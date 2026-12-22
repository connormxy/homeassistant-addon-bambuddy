"""Home Assistant add-on entrypoint for Bambuddy Obico ML API.

Reads Supervisor ``/data/options.json``, maps add-on options to environment
variables consumed by upstream ``auth.py`` / ``addon_wsgi.py``, and replaces
itself with Gunicorn serving ``addon_wsgi:app``.
"""

import json
import math
import os
import sys

OPTIONS_FILE = "/data/options.json"
VALID_LOG_LEVELS = ("debug", "info", "warning", "error", "critical")
MIN_WORKERS = 1
MAX_WORKERS = 4
MIN_THRESH = 0.01
MAX_THRESH = 0.99


def load_options(path):
    """Load HA options.json, failing closed if the file exists but is unreadable/corrupt."""
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except Exception as exc:
        print(
            f"FATAL: Failed reading/parsing {path} ({exc}); refusing to start with empty options "
            f"(which would silently disable ML_API_TOKEN authentication).",
            file=sys.stderr,
        )
        sys.exit(1)
    if not isinstance(data, dict):
        print(
            f"FATAL: {path} must contain a JSON object (got {type(data).__name__}); refusing to start.",
            file=sys.stderr,
        )
        sys.exit(1)
    return data


def main():
    options = load_options(OPTIONS_FILE)

    # Bounding boxes toggle (backward-compatible default: true)
    if "draw_bounding_boxes" in options and options["draw_bounding_boxes"] is not None:
        os.environ["DRAW_BOUNDING_BOXES"] = str(bool(options["draw_bounding_boxes"])).lower()
    else:
        os.environ.setdefault("DRAW_BOUNDING_BOXES", "true")

    # Optional Bearer token authentication (consumed by upstream auth.py)
    raw_token = options.get("ml_api_token")
    if isinstance(raw_token, str) and raw_token.strip():
        os.environ["ML_API_TOKEN"] = raw_token.strip()

    # Optional detection threshold override (consumed by addon_wsgi.py -> server.THRESH)
    raw_threshold = options.get("detection_threshold")
    if raw_threshold is not None and not isinstance(raw_threshold, bool) and str(raw_threshold).strip() != "":
        try:
            parsed_thresh = float(raw_threshold)
            if math.isfinite(parsed_thresh) and MIN_THRESH <= parsed_thresh <= MAX_THRESH:
                os.environ["THRESH"] = str(parsed_thresh)
            else:
                print(
                    f"Ignoring out-of-range detection_threshold={raw_threshold!r} "
                    f"(expected {MIN_THRESH}..{MAX_THRESH})",
                    file=sys.stderr,
                )
        except (TypeError, ValueError):
            print(
                f"Ignoring invalid detection_threshold={raw_threshold!r}",
                file=sys.stderr,
            )

    # Optional Gunicorn worker count (default 1; each worker loads ONNX weights)
    workers = 1
    raw_workers = options.get("workers", os.environ.get("WORKERS"))
    if raw_workers is not None and not isinstance(raw_workers, bool) and str(raw_workers).strip() != "":
        try:
            parsed_workers = int(raw_workers)
            if MIN_WORKERS <= parsed_workers <= MAX_WORKERS:
                workers = parsed_workers
            else:
                print(
                    f"Ignoring out-of-range workers={raw_workers!r} "
                    f"(expected {MIN_WORKERS}..{MAX_WORKERS}); defaulting to 1",
                    file=sys.stderr,
                )
        except (TypeError, ValueError):
            print(
                f"Ignoring invalid workers={raw_workers!r}; defaulting to 1",
                file=sys.stderr,
            )

    # Optional log level (default info)
    log_level = os.environ.get("LOG_LEVEL", "info").strip().lower()
    if log_level not in VALID_LOG_LEVELS:
        log_level = "info"
    raw_log_level = options.get("log_level")
    if isinstance(raw_log_level, str) and raw_log_level.strip():
        candidate = raw_log_level.strip().lower()
        if candidate in VALID_LOG_LEVELS:
            log_level = candidate
        else:
            print(
                f"Ignoring invalid log_level={raw_log_level!r}; using {log_level}",
                file=sys.stderr,
            )
    os.environ["LOG_LEVEL"] = log_level

    token_state = "enabled" if os.environ.get("ML_API_TOKEN") else "disabled"
    thresh_state = os.environ.get("THRESH", "upstream-default(0.08)")
    print(
        f"Starting Obico ML API: workers={workers}, log_level={log_level}, "
        f"draw_bounding_boxes={os.environ['DRAW_BOUNDING_BOXES']}, "
        f"ml_api_token={token_state}, threshold={thresh_state}",
        flush=True,
    )

    cmd = [
        "gunicorn",
        "--bind", "0.0.0.0:3333",
        "--chdir", "/app",
        "--limit-request-line", "8190",
        "--workers", str(workers),
        "--timeout", "120",
        "--log-level", log_level,
    ]
    if log_level == "debug":
        cmd.extend(["--access-logfile", "-"])
    cmd.append("addon_wsgi:app")

    os.execvp("gunicorn", cmd)


if __name__ == "__main__":
    main()
