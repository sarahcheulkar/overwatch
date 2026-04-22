"""
OVERWATCH — Object Detection Module
YOLOv8-based object detection for real aerial imagery.
Detects airplanes, cars, trucks, boats.
"""

import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO

class ObjectDetectionEngine:
    def __init__(self, model_name="yolov8n.pt"):
        print(f"Loading {model_name}...")
        self.model = YOLO(model_name)
    
    def detect(self, image_path):
        """Run detection on a single image and return detections and annotated image base64."""
        import base64
        image = cv2.imread(str(image_path))
        if image is None:
            return [], None
            
        results = self.model(image)
        
        detections = []
        for r in results:
            boxes = r.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = box.conf[0].item()
                cls = int(box.cls[0].item())
                class_name = self.model.names[cls]
                
                # Filter for surveillance-relevant objects (vehicles, planes, boats)
                relevant_classes = ['car', 'truck', 'bus', 'train', 'airplane', 'boat']
                if class_name in relevant_classes and conf > 0.3:
                    detections.append({
                        "class_name": class_name,
                        "confidence": round(conf, 3),
                        "bbox": [int(x1), int(y1), int(x2 - x1), int(y2 - y1)],
                        "center": [int((x1 + x2) / 2), int((y1 + y2) / 2)]
                    })
        
        # Get annotated image
        annotated_img = results[0].plot()
        _, buffer = cv2.imencode('.jpg', annotated_img)
        img_b64 = base64.b64encode(buffer).decode('utf-8')
        
        return detections, img_b64
        
    def get_detection_summary(self, detections):
        """Generate summary statistics from detections."""
        summary = {
            "total_objects": len(detections),
            "by_class": {},
            "avg_confidence": 0.0,
            "high_confidence_count": 0
        }

        if not detections:
            return summary

        for det in detections:
            cls = det["class_name"]
            if cls not in summary["by_class"]:
                summary["by_class"][cls] = {"count": 0, "avg_conf": 0}
            summary["by_class"][cls]["count"] += 1
            summary["by_class"][cls]["avg_conf"] += det["confidence"]

            if det["confidence"] > 0.8:
                summary["high_confidence_count"] += 1

        for cls in summary["by_class"]:
            count = summary["by_class"][cls]["count"]
            summary["by_class"][cls]["avg_conf"] = round(
                summary["by_class"][cls]["avg_conf"] / count, 3)

        summary["avg_confidence"] = round(
            np.mean([d["confidence"] for d in detections]), 3)

        return summary
