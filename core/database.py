"""
Database initialization and session management.
Provides seed data for Threat Intelligence and baseline telemetry.
"""
from datetime import datetime, timezone, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from core.config import DATABASE_URL
from core.models import Base, ThreatIntelItem, BlockedEntity, LogEntry, SecurityAlert

engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Create all tables and populate initial threat intelligence feeds."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        # Check if threat intel already loaded
        if session.query(ThreatIntelItem).count() == 0:
            seed_threat_intel(session)
        # Check if we should seed initial logs and alerts
        if session.query(LogEntry).count() == 0:
            seed_initial_logs_and_alerts(session)
    finally:
        session.close()

def seed_threat_intel(session):
    known_threats = [
        ThreatIntelItem(
            indicator="185.220.101.5",
            category="Tor Exit Node",
            threat_actor="Tor Anonymizer Network",
            confidence=95,
            description="Known Tor Exit Node frequently utilized for credential stuffing and cloud console probing."
        ),
        ThreatIntelItem(
            indicator="194.26.29.112",
            category="C2 Server",
            threat_actor="Cobalt Strike Beacon",
            confidence=99,
            description="Command & Control server associated with ransomware staging and data exfiltration."
        ),
        ThreatIntelItem(
            indicator="45.155.205.233",
            category="Scanner",
            threat_actor="Mirai Botnet / Masscan",
            confidence=85,
            description="Automated Internet scanner aggressively probing SSH port 22 and Kubernetes API 6443."
        ),
        ThreatIntelItem(
            indicator="103.145.13.18",
            category="Cryptomining Pool",
            threat_actor="XMRig Pool Proxy",
            confidence=92,
            description="Monero cryptomining pool proxy server used in illicit AWS EC2 hijacking attacks."
        ),
        ThreatIntelItem(
            indicator="91.240.118.172",
            category="Malicious Proxy",
            threat_actor="RedLine Stealer Operator",
            confidence=90,
            description="Residential proxy used for impossible travel credential validation."
        ),
        ThreatIntelItem(
            indicator="curl/7.68.0-scanner",
            category="Suspicious User-Agent",
            threat_actor="Automated Exploit Bot",
            confidence=80,
            description="Custom curl build used to exploit public cloud storage and API endpoints."
        ),
        ThreatIntelItem(
            indicator="sqlmap/1.6#stable",
            category="Attack Tool",
            threat_actor="Automated SQL Injection Scanner",
            confidence=98,
            description="Popular open-source penetration testing tool commonly abused by threat actors."
        )
    ]
    session.add_all(known_threats)
    session.commit()

def seed_initial_logs_and_alerts(session):
    """Seed baseline benign telemetry and some recent realistic security incidents."""
    now = datetime.now(timezone.utc)
    
    # 1. Benign background logs
    benign_logs = [
        LogEntry(
            timestamp=now - timedelta(minutes=45),
            cloud_provider="AWS",
            service="CloudTrail",
            source_ip="198.51.100.12",
            source_country="United States",
            source_city="Seattle",
            source_lat=47.6062,
            source_lon=-122.3321,
            user_identity="arn:aws:iam::123456789012:user/devops_sarah",
            action="DescribeInstances",
            status="SUCCESS",
            status_code=200,
            request_uri="/ec2/v2/DescribeInstances",
            user_agent="aws-cli/2.11.0",
            payload_snippet="filters=[instance-state-name:running]",
            is_anomaly=False,
            anomaly_score=0.02,
            raw_log='{"eventTime": "2026-10-19T16:00:00Z", "eventName": "DescribeInstances", "userIdentity": {"type": "IAMUser", "userName": "devops_sarah"}, "responseElements": null}'
        ),
        LogEntry(
            timestamp=now - timedelta(minutes=40),
            cloud_provider="Azure",
            service="ActivityLogs",
            source_ip="20.42.65.10",
            source_country="United States",
            source_city="San Jose",
            source_lat=37.3382,
            source_lon=-121.8863,
            user_identity="admin@contoso.onmicrosoft.com",
            action="Microsoft.Compute/virtualMachines/read",
            status="SUCCESS",
            status_code=200,
            request_uri="/subscriptions/sub-1/resourceGroups/rg-prod/providers/Microsoft.Compute",
            user_agent="AzurePortal/1.0",
            payload_snippet="resourceGroup=rg-prod",
            is_anomaly=False,
            anomaly_score=0.01,
            raw_log='{"operationName": "Microsoft.Compute/virtualMachines/read", "status": "Succeeded", "caller": "admin@contoso.onmicrosoft.com"}'
        ),
        LogEntry(
            timestamp=now - timedelta(minutes=30),
            cloud_provider="Linux Server",
            service="SSH Auth",
            source_ip="192.168.1.15",
            source_country="United States",
            source_city="New York",
            source_lat=40.7128,
            source_lon=-74.0060,
            user_identity="ubuntu",
            action="Accepted publickey",
            status="SUCCESS",
            status_code=0,
            request_uri="ssh:22",
            user_agent="OpenSSH_8.9p1",
            payload_snippet="Accepted publickey for ubuntu from 192.168.1.15 port 52341 ssh2: RSA SHA256",
            is_anomaly=False,
            anomaly_score=0.04,
            raw_log='sshd[1023]: Accepted publickey for ubuntu from 192.168.1.15 port 52341 ssh2'
        ),
        LogEntry(
            timestamp=now - timedelta(minutes=22),
            cloud_provider="Web / API Gateway",
            service="NGINX",
            source_ip="172.56.21.90",
            source_country="Germany",
            source_city="Frankfurt",
            source_lat=50.1109,
            source_lon=8.6821,
            user_identity="guest_session",
            action="GET /api/v1/products",
            status="SUCCESS",
            status_code=200,
            request_uri="/api/v1/products?category=security",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
            payload_snippet="category=security",
            is_anomaly=False,
            anomaly_score=0.03,
            raw_log='172.56.21.90 - - [19/Oct/2026:16:30:10 +0000] "GET /api/v1/products?category=security HTTP/1.1" 200 4521'
        )
    ]
    session.add_all(benign_logs)

    # 2. Simulated Attack Logs & Corresponding Security Alerts
    # Attack 1: AWS CloudTrail Tampering (StopLogging)
    attack_log_1 = LogEntry(
        timestamp=now - timedelta(minutes=18),
        cloud_provider="AWS",
        service="CloudTrail",
        source_ip="185.220.101.5",
        source_country="Germany",
        source_city="Frankfurt",
        source_lat=50.1109,
        source_lon=8.6821,
        user_identity="arn:aws:iam::123456789012:user/compromised_contractor",
        action="StopLogging",
        status="SUCCESS",
        status_code=200,
        request_uri="/cloudtrail/v1/StopLogging",
        user_agent="aws-cli/1.22.0 Python/3.8",
        payload_snippet="trailName=prod-audit-trail",
        is_anomaly=True,
        anomaly_score=0.98,
        raw_log='{"eventTime": "2026-10-19T16:35:00Z", "eventName": "StopLogging", "userIdentity": {"type": "IAMUser", "userName": "compromised_contractor"}, "requestParameters": {"name": "prod-audit-trail"}}'
    )
    alert_1 = SecurityAlert(
        timestamp=now - timedelta(minutes=18),
        rule_id="RULE-AWS-001",
        rule_name="CloudTrail Audit Logging Disabled",
        mitre_technique_id="T1562.001",
        mitre_tactic="Defense Evasion",
        severity="CRITICAL",
        description="Adversary disabled CloudTrail audit logging ('StopLogging'). This blinds SOC detection capabilities and is a high-confidence indicator of cloud compromise.",
        source_ip="185.220.101.5",
        user_identity="compromised_contractor",
        cloud_provider="AWS",
        evidence_json='{"action": "StopLogging", "trailName": "prod-audit-trail", "threat_intel_match": "Tor Exit Node (185.220.101.5)"}',
        status="NEW",
        soar_action_taken=None
    )

    # Attack 2: SSH Brute Force
    for i in range(5):
        session.add(LogEntry(
            timestamp=now - timedelta(minutes=14, seconds=40 - i*10),
            cloud_provider="Linux Server",
            service="SSH Auth",
            source_ip="45.155.205.233",
            source_country="Russia",
            source_city="Moscow",
            source_lat=55.7558,
            source_lon=37.6173,
            user_identity="root",
            action="Failed password",
            status="FAILURE",
            status_code=401,
            request_uri="ssh:22",
            user_agent="libssh2",
            payload_snippet=f"Failed password for invalid user root attempt {i+1}",
            is_anomaly=True,
            anomaly_score=0.92,
            raw_log=f"sshd[4102]: Failed password for invalid user root from 45.155.205.233 port {43210+i} ssh2"
        ))
    alert_2 = SecurityAlert(
        timestamp=now - timedelta(minutes=14),
        rule_id="RULE-AUTH-002",
        rule_name="High-Frequency SSH Brute Force Attack",
        mitre_technique_id="T1110",
        mitre_tactic="Credential Access",
        severity="HIGH",
        description="Repeated failed password attempts (5 failures in < 60s) detected against SSH port 22 from scanner IP 45.155.205.233.",
        source_ip="45.155.205.233",
        user_identity="root",
        cloud_provider="Linux Server",
        evidence_json='{"failed_attempts": 5, "protocol": "SSH", "window_seconds": 60, "threat_intel": "Known Mirai Scanner"}',
        status="INVESTIGATING",
        soar_action_taken="IP_BLOCKED_FIREWALL"
    )

    # Attack 3: SQL Injection Web Attack
    attack_log_3 = LogEntry(
        timestamp=now - timedelta(minutes=8),
        cloud_provider="Web / API Gateway",
        service="NGINX",
        source_ip="194.26.29.112",
        source_country="Netherlands",
        source_city="Amsterdam",
        source_lat=52.3676,
        source_lon=4.9041,
        user_identity="anonymous",
        action="GET /api/v1/users",
        status="FAILURE",
        status_code=500,
        request_uri="/api/v1/users?id=1%27%20UNION%20SELECT%20username,password_hash%20FROM%20admin_credentials--",
        user_agent="sqlmap/1.6#stable",
        payload_snippet="' UNION SELECT username,password_hash FROM admin_credentials--",
        is_anomaly=True,
        anomaly_score=0.99,
        raw_log='194.26.29.112 - - [19/Oct/2026:16:45:00 +0000] "GET /api/v1/users?id=1%27%20UNION%20SELECT%20username,password_hash%20FROM%20admin_credentials-- HTTP/1.1" 500 1204'
    )
    alert_3 = SecurityAlert(
        timestamp=now - timedelta(minutes=8),
        rule_id="RULE-WEB-003",
        rule_name="SQL Injection Attack (UNION SELECT)",
        mitre_technique_id="T1190",
        mitre_tactic="Initial Access",
        severity="CRITICAL",
        description="Web application firewall detected an active SQL Injection exploit attempting to extract admin credential hashes using UNION SELECT syntax.",
        source_ip="194.26.29.112",
        user_identity="anonymous",
        cloud_provider="Web / API Gateway",
        evidence_json='{"exploit_pattern": "UNION SELECT", "user_agent": "sqlmap/1.6#stable", "target_endpoint": "/api/v1/users"}',
        status="NEW",
        soar_action_taken=None
    )

    # Seed blocked entity for the investigated IP
    blocked_ip = BlockedEntity(
        entity_type="IP",
        entity_value="45.155.205.233",
        reason="Automated SOAR quarantine triggered by SSH Brute Force (RULE-AUTH-002)",
        blocked_at=now - timedelta(minutes=14),
        blocked_by="SOAR_AUTO_PLAYBOOK",
        is_active=True
    )

    session.add(attack_log_1)
    session.add(alert_1)
    session.add(alert_2)
    session.add(attack_log_3)
    session.add(alert_3)
    session.add(blocked_ip)

    session.commit()
