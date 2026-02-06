from flask import Flask, render_template, Response, request, jsonify
import cv2
from ultralytics import YOLO
import numpy as np
import base64
import json

app = Flask(__name__)

class YOLODetector:
    
    def __init__(self, model_path='runs/detect/train7/weights/best.pt'):
        self.model = YOLO(model_path)
        self.cap = None
        self.on_count = 0
        self.off_count = 0 
        self.current_frame = None
        
        self.on_count_buffer = []
        self.off_count_buffer = []
        self.buffer_size = 10

        self.monitor_state_time = {
            'on': {'count': 0, 'last_seen': 0},
            'off': {'count': 0, 'last_seen': 0}
        }
        self.state_persistence_threshold = 5

    def start_capture(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            return False
        return True

    def stop_capture(self):
        if self.cap:
            self.cap.release()
            self.cap = None
        self.current_frame = None 
        self.on_count_buffer = []
        self.off_count_buffer = [] 
        self.on_count = 0 
        self.off_count = 0

    def detect_monitors(self, frame):
        current_on_count = 0 
        current_off_count = 0
        height, width = frame.shape[:2]
        detections = []

        results = self.model(frame)
        class_labels = ['off', 'on']

        frame_area = height * width
        min_dimension = min(height, width)
        scale_factor = min_dimension / 1000 
        min_area = 1000 * (scale_factor ** 2)
        max_area = frame_area * 0.85

        for result in results[0].boxes:
            cls_id = int(result.cls)
            confidence = float(result.conf)
            
            if confidence < 0.65:
                continue

            x1, y1, x2, y2 = map(float, result.xyxy[0])
            box_width = x2 - x1
            box_height = y2 - y1 
            area = box_width * box_height

            if area < min_area or area > max_area:
                continue

            roi = frame[int(y1):int(y2), int(x1):int(x2)] 
            if roi.size == 0:
                continue
                
            if cls_id == 0:
                avg_brightness = np.mean(cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY))
                if avg_brightness > 180:
                    continue
            else:
                color_std = np.std(cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)[:,:,1])
                if color_std < 10:
                    continue

            detections.append({
                'class': class_labels[cls_id],
                'confidence': float(confidence),
                'bbox': [float(x1), float(y1), float(x2), float(y2)]
            })

            if cls_id == 0:
                current_off_count += 1
            else:
                current_on_count += 1

        self.on_count_buffer.append(current_on_count)
        self.off_count_buffer.append(current_off_count) 
        
        if len(self.on_count_buffer) > self.buffer_size:
            self.on_count_buffer.pop(0)
        if len(self.off_count_buffer) > self.buffer_size:
            self.off_count_buffer.pop(0)

        self.on_count = max(0, round(sum(self.on_count_buffer) / len(self.on_count_buffer))) if self.on_count_buffer else 0
        self.off_count = max(0, round(sum(self.off_count_buffer) / len(self.off_count_buffer))) if self.off_count_buffer else 0

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_base64 = base64.b64encode(buffer).decode('utf-8')

        return {
            'image': frame_base64,
            'detections': detections,
            'dimensions': {'width': float(width), 'height': float(height)}
        }

    def get_frame(self):
        if not self.cap:
            return None

        ret, frame = self.cap.read()
        if not ret:
            return None

        return self.detect_monitors(frame)

    def process_uploaded_image(self, image_path):
        self.on_count_buffer = []
        self.off_count_buffer = []
        frame = cv2.imread(image_path)
        if frame is None:
            return None
        return self.detect_monitors(frame)

detector = YOLODetector()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    def generate():
        while True:
            frame_data = detector.get_frame()
            if frame_data is None:
                break
            response = json.dumps(frame_data) + '\n'
            yield f"data: {response}\n\n"
    
    return Response(generate(), mimetype='text/event-stream')

@app.route('/start_detection')
def start_detection():
    success = detector.start_capture()
    if not success:
        return jsonify({'status': 'error', 'message': 'Could not access camera'}), 400
    return jsonify({
        'status': 'started',
        'on_monitors': detector.on_count,
        'off_monitors': detector.off_count
    })

@app.route('/stop_detection')
def stop_detection():
    detector.stop_capture()
    return jsonify({
        'status': 'stopped',
        'on_monitors': 0,
        'off_monitors': 0
    })

@app.route('/upload_image', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'No selected file'}), 400
    
    file_path = 'temp_upload.jpg'
    file.save(file_path)
    
    result = detector.process_uploaded_image(file_path)
    if result is None:
        return jsonify({'status': 'error', 'message': 'Could not process image'}), 400
    
    return jsonify({
        'status': 'success',
        'data': result,
        'on_monitors': detector.on_count,
        'off_monitors': detector.off_count
    })

@app.route('/get_monitor_counts')
def get_monitor_counts():
    return jsonify({
        'on_monitors': detector.on_count,
        'off_monitors': detector.off_count
    })

if __name__ == '__main__':
    app.run(debug=True)