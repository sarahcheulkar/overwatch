"""
OVERWATCH — Environmental Monitoring Module
NDVI, NDWI, NDBI, fire detection, deforestation tracking,
soil moisture, air quality estimation from satellite imagery.
"""

import numpy as np
import cv2
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    NDVI_HEALTHY_RANGE, NDVI_STRESS_THRESHOLD,
    NDWI_WATER_THRESHOLD, FIRE_TEMPERATURE_THRESHOLD,
    DEFORESTATION_RATE_ALERT, TILE_SIZE
)


class EnvironmentalMonitor:
    """Environmental health monitoring from satellite imagery."""

    def __init__(self):
        self.history = []

    def full_assessment(self, image, spectral_data=None, previous_image=None):
        """Run complete environmental assessment."""
        result = {
            "timestamp": datetime.now().isoformat(),
            "vegetation_health": self.assess_vegetation(image, spectral_data),
            "water_analysis": self.assess_water(image, spectral_data),
            "fire_detection": self.detect_fire(image, spectral_data),
            "urbanization": self.assess_urbanization(image, spectral_data),
            "soil_analysis": self.assess_soil(image, spectral_data),
            "air_quality": self.estimate_air_quality(image),
            "overall_health_score": 0.0,
            "alerts": []
        }

        # Deforestation analysis if previous image available
        if previous_image is not None:
            result["deforestation"] = self.detect_deforestation(
                previous_image, image)
        else:
            result["deforestation"] = {"deforestation_detected": False}

        # Compute overall health score
        scores = []
        veg = result["vegetation_health"]
        if veg.get("mean_ndvi") is not None:
            scores.append(min(veg["mean_ndvi"] / 0.6, 1.0))
        water = result["water_analysis"]
        scores.append(1.0 - min(water.get("flood_risk", 0), 1.0))
        fire = result["fire_detection"]
        scores.append(1.0 if not fire.get("fire_detected") else 0.2)
        air = result["air_quality"]
        scores.append(air.get("aqi_normalized", 0.7))

        result["overall_health_score"] = round(
            float(np.mean(scores)) if scores else 0.5, 3)

        # Generate alerts
        result["alerts"] = self._generate_alerts(result)

        self.history.append(result)
        return result

    def assess_vegetation(self, image, spectral_data=None):
        """Compute vegetation health indices."""
        if spectral_data is not None and spectral_data.shape[2] >= 4:
            r = spectral_data[:, :, 0].astype(np.float32)
            nir = spectral_data[:, :, 3].astype(np.float32)
        else:
            # Approximate from RGB
            b, g, r_ch = cv2.split(image.astype(np.float32))
            r = r_ch
            nir = g * 1.5  # Rough approximation

        # NDVI
        ndvi = np.where((nir + r) > 0, (nir - r) / (nir + r + 1e-8), 0)

        # Vegetation statistics
        veg_mask = ndvi > 0.2
        stressed_mask = (ndvi > 0.1) & (ndvi < NDVI_STRESS_THRESHOLD)
        healthy_mask = (ndvi > NDVI_HEALTHY_RANGE[0]) & (ndvi < NDVI_HEALTHY_RANGE[1])

        total_pixels = ndvi.size
        veg_coverage = float(np.sum(veg_mask) / total_pixels)
        stress_coverage = float(np.sum(stressed_mask) / total_pixels)
        healthy_coverage = float(np.sum(healthy_mask) / total_pixels)

        # SAVI (Soil Adjusted Vegetation Index)
        L = 0.5
        savi = np.where((nir + r + L) > 0,
                        ((nir - r) / (nir + r + L)) * (1 + L), 0)

        # Vegetation vigor classification
        vigor_classes = {
            "barren": float(np.sum(ndvi < 0.1) / total_pixels),
            "sparse": float(np.sum((ndvi >= 0.1) & (ndvi < 0.2)) / total_pixels),
            "moderate": float(np.sum((ndvi >= 0.2) & (ndvi < 0.4)) / total_pixels),
            "dense": float(np.sum((ndvi >= 0.4) & (ndvi < 0.6)) / total_pixels),
            "very_dense": float(np.sum(ndvi >= 0.6) / total_pixels),
        }

        return {
            "mean_ndvi": round(float(np.mean(ndvi)), 3),
            "median_ndvi": round(float(np.median(ndvi)), 3),
            "std_ndvi": round(float(np.std(ndvi)), 3),
            "min_ndvi": round(float(np.min(ndvi)), 3),
            "max_ndvi": round(float(np.max(ndvi)), 3),
            "vegetation_coverage": round(veg_coverage, 3),
            "stressed_vegetation": round(stress_coverage, 3),
            "healthy_vegetation": round(healthy_coverage, 3),
            "mean_savi": round(float(np.mean(savi)), 3),
            "vigor_classes": {k: round(v, 3) for k, v in vigor_classes.items()},
            "ndvi_map": ndvi,
            "vegetation_mask": veg_mask,
            "health_status": "healthy" if healthy_coverage > 0.3 else
                            "stressed" if stress_coverage > 0.2 else
                            "degraded" if veg_coverage < 0.1 else "moderate"
        }

    def assess_water(self, image, spectral_data=None):
        """Analyze water bodies and water-related features."""
        if spectral_data is not None and spectral_data.shape[2] >= 4:
            g = spectral_data[:, :, 1].astype(np.float32)
            nir = spectral_data[:, :, 3].astype(np.float32)
        else:
            b, g, r = cv2.split(image.astype(np.float32))
            nir = g * 0.5

        # NDWI
        ndwi = np.where((g + nir) > 0, (g - nir) / (g + nir + 1e-8), 0)

        water_mask = ndwi > NDWI_WATER_THRESHOLD
        water_coverage = float(np.sum(water_mask) / ndwi.size)

        # Water turbidity estimation (from blue/green ratio)
        b_ch = image[:, :, 0].astype(np.float32)
        g_ch = image[:, :, 1].astype(np.float32)
        turbidity = np.where(water_mask,
                            np.abs(b_ch - g_ch) / (b_ch + g_ch + 1e-8), 0)
        mean_turbidity = float(np.mean(turbidity[water_mask])) \
            if np.sum(water_mask) > 0 else 0

        # Flood risk (water coverage > threshold)
        flood_risk = min(water_coverage * 3, 1.0)

        return {
            "mean_ndwi": round(float(np.mean(ndwi)), 3),
            "water_coverage": round(water_coverage, 3),
            "water_area_pixels": int(np.sum(water_mask)),
            "mean_turbidity": round(mean_turbidity, 3),
            "flood_risk": round(flood_risk, 3),
            "ndwi_map": ndwi,
            "water_mask": water_mask,
            "water_quality": "clear" if mean_turbidity < 0.2 else
                           "moderate" if mean_turbidity < 0.4 else "turbid"
        }

    def detect_fire(self, image, spectral_data=None):
        """Detect active fires and burn scars."""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)

        # Active fire: high value, red/orange hue, high saturation
        fire_mask = (
            ((h < 15) | (h > 170)) &
            (s > 100) &
            (v > 200)
        )

        # Burn scar: very dark with specific color
        burn_mask = (
            (v < 80) &
            (s < 60) &
            (image[:, :, 2].astype(int) - image[:, :, 0].astype(int) > 10)
        )

        # Thermal estimation (using brightness as proxy)
        thermal_map = v.astype(np.float32) / 255.0

        # Hot spots
        hot_mask = thermal_map > FIRE_TEMPERATURE_THRESHOLD

        fire_pixels = int(np.sum(fire_mask))
        burn_pixels = int(np.sum(burn_mask))
        hot_pixels = int(np.sum(hot_mask))
        total = image.shape[0] * image.shape[1]

        # Find fire center
        fire_locations = []
        if fire_pixels > 0:
            contours, _ = cv2.findContours(fire_mask.astype(np.uint8),
                                            cv2.RETR_EXTERNAL,
                                            cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                M = cv2.moments(cnt)
                if M["m00"] > 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    area = cv2.contourArea(cnt)
                    fire_locations.append({
                        "center": [cx, cy],
                        "area_pixels": int(area),
                        "intensity": round(float(np.mean(v[fire_mask])) / 255, 3)
                    })

        return {
            "fire_detected": fire_pixels > 20,
            "active_fire_pixels": fire_pixels,
            "active_fire_coverage": round(fire_pixels / total, 4),
            "burn_scar_pixels": burn_pixels,
            "burn_scar_coverage": round(burn_pixels / total, 4),
            "hot_pixels": hot_pixels,
            "thermal_hotspot_coverage": round(hot_pixels / total, 4),
            "fire_locations": fire_locations,
            "fire_mask": fire_mask,
            "burn_mask": burn_mask,
            "thermal_map": thermal_map,
            "fire_risk": "high" if fire_pixels > 50 else
                        "moderate" if hot_pixels > 100 else "low"
        }

    def assess_urbanization(self, image, spectral_data=None):
        """Measure urbanization level from imagery."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Edge density (proxy for built-up areas)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = float(np.sum(edges > 0) / edges.size)

        # Gray/concrete detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        concrete_mask = (hsv[:, :, 1] < 40) & (hsv[:, :, 2] > 100) & (hsv[:, :, 2] < 200)
        concrete_coverage = float(np.sum(concrete_mask) / concrete_mask.size)

        # NDBI if spectral data available
        ndbi = None
        if spectral_data is not None and spectral_data.shape[2] >= 5:
            swir1 = spectral_data[:, :, 4].astype(np.float32)
            nir = spectral_data[:, :, 3].astype(np.float32)
            ndbi = np.where((swir1 + nir) > 0,
                           (swir1 - nir) / (swir1 + nir + 1e-8), 0)
            buildup_mask = ndbi > 0
            buildup_coverage = float(np.sum(buildup_mask) / ndbi.size)
        else:
            buildup_coverage = concrete_coverage

        urbanization_score = min(
            edge_density * 2 + concrete_coverage + buildup_coverage, 1.0)

        return {
            "urbanization_score": round(urbanization_score, 3),
            "edge_density": round(edge_density, 3),
            "concrete_coverage": round(concrete_coverage, 3),
            "buildup_coverage": round(buildup_coverage, 3),
            "ndbi_map": ndbi,
            "classification": "highly_urban" if urbanization_score > 0.6 else
                            "urban" if urbanization_score > 0.3 else
                            "peri_urban" if urbanization_score > 0.15 else "rural"
        }

    def assess_soil(self, image, spectral_data=None):
        """Analyze soil conditions."""
        if spectral_data is not None and spectral_data.shape[2] >= 6:
            r = spectral_data[:, :, 0].astype(np.float32)
            nir = spectral_data[:, :, 3].astype(np.float32)
            swir1 = spectral_data[:, :, 4].astype(np.float32)
            swir2 = spectral_data[:, :, 5].astype(np.float32)

            # BSI - Bare Soil Index
            bsi = np.where((swir1 + r + nir + image[:, :, 0].astype(np.float32)) > 0,
                          ((swir1 + r) - (nir + image[:, :, 0].astype(np.float32))) /
                          ((swir1 + r) + (nir + image[:, :, 0].astype(np.float32)) + 1e-8), 0)

            # Moisture Index
            moisture = np.where((nir + swir2) > 0,
                               (nir - swir2) / (nir + swir2 + 1e-8), 0)
        else:
            # Approximate from RGB
            r = image[:, :, 2].astype(np.float32)
            g = image[:, :, 1].astype(np.float32)
            b = image[:, :, 0].astype(np.float32)

            bsi = np.where((r + g + b) > 0,
                          (r - g) / (r + g + b + 1e-8), 0)
            moisture = np.where((g + r) > 0,
                               (g - r) / (g + r + 1e-8), 0)

        bare_soil_mask = bsi > 0.1
        bare_soil_coverage = float(np.sum(bare_soil_mask) / bsi.size)

        return {
            "mean_bsi": round(float(np.mean(bsi)), 3),
            "bare_soil_coverage": round(bare_soil_coverage, 3),
            "mean_moisture": round(float(np.mean(moisture)), 3),
            "moisture_status": "wet" if np.mean(moisture) > 0.3 else
                              "moderate" if np.mean(moisture) > 0 else "dry",
            "erosion_risk": round(min(bare_soil_coverage * 2, 1.0), 3),
            "bsi_map": bsi,
            "moisture_map": moisture
        }

    def estimate_air_quality(self, image):
        """Estimate air quality from haze/visibility in imagery."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        # Dark channel prior for haze estimation
        min_channel = np.min(image, axis=2).astype(np.float32)
        kernel_size = 15
        dark_channel = cv2.erode(min_channel,
                                 np.ones((kernel_size, kernel_size)))
        haze_density = float(np.mean(dark_channel) / 255.0)

        # Contrast as visibility proxy
        contrast = float(gray.std() / 128.0)

        # Color cast (pollution indicator)
        b, g, r = cv2.split(image.astype(np.float32))
        color_balance = float(np.abs(np.mean(r) - np.mean(b)) / 255.0)

        # AQI estimation (rough)
        aqi_score = 1.0 - (haze_density * 0.5 + (1 - contrast) * 0.3 +
                           color_balance * 0.2)
        aqi_score = max(0, min(1, aqi_score))

        if aqi_score > 0.8:
            category = "Good"
        elif aqi_score > 0.6:
            category = "Moderate"
        elif aqi_score > 0.4:
            category = "Unhealthy for Sensitive Groups"
        elif aqi_score > 0.2:
            category = "Unhealthy"
        else:
            category = "Hazardous"

        return {
            "aqi_normalized": round(aqi_score, 3),
            "aqi_category": category,
            "haze_density": round(haze_density, 3),
            "visibility_score": round(contrast, 3),
            "color_balance": round(color_balance, 3)
        }

    def detect_deforestation(self, image_before, image_after):
        """Detect deforestation between two temporal images."""
        # Compute green channel difference
        green_before = image_before[:, :, 1].astype(np.float32)
        green_after = image_after[:, :, 1].astype(np.float32)

        # Vegetation loss (green decrease)
        green_loss = np.clip(green_before - green_after, 0, 255)
        significant_loss = green_loss > 30

        loss_coverage = float(np.sum(significant_loss) / significant_loss.size)

        # Find deforestation regions
        regions = []
        if np.sum(significant_loss) > 0:
            mask = significant_loss.astype(np.uint8) * 255
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                            cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area > 200:
                    x, y, w, h = cv2.boundingRect(cnt)
                    regions.append({
                        "bbox": [int(x), int(y), int(w), int(h)],
                        "area_pixels": int(area),
                        "intensity": round(float(np.mean(green_loss[
                            y:y+h, x:x+w])), 1)
                    })

        alert_triggered = loss_coverage > DEFORESTATION_RATE_ALERT

        return {
            "deforestation_detected": loss_coverage > 0.02,
            "vegetation_loss_coverage": round(loss_coverage, 4),
            "alert_triggered": alert_triggered,
            "deforestation_regions": regions,
            "loss_map": green_loss,
            "severity": "severe" if loss_coverage > 0.1 else
                       "moderate" if loss_coverage > 0.05 else
                       "minor" if loss_coverage > 0.02 else "none"
        }

    def _generate_alerts(self, assessment):
        """Generate environmental alerts from assessment results."""
        alerts = []

        veg = assessment["vegetation_health"]
        if veg.get("health_status") == "degraded":
            alerts.append({
                "type": "VEGETATION_STRESS",
                "severity": "HIGH",
                "message": f"Degraded vegetation detected. NDVI: {veg.get('mean_ndvi', 0):.3f}"
            })

        fire = assessment["fire_detection"]
        if fire.get("fire_detected"):
            alerts.append({
                "type": "ACTIVE_FIRE",
                "severity": "CRITICAL",
                "message": f"Active fire detected. {fire.get('active_fire_pixels', 0)} pixels affected"
            })

        water = assessment["water_analysis"]
        if water.get("flood_risk", 0) > 0.6:
            alerts.append({
                "type": "FLOOD_RISK",
                "severity": "HIGH",
                "message": f"High flood risk. Water coverage: {water.get('water_coverage', 0):.1%}"
            })

        deforest = assessment.get("deforestation", {})
        if deforest.get("alert_triggered"):
            alerts.append({
                "type": "DEFORESTATION",
                "severity": "HIGH",
                "message": f"Significant deforestation. Loss: {deforest.get('vegetation_loss_coverage', 0):.1%}"
            })

        air = assessment["air_quality"]
        if air.get("aqi_category") in ["Unhealthy", "Hazardous"]:
            alerts.append({
                "type": "AIR_QUALITY",
                "severity": "MEDIUM",
                "message": f"Poor air quality: {air.get('aqi_category')}"
            })

        return alerts

    def create_ndvi_visualization(self, ndvi_map):
        """Create a colorized NDVI visualization."""
        # Normalize to 0-255
        ndvi_norm = ((ndvi_map + 1) / 2 * 255).clip(0, 255).astype(np.uint8)

        # Custom colormap: red (low) -> yellow -> green (high)
        colored = np.zeros((*ndvi_map.shape, 3), dtype=np.uint8)

        # Water/barren: dark blue/brown
        mask1 = ndvi_map < 0
        colored[mask1] = [139, 90, 43]  # Brown (BGR)

        # Sparse: yellow
        mask2 = (ndvi_map >= 0) & (ndvi_map < 0.2)
        colored[mask2] = [50, 200, 200]

        # Moderate: light green
        mask3 = (ndvi_map >= 0.2) & (ndvi_map < 0.4)
        colored[mask3] = [50, 200, 100]

        # Dense: green
        mask4 = (ndvi_map >= 0.4) & (ndvi_map < 0.6)
        colored[mask4] = [30, 150, 30]

        # Very dense: dark green
        mask5 = ndvi_map >= 0.6
        colored[mask5] = [20, 100, 20]

        return colored
