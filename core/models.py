"""
Database models for AegisCloud Cybersecurity SOC.
Uses SQLAlchemy for ORM persistence.
"""
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class LogEntry(Base):
    __tablename__ = "log_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    cloud_provider = Column(String(50), index=True)      # AWS, Azure, GCP, Linux, Web, etc.
    service = Column(String(50), index=True)             # CloudTrail, GuardDuty, Auth, Nginx, IAM
    source_ip = Column(String(64), index=True)
    source_country = Column(String(64), default="Unknown")
    source_city = Column(String(64), default="Unknown")
    source_lat = Column(Float, nullable=True)
    source_lon = Column(Float, nullable=True)
    user_identity = Column(String(128), index=True)      # username, IAM ARN, admin, root
    action = Column(String(128), index=True)             # ConsoleLogin, PutBucketAcl, GET /admin
    status = Column(String(20), index=True)              # SUCCESS, FAILURE, 403, 500, etc.
    status_code = Column(Integer, nullable=True)
    request_uri = Column(String(512), nullable=True)
    user_agent = Column(String(256), nullable=True)
    payload_snippet = Column(Text, nullable=True)
    is_anomaly = Column(Boolean, default=False)
    anomaly_score = Column(Float, default=0.0)
    raw_log = Column(Text, nullable=True)

class SecurityAlert(Base):
    __tablename__ = "security_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    rule_id = Column(String(50), index=True)
    rule_name = Column(String(128))
    mitre_technique_id = Column(String(30), index=True)
    mitre_tactic = Column(String(64))
    severity = Column(String(20), index=True)            # CRITICAL, HIGH, MEDIUM, LOW
    description = Column(Text)
    source_ip = Column(String(64), index=True)
    user_identity = Column(String(128), index=True)
    cloud_provider = Column(String(50))
    evidence_json = Column(Text, nullable=True)
    status = Column(String(30), default="NEW", index=True) # NEW, INVESTIGATING, MITIGATED, FALSE_POSITIVE
    soar_action_taken = Column(String(128), nullable=True)
    notes = Column(Text, nullable=True)

class BlockedEntity(Base):
    __tablename__ = "blocked_entities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_type = Column(String(30))                     # IP, USER_ACCOUNT, API_KEY
    entity_value = Column(String(128), unique=True, index=True)
    reason = Column(Text)
    blocked_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    blocked_by = Column(String(64), default="SOAR_AUTO_PLAYBOOK")
    is_active = Column(Boolean, default=True)

class ThreatIntelItem(Base):
    __tablename__ = "threat_intel"

    id = Column(Integer, primary_key=True, autoincrement=True)
    indicator = Column(String(128), unique=True, index=True)
    category = Column(String(64))                        # Tor Exit Node, C2 Server, Botnet, Scanner
    threat_actor = Column(String(64), default="Unknown")
    confidence = Column(Integer, default=90)             # 0 - 100
    description = Column(Text)
    source = Column(String(64), default="AegisCloud Global Threat Feeds")

class AuditAction(Base):
    __tablename__ = "audit_actions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    action_type = Column(String(64))
    target = Column(String(128))
    performed_by = Column(String(64))
    details = Column(Text)
