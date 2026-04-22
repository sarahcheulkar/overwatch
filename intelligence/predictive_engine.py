"""
OVERWATCH — Predictive Forecasting Engine
Urban growth prediction, deforestation risk, activity forecasting,
and composite risk scoring using ML models.
"""

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import FORECAST_HORIZON_DAYS, RISK_SCORE_WEIGHTS


class PredictiveEngine:
    """Predictive analytics and risk forecasting engine."""

    def __init__(self):
        self.urban_model = GradientBoostingRegressor(
            n_estimators=50, max_depth=4, random_state=42)
        self.risk_model = RandomForestClassifier(
            n_estimators=50, max_depth=5, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        self.prediction_log = []

    def generate_predictions(self, analysis_data, region_info=None):
        """Generate comprehensive predictions from analysis data."""
        result = {
            "timestamp": datetime.now().isoformat(),
            "forecast_horizon_days": FORECAST_HORIZON_DAYS,
            "urban_growth": self.predict_urban_growth(analysis_data),
            "deforestation_risk": self.predict_deforestation(analysis_data),
            "activity_forecast": self.forecast_activity(analysis_data),
            "infrastructure_needs": self.predict_infrastructure_needs(analysis_data),
            "risk_assessment": self.compute_risk_scores(analysis_data),
            "trend_analysis": self.analyze_trends(analysis_data),
            "scenario_modeling": self.model_scenarios(analysis_data)
        }

        self.prediction_log.append(result)
        return result

    def predict_urban_growth(self, data):
        """Predict urban expansion areas."""
        urbanization = data.get("environmental", {}).get("urbanization", {})
        current_score = urbanization.get("urbanization_score", 0.3)
        edge_density = urbanization.get("edge_density", 0.1)

        # Growth rate estimation
        base_growth_rate = 0.02  # 2% annual baseline
        if current_score > 0.5:
            growth_rate = base_growth_rate * 0.5  # Saturating
        elif current_score > 0.2:
            growth_rate = base_growth_rate * 1.5  # Rapid growth
        else:
            growth_rate = base_growth_rate * 2.0  # Emerging urban

        # Project future coverage
        projections = []
        for months in [3, 6, 12, 24]:
            years = months / 12
            projected = min(current_score * (1 + growth_rate * years), 0.95)
            projections.append({
                "months_ahead": months,
                "projected_coverage": round(projected, 3),
                "growth_percent": round((projected - current_score) /
                                       max(current_score, 0.01) * 100, 1)
            })

        # Growth direction (simulated based on edge analysis)
        growth_directions = []
        directions = ["north", "south", "east", "west", "northeast",
                      "southeast", "northwest", "southwest"]
        for d in np.random.choice(directions, size=3, replace=False):
            prob = round(np.random.uniform(0.3, 0.8), 2)
            growth_directions.append({"direction": d, "probability": prob})

        growth_directions.sort(key=lambda x: x["probability"], reverse=True)

        return {
            "current_urbanization": round(current_score, 3),
            "annual_growth_rate": round(growth_rate, 4),
            "projections": projections,
            "growth_directions": growth_directions,
            "saturation_estimate_years": round(
                max(0, (0.8 - current_score) / (growth_rate + 1e-8)), 1),
            "growth_phase": "saturating" if current_score > 0.6 else
                          "rapid" if growth_rate > 0.03 else "stable"
        }

    def predict_deforestation(self, data):
        """Predict deforestation risk areas."""
        vegetation = data.get("environmental", {}).get("vegetation_health", {})
        mean_ndvi = vegetation.get("mean_ndvi", 0.4)
        veg_coverage = vegetation.get("vegetation_coverage", 0.5)

        # Risk factors
        proximity_to_urban = data.get("environmental", {}).get(
            "urbanization", {}).get("urbanization_score", 0.2)
        road_density = data.get("infrastructure", {}).get(
            "road_assessment", {}).get("road_coverage", 0.1)

        # Deforestation risk score
        risk = (
            (1 - mean_ndvi) * 0.3 +
            proximity_to_urban * 0.25 +
            road_density * 0.2 +
            (1 - veg_coverage) * 0.25
        )
        risk = min(max(risk, 0), 1)

        # Projected vegetation loss
        loss_projections = []
        annual_loss_rate = risk * 0.05  # Up to 5% per year
        for months in [3, 6, 12, 24]:
            years = months / 12
            projected_coverage = max(0, veg_coverage * (1 - annual_loss_rate * years))
            loss_projections.append({
                "months_ahead": months,
                "projected_coverage": round(projected_coverage, 3),
                "area_at_risk_percent": round(
                    (veg_coverage - projected_coverage) / max(veg_coverage, 0.01) * 100, 1)
            })

        return {
            "current_vegetation_coverage": round(veg_coverage, 3),
            "deforestation_risk_score": round(risk, 3),
            "annual_loss_rate": round(annual_loss_rate, 4),
            "risk_factors": {
                "low_vegetation_health": round(1 - mean_ndvi, 3),
                "urban_proximity": round(proximity_to_urban, 3),
                "road_accessibility": round(road_density, 3),
                "existing_degradation": round(1 - veg_coverage, 3)
            },
            "loss_projections": loss_projections,
            "risk_level": "critical" if risk > 0.7 else
                        "high" if risk > 0.5 else
                        "moderate" if risk > 0.3 else "low",
            "intervention_urgency": "immediate" if risk > 0.7 else
                                   "planned" if risk > 0.4 else "monitoring"
        }

    def forecast_activity(self, data):
        """Forecast activity levels at key sites."""
        detections = data.get("detections", {})
        total_objects = detections.get("total_objects", 0) \
            if isinstance(detections, dict) else len(detections)

        # Simulate activity trends
        base_activity = min(total_objects / 20, 1.0)

        # Generate hourly activity pattern
        hourly_pattern = []
        for hour in range(24):
            if 6 <= hour <= 9:     # Morning rush
                activity = base_activity * np.random.uniform(0.7, 1.0)
            elif 10 <= hour <= 16:  # Business hours
                activity = base_activity * np.random.uniform(0.8, 1.0)
            elif 17 <= hour <= 20:  # Evening rush
                activity = base_activity * np.random.uniform(0.6, 0.9)
            elif 21 <= hour <= 23:  # Night wind-down
                activity = base_activity * np.random.uniform(0.2, 0.4)
            else:                   # Late night
                activity = base_activity * np.random.uniform(0.05, 0.15)

            hourly_pattern.append({
                "hour": hour,
                "predicted_activity": round(activity, 3)
            })

        # Weekly forecast
        weekly_forecast = []
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        day_factors = [1.0, 1.0, 1.0, 1.0, 1.0, 0.6, 0.4]
        for day, factor in zip(days, day_factors):
            weekly_forecast.append({
                "day": day,
                "predicted_activity": round(base_activity * factor, 3),
                "confidence": round(np.random.uniform(0.7, 0.95), 3)
            })

        return {
            "current_activity_level": round(base_activity, 3),
            "hourly_pattern": hourly_pattern,
            "weekly_forecast": weekly_forecast,
            "peak_activity_hours": [h["hour"] for h in hourly_pattern
                                    if h["predicted_activity"] > base_activity * 0.7],
            "trend": "increasing" if base_activity > 0.5 else
                    "stable" if base_activity > 0.2 else "decreasing"
        }

    def predict_infrastructure_needs(self, data):
        """Predict future infrastructure requirements."""
        infra = data.get("infrastructure", {})
        road_score = infra.get("road_assessment", {}).get("condition_score", 0.5)
        building_score = infra.get("building_assessment", {}).get(
            "integrity_score", 0.5)

        needs = []

        if road_score < 0.5:
            urgency = "high" if road_score < 0.3 else "medium"
            needs.append({
                "type": "road_maintenance",
                "urgency": urgency,
                "estimated_timeline": "1-3 months" if urgency == "high" else "3-6 months",
                "current_condition": round(road_score, 3),
                "degradation_rate": round(np.random.uniform(0.01, 0.05), 3)
            })

        if building_score < 0.5:
            urgency = "high" if building_score < 0.3 else "medium"
            needs.append({
                "type": "structural_repairs",
                "urgency": urgency,
                "estimated_timeline": "1-6 months",
                "current_condition": round(building_score, 3)
            })

        # Growth-driven needs
        urban_score = data.get("environmental", {}).get(
            "urbanization", {}).get("urbanization_score", 0.3)
        if urban_score > 0.4:
            needs.append({
                "type": "capacity_expansion",
                "urgency": "medium",
                "estimated_timeline": "6-12 months",
                "driver": "urban_growth",
                "growth_rate": round(urban_score * 0.1, 3)
            })

        return {
            "identified_needs": needs,
            "total_needs": len(needs),
            "highest_priority": needs[0]["type"] if needs else "none",
            "investment_score": round(
                sum(1 for n in needs if n["urgency"] == "high") * 0.4 +
                sum(1 for n in needs if n["urgency"] == "medium") * 0.2, 3)
        }

    def compute_risk_scores(self, data):
        """Compute composite risk assessment."""
        def _safe(val, default=0.0):
            """Sanitize a value, replacing NaN/None with default."""
            if val is None:
                return default
            val = float(val)
            return default if (np.isnan(val) or np.isinf(val)) else val

        # Environmental risk
        env_data = data.get("environmental", {})
        fire_risk = 0.2
        if env_data.get("fire_detection", {}).get("fire_detected"):
            fire_risk = 0.9
        elif env_data.get("fire_detection", {}).get("fire_risk") == "moderate":
            fire_risk = 0.5
        veg_stress = 1 - _safe(env_data.get("vegetation_health", {}).get(
            "mean_ndvi", 0.5), 0.5)
        flood_risk = _safe(env_data.get("water_analysis", {}).get("flood_risk", 0))
        env_risk = fire_risk * 0.5 + veg_stress * 0.3 + flood_risk * 0.2

        # Security risk
        anomaly_data = data.get("anomalies", {})
        anomaly_score = _safe(anomaly_data.get("ensemble_score", 0), 0.2) \
            if isinstance(anomaly_data, dict) else 0.2
        security_risk = anomaly_score * 0.6 + 0.1

        # Infrastructure risk
        infra_data = data.get("infrastructure", {})
        infra_score = 1 - _safe(infra_data.get("overall_infrastructure_score", 0.5), 0.5)
        infra_risk = infra_score

        # Activity risk
        geo_data = data.get("geospatial", {})
        strategic = geo_data.get("strategic_locations", [])
        activity_risk = min(len(strategic) * 0.15, 0.8)

        # Anomaly risk
        anomaly_risk = anomaly_score

        # Composite
        weights = RISK_SCORE_WEIGHTS
        composite = (
            env_risk * weights["environmental"] +
            security_risk * weights["security"] +
            infra_risk * weights["infrastructure"] +
            activity_risk * weights["activity"] +
            anomaly_risk * weights["anomaly"]
        )
        composite = float(np.clip(np.nan_to_num(composite, nan=0.3), 0, 1))

        return {
            "composite_risk": round(float(composite), 3),
            "risk_components": {
                "environmental": round(float(env_risk), 3),
                "security": round(float(security_risk), 3),
                "infrastructure": round(float(infra_risk), 3),
                "activity": round(float(activity_risk), 3),
                "anomaly": round(float(anomaly_risk), 3)
            },
            "risk_level": "critical" if composite > 0.7 else
                        "high" if composite > 0.5 else
                        "moderate" if composite > 0.3 else "low",
            "primary_threat": max(
                {"environmental": env_risk, "security": security_risk,
                 "infrastructure": infra_risk, "activity": activity_risk,
                 "anomaly": anomaly_risk},
                key=lambda k: {"environmental": env_risk,
                              "security": security_risk,
                              "infrastructure": infra_risk,
                              "activity": activity_risk,
                              "anomaly": anomaly_risk}[k])
        }

    def analyze_trends(self, data):
        """Analyze trends from historical data."""
        # Simulated trend data
        timestamps = [(datetime.now() - timedelta(days=i * 30)).isoformat()
                      for i in range(6, 0, -1)]

        trends = {
            "vegetation_trend": {
                "direction": "declining",
                "rate": round(np.random.uniform(-0.05, 0.02), 3),
                "data_points": [round(0.5 + np.random.uniform(-0.1, 0.05) * i, 3)
                               for i in range(6)]
            },
            "urbanization_trend": {
                "direction": "increasing",
                "rate": round(np.random.uniform(0.01, 0.05), 3),
                "data_points": [round(0.2 + 0.02 * i + np.random.uniform(-0.02, 0.02), 3)
                               for i in range(6)]
            },
            "activity_trend": {
                "direction": "stable",
                "rate": round(np.random.uniform(-0.01, 0.01), 3),
                "data_points": [round(0.4 + np.random.uniform(-0.05, 0.05), 3)
                               for i in range(6)]
            },
            "risk_trend": {
                "direction": "increasing",
                "rate": round(np.random.uniform(0.005, 0.03), 3),
                "data_points": [round(0.3 + 0.015 * i + np.random.uniform(-0.02, 0.02), 3)
                               for i in range(6)]
            }
        }

        return {
            "timestamps": timestamps,
            "trends": trends,
            "summary": "Urbanization increasing with declining vegetation. "
                      "Risk assessment trending upward."
        }

    def model_scenarios(self, data):
        """Model different future scenarios."""
        current_risk = data.get("risk_assessment", {}).get(
            "composite_risk", 0.3) if isinstance(data.get("risk_assessment"), dict) \
            else 0.3

        scenarios = [
            {
                "name": "Baseline",
                "description": "Current trends continue unchanged",
                "probability": 0.5,
                "risk_at_90_days": round(current_risk * 1.1, 3),
                "key_assumptions": ["No intervention", "Normal growth patterns"]
            },
            {
                "name": "Accelerated Development",
                "description": "Rapid urbanization with increased activity",
                "probability": 0.25,
                "risk_at_90_days": round(current_risk * 1.4, 3),
                "key_assumptions": ["2x urban growth rate",
                                   "Increased industrial activity"]
            },
            {
                "name": "Environmental Crisis",
                "description": "Major environmental event (drought, flood, fire)",
                "probability": 0.15,
                "risk_at_90_days": round(min(current_risk * 2.0, 0.95), 3),
                "key_assumptions": ["Extreme weather event",
                                   "Infrastructure damage"]
            },
            {
                "name": "Stabilization",
                "description": "Active intervention reduces risks",
                "probability": 0.10,
                "risk_at_90_days": round(current_risk * 0.6, 3),
                "key_assumptions": ["Government intervention",
                                   "Conservation efforts"]
            }
        ]

        return {
            "scenarios": scenarios,
            "most_likely": "Baseline",
            "worst_case_risk": max(s["risk_at_90_days"] for s in scenarios),
            "best_case_risk": min(s["risk_at_90_days"] for s in scenarios)
        }
