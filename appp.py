import os
import uuid
import cv2
import math
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from ultralytics import YOLO

# ==============================
# App Configuration
# ==============================

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ==============================
# Load YOLO Model (Load Once)
# ==============================

print("Loading YOLO model...")
model = YOLO("yolov8n.pt")   # Use your trained model if available
print("Model loaded successfully!")

# ==============================
# Utility: Speed Calculation
# ==============================

def calculate_speed(prev_center, curr_center, fps):
    pixel_distance = math.sqrt(
        (curr_center[0] - prev_center[0])**2 +
        (curr_center[1] - prev_center[1])**2
    )
    time = 1 / fps
    return pixel_distance / time

# ==============================
# Video Processing Function
# ==============================

def process_video(video_path):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)

    biker_data = {}
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        results = model(frame)

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                confidence = float(box.conf[0])

                # Class ID 0 = person (modify if custom trained)
                if cls_id == 0 and confidence > 0.5:

                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    center = ((x1 + x2) // 2, (y1 + y2) // 2)

                    biker_id = 1  # Replace with real tracking logic

                    if biker_id not in biker_data:
                        biker_data[biker_id] = {
                            "prev_center": center,
                            "total_distance": 0,
                            "speed": 0
                        }
                    else:
                        speed = calculate_speed(
                            biker_data[biker_id]["prev_center"],
                            center,
                            fps
                        )

                        biker_data[biker_id]["speed"] = speed
                        biker_data[biker_id]["total_distance"] += speed
                        biker_data[biker_id]["prev_center"] = center

    cap.release()

    return biker_data


# ==============================
# API Routes
# ==============================

@app.route("/")
def home():
    return jsonify({"message": "Biker Track Analysis API Running"})


@app.route("/upload", methods=["POST"])
def upload_video():
    if "video" not in request.files:
        return jsonify({"error": "No video file uploaded"}), 400

    file = request.files["video"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    filename = secure_filename(file.filename)
    unique_name = str(uuid.uuid4()) + "_" + filename
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)

    file.save(filepath)

    # Process Video
    results = process_video(filepath)

    return jsonify({
        "status": "Processing Complete",
        "results": results
    })


# ==============================
# Run Server
# ==============================

if __name__ == "__main__":
    app.run(debug=True)