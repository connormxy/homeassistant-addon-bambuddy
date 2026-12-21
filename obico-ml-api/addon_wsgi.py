"""Thin Home Assistant add-on WSGI overlay over upstream Obico ML API.

Imports upstream ``server`` (preserving ``GET /p/`` with deadline/backoff/auth
and ``GET /hc/`` unchanged) and registers the Bambuddy ``POST /detect/``
endpoint with optional bounding-box rendering.
"""

import base64
import binascii
import logging
import os

import cv2
import numpy as np
from flask import jsonify, request

import server
from auth import token_required
from lib.detection_model import detect

app = server.app
application = app
# Cap request body size (16 MiB) against unbounded LAN POST /detect/ payloads
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

_log_level_name = os.environ.get("LOG_LEVEL", "info").strip().upper()
_log_level = getattr(logging, _log_level_name, logging.INFO)
logging.basicConfig(level=_log_level)
app.logger.setLevel(_log_level)

_env_thresh = os.environ.get("THRESH", "").strip()
if _env_thresh:
    try:
        _parsed_thresh = float(_env_thresh)
        if 0.01 <= _parsed_thresh <= 0.99:
            server.THRESH = _parsed_thresh
            app.logger.info("Configured detection threshold: %.4f", server.THRESH)
        else:
            app.logger.warning(
                "Ignoring out-of-range THRESH=%r (expected 0.01..0.99); using %.4f",
                _env_thresh,
                server.THRESH,
            )
    except ValueError:
        app.logger.warning(
            "Ignoring invalid THRESH=%r; using %.4f",
            _env_thresh,
            server.THRESH,
        )


def draw_bounding_boxes(image, detections):
    for detection in detections:
        label, confidence, bbox = detection
        x, y, w, h = [int(v) for v in bbox]
        color = (0, 0, 255)  # Red color for bounding box
        cv2.rectangle(image, (x, y), (x + w, y + h), color, 5)
        text = f"{label}: {confidence:.2f}"
        cv2.putText(image, text, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 1.5, color, 2)
    return image


@app.route("/", methods=["GET"])
def index():
    return "Hello from the Obico ML Addon!"


@app.route("/detect/", methods=["POST"])
@token_required
def failure_detect():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "No image provided"}), 400

    img_base64 = data.get("img", None)
    if not img_base64:
        return jsonify({"error": "No image provided"}), 400

    try:
        try:
            img_bytes = base64.b64decode(img_base64)
        except (binascii.Error, TypeError, ValueError) as exc:
            return jsonify({"error": f"Invalid base64 image - {exc}"}), 400

        img_array = np.frombuffer(img_bytes, dtype=np.uint8)
        img = cv2.imdecode(img_array, -1)
        if img is None:
            return jsonify({"error": "Failed to decode image"}), 400
        if img.ndim == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        elif img.ndim == 3 and img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        raw_threshold = data.get("threshold", None)
        threshold = server.THRESH
        if raw_threshold is not None:
            try:
                threshold = float(raw_threshold)
            except (TypeError, ValueError):
                app.logger.debug(
                    "Ignoring non-numeric threshold %r in /detect/, using default %.4f",
                    raw_threshold,
                    threshold,
                )

        detections = detect(server.net_main, img, thresh=threshold)

        if os.environ.get("DRAW_BOUNDING_BOXES", "true").lower() == "true":
            img_with_boxes = draw_bounding_boxes(img, detections)
        else:
            img_with_boxes = img

        ok, buffer = cv2.imencode(".jpg", img_with_boxes)
        if not ok:
            return jsonify({"error": "Failed to encode annotated image"}), 500
        img_with_boxes_base64 = base64.b64encode(buffer).decode("utf-8")

        return jsonify({
            "detections": detections,
            "image_with_detections": img_with_boxes_base64,
        }), 200

    except Exception as exc:
        app.logger.error("Error processing image: %s", str(exc))
        return jsonify({"error": f"Failed to process image - {str(exc)}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3333, threaded=False)
