"""Home Assistant App 3-way settings reconciler for Bambuddy.

Uses Bambuddy's own SQLAlchemy async engine (`init_db`, `async_session`,
`Settings`) so first-boot initialization works identically on both SQLite
and external PostgreSQL (`DATABASE_URL`).

Reconciliation model (adapted from Antigravity Studio's `solve_3way` engine):
  - Persists origin metadata in `/config/data/.addon_settings_origin.json`.
  - Tracks `(prev_ha, cur_ha, db_val)` for DB-only HA App Config options
    (`preferred_slicer`, `obico_ml_url`):
      * Fresh Boot #1 (no DB row): seeds HA App Config value (`source="explicit"`).
      * Upgrade bootstrap (`S-Upgrade`, no origin file yet, existing non-empty DB row):
        never overwrites existing DB settings; records `"explicit"` if equal or
        `"custom"` if the Bambuddy Web UI already holds a different value.
      * HA Config changed (`cur_ha != prev_ha`): applies new HA value to DB.
      * Web UI changed while HA Config unchanged (`S3`): preserves Web UI value
        (`source="custom"`) and logs a loud startup notice banner.
      * HA Config cleared (`X -> ""`):
          - If `db_val != prev_ha` (`S7`): preserves Web UI value safely.
          - If `db_val == prev_ha` (`S6`): clears back to default when
            `preserve_on_unedited_delete=False` (`obico_ml_url`), or hands
            ownership to Web UI when `preserve_on_unedited_delete=True`
            (`preferred_slicer`).
  - Hybrid DB+env options (`orcaslicer_api_url`, `bambu_studio_api_url`) are
    never written into the DB (preserving upstream env fallback), but are
    inspected read-only so any active Web UI override is shown in the banner.
  - Supervisor MQTT auto-discovery (`mqtt_*`) seeds whenever DB `mqtt_broker`
    is absent or empty string, preserving any manual broker configured in UI.
"""

import asyncio
import json
import logging
import os
import sys
import time
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
logger = logging.getLogger("init_settings")

ORIGIN_FILE = os.environ.get("ADDON_SETTINGS_ORIGIN_FILE", "/config/data/.addon_settings_origin.json")

# Ensure /app is importable regardless of working directory
if "/app" not in sys.path and os.path.isdir("/app/backend"):
    sys.path.insert(0, "/app")


def inspect_json_file(path: str) -> tuple[dict[str, Any], bool]:
    """Load JSON safely with 150ms retry. Returns (data, is_valid)."""
    if not os.path.isfile(path):
        return {}, True
    if os.path.getsize(path) == 0:
        time.sleep(0.15)
        if os.path.getsize(path) == 0:
            return {}, True
    for attempt in range(2):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            if isinstance(data, dict):
                return data, True
        except Exception:
            if attempt == 0:
                time.sleep(0.15)
    logger.warning("Refusing to parse corrupted origin file '%s'; preserving DB values.", path)
    return {}, False


def save_json_atomic(path: str, data: dict[str, Any]) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(tmp_path, path)


def solve_3way(
    cur_ha_raw: str,
    prev_entry: dict[str, Any] | None,
    db_val_raw: str,
    *,
    default_val: str = "",
    preserve_on_unedited_delete: bool = False,
    first_bootstrap: bool = False,
) -> tuple[str, str, str, bool]:
    """Unified 3-way state machine solver for a single HA-backed DB setting.

    Returns `(applied_val, source, recorded_ha_val, should_write_db)`.
    """
    cur_ha = (cur_ha_raw or "").strip()
    db_val = (db_val_raw or "").strip()

    # S-Upgrade / first bootstrap without prior origin state:
    # Never overwrite an existing non-empty DB value on an upgrading installation.
    if first_bootstrap and not prev_entry:
        if db_val:
            if cur_ha and db_val == cur_ha:
                return (db_val, "explicit", cur_ha, False)
            if cur_ha:
                return (db_val, "custom", cur_ha, False)
            return (db_val, "custom", "", False)
        if cur_ha:
            return (cur_ha, "explicit", cur_ha, True)
        return (default_val, "auto", "", False)

    entry = prev_entry or {}
    prev_ha = (entry.get("ha_config_val") or "").strip()
    prev_applied = (entry.get("applied_val") or "").strip()
    prev_source = (entry.get("source") or "auto").strip()

    # Rule 1 (S1): User explicitly set or changed value in HA App Config
    if cur_ha and cur_ha != prev_ha:
        return (cur_ha, "explicit", cur_ha, db_val != cur_ha)

    # Rule 1b (S6 / S7): User explicitly cleared value in HA App Config (X -> "")
    if not cur_ha and prev_ha:
        custom_val = ""
        if db_val and db_val != prev_ha:
            custom_val = db_val
        elif prev_source == "custom" and prev_applied and prev_applied != prev_ha:
            custom_val = prev_applied

        if custom_val:
            # S7 (Ambiguous delete after Web UI edit): preserve Web UI value safely
            return (custom_val, "custom", "", False)

        # S6 (Unedited HA config deleted)
        if preserve_on_unedited_delete:
            kept = db_val or prev_ha or default_val
            return (kept, "auto", "", False)

        return (default_val, "auto", "", db_val != default_val)

    # Rule 2 (S2 / S3): Explicit HA option unchanged (X -> X)
    if cur_ha and cur_ha == prev_ha:
        if db_val and db_val != cur_ha:
            return (db_val, "custom", cur_ha, False)
        if not db_val and prev_applied:
            # User cleared value in Bambuddy Web UI (or DB was reset while HA stayed X)
            if prev_source == "custom":
                return ("", "custom", cur_ha, False)
            return (cur_ha, "explicit", cur_ha, True)
        if prev_source == "custom" and prev_applied and prev_applied != cur_ha:
            return (prev_applied, "custom", cur_ha, False)
        return (cur_ha, "explicit", cur_ha, db_val != cur_ha)

    # Rule 3 (S0): Blank -> Blank
    if db_val:
        src = "auto" if (prev_source == "auto" and db_val == prev_applied) else "custom"
        return (db_val, src, "", False)
    return (default_val, "auto", "", False)


async def _ensure_schema_and_read_settings(keys: list[str]) -> dict[str, str]:
    from sqlalchemy import select, text
    from backend.app.core.database import async_session, init_db
    from backend.app.models.settings import Settings

    needs_init = False
    try:
        async with async_session() as db:
            await db.execute(text("SELECT 1 FROM settings LIMIT 1"))
    except Exception:
        needs_init = True

    if needs_init:
        logger.info("Settings table not initialized yet; running Bambuddy init_db() for first-boot setup...")
        await init_db()

    async with async_session() as db:
        rows = (await db.execute(select(Settings).where(Settings.key.in_(keys)))).scalars().all()
        return {row.key: (row.value or "") for row in rows}


async def _write_settings(updates: dict[str, str]) -> None:
    if not updates:
        return
    from sqlalchemy import select
    from backend.app.core.database import async_session
    from backend.app.models.settings import Settings

    async with async_session() as db:
        existing_rows = (
            await db.execute(select(Settings).where(Settings.key.in_(list(updates.keys()))))
        ).scalars().all()
        by_key = {row.key: row for row in existing_rows}
        for key, value in updates.items():
            if key in by_key:
                logger.info("Updating DB setting '%s'", key)
                by_key[key].value = str(value)
            else:
                logger.info("Inserting DB setting '%s'", key)
                db.add(Settings(key=key, value=str(value)))
        await db.commit()


def _print_override_banner(notices: list[str]) -> None:
    if not notices:
        return
    print("----------------------------------------------------------------------", flush=True)
    print("  WARNING: IN-APP OVERRIDES ACTIVE (Bambuddy Web UI Setting Respected):", flush=True)
    for notice in notices:
        print(notice, flush=True)
    print("  [i] Tip: Update or clear those fields in the Home Assistant App", flush=True)
    print("      Configuration tab to match and silence this notice.", flush=True)
    print("----------------------------------------------------------------------", flush=True)


async def sync_settings() -> None:
    from backend.app.core.database import engine

    origin_exists = os.path.isfile(ORIGIN_FILE)
    origin, origin_valid = inspect_json_file(ORIGIN_FILE)
    if not origin_valid:
        return

    tracked_3way = [
        {
            "key": "preferred_slicer",
            "label": "Preferred Slicer",
            "env": "PREFERRED_SLICER",
            "default": "bambu_studio",
            "preserve_on_unedited_delete": True,
        },
        {
            "key": "obico_ml_url",
            "label": "Obico ML URL",
            "env": "OBICO_ML_URL",
            "default": "",
            "preserve_on_unedited_delete": False,
        },
    ]

    hybrid_readonly = [
        ("bambu_studio_api_url", "Bambu Studio API URL", "BAMBU_STUDIO_API_URL"),
        ("orcaslicer_api_url", "OrcaSlicer API URL", "SLICER_API_URL"),
    ]

    mqtt_env_map = {
        "mqtt_enabled": (os.environ.get("MQTT_ENABLED") or "").strip(),
        "mqtt_broker": (os.environ.get("MQTT_BROKER") or "").strip(),
        "mqtt_port": (os.environ.get("MQTT_PORT") or "").strip(),
        "mqtt_username": (os.environ.get("MQTT_USERNAME") or "").strip(),
        "mqtt_password": (os.environ.get("MQTT_PASSWORD") or "").strip(),
        "mqtt_use_tls": (os.environ.get("MQTT_USE_TLS") or "").strip(),
    }

    all_keys = (
        [item["key"] for item in tracked_3way]
        + [k for k, _, _ in hybrid_readonly]
        + list(mqtt_env_map.keys())
    )

    try:
        db_values = await _ensure_schema_and_read_settings(all_keys)
        updates: dict[str, str] = {}
        new_origin: dict[str, Any] = dict(origin)
        notices: list[str] = []

        # 1. Reconcile DB-only HA App Config options via 3-way state machine
        for spec in tracked_3way:
            key = spec["key"]
            cur_ha = (os.environ.get(spec["env"]) or "").strip()
            db_val = (db_values.get(key) or "").strip()
            prev_entry = origin.get(key) if isinstance(origin.get(key), dict) else None

            applied, source, recorded_ha, should_write = solve_3way(
                cur_ha,
                prev_entry,
                db_val,
                default_val=spec["default"],
                preserve_on_unedited_delete=spec["preserve_on_unedited_delete"],
                first_bootstrap=(not origin_exists),
            )
            if should_write:
                updates[key] = applied
            new_origin[key] = {
                "source": source,
                "applied_val": applied,
                "ha_config_val": recorded_ha,
            }

            if source == "custom" and recorded_ha and applied != recorded_ha:
                app_disp = f"'{applied}'" if applied else "blank"
                notices.append(
                    f"  - {spec['label'] + ':':22s} Using Web UI {app_disp}\n"
                    f"                             (HA App Config is set to '{recorded_ha}')"
                )
            elif not cur_ha and prev_entry and (prev_entry.get("ha_config_val") or "").strip() and source == "custom":
                logger.info(
                    "HA App Config '%s' was cleared while Bambuddy Web UI had '%s'; preserved Web UI value.",
                    key,
                    applied,
                )

        # 2. Seed Supervisor MQTT auto-discovery when DB mqtt_broker is absent/empty
        if mqtt_env_map["mqtt_broker"]:
            existing_broker = (db_values.get("mqtt_broker") or "").strip()
            if not existing_broker:
                logger.info("Seeding Supervisor-discovered MQTT settings into Bambuddy DB (no broker configured yet).")
                for mkey, mval in mqtt_env_map.items():
                    if mval:
                        updates[mkey] = mval
            else:
                logger.info("MQTT broker already configured in Bambuddy DB; preserving Web UI MQTT settings.")

        # 3. Inspect hybrid DB+env slicer URLs read-only for override visibility
        for db_key, label, env_key in hybrid_readonly:
            db_url = (db_values.get(db_key) or "").strip()
            ha_url = (os.environ.get(env_key) or "").strip()
            if db_url and ha_url and db_url.rstrip("/") != ha_url.rstrip("/"):
                notices.append(
                    f"  - {label + ':':22s} Using Web UI '{db_url}'\n"
                    f"                             (HA App Config fallback is '{ha_url}')"
                )

        await _write_settings(updates)
        save_json_atomic(ORIGIN_FILE, new_origin)
        _print_override_banner(notices)
        logger.info("Settings reconciliation completed (%d DB write(s)).", len(updates))
    finally:
        await engine.dispose()


def main() -> None:
    try:
        asyncio.run(sync_settings())
    except Exception as exc:
        logger.error("Failed to reconcile Bambuddy settings: %s", exc)


if __name__ == "__main__":
    main()
