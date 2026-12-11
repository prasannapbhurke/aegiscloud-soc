"""
Configuration settings, MITRE ATT&CK definitions, and threshold constants.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "cybersecurity_soc.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# Severity Levels
SEVERITY_CRITICAL = "CRITICAL"
SEVERITY_HIGH = "HIGH"
SEVERITY_MEDIUM = "MEDIUM"
SEVERITY_LOW = "LOW"
SEVERITY_INFO = "INFO"

# Cloud Providers
CLOUD_AWS = "AWS"
CLOUD_AZURE = "Azure"
CLOUD_GCP = "GCP"
CLOUD_LINUX = "Linux Server"
CLOUD_WEB = "Web / API Gateway"
CLOUD_WINDOWS = "Windows Cloud VM"

# MITRE ATT&CK Mapping Reference
MITRE_TACTICS = {
    "TA0001": {"name": "Initial Access", "desc": "Techniques that use various entry vectors to gain a foothold."},
    "TA0002": {"name": "Execution", "desc": "Techniques that result in adversary-controlled code running."},
    "TA0003": {"name": "Persistence", "desc": "Techniques that adversaries use to keep access across restarts."},
    "TA0004": {"name": "Privilege Escalation", "desc": "Techniques that adversaries use to gain higher-level permissions."},
    "TA0005": {"name": "Defense Evasion", "desc": "Techniques that adversaries use to avoid detection throughout their compromise."},
    "TA0006": {"name": "Credential Access", "desc": "Techniques for stealing credentials like account names and passwords."},
    "TA0007": {"name": "Discovery", "desc": "Techniques an adversary may use to gain knowledge about the system and internal network."},
    "TA0008": {"name": "Lateral Movement", "desc": "Techniques an adversary uses to enter and control remote systems."},
    "TA0009": {"name": "Collection", "desc": "Techniques adversaries use to gather information of interest."},
    "TA0010": {"name": "Exfiltration", "desc": "Techniques that adversaries use to steal data from your network."},
    "TA0011": {"name": "Command and Control", "desc": "Techniques that adversaries use to communicate with systems under their control."},
    "TA0040": {"name": "Impact", "desc": "Techniques used by adversaries to disrupt availability or compromise integrity."}
}

MITRE_TECHNIQUES = {
    "T1110": {"name": "Brute Force", "tactic": "Credential Access", "id": "TA0006"},
    "T1078": {"name": "Valid Accounts (Impossible Travel)", "tactic": "Defense Evasion", "id": "TA0005"},
    "T1190": {"name": "Exploit Public-Facing Application (SQLi/XSS)", "tactic": "Initial Access", "id": "TA0001"},
    "T1098": {"name": "Account Manipulation (Cloud IAM)", "tactic": "Persistence", "id": "TA0003"},
    "T1562.001": {"name": "Impair Defenses: Disable Cloud Logging", "tactic": "Defense Evasion", "id": "TA0005"},
    "T1530": {"name": "Data from Cloud Storage Object (S3 Bucket Leak)", "tactic": "Collection", "id": "TA0009"},
    "T1496": {"name": "Resource Hijacking (Cryptomining)", "tactic": "Impact", "id": "TA0040"},
    "T1071.001": {"name": "Application Layer Protocol: C2 Beaconing", "tactic": "Command and Control", "id": "TA0011"},
    "T1046": {"name": "Network Service Discovery (Port Scan)", "tactic": "Discovery", "id": "TA0007"},
    "T1059": {"name": "Command and Scripting Interpreter", "tactic": "Execution", "id": "TA0002"}
}

# Detection Thresholds
BRUTE_FORCE_WINDOW_SECONDS = 180
BRUTE_FORCE_FAILURE_LIMIT = 4
IMPOSSIBLE_TRAVEL_KMH_THRESHOLD = 900.0  # Faster than standard passenger aircraft
ANOMALY_CONTAMINATION_RATE = 0.05
