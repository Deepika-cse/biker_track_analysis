from flask import Flask, request, jsonify
import os
import cv2

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'message': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'No file selected'}), 400
    
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    cap = cv2.VideoCapture(file_path)
    results = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # **Sample Object Detection using Haar Cascade**
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        objects = cascade.detectMultiScale(gray, 1.1, 4)

        for (x, y, w, h) in objects:
            results.append({
                'label': 'Biker',
                'confidence': 0.95,
                'x': int(x),
                'y': int(y),
                'width': int(w),
                'height': int(h),
                'front_wheel_speed': 120,
                'rear_wheel_speed': 115,
                'rpm': 5000,
                'throttle': 40,
                'power': 85,
                'tilt_angle': 30
            })

    cap.release()

    if not results:
        return jsonify({'message': 'No biker detected'}), 400

    return jsonify({'stats': results})

if __name__ == '__main__':
    app.run(debug=True)
