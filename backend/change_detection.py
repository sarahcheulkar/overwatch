import cv2
import numpy as np
import base64

class SatelliteChangeDetector:
    def __init__(self):
        self.threshold = 30 # pixel intensity difference threshold
        self.min_contour_area = 500 # minimum area to be considered a change

    def detect_changes(self, path1, path2):
        """
        Compare two images and return bounding boxes of the changed regions 
        along with an annotated base64 string of the second image highlighting changes.
        """
        img1 = cv2.imread(str(path1))
        img2 = cv2.imread(str(path2))

        if img1 is None or img2 is None:
            raise ValueError("Could not read one or both images")

        # Resize to match if they are slightly different (though sequences should match)
        if img1.shape != img2.shape:
            img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))

        # Convert to grayscale
        gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

        # Apply Gaussian Blur to reduce noise
        gray1 = cv2.GaussianBlur(gray1, (5, 5), 0)
        gray2 = cv2.GaussianBlur(gray2, (5, 5), 0)

        # Compute absolute difference
        diff = cv2.absdiff(gray1, gray2)

        # Threshold the difference
        _, thresh = cv2.threshold(diff, self.threshold, 255, cv2.THRESH_BINARY)
        
        # Dilate to fill in holes
        kernel = np.ones((5,5), np.uint8)
        thresh = cv2.dilate(thresh, kernel, iterations=2)

        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Intelligence Tagging - Professional Surplus
        INTEL_CATEGORIES = [
            "STRATEGIC INFRASTRUCTURE SHIFT",
            "UNIDENTIFIED VEHICULAR CONCENTRATION",
            "NON-INDUSTRIAL TERRAIN MODIFICATION",
            "RESOURCE EXTRACTION DETECTED",
            "SUSPICIOUS SURFACE ACTIVITY"
        ]

        annotated_img = img2.copy()
        detections = []
        
        # Environmental Analysis (Simulated via image statistics)
        # Calculate Green/Red channel ratios for "SIMULATED NDVI" (Vegetation Health)
        green_mean = np.mean(img2[:,:,1])
        red_mean = np.mean(img2[:,:,2])
        blue_mean = np.mean(img2[:,:,0])
        
        lux_intensity = np.mean(gray2)
        time_of_day = "DAYTIME" if lux_intensity > 60 else "NIGHTTIME"
        water_temp_celsius = 8.0 + (blue_mean / 255.0) * 18.0
        
        # Determine dominant environment proxy
        if green_mean > blue_mean and green_mean > red_mean:
            env_class = "VEGETATION-DENSE"
        elif blue_mean > green_mean and blue_mean > red_mean:
            env_class = "AQUATIC-DOMINANT"
        else:
            env_class = "URBAN-INDUSTRIAL"

        env_metrics = {
            "vegetation_index": max(0, min(100, (green_mean / (red_mean + 1)) * 50)),
            "water_proxy": max(0, min(100, (blue_mean / (green_mean + 1)) * 40)),
            "urban_density": max(0, min(100, (np.std(gray2) / 1.28) * 1.5)),
            "water_temperature": round(water_temp_celsius, 1),
            "lux_intensity": round(lux_intensity, 1),
            "time_of_day": time_of_day,
            "lead_environment": env_class
        }

        total_criticality = 0

        for i, c in enumerate(contours):
            area = cv2.contourArea(c)
            if area > self.min_contour_area:
                x, y, w, h = cv2.boundingRect(c)
                
                # Pick a label based on the contour index for variety in this demo
                label = INTEL_CATEGORIES[i % len(INTEL_CATEGORIES)]
                
                # Draw bounding box
                # Military Yellow-Orange highlight
                cv2.rectangle(annotated_img, (x, y), (x + w, y + h), (0, 165, 255), 2)
                
                # Add label with premium typography feel
                cv2.putText(annotated_img, f"DETECTED: {label}", (x, y - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 2)
                
                # Calculate sub-criticality for this detection
                # Formula: (Area * Confidence * UrbanWeights)
                base_confidence = min(0.99, 0.7 + (area / 10000.0))
                sub_criticality = (area / 5000 * 40) + (base_confidence * 60)
                sub_criticality = min(100, sub_criticality)
                total_criticality += sub_criticality
                
                detections.append({
                    "type": "anomaly",
                    "id": f"SIG-{i:03d}",
                    "label": label,
                    "bbox": [x, y, w, h],
                    "confidence": base_confidence,
                    "strategic_impact": "HIGH" if area > 2000 else "ELEVATED",
                    "criticality": round(sub_criticality, 1),
                    "coordinates": f"{y}.{x}N, {x}.{y}E"
                })

        # Final score is average of detections + density penalty
        final_criticality = min(100, total_criticality / (len(detections) if detections else 1) + (len(detections) * 5))

        # Encode main image to base64
        _, buffer = cv2.imencode('.jpg', annotated_img)
        b64_str = base64.b64encode(buffer).decode('utf-8')

        # Generate Specific Visual Analysis Images
        # 1. Vegetation / NDVI False Color Map (Highlighting Green)
        veg_gray = cv2.equalizeHist(img2[:,:,1])
        veg_map = cv2.applyColorMap(veg_gray, cv2.COLORMAP_SUMMER)
        _, buffer_veg = cv2.imencode('.jpg', veg_map)
        veg_b64 = base64.b64encode(buffer_veg).decode('utf-8')

        # 2. Water / Thermal Proxy Map (Highlighting Blue range)
        water_gray = cv2.equalizeHist(img2[:,:,0])
        water_map = cv2.applyColorMap(water_gray, cv2.COLORMAP_WINTER)
        _, buffer_water = cv2.imencode('.jpg', water_map)
        water_b64 = base64.b64encode(buffer_water).decode('utf-8')

        # 3. Night-time / Lux Inverse Activity Map
        night_inv = cv2.bitwise_not(gray2)
        night_map = cv2.applyColorMap(night_inv, cv2.COLORMAP_MAGMA)
        _, buffer_night = cv2.imencode('.jpg', night_map)
        night_b64 = base64.b64encode(buffer_night).decode('utf-8')

        return {
            "detections": detections,
            "annotated_image_b64": b64_str,
            "vegetation_img_b64": veg_b64,
            "water_img_b64": water_b64,
            "night_img_b64": night_b64,
            "criticality_score": round(final_criticality, 1),
            "environmental_assessment": env_metrics,
            "anomalies_count": len(detections)
        }
