"""Thin Home Assistant add-on WSGI overlay over upstream Obico ML API.

Imports upstream ``server`` (preserving ``GET /p/`` with deadline/backoff/auth
and ``GET /hc/`` unchanged) and registers the Bambuddy ``POST /detect/``
endpoint with optional bounding-box rendering.
"""

import base64
import binascii
import logging
import math
import os

# Guard against crafted PNG/JPEG decompression bombs before importing cv2
os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", str(16 * 1024 * 1024))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from flask import jsonify, request  # noqa: E402

import server  # noqa: E402
from auth import token_required  # noqa: E402
from lib.detection_model import detect  # noqa: E402

MIN_THRESH = 0.01
MAX_THRESH = 0.99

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
        if math.isfinite(_parsed_thresh) and MIN_THRESH <= _parsed_thresh <= MAX_THRESH:
            server.THRESH = _parsed_thresh
            app.logger.info("Configured detection threshold: %.4f", server.THRESH)
        else:
            app.logger.warning(
                "Ignoring out-of-range THRESH=%r (expected %.2f..%.2f); using %.4f",
                _env_thresh,
                MIN_THRESH,
                MAX_THRESH,
                server.THRESH,
            )
    except ValueError:
        app.logger.warning(
            "Ignoring invalid THRESH=%r; using %.4f",
            _env_thresh,
            server.THRESH,
        )


def draw_bounding_boxes(image, detections):
    """Draw red bounding boxes for upstream YOLO center-format (xc, yc, w, h) boxes."""
    img_h, img_w = image.shape[:2]
    for detection in detections:
        label, confidence, bbox = detection
        xc, yc, w, h = [float(v) for v in bbox]
        x1 = max(0, int(round(xc - w / 2.0)))
        y1 = max(0, int(round(yc - h / 2.0)))
        x2 = min(img_w - 1, int(round(xc + w / 2.0)))
        y2 = min(img_h - 1, int(round(yc + h / 2.0)))
        color = (0, 0, 255)  # Red color for bounding box
        cv2.rectangle(image, (x1, y1), (x2, y2), color, 5)
        text = f"{label}: {confidence:.2f}"
        cv2.putText(image, text, (x1, max(20, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 1.5, color, 2)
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
    if not img_base64 or not isinstance(img_base64, str):
        return jsonify({"error": "No image provided"}), 400

    try:
        try:
            img_bytes = base64.b64decode(img_base64)
        except (binascii.Error, TypeError, ValueError):
            return jsonify({"error": "Invalid base64 image"}), 400

        img_array = np.frombuffer(img_bytes, dtype=np.uint8)
        # Always decode as 8-bit 3-channel BGR (prevents uint16 /= 255 scaling bug)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if img is None:
            return jsonify({"error": "Failed to decode image"}), 400

        raw_threshold = data.get("threshold", None)
        threshold = server.THRESH
        if raw_threshold is not None and not isinstance(raw_threshold, bool):
            try:
                parsed = float(raw_threshold)
                if math.isfinite(parsed) and MIN_THRESH <= parsed <= MAX_THRESH:
                    threshold = parsed
                else:
                    app.logger.debug(
                        "Ignoring out-of-range threshold %r in /detect/ (expected %.2f..%.2f), using default %.4f",
                        raw_threshold,
                        MIN_THRESH,
                        MAX_THRESH,
                        threshold,
                    )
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

    except Exception:
        app.logger.exception("Error processing image in /detect/")
        return jsonify({"error": "Failed to process image"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3333, threaded=False)
