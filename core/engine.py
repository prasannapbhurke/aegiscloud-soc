"""
Unified Cybersecurity Monitoring & Detection Engine.
Coordinates Log Ingestion, Threat Intelligence, Rule Engine, ML Detector, and SOAR.
"""
import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from core.database import SessionLocal, init_db
from core.models import LogEntry, SecurityAlert, BlockedEntity
from core.threat_intel import ThreatIntelEngine
from core.rules import RuleEngine
from core.ml_detector import MLAnomalyDetector
from core.soar import SOAREngine

class SOCEngine:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SOCEngine, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        init_db()
        self.threat_intel = ThreatIntelEngine()
        self.rule_engine = RuleEngine(SessionLocal)
        self.ml_detector = MLAnomalyDetector()
        self.soar = SOAREngine()

    def process_log(self, log_data: Dict[str, Any], auto_respond: bool = True) -> Dict[str, Any]:
        """
        Ingest, analyze, and detect threats in a single log event.
        Persists log and any generated alerts to the database.
        """
        session = SessionLocal()
        try:
            # Timestamp normalization
            ts = log_data.get("timestamp")
            if not ts:
                ts = datetime.now(timezone.utc)
            elif isinstance(ts, str):
                try:
                    ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                except Exception:
                    ts = datetime.now(timezone.utc)

            # ML Anomaly Detection Scoring
            is_anomaly, anomaly_score = self.ml_detector.score_event(log_data)

            # Create LogEntry model
            log_entry = LogEntry(
                timestamp=ts,
                cloud_provider=log_data.get("cloud_provider", "Unknown Cloud"),
                service=log_data.get("service", "General Log"),
                source_ip=log_data.get("source_ip", "0.0.0.0"),
                source_country=log_data.get("source_country", "Unknown"),
                source_city=log_data.get("source_city", "Unknown"),
                source_lat=log_data.get("source_lat"),
                source_lon=log_data.get("source_lon"),
                user_identity=log_data.get("user_identity", "anonymous"),
                action=log_data.get("action", "unknown_action"),
                status=log_data.get("status", "SUCCESS"),
                status_code=log_data.get("status_code", 200),
                request_uri=log_data.get("request_uri"),
                user_agent=log_data.get("user_agent"),
                payload_snippet=log_data.get("payload_snippet"),
                is_anomaly=is_anomaly,
                anomaly_score=anomaly_score,
                raw_log=log_data.get("raw_log") or json.dumps(log_data)
            )
            session.add(log_entry)
            session.flush() # get log_entry.id

            # Rule & Threat Intel Evaluation
            detected_alerts = self.rule_engine.evaluate(log_data, self.threat_intel, session=session)

            # If ML detected an anomaly with extreme score (>0.85) and no rule caught it, trigger ML alert
            if is_anomaly and anomaly_score >= 0.85 and len(detected_alerts) == 0:
                detected_alerts.append({
                    "rule_id": "RULE-ML-001",
                    "rule_name": "Unsupervised Machine Learning Behavioral Anomaly",
                    "mitre_technique_id": "T1059",
                    "mitre_tactic": "Execution",
                    "severity": "MEDIUM",
                    "description": f"Statistical outlier detected by Isolation Forest engine (anomaly score: {anomaly_score:.2f}) from user '{log_data.get('user_identity')}' on service '{log_data.get('service')}'.",
                    "evidence": {
                        "anomaly_score": anomaly_score,
                        "features": "Abnormal timing, unexpected action payload length, or novel user origin"
                    }
                })

            persisted_alerts = []
            for alert_info in detected_alerts:
                soar_action = None
                if auto_respond:
                    alert_info["source_ip"] = log_data.get("source_ip")
                    alert_info["user_identity"] = log_data.get("user_identity")
                    soar_action = self.soar.execute_auto_playbook(alert_info, session=session)

                alert = SecurityAlert(
                    timestamp=ts,
                    rule_id=alert_info["rule_id"],
                    rule_name=alert_info["rule_name"],
                    mitre_technique_id=alert_info["mitre_technique_id"],
                    mitre_tactic=alert_info["mitre_tactic"],
                    severity=alert_info["severity"],
                    description=alert_info["description"],
                    source_ip=log_data.get("source_ip"),
                    user_identity=log_data.get("user_identity"),
                    cloud_provider=log_data.get("cloud_provider"),
                    evidence_json=json.dumps(alert_info.get("evidence", {})),
                    status="NEW",
                    soar_action_taken=soar_action
                )
                session.add(alert)
                persisted_alerts.append(alert_info)

            session.commit()

            return {
                "log_id": log_entry.id,
                "is_anomaly": is_anomaly,
                "anomaly_score": anomaly_score,
                "alerts_triggered": len(persisted_alerts),
                "alerts": persisted_alerts
            }
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_stats(self) -> Dict[str, Any]:
        """Aggregate high-level metrics for the SOC dashboard."""
        session = SessionLocal()
        try:
            total_logs = session.query(LogEntry).count()
            total_alerts = session.query(SecurityAlert).count()
            critical_alerts = session.query(SecurityAlert).filter(SecurityAlert.severity == "CRITICAL").count()
            high_alerts = session.query(SecurityAlert).filter(SecurityAlert.severity == "HIGH").count()
            medium_alerts = session.query(SecurityAlert).filter(SecurityAlert.severity == "MEDIUM").count()
            low_alerts = session.query(SecurityAlert).filter(SecurityAlert.severity == "LOW").count()
            active_threats = session.query(SecurityAlert).filter(SecurityAlert.status.in_(["NEW", "INVESTIGATING"])).count()
            blocked_ips = session.query(BlockedEntity).filter(BlockedEntity.is_active == True).count()

            return {
                "total_logs": total_logs,
                "total_alerts": total_alerts,
                "critical_alerts": critical_alerts,
                "high_alerts": high_alerts,
                "medium_alerts": medium_alerts,
                "low_alerts": low_alerts,
                "active_threats": active_threats,
                "blocked_entities": blocked_ips
            }
        finally:
            session.close()
