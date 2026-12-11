# 🛡️ AegisCloud SOC — Cloud-Based Cybersecurity Log Monitoring & Threat Detection System

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![MITRE ATT&CK](https://img.shields.io/badge/MITRE%20ATT%26CK-v14%20Aligned-orange.svg)](https://attack.mitre.org/)
[![Framework](https://img.shields.io/badge/Framework-Streamlit%20SIEM-red.svg)](https://streamlit.io/)

A complete, production-grade **Cloud Security Information and Event Management (SIEM)** and **Security Orchestration, Automation, and Response (SOAR)** platform. 

AegisCloud ingests multi-cloud telemetry (AWS, Azure, GCP, Linux, Web Gateways), correlates threats against global threat intelligence feeds, evaluates events using MITRE ATT&CK detection rules, applies unsupervised machine learning (`IsolationForest`) for zero-day anomaly detection, and executes automated containment playbooks.

---

## ⚡ Quick Start (1-Click Run)

### Method 1: Windows Batch File (Recommended)
Simply double-click:
```bat
run.bat
```
This batch file will:
1. Verify Python availability.
2. Initialize the SQLite database and seed threat feeds.
3. Automatically launch your default web browser to `http://localhost:8501`.
4. Run the Streamlit SOC engine.

### Method 2: Manual Command Line
```powershell
# 1. Generate the comprehensive PDF guide (if not already built)
python generate_pdf.py

# 2. Launch the Streamlit SOC Dashboard
python -m streamlit run app.py
```

---

## 🌟 Key Capabilities

### 1. Multi-Cloud & Hybrid Log Ingestion
- **AWS CloudTrail & VPC Flow Logs**: IAM modifications, S3 bucket permission changes, EC2 API calls, outbound network connections.
- **Microsoft Azure Activity Logs**: Virtual machine lifecycle, administrative role assignments.
- **Google Cloud Platform (GCP) Audit Logs**: BigQuery jobs, IAM policy updates, service accounts.
- **Linux Server Auth & Syslog**: SSH logins, failed password bursts, sudo privilege escalation.
- **Web Application Firewall (WAF) & NGINX**: SQL Injection (`UNION SELECT`), Cross-Site Scripting (XSS), suspicious user-agents.

### 2. Hybrid Threat Detection Engine
- **Signature & Rule-Based Detection**: Maps directly to the **MITRE ATT&CK Framework** with zero-latency regex and temporal sliding-window evaluators.
- **Machine Learning Behavioral Anomaly Detection**: Unsupervised `IsolationForest` analyzes 8 behavioral dimensions (hour of day, status code, payload length, failure flags, administrative roles, geographic origins) to detect zero-day and outlier attacks.
- **Threat Intelligence Correlation**: Embedded database of known malicious Tor Exit Nodes, Cobalt Strike C2 beacons, Mirai scanner botnets, and offensive scanning tools (`sqlmap`).

### 3. MITRE ATT&CK Framework Coverage
| Rule ID | Threat Detected | MITRE Technique | MITRE Tactic | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| `RULE-AWS-001` | CloudTrail Logging Disabled | **T1562.001** | Defense Evasion | **CRITICAL** |
| `RULE-AWS-002` | Suspicious IAM Privilege Escalation | **T1098** | Persistence | **HIGH** |
| `RULE-AWS-003` | Cloud Storage S3 Made Public | **T1530** | Collection | **HIGH** |
| `RULE-AUTH-001` | High-Frequency SSH Brute Force | **T1110** | Credential Access | **HIGH** |
| `RULE-AUTH-002` | Impossible Travel Velocity Anomaly | **T1078** | Defense Evasion | **HIGH** |
| `RULE-WEB-001` | SQL Injection Exploit (`UNION SELECT`) | **T1190** | Initial Access | **CRITICAL** |
| `RULE-WEB-002` | Cross-Site Scripting (XSS) Tag Injection | **T1190** | Initial Access | **MEDIUM** |
| `RULE-TI-001` | Tor Exit Node / C2 Server Communication | **T1071.001** | Command & Control | **CRITICAL** |
| `RULE-CRYPTO-001` | Cloud Cryptomining Hijack (Stratum TCP) | **T1496** | Impact | **CRITICAL** |
| `RULE-ML-001` | Statistical Outlier Behavioral Anomaly | **T1059** | Execution | **MEDIUM** |

### 4. Automated Incident Response (SOAR)
- **Instant Firewall Quarantine**: Automatically adds malicious source IPs to the cloud blocklist upon detecting Critical SQLi or C2 traffic.
- **IAM Credential Revocation**: Instantly invalidates session tokens and access keys when administrative tampering is detected.
- **Analyst Triage**: 1-click manual remediation, IP unblocking, mitigation tracking, and false-positive filtering.
- **Audit Logging**: Immutable action history recording every containment action for SOC2 and ISO-27001 regulatory compliance.

### 5. Interactive Attack Simulator
Launch real-world cyber adversary attacks directly from the UI to observe live detection:
- 🚀 **AWS CloudTrail Tampering** (`StopLogging`)
- 🚀 **SSH Brute-Force Password Storm** (Rapid failed dictionary logins)
- 🚀 **Web SQL Injection Attack** (`' UNION SELECT password FROM admin--`)
- 🚀 **Cross-Site Scripting (XSS)** (`<script>fetch(...)</script>`)
- 🚀 **AWS IAM Privilege Escalation** (`AdministratorAccess` attachment)
- 🚀 **Impossible Travel Anomaly** (Sequential logins from New York and Tokyo within 5 minutes)
- 🚀 **Monero Cryptomining Malware** (`stratum+tcp://xmr.pool-hash.org:3333`)
- 🟢 **Benign Telemetry Generator** (Normal AWS, Azure, GCP, and Linux background events)

---

## 📁 Project Structure

```
c:\Users\PRASANNA\Desktop\sage\
├── core/
│   ├── __init__.py           # Package initializer
│   ├── config.py             # MITRE ATT&CK reference, thresholds, settings
│   ├── models.py             # SQLAlchemy models (Logs, Alerts, BlockedEntities, ThreatIntel)
│   ├── database.py           # Database connection, seed data, session factory
│   ├── rules.py              # Rule-based signature engine with MITRE mapping
│   ├── ml_detector.py        # Isolation Forest machine learning anomaly detector
│   ├── threat_intel.py       # Global threat reputation lookup engine
│   ├── engine.py             # Unified SOC processing and ingestion engine
│   ├── simulator.py          # Real-world cloud telemetry & attack simulator
│   └── soar.py               # Security Orchestration, Automation & Response playbooks
├── app.py                    # Streamlit SOC / SIEM Dashboard UI
├── generate_pdf.py           # ReportLab PDF compiler script
├── Cybersecurity_System_Guide.pdf # 9-page comprehensive manual in simple English
├── run.bat                   # 1-click Windows batch launcher
└── README.md                 # Project documentation
```

---

## 📄 Comprehensive PDF Documentation

A complete 9-page technical guide written in simple English is included as **`Cybersecurity_System_Guide.pdf`**.
It covers:
- What Cloud Log Monitoring & SIEM is and why it matters
- Technical breakdown of the 5-layer ingestion and detection pipeline
- How Rule Engines, Machine Learning, and Threat Intel work together
- The MITRE ATT&CK Matrix explained in simple terms
- Step-by-step SOC analyst operational workflow
- Plain English glossary of essential cybersecurity concepts (SIEM, SOAR, SQLi, C2, Isolation Forest, etc.)
- 5 Golden Best Practices for hardening production cloud environments

To regenerate the PDF at any time:
```powershell
python generate_pdf.py
```

---

## 🔒 Security & Privacy Notice
All telemetry and simulation data are processed locally within your environment using an embedded SQLite database (`data/cybersecurity_soc.db`). No confidential credentials or production data are transmitted externally.
