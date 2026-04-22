"""
OVERWATCH — Alert & Early Warning System
Real-time alerting on critical detections and anomalies
with 4-tier severity and deduplication.
"""

import json
from datetime import datetime, timedelta
from collections import deque
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import ALERT_SEVERITIES, MAX_ALERTS, ALERT_RETENTION_HOURS


class Alert:
    """Single alert entry."""

    def __init__(self, severity, alert_type, message, source, details=None,
                 location=None, region_id=None):
        self.id = f"ALT-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        self.severity = severity
        self.alert_type = alert_type
        self.message = message
        self.source = source
        self.details = details or {}
        self.location = location
        self.region_id = region_id
        self.timestamp = datetime.now()
        self.acknowledged = False
        self.resolved = False

    def to_dict(self):
        return {
            "id": self.id,
            "severity": self.severity,
            "severity_info": ALERT_SEVERITIES.get(self.severity, {}),
            "alert_type": self.alert_type,
            "message": self.message,
            "source": self.source,
            "details": self.details,
            "location": self.location,
            "region_id": self.region_id,
            "timestamp": self.timestamp.isoformat(),
            "acknowledged": self.acknowledged,
            "resolved": self.resolved,
            "age_minutes": round(
                (datetime.now() - self.timestamp).total_seconds() / 60, 1)
        }


class AlertSystem:
    """Alert management and early warning system."""

    def __init__(self):
        self.alerts = deque(maxlen=MAX_ALERTS)
        self.alert_rules = self._init_rules()
        self.alert_history = []
        self.suppressed_count = 0

    def _init_rules(self):
        """Initialize alert rules engine."""
        return [
            {
                "name": "active_fire",
                "condition": lambda d: d.get("fire_detection", {}).get("fire_detected"),
                "severity": "CRITICAL",
                "type": "FIRE",
                "message_template": "Active fire detected. {details}",
                "source": "environmental_monitor"
            },
            {
                "name": "military_detection",
                "condition": lambda d: any(
                    det.get("class_name") == "military_installation"
                    for det in (d.get("detections", [])
                               if isinstance(d.get("detections"), list) else [])
                ),
                "severity": "HIGH",
                "type": "SECURITY",
                "message_template": "Military installation detected in monitored area",
                "source": "object_detection"
            },
            {
                "name": "high_anomaly",
                "condition": lambda d: (
                    isinstance(d.get("anomalies"), dict) and
                    d.get("anomalies", {}).get("is_anomaly") and
                    d.get("anomalies", {}).get("ensemble_score", 0) > 0.7
                ),
                "severity": "HIGH",
                "type": "ANOMALY",
                "message_template": "High-confidence anomaly detected (score: {score:.3f})",
                "source": "anomaly_detection"
            },
            {
                "name": "flood_risk",
                "condition": lambda d: d.get("water_analysis", {}).get("flood_risk", 0) > 0.6,
                "severity": "HIGH",
                "type": "FLOOD",
                "message_template": "Elevated flood risk detected. Water coverage: {coverage:.1%}",
                "source": "environmental_monitor"
            },
            {
                "name": "deforestation",
                "condition": lambda d: d.get("deforestation", {}).get("alert_triggered"),
                "severity": "MEDIUM",
                "type": "ENVIRONMENTAL",
                "message_template": "Significant deforestation detected. Loss: {loss:.2%}",
                "source": "environmental_monitor"
            },
            {
                "name": "infrastructure_critical",
                "condition": lambda d: d.get("infrastructure", {}).get(
                    "overall_infrastructure_score", 1) < 0.3,
                "severity": "HIGH",
                "type": "INFRASTRUCTURE",
                "message_template": "Critical infrastructure degradation detected",
                "source": "infrastructure_assessment"
            },
            {
                "name": "power_outage",
                "condition": lambda d: d.get("nighttime", {}).get(
                    "power_status", {}).get("outage_detected"),
                "severity": "MEDIUM",
                "type": "POWER",
                "message_template": "Power outage detected in monitored area",
                "source": "nighttime_analysis"
            },
            {
                "name": "unusual_night_activity",
                "condition": lambda d: (
                    isinstance(d.get("nighttime", {}).get("anomalous_lights"), dict) and
                    d.get("nighttime", {}).get("anomalous_lights", {}).get("anomaly_count", 0) > 0
                ),
                "severity": "MEDIUM",
                "type": "ACTIVITY",
                "message_template": "Unusual nighttime activity detected",
                "source": "nighttime_analysis"
            },
            {
                "name": "threat_level_high",
                "condition": lambda d: d.get("intel", {}).get(
                    "final_threat_level") in ["HIGH", "CRITICAL"],
                "severity": "HIGH" if True else "CRITICAL",
                "type": "THREAT",
                "message_template": "Intelligence assessment threat level: {level}",
                "source": "intelligence_pipeline"
            },
            {
                "name": "change_detected",
                "condition": lambda d: (
                    isinstance(d.get("changes"), dict) and
                    d.get("changes", {}).get("has_change") and
                    d.get("changes", {}).get("change_score", 0) > 0.6
                ),
                "severity": "MEDIUM",
                "type": "CHANGE",
                "message_template": "Significant ground change detected: {change_type}",
                "source": "change_detection"
            }
        ]

    def evaluate_rules(self, analysis_data):
        """Evaluate all alert rules against current data."""
        new_alerts = []

        for rule in self.alert_rules:
            try:
                if rule["condition"](analysis_data):
                    # Check for deduplication
                    if not self._is_duplicate(rule["type"]):
                        message = self._format_message(rule, analysis_data)
                        alert = Alert(
                            severity=rule["severity"],
                            alert_type=rule["type"],
                            message=message,
                            source=rule["source"],
                            details={"rule": rule["name"]}
                        )
                        self.alerts.append(alert)
                        new_alerts.append(alert)
                    else:
                        self.suppressed_count += 1
            except Exception:
                pass  # Rule evaluation failed, skip

        return new_alerts

    def _format_message(self, rule, data):
        """Format alert message with data."""
        template = rule["message_template"]
        try:
            # Try to fill in template variables
            params = {
                "details": "",
                "score": data.get("anomalies", {}).get("ensemble_score", 0)
                         if isinstance(data.get("anomalies"), dict) else 0,
                "coverage": data.get("water_analysis", {}).get("water_coverage", 0),
                "loss": data.get("deforestation", {}).get("vegetation_loss_coverage", 0),
                "level": data.get("intel", {}).get("final_threat_level", "UNKNOWN"),
                "change_type": data.get("changes", {}).get("predicted_class", "unknown")
                              if isinstance(data.get("changes"), dict) else "unknown"
            }
            return template.format(**params)
        except (KeyError, ValueError):
            return template

    def _is_duplicate(self, alert_type, window_minutes=5):
        """Check if similar alert was recently created."""
        cutoff = datetime.now() - timedelta(minutes=window_minutes)
        for alert in reversed(list(self.alerts)):
            if alert.timestamp < cutoff:
                break
            if alert.alert_type == alert_type and not alert.resolved:
                return True
        return False

    def add_manual_alert(self, severity, alert_type, message,
                         source="manual", details=None):
        """Manually add an alert."""
        alert = Alert(severity, alert_type, message, source, details)
        self.alerts.append(alert)
        return alert

    def acknowledge_alert(self, alert_id):
        """Acknowledge an alert."""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                return True
        return False

    def resolve_alert(self, alert_id):
        """Resolve an alert."""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                self.alert_history.append(alert.to_dict())
                return True
        return False

    def get_active_alerts(self, severity=None):
        """Get all active (unresolved) alerts."""
        active = [a for a in self.alerts if not a.resolved]
        if severity:
            active = [a for a in active if a.severity == severity]
        # Sort by priority (highest first)
        active.sort(key=lambda a: ALERT_SEVERITIES.get(
            a.severity, {}).get("priority", 0), reverse=True)
        return [a.to_dict() for a in active]

    def get_alert_summary(self):
        """Get summary of current alert status."""
        active = [a for a in self.alerts if not a.resolved]

        by_severity = {}
        for s in ALERT_SEVERITIES:
            count = sum(1 for a in active if a.severity == s)
            by_severity[s] = count

        by_type = {}
        for a in active:
            by_type[a.alert_type] = by_type.get(a.alert_type, 0) + 1

        return {
            "total_active": len(active),
            "total_acknowledged": sum(1 for a in active if a.acknowledged),
            "total_resolved": len(self.alert_history),
            "total_suppressed": self.suppressed_count,
            "by_severity": by_severity,
            "by_type": by_type,
            "highest_severity": next(
                (s for s in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
                 if by_severity.get(s, 0) > 0), "NONE"),
            "recent_alerts": [a.to_dict() for a in list(active)[-5:]]
        }

    def cleanup_old_alerts(self):
        """Remove alerts older than retention period."""
        cutoff = datetime.now() - timedelta(hours=ALERT_RETENTION_HOURS)
        old_alerts = [a for a in self.alerts if a.timestamp < cutoff]
        for a in old_alerts:
            self.alert_history.append(a.to_dict())
            self.alerts.remove(a)
        return len(old_alerts)
