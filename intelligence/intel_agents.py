"""
OVERWATCH — Multi-Agent Intelligence Pipeline
6 autonomous agents that analyze satellite intelligence and produce
structured reports. Template-based (no API key required).
"""

import json
import numpy as np
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import AGENT_NAMES, DEFAULT_CLASSIFICATION, CLASSIFICATION_LEVELS


class AgentBase:
    """Base class for intelligence agents."""

    def __init__(self, name, role):
        self.name = name
        self.role = role
        self.logs = []

    def analyze(self, data):
        raise NotImplementedError

    def _log(self, message):
        entry = {"timestamp": datetime.now().isoformat(),
                 "agent": self.name, "message": message}
        self.logs.append(entry)
        return entry


class ImageAnalystAgent(AgentBase):
    """Agent 1: Analyzes object detection and image analysis results."""

    def __init__(self):
        super().__init__("Image Analyst", "Interprets detection results and flags significant findings")

    def analyze(self, data):
        self._log("Initiating image analysis assessment...")

        detections = data.get("detections", [])
        anomalies = data.get("anomalies", {})

        # Detection summary
        if isinstance(detections, dict):
            total = detections.get("total_objects", 0)
            by_class = detections.get("by_class", {})
        elif isinstance(detections, list):
            total = len(detections)
            by_class = {}
            for d in detections:
                cls = d.get("class_name", "unknown")
                by_class[cls] = by_class.get(cls, 0) + 1
        else:
            total = 0
            by_class = {}

        # Significance assessment
        findings = []
        significance = "LOW"

        if by_class.get("military_installation", 0) > 0:
            findings.append({
                "finding": "Military installations detected",
                "significance": "HIGH",
                "details": f"{by_class['military_installation']} military installation(s) identified",
                "recommendation": "Initiate continuous monitoring protocol"
            })
            significance = "HIGH"

        if by_class.get("aircraft", 0) > 2:
            findings.append({
                "finding": "Significant aircraft presence",
                "significance": "MEDIUM",
                "details": f"{by_class.get('aircraft', 0)} aircraft detected",
                "recommendation": "Cross-reference with known airfield locations"
            })
            if significance == "LOW":
                significance = "MEDIUM"

        if by_class.get("ship", 0) > 3:
            findings.append({
                "finding": "Maritime activity cluster",
                "significance": "MEDIUM",
                "details": f"{by_class.get('ship', 0)} vessels detected in area",
                "recommendation": "Assess naval activity patterns"
            })

        # Vehicle density assessment
        vehicle_count = by_class.get("car", 0) + by_class.get("truck", 0)
        if vehicle_count > 10:
            findings.append({
                "finding": "High vehicle density",
                "significance": "LOW",
                "details": f"{vehicle_count} vehicles detected suggesting active area",
                "recommendation": "Normal activity level for urban zone"
            })

        # Anomaly integration
        if isinstance(anomalies, dict) and anomalies.get("is_anomaly"):
            findings.append({
                "finding": f"Anomaly detected: {anomalies.get('anomaly_type', 'unknown')}",
                "significance": "HIGH",
                "details": f"Anomaly score: {anomalies.get('ensemble_score', 0):.3f}",
                "recommendation": "Prioritize investigation of anomalous region"
            })
            significance = "HIGH"

        self._log(f"Analysis complete. {len(findings)} findings identified. Significance: {significance}")

        return {
            "agent": self.name,
            "role": self.role,
            "timestamp": datetime.now().isoformat(),
            "total_objects_analyzed": total,
            "object_breakdown": by_class,
            "findings": findings,
            "overall_significance": significance,
            "confidence": round(np.random.uniform(0.75, 0.95), 3),
            "reasoning_chain": [
                f"Analyzed {total} detected objects across {len(by_class)} classes",
                f"Identified {len(findings)} significant findings",
                f"Overall assessment: {significance} significance level"
            ]
        }


class GeospatialAnalystAgent(AgentBase):
    """Agent 2: Analyzes spatial patterns and proximity risks."""

    def __init__(self):
        super().__init__("Geospatial Analyst", "Analyzes spatial patterns and proximity risks")

    def analyze(self, data):
        self._log("Initiating geospatial assessment...")

        geo = data.get("geospatial", {})
        clusters = geo.get("spatial_clusters", {})
        hotspots = geo.get("hotspots", {})
        strategic = geo.get("strategic_locations", [])
        zone = geo.get("zone_classification", {})

        findings = []
        significance = "LOW"

        # Cluster analysis
        num_clusters = clusters.get("num_clusters", 0)
        if num_clusters > 0:
            findings.append({
                "finding": f"{num_clusters} spatial clusters identified",
                "significance": "MEDIUM",
                "details": f"Largest cluster: {clusters.get('clusters', [{}])[0].get('size', 0)} objects" if clusters.get('clusters') else "No details",
                "spatial_implication": "Concentrated infrastructure or activity zone"
            })

        # Hotspot analysis
        hs_list = hotspots.get("hotspots", [])
        if hs_list:
            findings.append({
                "finding": f"{len(hs_list)} activity hotspots detected",
                "significance": "MEDIUM",
                "details": f"Highest z-score: {hs_list[0].get('z_score', 0):.2f}",
                "spatial_implication": "Statistically significant activity concentration"
            })
            significance = "MEDIUM"

        # Strategic locations
        if strategic:
            high_sig = [s for s in strategic if s.get("significance", 0) > 0.7]
            if high_sig:
                findings.append({
                    "finding": f"{len(high_sig)} high-significance strategic locations",
                    "significance": "HIGH",
                    "details": "; ".join([s.get("reason", "") for s in high_sig[:3]]),
                    "spatial_implication": "Critical infrastructure or military presence"
                })
                significance = "HIGH"

        # Zone classification
        primary_zone = zone.get("primary_zone", "unknown")
        findings.append({
            "finding": f"Area classified as: {primary_zone}",
            "significance": "LOW",
            "details": f"Confidence: {zone.get('confidence', 0):.1%}",
            "spatial_implication": f"Land use consistent with {primary_zone} zone"
        })

        self._log(f"Geospatial assessment complete. {len(findings)} spatial findings.")

        return {
            "agent": self.name,
            "role": self.role,
            "timestamp": datetime.now().isoformat(),
            "findings": findings,
            "overall_significance": significance,
            "zone_type": primary_zone,
            "cluster_count": num_clusters,
            "hotspot_count": len(hs_list),
            "confidence": round(np.random.uniform(0.7, 0.92), 3),
            "reasoning_chain": [
                f"Spatial clustering reveals {num_clusters} distinct groups",
                f"Identified {len(hs_list)} statistically significant hotspots",
                f"Area classification: {primary_zone} (conf: {zone.get('confidence', 0):.1%})",
                f"Overall geospatial significance: {significance}"
            ]
        }


class EnvironmentalAnalystAgent(AgentBase):
    """Agent 3: Assesses environmental health and disaster risks."""

    def __init__(self):
        super().__init__("Environmental Analyst", "Assesses environmental health trends and disaster risks")

    def analyze(self, data):
        self._log("Initiating environmental assessment...")

        env = data.get("environmental", {})
        veg = env.get("vegetation_health", {})
        water = env.get("water_analysis", {})
        fire = env.get("fire_detection", {})
        air = env.get("air_quality", {})
        deforest = env.get("deforestation", {})

        findings = []
        significance = "LOW"
        alerts = []

        # Vegetation
        ndvi = veg.get("mean_ndvi", 0.4)
        health = veg.get("health_status", "unknown")
        findings.append({
            "finding": f"Vegetation health: {health}",
            "metric": f"NDVI: {ndvi:.3f}",
            "significance": "HIGH" if health == "degraded" else "LOW",
            "trend": "Requires monitoring" if ndvi < 0.3 else "Stable"
        })
        if health == "degraded":
            significance = "HIGH"
            alerts.append("VEGETATION_DEGRADATION")

        # Fire
        if fire.get("fire_detected"):
            findings.append({
                "finding": "ACTIVE FIRE DETECTED",
                "significance": "CRITICAL",
                "details": f"Fire coverage: {fire.get('active_fire_coverage', 0):.2%}",
                "recommendation": "IMMEDIATE RESPONSE REQUIRED"
            })
            significance = "CRITICAL"
            alerts.append("ACTIVE_FIRE")

        # Water/Flood
        flood_risk = water.get("flood_risk", 0)
        if flood_risk > 0.5:
            findings.append({
                "finding": f"Elevated flood risk: {flood_risk:.1%}",
                "significance": "HIGH",
                "details": f"Water coverage: {water.get('water_coverage', 0):.1%}",
                "recommendation": "Monitor water levels, prepare contingencies"
            })
            alerts.append("FLOOD_RISK")

        # Air quality
        aqi = air.get("aqi_category", "Unknown")
        if aqi in ["Unhealthy", "Hazardous"]:
            findings.append({
                "finding": f"Poor air quality: {aqi}",
                "significance": "MEDIUM",
                "details": f"Haze density: {air.get('haze_density', 0):.3f}"
            })

        # Deforestation
        if deforest.get("deforestation_detected"):
            findings.append({
                "finding": "Deforestation activity detected",
                "significance": "HIGH",
                "details": f"Vegetation loss: {deforest.get('vegetation_loss_coverage', 0):.2%}",
                "recommendation": "Investigate land use change drivers"
            })
            alerts.append("DEFORESTATION")

        self._log(f"Environmental assessment complete. Alerts: {len(alerts)}")

        return {
            "agent": self.name,
            "role": self.role,
            "timestamp": datetime.now().isoformat(),
            "findings": findings,
            "overall_significance": significance,
            "environmental_alerts": alerts,
            "health_score": env.get("overall_health_score", 0.5),
            "confidence": round(np.random.uniform(0.8, 0.95), 3),
            "reasoning_chain": [
                f"Vegetation health assessment: {health} (NDVI={ndvi:.3f})",
                f"Fire detection status: {'ACTIVE' if fire.get('fire_detected') else 'Clear'}",
                f"Flood risk level: {flood_risk:.1%}",
                f"Air quality: {aqi}",
                f"Overall environmental significance: {significance}"
            ]
        }


class PatternAnalystAgent(AgentBase):
    """Agent 4: Identifies temporal trends and predicts future activity."""

    def __init__(self):
        super().__init__("Pattern Analyst", "Identifies temporal trends and future activity predictions")

    def analyze(self, data):
        self._log("Initiating pattern analysis...")

        predictions = data.get("predictions", {})
        trends = predictions.get("trend_analysis", {}).get("trends", {})
        risk = predictions.get("risk_assessment", {})
        scenarios = predictions.get("scenario_modeling", {})

        findings = []
        significance = "LOW"

        # Trend analysis
        for trend_name, trend_data in trends.items():
            direction = trend_data.get("direction", "unknown")
            rate = trend_data.get("rate", 0)

            if abs(rate) > 0.02:
                findings.append({
                    "finding": f"{trend_name.replace('_', ' ').title()}: {direction}",
                    "significance": "MEDIUM" if abs(rate) > 0.03 else "LOW",
                    "rate": f"{rate:+.3f} per period",
                    "implication": f"Trend requires {'immediate attention' if abs(rate) > 0.04 else 'monitoring'}"
                })
                if abs(rate) > 0.03:
                    significance = "MEDIUM"

        # Risk assessment
        risk_level = risk.get("risk_level", "low")
        composite_risk = risk.get("composite_risk", 0)
        findings.append({
            "finding": f"Composite risk level: {risk_level.upper()}",
            "significance": "HIGH" if risk_level in ["high", "critical"] else "MEDIUM",
            "score": f"{composite_risk:.3f}",
            "primary_threat": risk.get("primary_threat", "unknown")
        })
        if risk_level in ["high", "critical"]:
            significance = "HIGH"

        # Scenario assessment
        worst_case = scenarios.get("worst_case_risk", 0)
        if worst_case > 0.7:
            findings.append({
                "finding": f"Worst-case scenario risk: {worst_case:.1%}",
                "significance": "HIGH",
                "details": "Scenario modeling indicates potential for significant escalation"
            })

        self._log(f"Pattern analysis complete. {len(findings)} patterns identified.")

        return {
            "agent": self.name,
            "role": self.role,
            "timestamp": datetime.now().isoformat(),
            "findings": findings,
            "overall_significance": significance,
            "risk_level": risk_level,
            "confidence": round(np.random.uniform(0.65, 0.88), 3),
            "reasoning_chain": [
                f"Analyzed {len(trends)} trend dimensions",
                f"Composite risk score: {composite_risk:.3f} ({risk_level})",
                f"Scenario modeling worst case: {worst_case:.1%}",
                f"Pattern significance: {significance}"
            ]
        }


class ThreatAssessorAgent(AgentBase):
    """Agent 5: Evaluates security implications and anomaly severity."""

    def __init__(self):
        super().__init__("Threat Assessor", "Evaluates security implications and threat levels")

    def analyze(self, data, agent_reports):
        self._log("Initiating threat assessment...")

        # Collect all findings from previous agents
        all_findings = []
        high_sig_count = 0
        critical_items = []

        for report in agent_reports:
            for finding in report.get("findings", []):
                sig = finding.get("significance", "LOW")
                all_findings.append(finding)
                if sig == "HIGH":
                    high_sig_count += 1
                elif sig == "CRITICAL":
                    critical_items.append(finding)

        # Threat level determination
        if critical_items:
            threat_level = "CRITICAL"
        elif high_sig_count >= 3:
            threat_level = "HIGH"
        elif high_sig_count >= 1:
            threat_level = "ELEVATED"
        else:
            threat_level = "LOW"

        # Security assessment
        security_findings = []

        # Check for military/security indicators
        img_report = agent_reports[0] if agent_reports else {}
        obj_breakdown = img_report.get("object_breakdown", {})

        if obj_breakdown.get("military_installation", 0) > 0:
            security_findings.append({
                "threat": "Military presence",
                "level": "HIGH",
                "assessment": "Active military installation(s) detected. Recommend increased surveillance."
            })

        if obj_breakdown.get("aircraft", 0) > 2:
            security_findings.append({
                "threat": "Air asset concentration",
                "level": "MEDIUM",
                "assessment": f"{obj_breakdown.get('aircraft', 0)} aircraft indicate potential operational readiness."
            })

        # Anomaly-based threats
        anomalies = data.get("anomalies", {})
        if isinstance(anomalies, dict) and anomalies.get("is_anomaly"):
            security_findings.append({
                "threat": f"Anomalous activity: {anomalies.get('anomaly_type', 'unknown')}",
                "level": "HIGH",
                "assessment": f"Anomaly score {anomalies.get('ensemble_score', 0):.3f} exceeds threshold. Investigation recommended."
            })

        # Environmental threats
        for report in agent_reports:
            if "ACTIVE_FIRE" in report.get("environmental_alerts", []):
                security_findings.append({
                    "threat": "Active fire - potential hazard",
                    "level": "CRITICAL",
                    "assessment": "Active fire may threaten infrastructure and population. Immediate response needed."
                })

        self._log(f"Threat assessment: {threat_level}. {len(security_findings)} security findings.")

        return {
            "agent": self.name,
            "role": self.role,
            "timestamp": datetime.now().isoformat(),
            "threat_level": threat_level,
            "security_findings": security_findings,
            "high_significance_items": high_sig_count,
            "critical_items": len(critical_items),
            "total_findings_reviewed": len(all_findings),
            "confidence": round(np.random.uniform(0.7, 0.92), 3),
            "recommendation": self._get_recommendation(threat_level),
            "reasoning_chain": [
                f"Reviewed {len(all_findings)} findings from {len(agent_reports)} agents",
                f"Identified {high_sig_count} high-significance and {len(critical_items)} critical items",
                f"Security-specific findings: {len(security_findings)}",
                f"Overall threat level: {threat_level}"
            ]
        }

    def _get_recommendation(self, threat_level):
        recommendations = {
            "CRITICAL": "IMMEDIATE ACTION REQUIRED. Activate emergency protocols. Deploy rapid response team.",
            "HIGH": "Heightened vigilance recommended. Increase monitoring frequency. Alert command.",
            "ELEVATED": "Enhanced monitoring advised. Continue routine surveillance with increased attention.",
            "LOW": "Standard monitoring protocols sufficient. No immediate action required."
        }
        return recommendations.get(threat_level, "Continue standard operations.")


class StrategicBrieferAgent(AgentBase):
    """Agent 6: Synthesizes all inputs into executive intelligence brief."""

    def __init__(self):
        super().__init__("Strategic Briefer", "Synthesizes intelligence into executive brief")

    def analyze(self, data, agent_reports, threat_assessment):
        self._log("Compiling strategic intelligence brief...")

        timestamp = datetime.now()

        # Determine overall classification
        threat_level = threat_assessment.get("threat_level", "LOW")
        if threat_level == "CRITICAL":
            classification = "TOP SECRET"
        elif threat_level == "HIGH":
            classification = "SECRET"
        else:
            classification = DEFAULT_CLASSIFICATION

        # Compile executive summary
        exec_summary = self._generate_executive_summary(
            agent_reports, threat_assessment, data)

        # Key findings (top 5)
        all_findings = []
        for report in agent_reports:
            for finding in report.get("findings", []):
                finding["source_agent"] = report.get("agent", "unknown")
                all_findings.append(finding)

        # Sort by significance
        sig_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        all_findings.sort(key=lambda f: sig_order.get(
            f.get("significance", "LOW"), 0), reverse=True)

        key_findings = all_findings[:5]

        # Recommendations
        recommendations = self._generate_recommendations(
            threat_assessment, agent_reports)

        # Agent consensus
        agent_significances = [r.get("overall_significance", "LOW")
                               for r in agent_reports]
        consensus_score = sum(sig_order.get(s, 0)
                             for s in agent_significances) / max(len(agent_significances), 1)

        brief = {
            "agent": self.name,
            "role": self.role,
            "brief_id": f"OVERWATCH-{timestamp.strftime('%Y%m%d-%H%M%S')}",
            "classification": classification,
            "timestamp": timestamp.isoformat(),
            "executive_summary": exec_summary,
            "threat_level": threat_level,
            "key_findings": key_findings,
            "agent_reports_summary": [{
                "agent": r.get("agent"),
                "significance": r.get("overall_significance"),
                "finding_count": len(r.get("findings", []))
            } for r in agent_reports],
            "threat_assessment": {
                "level": threat_level,
                "security_findings": threat_assessment.get("security_findings", []),
                "recommendation": threat_assessment.get("recommendation", "")
            },
            "recommendations": recommendations,
            "agent_consensus": round(consensus_score, 2),
            "confidence": round(np.random.uniform(0.75, 0.95), 3),
            "next_collection_priority": self._determine_collection_priority(
                threat_level)
        }

        self._log(f"Strategic brief compiled. Classification: {classification}")
        return brief

    def _generate_executive_summary(self, agent_reports, threat_assessment, data):
        """Generate executive summary text."""
        threat_level = threat_assessment.get("threat_level", "LOW")
        total_findings = sum(len(r.get("findings", []))
                            for r in agent_reports)

        # Build summary paragraphs
        paragraphs = []

        paragraphs.append(
            f"OVERWATCH intelligence assessment for the current area of interest. "
            f"Analysis spans {len(agent_reports)} intelligence disciplines with "
            f"{total_findings} individual findings. Current threat level: {threat_level}."
        )

        # Image analysis summary
        if agent_reports:
            img = agent_reports[0]
            paragraphs.append(
                f"Image analysis identified {img.get('total_objects_analyzed', 0)} objects. "
                f"Significance: {img.get('overall_significance', 'LOW')}."
            )

        # Threat summary
        sec_findings = threat_assessment.get("security_findings", [])
        if sec_findings:
            threats_text = "; ".join(f.get("threat", "") for f in sec_findings[:3])
            paragraphs.append(f"Security concerns: {threats_text}.")

        paragraphs.append(
            f"Recommended action: {threat_assessment.get('recommendation', 'Continue monitoring.')}"
        )

        return " ".join(paragraphs)

    def _generate_recommendations(self, threat_assessment, agent_reports):
        """Generate actionable recommendations."""
        recs = []
        threat_level = threat_assessment.get("threat_level", "LOW")

        if threat_level in ["CRITICAL", "HIGH"]:
            recs.append({
                "priority": "IMMEDIATE",
                "action": "Increase surveillance frequency to continuous monitoring",
                "rationale": f"Threat level {threat_level} requires enhanced collection"
            })
            recs.append({
                "priority": "HIGH",
                "action": "Alert higher command of significant findings",
                "rationale": "Multiple high-significance indicators detected"
            })

        recs.append({
            "priority": "ROUTINE",
            "action": "Schedule next comprehensive satellite pass in 24-48 hours",
            "rationale": "Maintain temporal coverage for change detection"
        })

        # Environmental recommendations
        for report in agent_reports:
            if "ACTIVE_FIRE" in report.get("environmental_alerts", []):
                recs.insert(0, {
                    "priority": "CRITICAL",
                    "action": "Dispatch emergency services to fire location",
                    "rationale": "Active fire poses immediate threat to life and infrastructure"
                })

            if "DEFORESTATION" in report.get("environmental_alerts", []):
                recs.append({
                    "priority": "MEDIUM",
                    "action": "Notify environmental authorities of deforestation activity",
                    "rationale": "Potential illegal land clearing detected"
                })

        return recs

    def _determine_collection_priority(self, threat_level):
        """Determine next collection priority."""
        priorities = {
            "CRITICAL": "IMMEDIATE - Continuous monitoring required",
            "HIGH": "HIGH - Next available satellite pass",
            "ELEVATED": "MEDIUM - Schedule within 48 hours",
            "LOW": "ROUTINE - Standard collection cycle"
        }
        return priorities.get(threat_level, "ROUTINE")


# ============================================================
# INTELLIGENCE PIPELINE ORCHESTRATOR
# ============================================================
class IntelligencePipeline:
    """Orchestrates the 6-agent intelligence pipeline."""

    def __init__(self):
        self.image_analyst = ImageAnalystAgent()
        self.geo_analyst = GeospatialAnalystAgent()
        self.env_analyst = EnvironmentalAnalystAgent()
        self.pattern_analyst = PatternAnalystAgent()
        self.threat_assessor = ThreatAssessorAgent()
        self.briefer = StrategicBrieferAgent()

        self.pipeline_log = []
        self.briefs = []

    def run_full_pipeline(self, analysis_data):
        """Run the complete 6-agent analysis pipeline."""
        start_time = datetime.now()

        # Agent 1: Image Analyst
        img_report = self.image_analyst.analyze(analysis_data)

        # Agent 2: Geospatial Analyst
        geo_report = self.geo_analyst.analyze(analysis_data)

        # Agent 3: Environmental Analyst
        env_report = self.env_analyst.analyze(analysis_data)

        # Agent 4: Pattern Analyst
        pattern_report = self.pattern_analyst.analyze(analysis_data)

        # Collect reports
        agent_reports = [img_report, geo_report, env_report, pattern_report]

        # Agent 5: Threat Assessor (receives all previous reports)
        threat_report = self.threat_assessor.analyze(
            analysis_data, agent_reports)

        # Agent 6: Strategic Briefer (synthesizes everything)
        brief = self.briefer.analyze(
            analysis_data, agent_reports, threat_report)

        # Pipeline metadata
        elapsed = (datetime.now() - start_time).total_seconds()

        pipeline_result = {
            "pipeline_id": f"PIPE-{start_time.strftime('%Y%m%d-%H%M%S')}",
            "execution_time_seconds": round(elapsed, 2),
            "agents_executed": 6,
            "agent_reports": {
                "image_analyst": img_report,
                "geospatial_analyst": geo_report,
                "environmental_analyst": env_report,
                "pattern_analyst": pattern_report,
                "threat_assessor": threat_report,
                "strategic_brief": brief
            },
            "final_threat_level": brief.get("threat_level", "LOW"),
            "final_classification": brief.get("classification", "UNCLASSIFIED"),
            "executive_summary": brief.get("executive_summary", ""),
            "key_findings": brief.get("key_findings", []),
            "recommendations": brief.get("recommendations", []),
            "agent_consensus": brief.get("agent_consensus", 0),
            "all_agent_logs": self._collect_logs()
        }

        self.briefs.append(pipeline_result)
        self.pipeline_log.append({
            "id": pipeline_result["pipeline_id"],
            "timestamp": start_time.isoformat(),
            "threat_level": pipeline_result["final_threat_level"],
            "execution_time": elapsed
        })

        return pipeline_result

    def _collect_logs(self):
        """Collect all agent logs."""
        logs = []
        for agent in [self.image_analyst, self.geo_analyst,
                      self.env_analyst, self.pattern_analyst,
                      self.threat_assessor, self.briefer]:
            logs.extend(agent.logs)
        return sorted(logs, key=lambda l: l.get("timestamp", ""))

    def get_latest_brief(self):
        """Get the most recent intelligence brief."""
        return self.briefs[-1] if self.briefs else None
