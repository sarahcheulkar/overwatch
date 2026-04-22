"""
OVERWATCH — Infrastructure Health Assessment
Road quality, bridge condition, building integrity, power grid,
port activity, and airport assessment from satellite imagery.
"""

import numpy as np
import cv2
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import CONDITION_LEVELS, INFRASTRUCTURE_TYPES, TILE_SIZE


class InfrastructureAssessment:
    """Assess infrastructure health from satellite/aerial imagery."""

    def __init__(self):
        self.assessment_history = []

    def full_assessment(self, image, detections=None):
        """Run complete infrastructure assessment."""
        result = {
            "timestamp": datetime.now().isoformat(),
            "road_assessment": self.assess_roads(image),
            "building_assessment": self.assess_buildings(image, detections),
            "power_grid": self.assess_power_grid(image),
            "port_activity": self.assess_port(image, detections),
            "airport_activity": self.assess_airport(image, detections),
            "overall_infrastructure_score": 0.0,
            "critical_issues": [],
            "asset_inventory": self._compute_inventory(detections)
        }

        # Compute overall score
        scores = [
            result["road_assessment"].get("condition_score", 0.5),
            result["building_assessment"].get("integrity_score", 0.5),
            result["power_grid"].get("health_score", 0.5),
        ]
        result["overall_infrastructure_score"] = round(
            float(np.mean(scores)), 3)

        # Critical issues
        if result["road_assessment"]["condition_score"] < 0.3:
            result["critical_issues"].append({
                "type": "ROAD_DEGRADATION",
                "severity": "HIGH",
                "details": "Road surfaces show significant degradation"
            })

        if result["building_assessment"]["integrity_score"] < 0.3:
            result["critical_issues"].append({
                "type": "STRUCTURAL_DAMAGE",
                "severity": "CRITICAL",
                "details": "Building integrity concerns detected"
            })

        self.assessment_history.append(result)
        return result

    def assess_roads(self, image):
        """Assess road condition from satellite imagery."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Detect road-like features (linear, gray, low saturation)
        road_mask = (hsv[:, :, 1] < 50) & (hsv[:, :, 2] > 80) & (hsv[:, :, 2] < 180)

        # Edge detection for crack analysis
        edges = cv2.Canny(gray, 80, 200)
        road_edges = edges & road_mask.astype(np.uint8) * 255

        # Road coverage
        road_coverage = float(np.sum(road_mask) / road_mask.size)

        # Crack density (edges within road areas)
        crack_density = float(np.sum(road_edges > 0) /
                             max(np.sum(road_mask), 1))

        # Surface uniformity
        if np.sum(road_mask) > 100:
            road_pixels = gray[road_mask]
            uniformity = 1.0 - min(float(np.std(road_pixels)) / 50, 1.0)
        else:
            uniformity = 0.5

        # Pothole detection (dark spots in road areas)
        dark_spots = (gray < 60) & road_mask
        pothole_density = float(np.sum(dark_spots) /
                               max(np.sum(road_mask), 1))

        # Condition score
        condition_score = max(0, 1.0 - crack_density * 2 -
                             pothole_density * 3 + uniformity * 0.3)
        condition_score = min(1.0, condition_score)

        # Condition level
        level = int(condition_score * 4)
        level = min(level, 4)
        level_name, level_color = CONDITION_LEVELS[level]

        # Road network metrics
        lines = cv2.HoughLinesP(road_edges, 1, np.pi / 180, 30,
                                minLineLength=20, maxLineGap=10)
        num_segments = len(lines) if lines is not None else 0
        total_length = 0
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                total_length += np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

        return {
            "road_coverage": round(road_coverage, 3),
            "condition_score": round(condition_score, 3),
            "condition_level": level_name,
            "condition_color": level_color,
            "crack_density": round(crack_density, 4),
            "pothole_density": round(pothole_density, 4),
            "surface_uniformity": round(uniformity, 3),
            "road_segments": num_segments,
            "total_road_length_px": round(total_length, 1),
            "road_mask": road_mask,
            "maintenance_priority": "urgent" if condition_score < 0.3 else
                                   "scheduled" if condition_score < 0.6 else "routine"
        }

    def assess_buildings(self, image, detections=None):
        """Assess building conditions."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Count buildings from detections
        buildings = []
        if detections:
            buildings = [d for d in detections
                        if "building" in d.get("class_name", "")]

        # Structural analysis per building
        building_assessments = []
        for b in buildings[:20]:
            x, y, w, h = b.get("bbox", [0, 0, 10, 10])

            # Ensure bounds
            x, y = max(0, x), max(0, y)
            x2 = min(x + w, image.shape[1])
            y2 = min(y + h, image.shape[0])

            if x2 <= x or y2 <= y:
                continue

            roi = gray[y:y2, x:x2]

            # Edge regularity (regular = good structural integrity)
            edges = cv2.Canny(roi, 50, 150)
            edge_density = float(np.sum(edges > 0) / max(roi.size, 1))

            # Color uniformity (uniform = intact roof)
            color_roi = image[y:y2, x:x2]
            color_std = float(np.mean(np.std(color_roi, axis=(0, 1))))
            color_uniformity = 1.0 - min(color_std / 40, 1.0)

            # Shadow analysis (consistent shadow = intact structure)
            shadow_score = 1.0 - min(float(np.sum(roi < 40) / max(roi.size, 1)) * 5, 1.0)

            integrity = (edge_density * 0.3 + color_uniformity * 0.4 +
                        shadow_score * 0.3)
            integrity = min(1.0, max(0, integrity))

            level = int(integrity * 4)
            level = min(level, 4)
            level_name, level_color = CONDITION_LEVELS[level]

            building_assessments.append({
                "building_id": b.get("class_name", "building"),
                "bbox": [x, y, x2 - x, y2 - y],
                "integrity_score": round(integrity, 3),
                "condition": level_name,
                "condition_color": level_color,
                "edge_regularity": round(edge_density, 3),
                "roof_uniformity": round(color_uniformity, 3),
                "structural_concerns": integrity < 0.4
            })

        avg_integrity = float(np.mean([b["integrity_score"]
                                        for b in building_assessments])) \
            if building_assessments else 0.5

        return {
            "total_buildings": len(buildings),
            "assessed_buildings": len(building_assessments),
            "integrity_score": round(avg_integrity, 3),
            "buildings": building_assessments,
            "damaged_count": sum(1 for b in building_assessments
                                if b["structural_concerns"]),
            "condition_distribution": self._condition_distribution(
                building_assessments)
        }

    def assess_power_grid(self, image):
        """Assess power grid infrastructure."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Detect linear structures (potential power lines)
        edges = cv2.Canny(gray, 30, 100)
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 50,
                                minLineLength=30, maxLineGap=5)

        # Analyze line patterns for power line detection
        power_lines = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                length = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
                angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))

                if length > 40:  # Long straight lines
                    power_lines.append({
                        "start": [int(x1), int(y1)],
                        "end": [int(x2), int(y2)],
                        "length": round(float(length), 1),
                        "angle": round(float(angle), 1)
                    })

        # Substation detection (bright compact clusters)
        bright_mask = gray > 200
        kernel = np.ones((5, 5), np.uint8)
        bright_clusters = cv2.morphologyEx(bright_mask.astype(np.uint8),
                                            cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(bright_clusters, cv2.RETR_EXTERNAL,
                                        cv2.CHAIN_APPROX_SIMPLE)

        substations = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if 100 < area < 2000:
                x, y, w, h = cv2.boundingRect(cnt)
                substations.append({
                    "position": [int(x + w // 2), int(y + h // 2)],
                    "area": int(area),
                    "status": "operational"
                })

        health_score = min(len(power_lines) * 0.1 + len(substations) * 0.2, 1.0)
        if len(power_lines) == 0 and len(substations) == 0:
            health_score = 0.5  # No grid detected = neutral

        return {
            "power_line_segments": len(power_lines),
            "substations_detected": len(substations),
            "health_score": round(health_score, 3),
            "power_lines": power_lines[:10],
            "substations": substations[:5],
            "grid_status": "operational" if health_score > 0.5 else "degraded"
        }

    def assess_port(self, image, detections=None):
        """Assess port activity level."""
        ships = []
        cranes = []
        if detections:
            ships = [d for d in detections if d.get("class_name") == "ship"]
            cranes = [d for d in detections if d.get("class_name") == "port_crane"]

        # Water area detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        water_mask = (hsv[:, :, 0] > 90) & (hsv[:, :, 0] < 130) & (hsv[:, :, 1] > 30)
        water_coverage = float(np.sum(water_mask) / water_mask.size)

        # Activity level
        activity_score = min(len(ships) * 0.15 + len(cranes) * 0.3, 1.0)

        # Cargo throughput estimation
        throughput = len(ships) * np.random.uniform(5000, 15000)

        return {
            "ships_count": len(ships),
            "cranes_count": len(cranes),
            "water_coverage": round(water_coverage, 3),
            "activity_score": round(activity_score, 3),
            "estimated_throughput_tons": round(throughput, 0),
            "port_status": "active" if activity_score > 0.4 else
                          "moderate" if activity_score > 0.1 else "inactive",
            "ships": ships,
            "congestion_level": "high" if len(ships) > 5 else
                               "moderate" if len(ships) > 2 else "low"
        }

    def assess_airport(self, image, detections=None):
        """Assess airport/airfield activity."""
        aircraft_list = []
        if detections:
            aircraft_list = [d for d in detections
                            if d.get("class_name") == "aircraft"]

        # Runway detection (long straight features)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 80,
                                minLineLength=50, maxLineGap=10)

        runways = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                length = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
                if length > 60:
                    runways.append({
                        "start": [int(x1), int(y1)],
                        "end": [int(x2), int(y2)],
                        "length": round(float(length), 1)
                    })

        activity_score = min(len(aircraft_list) * 0.2 + len(runways) * 0.1, 1.0)

        return {
            "aircraft_count": len(aircraft_list),
            "runway_count": len(runways[:5]),
            "activity_score": round(activity_score, 3),
            "runway_status": "operational" if runways else "not_detected",
            "aircraft": aircraft_list,
            "airport_status": "active" if activity_score > 0.3 else "inactive"
        }

    def _compute_inventory(self, detections):
        """Compute infrastructure asset inventory."""
        if not detections:
            return {}

        inventory = {}
        for d in detections:
            cls = d.get("class_name", "unknown")
            if cls not in inventory:
                inventory[cls] = {"count": 0, "avg_confidence": 0,
                                  "locations": []}
            inventory[cls]["count"] += 1
            inventory[cls]["avg_confidence"] += d.get("confidence", 0)
            if len(inventory[cls]["locations"]) < 5:
                inventory[cls]["locations"].append(d.get("center", [0, 0]))

        for cls in inventory:
            c = inventory[cls]["count"]
            inventory[cls]["avg_confidence"] = round(
                inventory[cls]["avg_confidence"] / c, 3)

        return inventory

    def _condition_distribution(self, assessments):
        """Get distribution of condition levels."""
        dist = {name: 0 for _, (name, _) in CONDITION_LEVELS.items()}
        for a in assessments:
            cond = a.get("condition", "Fair")
            if cond in dist:
                dist[cond] += 1
        return dist
