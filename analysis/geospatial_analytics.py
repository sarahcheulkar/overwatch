"""
OVERWATCH — Geospatial Analytics Engine
Spatial clustering, density analysis, hotspot detection,
movement patterns, and proximity analysis.
"""

import numpy as np
from scipy import ndimage
from scipy.spatial.distance import cdist
from sklearn.cluster import DBSCAN, KMeans
from sklearn.neighbors import KernelDensity
import json
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import TILE_SIZE, DETECTION_CLASSES


class GeospatialAnalytics:
    """Comprehensive geospatial analysis engine."""

    def __init__(self):
        self.analysis_cache = {}

    def run_full_analysis(self, detections, region_info=None):
        """Run complete geospatial analysis on detection results."""
        if not detections:
            return self._empty_result()

        # Extract coordinates
        points = np.array([d["center"] for d in detections if "center" in d])
        if len(points) < 2:
            return self._empty_result()

        result = {
            "timestamp": datetime.now().isoformat(),
            "total_objects": len(detections),
            "spatial_clusters": self.spatial_clustering(points, detections),
            "density_analysis": self.density_analysis(points),
            "hotspots": self.hotspot_detection(points),
            "proximity_analysis": self.proximity_analysis(detections),
            "zone_classification": self.classify_zones(detections),
            "distribution_stats": self.distribution_statistics(points),
            "object_density_map": self.compute_density_map(points),
            "movement_patterns": self.detect_movement_patterns(detections),
            "strategic_locations": self.identify_strategic_locations(detections),
        }

        return result

    def spatial_clustering(self, points, detections, eps=30, min_samples=2):
        """DBSCAN spatial clustering of detected objects."""
        if len(points) < min_samples:
            return {"clusters": [], "noise_points": len(points)}

        clustering = DBSCAN(eps=eps, min_samples=min_samples).fit(points)
        labels = clustering.labels_

        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        clusters = []

        for cluster_id in range(n_clusters):
            mask = labels == cluster_id
            cluster_points = points[mask]
            cluster_detections = [d for d, m in zip(detections, mask) if m]

            # Cluster properties
            centroid = cluster_points.mean(axis=0).tolist()
            spread = float(np.std(cdist(cluster_points, [centroid])))

            # Dominant class in cluster
            class_counts = {}
            for d in cluster_detections:
                cls = d.get("class_name", "unknown")
                class_counts[cls] = class_counts.get(cls, 0) + 1

            dominant_class = max(class_counts, key=class_counts.get) \
                if class_counts else "unknown"

            clusters.append({
                "cluster_id": cluster_id,
                "centroid": [round(c, 1) for c in centroid],
                "size": int(mask.sum()),
                "spread": round(spread, 2),
                "dominant_class": dominant_class,
                "class_distribution": class_counts,
                "area_estimate": round(spread ** 2 * np.pi, 1)
            })

        noise_count = int(np.sum(labels == -1))

        return {
            "num_clusters": n_clusters,
            "clusters": sorted(clusters, key=lambda c: c["size"], reverse=True),
            "noise_points": noise_count,
            "cluster_labels": labels.tolist()
        }

    def density_analysis(self, points, bandwidth=20):
        """Kernel Density Estimation for object density."""
        if len(points) < 2:
            return {"density_map": None, "peak_density": 0}

        kde = KernelDensity(bandwidth=bandwidth, kernel='gaussian')
        kde.fit(points)

        # Create grid
        x_range = np.linspace(0, TILE_SIZE, 50)
        y_range = np.linspace(0, TILE_SIZE, 50)
        xx, yy = np.meshgrid(x_range, y_range)
        grid_points = np.column_stack([xx.ravel(), yy.ravel()])

        log_density = kde.score_samples(grid_points)
        density = np.exp(log_density).reshape(xx.shape)

        # Normalize
        density = (density - density.min()) / (density.max() - density.min() + 1e-8)

        return {
            "density_grid": density.tolist(),
            "peak_density": float(density.max()),
            "mean_density": float(density.mean()),
            "high_density_regions": self._find_density_peaks(density, x_range, y_range),
            "grid_x": x_range.tolist(),
            "grid_y": y_range.tolist()
        }

    def _find_density_peaks(self, density, x_range, y_range, threshold=0.7):
        """Find peak density regions."""
        peaks = []
        binary = density > threshold

        labeled, num_features = ndimage.label(binary)
        for i in range(1, num_features + 1):
            region = labeled == i
            y_idx, x_idx = np.where(region)
            if len(y_idx) > 0:
                center_x = float(x_range[int(np.mean(x_idx))])
                center_y = float(y_range[int(np.mean(y_idx))])
                peak_val = float(density[region].max())
                peaks.append({
                    "center": [round(center_x, 1), round(center_y, 1)],
                    "peak_value": round(peak_val, 3),
                    "area_cells": int(region.sum())
                })

        return sorted(peaks, key=lambda p: p["peak_value"], reverse=True)

    def hotspot_detection(self, points, cell_size=32):
        """Getis-Ord Gi* inspired hotspot detection."""
        if len(points) < 3:
            return {"hotspots": [], "coldspots": []}

        # Create grid counts
        grid_w = TILE_SIZE // cell_size
        grid_h = TILE_SIZE // cell_size
        grid = np.zeros((grid_h, grid_w))

        for p in points:
            gx = min(int(p[0] / cell_size), grid_w - 1)
            gy = min(int(p[1] / cell_size), grid_h - 1)
            grid[gy, gx] += 1

        # Compute local sum vs expected
        mean_count = grid.mean()
        std_count = grid.std() + 1e-8

        # Simple z-score based hotspot
        z_scores = (grid - mean_count) / std_count

        hotspots = []
        coldspots = []

        for gy in range(grid_h):
            for gx in range(grid_w):
                z = z_scores[gy, gx]
                cx = (gx + 0.5) * cell_size
                cy = (gy + 0.5) * cell_size

                if z > 1.96:  # 95% confidence
                    hotspots.append({
                        "center": [round(cx, 1), round(cy, 1)],
                        "z_score": round(float(z), 2),
                        "count": int(grid[gy, gx]),
                        "significance": "p<0.05" if z > 1.96 else "p<0.01" if z > 2.58 else "p<0.001"
                    })
                elif z < -1.96:
                    coldspots.append({
                        "center": [round(cx, 1), round(cy, 1)],
                        "z_score": round(float(z), 2),
                        "count": int(grid[gy, gx])
                    })

        return {
            "hotspots": sorted(hotspots, key=lambda h: h["z_score"], reverse=True),
            "coldspots": sorted(coldspots, key=lambda c: c["z_score"]),
            "grid_z_scores": z_scores.tolist()
        }

    def proximity_analysis(self, detections):
        """Analyze spatial relationships between detected objects."""
        if len(detections) < 2:
            return {"pairs": [], "nearest_neighbors": []}

        points = np.array([d.get("center", [0, 0]) for d in detections])
        dist_matrix = cdist(points, points)

        # Find significant proximity pairs
        significant_pairs = []
        threshold = TILE_SIZE * 0.15  # 15% of tile size

        for i in range(len(detections)):
            for j in range(i + 1, len(detections)):
                dist = dist_matrix[i, j]
                if dist < threshold:
                    significant_pairs.append({
                        "object_1": {
                            "class": detections[i].get("class_name", "unknown"),
                            "position": points[i].tolist()
                        },
                        "object_2": {
                            "class": detections[j].get("class_name", "unknown"),
                            "position": points[j].tolist()
                        },
                        "distance": round(float(dist), 1),
                        "relationship": self._classify_proximity(
                            detections[i], detections[j], dist)
                    })

        # Nearest neighbors
        nearest = []
        for i in range(len(detections)):
            dists = dist_matrix[i].copy()
            dists[i] = float('inf')
            nn_idx = np.argmin(dists)
            nearest.append({
                "object": detections[i].get("class_name", "unknown"),
                "nearest": detections[nn_idx].get("class_name", "unknown"),
                "distance": round(float(dists[nn_idx]), 1)
            })

        return {
            "pairs": significant_pairs[:20],
            "nearest_neighbors": nearest,
            "mean_nearest_distance": round(float(np.mean([
                n["distance"] for n in nearest])), 1),
            "spatial_dispersion": round(float(np.std(dist_matrix[
                dist_matrix > 0])), 1)
        }

    def _classify_proximity(self, det1, det2, distance):
        """Classify the relationship between two nearby objects."""
        c1 = det1.get("class_name", "")
        c2 = det2.get("class_name", "")

        if "vehicle" in c1 or "car" in c1 or "truck" in c1:
            if "building" in c2:
                return "parked_at"
            elif "road" in c2:
                return "on_road"
        if "ship" in c1 and "port" in c2:
            return "docked"
        if "aircraft" in c1 and "military" in c2:
            return "stationed_at"

        if distance < TILE_SIZE * 0.05:
            return "adjacent"
        return "nearby"

    def classify_zones(self, detections):
        """Classify the tile into zone types based on object composition."""
        class_counts = {}
        for d in detections:
            cls = d.get("class_name", "unknown")
            class_counts[cls] = class_counts.get(cls, 0) + 1

        total = sum(class_counts.values())
        if total == 0:
            return {"primary_zone": "unknown", "confidence": 0}

        # Zone classification rules
        building_count = sum(v for k, v in class_counts.items() if "building" in k)
        vehicle_count = sum(v for k, v in class_counts.items()
                           if k in ["car", "truck"])
        military_count = class_counts.get("military_installation", 0)
        ship_count = class_counts.get("ship", 0)
        aircraft_count = class_counts.get("aircraft", 0)
        industrial_count = class_counts.get("industrial_facility", 0)

        scores = {
            "residential": building_count * 2 + vehicle_count,
            "commercial": building_count * 1.5 + vehicle_count * 2,
            "industrial": industrial_count * 5 + vehicle_count,
            "military": military_count * 10 + aircraft_count * 3,
            "maritime": ship_count * 8,
            "transport": vehicle_count * 3 + class_counts.get("road_segment", 0) * 2
        }

        primary = max(scores, key=scores.get)
        confidence = scores[primary] / (sum(scores.values()) + 1e-8)

        return {
            "primary_zone": primary,
            "confidence": round(confidence, 3),
            "zone_scores": {k: round(v / (sum(scores.values()) + 1e-8), 3)
                           for k, v in sorted(scores.items(), key=lambda x: -x[1])},
            "object_composition": class_counts
        }

    def distribution_statistics(self, points):
        """Compute spatial distribution statistics."""
        if len(points) < 2:
            return {}

        centroid = points.mean(axis=0)
        distances = cdist(points, [centroid]).flatten()

        return {
            "centroid": centroid.tolist(),
            "mean_distance_from_center": round(float(distances.mean()), 2),
            "std_distance": round(float(distances.std()), 2),
            "max_distance": round(float(distances.max()), 2),
            "spread_area": round(float(
                (points[:, 0].max() - points[:, 0].min()) *
                (points[:, 1].max() - points[:, 1].min())), 1),
            "nearest_neighbor_index": round(float(self._nni(points)), 3),
            "spatial_pattern": self._classify_pattern(points)
        }

    def _nni(self, points):
        """Nearest Neighbor Index for spatial pattern classification."""
        n = len(points)
        if n < 2:
            return 1.0

        dist_matrix = cdist(points, points)
        np.fill_diagonal(dist_matrix, float('inf'))
        nn_dists = dist_matrix.min(axis=1)

        observed_mean = nn_dists.mean()
        area = (points[:, 0].max() - points[:, 0].min()) * \
               (points[:, 1].max() - points[:, 1].min())
        expected_mean = 0.5 / np.sqrt(n / (area + 1e-8))

        return observed_mean / (expected_mean + 1e-8)

    def _classify_pattern(self, points):
        """Classify spatial distribution pattern."""
        nni = self._nni(points)
        if nni < 0.5:
            return "clustered"
        elif nni < 1.5:
            return "random"
        else:
            return "dispersed"

    def compute_density_map(self, points, grid_size=64):
        """Compute a density heatmap."""
        density = np.zeros((grid_size, grid_size))
        scale = grid_size / TILE_SIZE

        for p in points:
            gx = min(int(p[0] * scale), grid_size - 1)
            gy = min(int(p[1] * scale), grid_size - 1)
            density[gy, gx] += 1

        # Gaussian smoothing
        density = ndimage.gaussian_filter(density, sigma=2)

        return density.tolist()

    def detect_movement_patterns(self, detections):
        """Detect potential movement patterns from object positions."""
        vehicles = [d for d in detections
                   if d.get("class_name") in ["car", "truck", "ship", "aircraft"]]

        if len(vehicles) < 3:
            return {"patterns": [], "movement_corridors": []}

        points = np.array([d.get("center", [0, 0]) for d in vehicles])

        # Find linear arrangements (potential movement corridors)
        corridors = []
        for i in range(len(points)):
            for j in range(i + 1, len(points)):
                direction = points[j] - points[i]
                dist = np.linalg.norm(direction)
                if dist < 10:
                    continue

                direction = direction / dist

                # Count points aligned with this direction
                aligned = 0
                for k in range(len(points)):
                    if k == i or k == j:
                        continue
                    proj = np.dot(points[k] - points[i], direction)
                    perp_dist = np.linalg.norm(
                        points[k] - points[i] - proj * direction)
                    if perp_dist < 15:
                        aligned += 1

                if aligned >= 1:
                    corridors.append({
                        "start": points[i].tolist(),
                        "end": points[j].tolist(),
                        "direction": direction.tolist(),
                        "aligned_objects": aligned + 2,
                        "length": round(float(dist), 1)
                    })

        return {
            "vehicle_count": len(vehicles),
            "movement_corridors": corridors[:5],
            "dispersion": round(float(np.std(points)), 2)
        }

    def identify_strategic_locations(self, detections):
        """Identify strategically significant locations."""
        strategic = []

        for d in detections:
            cls = d.get("class_name", "")
            conf = d.get("confidence", 0)

            significance = 0
            reason = ""

            if cls == "military_installation":
                significance = 0.9
                reason = "Military facility detected"
            elif cls == "power_plant":
                significance = 0.8
                reason = "Critical infrastructure - power generation"
            elif cls == "bridge":
                significance = 0.7
                reason = "Critical infrastructure - transport chokepoint"
            elif cls == "port_crane":
                significance = 0.7
                reason = "Maritime infrastructure"
            elif cls == "aircraft":
                significance = 0.75
                reason = "Aircraft detected - potential air asset"
            elif cls == "ship":
                significance = 0.65
                reason = "Maritime vessel"

            if significance > 0.5:
                strategic.append({
                    "location": d.get("center", [0, 0]),
                    "class": cls,
                    "significance": round(significance * conf, 3),
                    "reason": reason,
                    "confidence": conf
                })

        return sorted(strategic, key=lambda s: s["significance"], reverse=True)

    def _empty_result(self):
        return {
            "timestamp": datetime.now().isoformat(),
            "total_objects": 0,
            "spatial_clusters": {"clusters": [], "noise_points": 0},
            "density_analysis": {"density_map": None, "peak_density": 0},
            "hotspots": {"hotspots": [], "coldspots": []},
            "proximity_analysis": {"pairs": []},
            "zone_classification": {"primary_zone": "unknown"},
            "distribution_stats": {},
            "object_density_map": [],
            "movement_patterns": {"patterns": []},
            "strategic_locations": []
        }
