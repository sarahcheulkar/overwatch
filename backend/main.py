import os
import sys
import base64
from pathlib import Path
from flask import Flask, jsonify, request
from flask_cors import CORS
import cv2

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.sample_loader import get_available_samples, get_sample_path, get_temporal_sequences, get_temporal_path
from detection.object_detection import ObjectDetectionEngine
from backend.change_detection import SatelliteChangeDetector

app = Flask(__name__)
CORS(app)

# Initialize models
try:
    print("Loading YOLOv8 Engine...")
    detector = ObjectDetectionEngine("yolov8n.pt")
except Exception as e:
    print(f"Error loading YOLO: {e}")
    detector = None

try:
    print("Loading Satellite Change Detector...")
    change_detector = SatelliteChangeDetector()
except Exception as e:
    print(f"Error loading Change Detector: {e}")
    change_detector = None


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "status": "operational",
        "version": "4.1.0",
        "system": "OVERWATCH — AI Vision Intelligence",
        "ai_loaded": detector is not None,
        "change_detection_loaded": change_detector is not None
    })

@app.route('/api/samples', methods=['GET'])
def list_samples():
    """List available real sample images."""
    samples = get_available_samples()
    return jsonify({"samples": samples})
    
@app.route('/api/regions', methods=['GET'])
def list_regions():
    """List available regions for change detection."""
    regions = get_temporal_sequences()
    return jsonify({"regions": regions})

@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    """Analyze a selected sample image."""
    data = request.json
    filename = data.get("filename")
    
    if not filename:
        return jsonify({"error": "No filename provided"}), 400
        
    path = get_sample_path(filename)
    if not path.exists():
        return jsonify({"error": "File not found"}), 404
        
    if not detector:
        return jsonify({"error": "AI Engine not initialized"}), 500
        
    try:
        detections, annotated_b64 = detector.detect(path)
        summary = detector.get_detection_summary(detections)
        
        return jsonify({
            "success": True,
            "filename": filename,
            "detections": detections,
            "summary": summary,
            "annotated_image": annotated_b64
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/detect_change', methods=['POST'])
def detect_change():
    """Perform change detection between two satellite images."""
    data = request.json
    filename1 = data.get("image1")
    filename2 = data.get("image2")
    
    if not filename1 or not filename2:
        return jsonify({"error": "Missing image filenames"}), 400
        
    path1 = get_temporal_path(filename1)
    path2 = get_temporal_path(filename2)
    
    if not path1.exists() or not path2.exists():
        return jsonify({"error": "One or both files not found"}), 404
        
    if not change_detector:
        return jsonify({"error": "Change Detection Engine not initialized"}), 500
        
    try:
        img1 = cv2.imread(str(path1))
        _, buffer1 = cv2.imencode('.jpg', img1)
        b64_str1 = base64.b64encode(buffer1).decode('utf-8')
        
        result = change_detector.detect_changes(path1, path2)
        
        return jsonify({
            "success": True,
            "image1": filename1,
            "image2": filename2,
            "base_image_b64": b64_str1,
            **result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🛰️ OVERWATCH v4.1 — AI Satellite Intelligence API")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5001, debug=True)
