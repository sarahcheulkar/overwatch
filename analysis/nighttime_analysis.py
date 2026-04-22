"""
OVERWATCH — Night-Time Light Analysis
Economic activity, population estimation, power outage detection,
and military activity analysis from nighttime imagery.
"""

import numpy as np
import cv2
from datetime import datetime
from scipy import ndimage
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    LIGHT_INTENSITY_BINS, ECONOMIC_ACTIVITY_CORRELATION,
    POPULATION_DENSITY_FACTOR, BLACKOUT_THRESHOLD, TILE_SIZE
)


class NighttimeAnalysis:
    """Night-time light analysis for intelligence."""

    def __init__(self):
        self.baselines = {}
        self.history = []

    def full_analysis(self, night_image, region_type=None, baseline_image=None):
        """Run complete nighttime analysis."""
        result = {
            "timestamp": datetime.now().isoformat(),
            "light_intensity": self.analyze_intensity(night_image),
            "economic_indicators": self.estimate_economic_activity(night_image),
            "population_estimate": self.estimate_population(night_image),
            "power_status": self.detect_power_outages(night_image, baseline_image),
            "activity_patterns": self.analyze_activity_patterns(
                night_image, region_type),
            "light_clusters": self.cluster_light_sources(night_image),
            "anomalous_lights": self.detect_anomalous_lights(
                night_image, region_type),
            "overall_activity_level": 0.0
        }

        # Overall activity level
        intensity = result["light_intensity"]
        result["overall_activity_level"] = round(
            intensity.get("mean_intensity", 0), 3)

        self.history.append(result)
        return result

    def analyze_intensity(self, night_image):
        """Analyze light intensity distribution."""
        gray = cv2.cvtColor(night_image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        # Basic statistics
        mean_intensity = float(np.mean(gray) / 255)
        max_intensity = float(np.max(gray) / 255)
        total_luminance = float(np.sum(gray) / (gray.size * 255))

        # Intensity histogram
        hist, bins = np.histogram(gray / 255, bins=LIGHT_INTENSITY_BINS,
                                  range=(0, 1))
        hist_normalized = (hist / hist.sum()).tolist()

        # Light vs dark ratio
        lit_pixels = np.sum(gray > 20)
        dark_pixels = np.sum(gray <= 20)
        light_ratio = float(lit_pixels / (lit_pixels + dark_pixels + 1e-8))

        # Radiance map
        radiance_map = cv2.GaussianBlur(gray, (15, 15), 5)
        radiance_map = radiance_map / 255.0

        # Dynamic range
        p5, p95 = np.percentile(gray, [5, 95])
        dynamic_range = float((p95 - p5) / 255)

        return {
            "mean_intensity": round(mean_intensity, 3),
            "max_intensity": round(max_intensity, 3),
            "total_luminance": round(total_luminance, 3),
            "light_ratio": round(light_ratio, 3),
            "dynamic_range": round(dynamic_range, 3),
            "intensity_histogram": hist_normalized,
            "histogram_bins": [round(b, 2) for b in bins.tolist()],
            "radiance_map": radiance_map,
            "lit_area_percent": round(light_ratio * 100, 1),
            "intensity_class": "bright" if mean_intensity > 0.3 else
                              "moderate" if mean_intensity > 0.1 else
                              "dim" if mean_intensity > 0.02 else "dark"
        }

    def estimate_economic_activity(self, night_image):
        """Estimate economic activity from light emissions."""
        gray = cv2.cvtColor(night_image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        # Sum of Lights (SOL) - standard economic proxy
        sol = float(np.sum(gray))
        normalized_sol = sol / (gray.size * 255)

        # GDP proxy (logarithmic relationship)
        gdp_proxy = float(np.log1p(sol) * ECONOMIC_ACTIVITY_CORRELATION)

        # Electrification rate
        electrification = float(np.sum(gray > 10) / gray.size)

        # Industrial activity (very bright concentrated areas)
        bright_mask = gray > 180
        industrial_zones = float(np.sum(bright_mask) / gray.size)

        # Commercial activity (moderate brightness, clustered)
        commercial_mask = (gray > 80) & (gray < 180)
        commercial_zones = float(np.sum(commercial_mask) / gray.size)

        # Gini coefficient of light distribution (inequality)
        sorted_vals = np.sort(gray.flatten())
        n = len(sorted_vals)
        cumsum = np.cumsum(sorted_vals)
        gini = float(1 - 2 * np.sum(cumsum) / (n * cumsum[-1] + 1e-8) +
                   1 / n) if cumsum[-1] > 0 else 0

        # Economic development stage
        if normalized_sol > 0.3 and electrification > 0.6:
            dev_stage = "developed"
        elif normalized_sol > 0.1 and electrification > 0.3:
            dev_stage = "developing"
        elif electrification > 0.1:
            dev_stage = "emerging"
        else:
            dev_stage = "undeveloped"

        return {
            "sum_of_lights": round(normalized_sol, 4),
            "gdp_proxy_index": round(gdp_proxy, 3),
            "electrification_rate": round(electrification, 3),
            "industrial_activity": round(industrial_zones, 4),
            "commercial_activity": round(commercial_zones, 3),
            "light_gini_coefficient": round(gini, 3),
            "development_stage": dev_stage,
            "economic_trend": "stable"  # Would need temporal data
        }

    def estimate_population(self, night_image):
        """Estimate population density from nighttime lights."""
        gray = cv2.cvtColor(night_image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        # Light-based population estimation
        lit_area = np.sum(gray > 15)
        total_area = gray.size

        # Population density proxy
        weighted_sum = float(np.sum(gray * (gray > 15)))
        pop_density = (weighted_sum / (total_area * 255)) * POPULATION_DENSITY_FACTOR

        # Settlement pattern
        bright_clusters = (gray > 50).astype(np.uint8)
        labeled, num_settlements = ndimage.label(bright_clusters)

        settlement_sizes = []
        for i in range(1, num_settlements + 1):
            size = int(np.sum(labeled == i))
            if size > 5:
                center = ndimage.center_of_mass(labeled == i)
                brightness = float(np.mean(gray[labeled == i]))
                settlement_sizes.append({
                    "center": [round(float(center[1]), 1),
                              round(float(center[0]), 1)],
                    "size_pixels": size,
                    "brightness": round(brightness / 255, 3),
                    "estimated_pop": int(size * brightness / 255 *
                                        POPULATION_DENSITY_FACTOR * 0.01)
                })

        total_pop = sum(s["estimated_pop"] for s in settlement_sizes)

        return {
            "estimated_density": round(pop_density, 1),
            "total_estimated_population": total_pop,
            "lit_area_ratio": round(float(lit_area / total_area), 3),
            "num_settlements": num_settlements,
            "settlements": sorted(settlement_sizes,
                                 key=lambda s: s["estimated_pop"],
                                 reverse=True)[:10],
            "urbanization_level": "high" if pop_density > 500 else
                                "moderate" if pop_density > 100 else "low"
        }

    def detect_power_outages(self, night_image, baseline_image=None):
        """Detect power outages by comparing with baseline."""
        gray = cv2.cvtColor(night_image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        if baseline_image is not None:
            baseline_gray = cv2.cvtColor(baseline_image,
                                          cv2.COLOR_BGR2GRAY).astype(np.float32)
            baseline_gray = cv2.resize(baseline_gray, (gray.shape[1], gray.shape[0]))

            # Light reduction map
            reduction = np.clip(baseline_gray - gray, 0, 255)
            reduction_ratio = reduction / (baseline_gray + 1e-8)

            # Significant darkening
            outage_mask = reduction_ratio > 0.5
            outage_coverage = float(np.sum(outage_mask) / outage_mask.size)

            # Find outage regions
            outage_regions = []
            labeled, num = ndimage.label(outage_mask.astype(np.uint8))
            for i in range(1, min(num + 1, 11)):
                region = labeled == i
                area = int(np.sum(region))
                if area > 50:
                    center = ndimage.center_of_mass(region)
                    outage_regions.append({
                        "center": [round(float(center[1]), 1),
                                  round(float(center[0]), 1)],
                        "area_pixels": area,
                        "severity": round(float(np.mean(
                            reduction_ratio[region])), 3)
                    })

            outage_detected = outage_coverage > BLACKOUT_THRESHOLD
        else:
            # Without baseline, check for unusually dark areas
            mean = float(np.mean(gray))
            overall_darkness = mean < 10
            outage_detected = overall_darkness
            outage_coverage = 1.0 if overall_darkness else 0.0
            outage_regions = []
            reduction = None

        return {
            "outage_detected": outage_detected,
            "outage_coverage": round(outage_coverage, 3),
            "outage_regions": outage_regions,
            "grid_status": "blackout" if outage_coverage > 0.5 else
                          "partial_outage" if outage_coverage > 0.1 else
                          "operational",
            "baseline_available": baseline_image is not None,
            "reduction_map": reduction
        }

    def analyze_activity_patterns(self, night_image, region_type=None):
        """Analyze patterns of nighttime activity."""
        gray = cv2.cvtColor(night_image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        # Spatial pattern analysis
        h, w = gray.shape
        quadrants = {
            "NW": gray[:h//2, :w//2],
            "NE": gray[:h//2, w//2:],
            "SW": gray[h//2:, :w//2],
            "SE": gray[h//2:, w//2:]
        }

        quadrant_activity = {}
        for name, quad in quadrants.items():
            quadrant_activity[name] = round(float(np.mean(quad) / 255), 3)

        # Radial distribution (center vs periphery)
        cy, cx = h // 2, w // 2
        y, x = np.ogrid[:h, :w]
        dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        max_dist = np.sqrt(cx ** 2 + cy ** 2)

        inner_mask = dist < max_dist * 0.3
        middle_mask = (dist >= max_dist * 0.3) & (dist < max_dist * 0.7)
        outer_mask = dist >= max_dist * 0.7

        radial = {
            "core": round(float(np.mean(gray[inner_mask]) / 255), 3),
            "middle": round(float(np.mean(gray[middle_mask]) / 255), 3),
            "periphery": round(float(np.mean(gray[outer_mask]) / 255), 3)
        }

        # Activity type inference
        if region_type:
            if region_type in ["military_zone"] and np.mean(gray) > 30:
                activity_type = "nighttime_military_operations"
            elif region_type in ["industrial"] and np.mean(gray) > 50:
                activity_type = "24h_industrial_operations"
            elif region_type in ["port_area"] and np.mean(gray) > 40:
                activity_type = "port_operations"
            else:
                activity_type = "standard_lighting"
        else:
            activity_type = "unknown"

        return {
            "quadrant_activity": quadrant_activity,
            "radial_distribution": radial,
            "spatial_concentration": round(float(radial["core"] /
                                                  (radial["periphery"] + 1e-8)), 2),
            "activity_type": activity_type,
            "is_concentrated": radial["core"] > radial["periphery"] * 2
        }

    def cluster_light_sources(self, night_image):
        """Cluster individual light sources."""
        gray = cv2.cvtColor(night_image, cv2.COLOR_BGR2GRAY)

        # Threshold to find light sources
        _, bright = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY)

        # Find individual sources
        contours, _ = cv2.findContours(bright, cv2.RETR_EXTERNAL,
                                        cv2.CHAIN_APPROX_SIMPLE)

        sources = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 3:
                continue

            M = cv2.moments(cnt)
            if M["m00"] > 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
            else:
                continue

            x, y, w, h = cv2.boundingRect(cnt)
            brightness = float(np.mean(gray[y:y+h, x:x+w]))

            # Classify light type based on characteristics
            if area > 200 and brightness > 150:
                light_type = "industrial/commercial"
            elif area > 50:
                light_type = "institutional"
            elif brightness > 200:
                light_type = "spotlight"
            else:
                light_type = "residential"

            sources.append({
                "center": [cx, cy],
                "area": int(area),
                "brightness": round(brightness / 255, 3),
                "type": light_type
            })

        # Aggregate by type
        type_counts = {}
        for s in sources:
            t = s["type"]
            type_counts[t] = type_counts.get(t, 0) + 1

        return {
            "total_sources": len(sources),
            "sources": sorted(sources, key=lambda s: s["brightness"],
                             reverse=True)[:20],
            "by_type": type_counts,
            "density": round(len(sources) / (TILE_SIZE * TILE_SIZE) * 10000, 2)
        }

    def detect_anomalous_lights(self, night_image, region_type=None):
        """Detect unusual nighttime light patterns."""
        gray = cv2.cvtColor(night_image, cv2.COLOR_BGR2GRAY).astype(np.float32)

        anomalies = []

        # Expected brightness by region type
        expected_brightness = {
            "urban_dense": 0.3, "urban_sparse": 0.2,
            "suburban": 0.12, "industrial": 0.2,
            "agricultural": 0.03, "forest": 0.01,
            "coastal": 0.05, "arid_desert": 0.01,
            "military_zone": 0.08, "port_area": 0.15,
            "mountain": 0.02, "wetland": 0.01
        }

        actual_brightness = float(np.mean(gray) / 255)
        expected = expected_brightness.get(region_type, 0.1)

        # Unusually bright for region type
        if actual_brightness > expected * 3:
            anomalies.append({
                "type": "unexpected_brightness",
                "severity": "HIGH",
                "details": f"Region brightness ({actual_brightness:.3f}) "
                          f"exceeds expected ({expected:.3f}) by {actual_brightness/expected:.1f}x",
                "score": round(min(actual_brightness / expected / 3, 1), 3)
            })

        # Isolated bright spots in dark areas
        if region_type in ["forest", "arid_desert", "mountain", "wetland"]:
            bright_spots = gray > 100
            num_spots = np.sum(bright_spots)
            if num_spots > 50:
                # Find isolated bright spots
                labeled, n = ndimage.label(bright_spots.astype(np.uint8))
                for i in range(1, min(n + 1, 6)):
                    region = labeled == i
                    area = np.sum(region)
                    if area > 20:
                        center = ndimage.center_of_mass(region)
                        anomalies.append({
                            "type": "isolated_light",
                            "severity": "MEDIUM",
                            "location": [round(float(center[1]), 1),
                                        round(float(center[0]), 1)],
                            "area": int(area),
                            "score": round(float(np.mean(gray[region]) / 255), 3),
                            "details": "Isolated light source in remote area"
                        })

        # Color anomalies (non-white lights)
        hsv = cv2.cvtColor(night_image, cv2.COLOR_BGR2HSV)
        bright_hsv = hsv[gray > 50]
        if len(bright_hsv) > 0:
            mean_sat = float(np.mean(bright_hsv[:, 1]))
            if mean_sat > 100:
                anomalies.append({
                    "type": "colored_light",
                    "severity": "LOW",
                    "details": f"Unusual colored lighting detected (saturation: {mean_sat:.0f})",
                    "score": round(mean_sat / 255, 3)
                })

        return {
            "anomalies": anomalies,
            "anomaly_count": len(anomalies),
            "max_severity": max([a["severity"] for a in anomalies],
                               key=lambda s: {"LOW": 0, "MEDIUM": 1,
                                             "HIGH": 2, "CRITICAL": 3}.get(s, 0),
                               default="NONE")
        }
