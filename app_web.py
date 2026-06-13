from flask import Flask, Response, jsonify, request
from flask_cors import CORS
import cv2
import threading
import platform
import time

from age_detector import AgeDetector

app = Flask(__name__)
CORS(app)

detector = None
cap = None
is_running = False

# Global state for stats
current_detections = []
current_fps = 0

def init_detector():
    global detector
    if detector is None:
        try:
            detector = AgeDetector()
            print("[INFO] Model loaded successfully.")
        except Exception as e:
            print(f"[ERROR] Loading model: {e}")

def generate_frames():
    global cap, is_running, current_detections, current_fps

    # Initialize camera if not running
    if cap is None or not cap.isOpened():
        if platform.system() == "Windows":
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        else:
            cap = cv2.VideoCapture(0)
            
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    is_running = True
    prev_time = time.time()

    while is_running:
        success, frame = cap.read()
        if not success:
            break
        
        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
        prev_time = curr_time
        current_fps = round(fps)

        if detector:
            result_frame, detections = detector.process_frame(frame)
            current_detections = detections
        else:
            result_frame = frame
            current_detections = []

        ret, buffer = cv2.imencode('.jpg', result_frame)
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/stats')
def stats():
    return jsonify({
        "detections": current_detections,
        "fps": current_fps
    })

@app.route('/stop_camera', methods=['POST'])
def stop_camera():
    global is_running, cap, current_detections
    is_running = False
    if cap is not None:
        cap.release()
        cap = None
    current_detections = []
    return jsonify({"status": "stopped"})

if __name__ == '__main__':
    init_detector()
    app.run(host='0.0.0.0', port=5000, threaded=True)
