"""
Core Age Detection Engine
=========================
Provides face detection and age prediction functionality using
OpenCV DNN with pre-trained Caffe models.
"""

import os
import cv2
import numpy as np

# ---------------------------------------------------------------------------
#  Constants
# ---------------------------------------------------------------------------

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")

FACE_PROTO = os.path.join(MODEL_DIR, "deploy.prototxt")
FACE_MODEL = os.path.join(MODEL_DIR, "res10_300x300_ssd_iter_140000.caffemodel")
AGE_PROTO = os.path.join(MODEL_DIR, "age_deploy.prototxt")
AGE_MODEL = os.path.join(MODEL_DIR, "age_net.caffemodel")

# Mean values used during training of the age model
MODEL_MEAN_VALUES = (78.4263377603, 87.7689143744, 114.895847746)

# Age ranges the model was trained to predict
AGE_CATEGORIES = [
    "(0-2)",
    "(4-6)",
    "(8-12)",
    "(15-20)",
    "(25-32)",
    "(38-43)",
    "(48-53)",
    "(60-100)",
]

# Minimum confidence for a face detection to be considered valid
FACE_CONFIDENCE_THRESHOLD = 0.7

# ---------------------------------------------------------------------------
#  Detector class
# ---------------------------------------------------------------------------


class AgeDetector:
    """Detects faces and predicts age ranges from images / frames."""

    def __init__(self):
        self._check_models()
        self.face_net = cv2.dnn.readNetFromCaffe(FACE_PROTO, FACE_MODEL)
        self.age_net = cv2.dnn.readNetFromCaffe(AGE_PROTO, AGE_MODEL)

    # ------------------------------------------------------------------
    #  Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _check_models():
        """Raise an error if any required model file is missing."""
        for path in (FACE_PROTO, FACE_MODEL, AGE_PROTO, AGE_MODEL):
            if not os.path.isfile(path):
                raise FileNotFoundError(
                    f"Model file not found: {path}\n"
                    "Run  python download_models.py  first to fetch the models."
                )

    def _detect_faces(self, frame):
        """Return a list of (x1, y1, x2, y2) bounding boxes for detected faces."""
        h, w = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(
            frame, 1.0, (300, 300), (104.0, 177.0, 123.0)
        )
        self.face_net.setInput(blob)
        detections = self.face_net.forward()

        boxes = []
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            if confidence < FACE_CONFIDENCE_THRESHOLD:
                continue
            x1 = int(detections[0, 0, i, 3] * w)
            y1 = int(detections[0, 0, i, 4] * h)
            x2 = int(detections[0, 0, i, 5] * w)
            y2 = int(detections[0, 0, i, 6] * h)
            # Clamp to image bounds
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w - 1, x2), min(h - 1, y2)
            boxes.append((x1, y1, x2, y2))
        return boxes

    def _predict_age(self, face_roi):
        """Predict age range for a single face ROI (BGR numpy array)."""
        blob = cv2.dnn.blobFromImage(
            face_roi, 1.0, (227, 227), MODEL_MEAN_VALUES, swapRB=False
        )
        self.age_net.setInput(blob)
        preds = self.age_net.forward()
        idx = preds[0].argmax()
        return AGE_CATEGORIES[idx], float(preds[0][idx])

    # ------------------------------------------------------------------
    #  Public API
    # ------------------------------------------------------------------

    def process_frame(self, frame):
        """
        Detect faces and predict ages in *frame*.

        Parameters
        ----------
        frame : numpy.ndarray
            BGR image (as read by ``cv2.imread`` or captured from a webcam).

        Returns
        -------
        result_frame : numpy.ndarray
            Copy of *frame* with bounding boxes and age labels drawn.
        detections : list[dict]
            Each dict has keys ``box`` (x1, y1, x2, y2), ``age`` (str),
            and ``confidence`` (float).
        """
        result = frame.copy()
        detections = []
        boxes = self._detect_faces(frame)

        for x1, y1, x2, y2 in boxes:
            face_roi = frame[y1:y2, x1:x2]
            if face_roi.size == 0:
                continue

            age_range, conf = self._predict_age(face_roi)
            detections.append(
                {"box": (x1, y1, x2, y2), "age": age_range, "confidence": conf}
            )

            # Draw bounding box
            cv2.rectangle(result, (x1, y1), (x2, y2), (0, 220, 120), 2)

            # Draw label background
            label = f"Age: {age_range}"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.65
            thickness = 2
            (tw, th), baseline = cv2.getTextSize(label, font, font_scale, thickness)
            cv2.rectangle(
                result,
                (x1, y1 - th - 14),
                (x1 + tw + 8, y1),
                (0, 220, 120),
                cv2.FILLED,
            )
            cv2.putText(
                result,
                label,
                (x1 + 4, y1 - 8),
                font,
                font_scale,
                (0, 0, 0),
                thickness,
                cv2.LINE_AA,
            )

        return result, detections

    def process_image(self, image_path):
        """Load an image from disk and run detection."""
        frame = cv2.imread(image_path)
        if frame is None:
            raise ValueError(f"Could not read image: {image_path}")
        return self.process_frame(frame)
