"""
Signature and Rule-Based Detection Engine with MITRE ATT&CK Framework Mapping.
"""
import re
import math
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from core.config import (
    BRUTE_FORCE_WINDOW_SECONDS,
    BRUTE_FORCE_FAILURE_LIMIT,
    IMPOSSIBLE_TRAVEL_KMH_THRESHOLD
)

# Regular expressions for common web attacks
SQLI_PATTERNS = [
    re.compile(r"(\bUNION\b.*\bSELECT\b)", re.IGNORECASE),
    re.compile(r"(\bor\b\s+['\"0-9]+\s*=\s*['\"0-9]+)", re.IGNORECASE),
    re.compile(r"(--|#|/\*).*\b(DROP|ALTER|SELECT|INSERT|UPDATE|DELETE)\b", re.IGNORECASE),
    re.compile(r"(\bxp_cmdshell\b|\bEXEC\(|\bpg_sleep\()", re.IGNORECASE)
]

XSS_PATTERNS = [
    re.compile(r"(<script\b[^>]*>.*?</script>)", re.IGNORECASE),
    re.compile(r"(javascript:\s*[\w\.\(\)]+)", re.IGNORECASE),
    re.compile(r"(onerror\s*=|onload\s*=|alert\(|prompt\()", re.IGNORECASE)
]

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great circle distance between two points on the earth in kilometers."""
    R = 6371.0 # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

class RuleEngine:
    def __init__(self, session_factory):
        self.session_factory = session_factory

    def evaluate(self, log_dict: Dict[str, Any], threat_intel, session=None) -> List[Dict[str, Any]]:
        """
        Evaluate a single incoming log entry against all active SIEM detection rules.
        Returns a list of triggered security alerts.
        """
        alerts = []

        # 1. Threat Intel Correlation
        ip = log_dict.get("source_ip")
        ti_ip_match = threat_intel.check_ip(ip) if threat_intel else None
        if ti_ip_match:
            alerts.append({
                "rule_id": "RULE-TI-001",
                "rule_name": f"Known Malicious IP Activity ({ti_ip_match['category']})",
                "mitre_technique_id": "T1071.001",
                "mitre_tactic": "Command and Control",
                "severity": "CRITICAL" if "C2" in ti_ip_match['category'] or "Tor" in ti_ip_match['category'] else "HIGH",
                "description": f"Log activity observed from known malicious indicator {ip} classified as '{ti_ip_match['category']}'. Threat actor: {ti_ip_match['threat_actor']}.",
                "evidence": {
                    "matched_ip": ip,
                    "threat_category": ti_ip_match['category'],
                    "confidence": ti_ip_match['confidence'],
                    "details": ti_ip_match['description']
                }
            })

        # 2. AWS CloudTrail Tampering - StopLogging or DeleteTrail
        action = str(log_dict.get("action", ""))
        cloud = str(log_dict.get("cloud_provider", ""))
        payload = str(log_dict.get("payload_snippet", "")) + " " + str(log_dict.get("request_uri", ""))

        if cloud == "AWS" and action in ("StopLogging", "DeleteTrail", "UpdateTrail"):
            alerts.append({
                "rule_id": "RULE-AWS-001",
                "rule_name": "CloudTrail Audit Logging Modification",
                "mitre_technique_id": "T1562.001",
                "mitre_tactic": "Defense Evasion",
                "severity": "CRITICAL",
                "description": f"Critical security defense evasion: AWS CloudTrail operation '{action}' executed by {log_dict.get('user_identity')} from IP {ip}.",
                "evidence": {"action": action, "user": log_dict.get("user_identity"), "ip": ip}
            })

        # 3. AWS IAM Privilege Escalation
        if cloud == "AWS" and action in ("CreateAccessKey", "AttachUserPolicy", "PutUserPolicy", "CreateLoginProfile"):
            if "AdministratorAccess" in payload or "arn:aws:iam::aws:policy/AdministratorAccess" in payload or action == "CreateAccessKey":
                alerts.append({
                    "rule_id": "RULE-AWS-002",
                    "rule_name": "Suspicious IAM Policy Privilege Escalation",
                    "mitre_technique_id": "T1098",
                    "mitre_tactic": "Persistence",
                    "severity": "HIGH",
                    "description": f"IAM Administrative Privilege modification detected: '{action}' executed by {log_dict.get('user_identity')}.",
                    "evidence": {"action": action, "payload": payload, "user": log_dict.get("user_identity")}
                })

        # 4. S3 Bucket Public Exposure
        if (cloud == "AWS" or "s3" in action.lower()) and any(k in action for k in ("PutBucketAcl", "PutBucketPolicy", "PublicAccessBlock")):
            if "AllUsers" in payload or "public-read" in payload or "False" in payload:
                alerts.append({
                    "rule_id": "RULE-AWS-003",
                    "rule_name": "Cloud Storage Bucket Made Public",
                    "mitre_technique_id": "T1530",
                    "mitre_tactic": "Collection",
                    "severity": "HIGH",
                    "description": f"Cloud storage bucket ACL altered to allow unauthorized public exposure by {log_dict.get('user_identity')}.",
                    "evidence": {"action": action, "payload": payload}
                })

        # 5. Web Exploit - SQL Injection
        for pattern in SQLI_PATTERNS:
            if pattern.search(payload):
                alerts.append({
                    "rule_id": "RULE-WEB-001",
                    "rule_name": "SQL Injection Exploit Pattern Detected",
                    "mitre_technique_id": "T1190",
                    "mitre_tactic": "Initial Access",
                    "severity": "CRITICAL",
                    "description": f"Web Application Firewall detected SQL injection payload in request to {log_dict.get('request_uri')}.",
                    "evidence": {"matched_pattern": pattern.pattern, "payload_sample": payload[:120]}
                })
                break

        # 6. Web Exploit - Cross-Site Scripting (XSS)
        for pattern in XSS_PATTERNS:
            if pattern.search(payload):
                alerts.append({
                    "rule_id": "RULE-WEB-002",
                    "rule_name": "Cross-Site Scripting (XSS) Attack Attempt",
                    "mitre_technique_id": "T1190",
                    "mitre_tactic": "Initial Access",
                    "severity": "MEDIUM",
                    "description": f"Malicious XSS script injection tags detected in web request payload.",
                    "evidence": {"payload_sample": payload[:120]}
                })
                break

        # 7. Cryptomining & C2 Traffic
        if any(term in payload.lower() for term in ("stratum+tcp://", "xmr.pool", "monero", "minergate", "nicehash")):
            alerts.append({
                "rule_id": "RULE-CRYPTO-001",
                "rule_name": "Cloud Resource Hijacking / Cryptomining Traffic",
                "mitre_technique_id": "T1496",
                "mitre_tactic": "Impact",
                "severity": "CRITICAL",
                "description": "Network traffic or container process command matching known cryptocurrency mining protocols.",
                "evidence": {"signature": "Mining pool address detected", "payload": payload[:120]}
            })

        # 8. High-Frequency Brute Force Detection
        status = str(log_dict.get("status", "")).upper()
        if status in ("FAILURE", "FAILED", "401", "403") and ip:
            brute_alert = self._check_brute_force(ip, log_dict, session=session)
            if brute_alert:
                alerts.append(brute_alert)

        # 9. Impossible Travel Anomaly Detection
        if log_dict.get("user_identity") and log_dict.get("source_lat") and log_dict.get("source_lon"):
            travel_alert = self._check_impossible_travel(log_dict, session=session)
            if travel_alert:
                alerts.append(travel_alert)

        return alerts

    def _check_brute_force(self, ip: str, current_log: Dict[str, Any], session=None) -> Optional[Dict[str, Any]]:
        """Check if source IP has exceeded threshold failed login attempts within window."""
        own_session = False
        if session is None:
            session = self.session_factory()
            own_session = True
        try:
            from core.models import LogEntry
            cutoff = datetime.now(timezone.utc) - timedelta(seconds=BRUTE_FORCE_WINDOW_SECONDS)
            failed_count = session.query(LogEntry).filter(
                LogEntry.source_ip == ip,
                LogEntry.status.in_(["FAILURE", "FAILED", "401", "403"]),
                LogEntry.timestamp >= cutoff
            ).count()

            # Include the current event
            if failed_count + 1 >= BRUTE_FORCE_FAILURE_LIMIT:
                return {
                    "rule_id": "RULE-AUTH-001",
                    "rule_name": "High-Frequency Authentication Brute Force",
                    "mitre_technique_id": "T1110",
                    "mitre_tactic": "Credential Access",
                    "severity": "HIGH",
                    "description": f"Detected {failed_count + 1} failed authentication attempts from IP {ip} within {BRUTE_FORCE_WINDOW_SECONDS} seconds.",
                    "evidence": {
                        "ip": ip,
                        "failed_attempts": failed_count + 1,
                        "window_seconds": BRUTE_FORCE_WINDOW_SECONDS,
                        "target_user": current_log.get("user_identity", "unknown")
                    }
                }
        finally:
            if own_session:
                session.close()
        return None

    def _check_impossible_travel(self, current_log: Dict[str, Any], session=None) -> Optional[Dict[str, Any]]:
        """Check if the same user logged in from two distant geographic locations too quickly."""
        user = current_log.get("user_identity")
        cur_lat = current_log.get("source_lat")
        cur_lon = current_log.get("source_lon")
        cur_time = current_log.get("timestamp") or datetime.now(timezone.utc)

        own_session = False
        if session is None:
            session = self.session_factory()
            own_session = True
        try:
            from core.models import LogEntry
            # Find the most recent previous login for this user
            prev_log = session.query(LogEntry).filter(
                LogEntry.user_identity == user,
                LogEntry.source_lat.isnot(None),
                LogEntry.source_lon.isnot(None),
                LogEntry.status.in_(["SUCCESS", "200"])
            ).order_by(LogEntry.timestamp.desc()).first()

            if prev_log and prev_log.source_lat and prev_log.source_lon:
                dist_km = haversine_distance(prev_log.source_lat, prev_log.source_lon, cur_lat, cur_lon)
                prev_ts = prev_log.timestamp
                if cur_time.tzinfo and not prev_ts.tzinfo:
                    prev_ts = prev_ts.replace(tzinfo=timezone.utc)
                elif not cur_time.tzinfo and prev_ts.tzinfo:
                    cur_time = cur_time.replace(tzinfo=timezone.utc)
                time_diff_hours = abs((cur_time - prev_ts).total_seconds()) / 3600.0

                if time_diff_hours > 0.001 and dist_km > 200: # at least 200km away
                    speed_kmh = dist_km / time_diff_hours
                    if speed_kmh > IMPOSSIBLE_TRAVEL_KMH_THRESHOLD:
                        return {
                            "rule_id": "RULE-AUTH-002",
                            "rule_name": "Impossible Travel Geolocation Velocity Anomaly",
                            "mitre_technique_id": "T1078",
                            "mitre_tactic": "Defense Evasion",
                            "severity": "HIGH",
                            "description": f"User '{user}' authenticated from {current_log.get('source_city', 'City')}, {current_log.get('source_country', 'Country')} only {int(time_diff_hours * 60)} minutes after logging in from {prev_log.source_city}, {prev_log.source_country} ({int(dist_km)} km away at calculated speed of {int(speed_kmh)} km/h).",
                            "evidence": {
                                "user": user,
                                "previous_location": f"{prev_log.source_city}, {prev_log.source_country}",
                                "current_location": f"{current_log.get('source_city')}, {current_log.get('source_country')}",
                                "distance_km": round(dist_km, 1),
                                "time_elapsed_minutes": round(time_diff_hours * 60, 1),
                                "calculated_speed_kmh": round(speed_kmh, 1)
                            }
                        }
        finally:
            if own_session:
                session.close()
        return None
