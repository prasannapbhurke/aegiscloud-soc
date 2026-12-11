<div align="center">

# 🛡️ AegisCloud SOC

**Cloud-Based Cybersecurity Log Monitoring & Threat Detection System (SIEM + SOAR)**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-SIEM%20UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-SQLite-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-IsolationForest-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![MITRE ATT&CK](https://img.shields.io/badge/MITRE%20ATT%26CK-Aligned-EE0000?style=for-the-badge)
![License](https://img.shields.io/badge/License-Not%20Specified-lightgrey?style=for-the-badge)

[Overview](#project-overview) • [Features](#key-features) • [Screenshots](#screenshots-and-demo) • [Architecture](#system-architecture) • [Installation](#installation-and-setup) • [Usage](#usage-guide)

</div>

---

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [Screenshots and Demo](#screenshots-and-demo)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [How It Works](#how-it-works)
- [Installation and Setup](#installation-and-setup)
- [Usage Guide](#usage-guide)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Future Improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)
- [Author](#author)

---

## Project Overview

**AegisCloud SOC** is a local **Security Information and Event Management (SIEM)** and **Security Orchestration, Automation, and Response (SOAR)** platform built in Python with a Streamlit dashboard.

- **What problem it solves**: Multi-cloud and hybrid environments generate disparate logs across AWS, Azure, GCP, Linux hosts, and web gateways. AegisCloud unifies log ingestion, correlates events against threat intelligence and MITRE ATT&CK rules, scores behavioral anomalies with unsupervised machine learning (`IsolationForest`), and executes automated containment playbooks.
- **Who it is for**: Cybersecurity students, SOC analysts, cloud security engineers, and educators demonstrating end-to-end SIEM/SOAR detection and response workflows locally without external cloud dependencies.

---

## Key Features

### Multi-Cloud & Hybrid Telemetry Ingestion
- Supports simulated and structured telemetry across **AWS**, **Azure**, **GCP**, **Linux Server**, **Web / API Gateway**, and **Windows Cloud VM**.
- Normalizes timestamps, source IPs, geolocation coordinates, user identities, HTTP/API actions, status codes, and raw payloads into an embedded SQLite database (`data/cybersecurity_soc.db`).

### Hybrid Threat Detection Engine
- **MITRE ATT&CK Rule Engine (`core/rules.py`)**: Evaluates incoming events using regex signatures and temporal sliding windows across 10 mapped techniques:

| Rule ID | Threat Detected | MITRE Technique | MITRE Tactic | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| `RULE-AWS-001` | CloudTrail Logging Disabled | `T1562.001` | Defense Evasion | `CRITICAL` |
| `RULE-AWS-002` | Suspicious IAM Privilege Escalation | `T1098` | Persistence | `HIGH` |
| `RULE-AWS-003` | Cloud Storage S3 Made Public | `T1530` | Collection | `HIGH` |
| `RULE-AUTH-001` | High-Frequency SSH Brute Force | `T1110` | Credential Access | `HIGH` |
| `RULE-AUTH-002` | Impossible Travel Velocity Anomaly | `T1078` | Defense Evasion | `HIGH` |
| `RULE-WEB-001` | SQL Injection Exploit (`UNION SELECT`) | `T1190` | Initial Access | `CRITICAL` |
| `RULE-WEB-002` | Cross-Site Scripting (XSS) Tag Injection | `T1190` | Initial Access | `MEDIUM` |
| `RULE-TI-001` | Tor Exit Node / C2 Server Communication | `T1071.001` | Command & Control | `CRITICAL` |
| `RULE-CRYPTO-001` | Cloud Cryptomining Hijack (Stratum TCP) | `T1496` | Impact | `CRITICAL` |
| `RULE-ML-001` | Statistical Outlier Behavioral Anomaly | `T1059` | Execution | `MEDIUM` |

- **Machine Learning Anomaly Detector (`core/ml_detector.py`)**: Uses `scikit-learn` `IsolationForest` to score behavioral outliers; events with `is_anomaly` and `anomaly_score >= 0.85` that are not caught by static rules trigger `RULE-ML-001`.
- **Threat Intelligence Correlation (`core/threat_intel.py`)**: Checks source IPs and indicators against seeded malicious indicators stored in the `ThreatIntelItem` table.

### Automated Incident Response (SOAR)
- **Auto-Playbooks (`core/soar.py`)**: Automatically quarantines malicious source IPs or revokes/flags compromised user identities in `BlockedEntity` when critical/high-risk rules fire.
- **Analyst Triage & Audit Trail**: Interactive triage buttons in the UI (`Block IP`, `Revoke IAM`, `Mitigate`, `False Positive`, `Unblock`) with every action recorded in `AuditAction`.

### Interactive Attack Simulator & Documentation Generators
- **Built-in Simulator (`core/simulator.py`)**: Launch CloudTrail tampering, IAM privilege escalation, impossible travel, cryptomining traffic, SSH brute-force waves, SQL injection, XSS payloads, or benign background logs directly from the UI.
- **PDF & DOCX Generators**: Includes `generate_pdf.py` (builds `Cybersecurity_System_Guide.pdf`) and `generate_soc_project_report.py` (builds `Cloud_Cybersecurity_Monitoring_Project_Report.pdf` and `.docx`).

---

## Screenshots and Demo

| Preview | Description |
| :--- | :--- |
| ![AegisCloud SOC Dashboard](screenshot_dashboard.png) | **AegisCloud SOC Dashboard** — Top-level KPI metrics, dark SOC theme, and multi-tab navigation. |
| ![Incident Feed](screenshot_incident_feed.png) | **Live Threats & Incident Feed** — Real-time MITRE ATT&CK alert cards with severity badges and SOAR triage actions. |
| ![System Architecture Diagram](architecture_diagram.png) | **System Architecture Diagram** — End-to-end telemetry ingestion, detection, ML scoring, and SOAR response flow. |

---

## Technology Stack

| Category | Technologies Used |
| :--- | :--- |
| **Language** | Python 3.10+ |
| **Frontend / UI** | Streamlit, Plotly (`plotly.express`, `plotly.graph_objects`), Pandas |
| **Backend / Detection** | `SOCEngine`, `RuleEngine`, `ThreatIntelEngine`, `SOAREngine`, `CloudSimulator` |
| **Machine Learning** | `scikit-learn` (`IsolationForest`), NumPy |
| **Database & ORM** | SQLite (`data/cybersecurity_soc.db`), SQLAlchemy |
| **Reporting / Docs** | ReportLab (`generate_pdf.py`, `generate_soc_project_report.py`), `python-docx` |
| **Testing** | No automated test suite is currently included in the repository |
| **Infrastructure** | Local Windows batch launcher (`run.bat`) |

---

## System Architecture

```mermaid
flowchart LR
    SIM["CloudSimulator / Log Sources"] --> ENG["SOCEngine (core/engine.py)"]
    ENG --> ML["MLAnomalyDetector (IsolationForest)"]
    ENG --> RE["RuleEngine (MITRE ATT&CK Rules)"]
    RE --> TI["ThreatIntelEngine (IOC Lookup)"]
    ENG --> DB[("SQLite DB\ndata/cybersecurity_soc.db")]
    RE --> SOAR["SOAREngine (Auto-Playbooks & Audit)"]
    ML --> SOAR
    SOAR --> DB
    DB --> UI["Streamlit SOC Dashboard (app.py)"]
```

**Component Communication**: `app.py` initializes the singleton `SOCEngine`, which creates the SQLite schema and seeds threat intelligence on startup. Each ingested log event is scored by `MLAnomalyDetector`, persisted as a `LogEntry`, and evaluated by `RuleEngine` alongside `ThreatIntelEngine`. Triggered alerts are optionally passed to `SOAREngine` for automated containment (`BlockedEntity` and `AuditAction`) before committing to SQLite, and `app.py` queries those tables to render live metrics, charts, and triage controls.

---

## How It Works

1. **Initialization**: `SOCEngine._initialize()` calls `init_db()` to create SQLite tables (`LogEntry`, `SecurityAlert`, `BlockedEntity`, `ThreatIntelItem`, `AuditAction`) and seeds initial threat intelligence indicators.
2. **Log Ingestion**: `SOCEngine.process_log(log_data, auto_respond=True)` normalizes the event timestamp and metadata.
3. **ML Behavioral Scoring**: `MLAnomalyDetector.score_event()` evaluates the event with `IsolationForest` and returns `(is_anomaly, anomaly_score)`.
4. **Rule & Threat-Intel Evaluation**: `RuleEngine.evaluate()` checks regex patterns, sliding-window thresholds (e.g., brute-force and impossible travel), and `ThreatIntelEngine` IOC matches. If no rule triggers but `is_anomaly` is `True` and `anomaly_score >= 0.85`, `RULE-ML-001` is raised.
5. **SOAR Execution & Persistence**: When `auto_respond=True`, `SOAREngine.execute_auto_playbook()` applies containment actions and logs them to `AuditAction`. All logs and `SecurityAlert` records are committed to `data/cybersecurity_soc.db`.
6. **Visualization & Triage**: The Streamlit UI displays live KPIs, analytics charts, raw logs, simulator triggers, and 1-click analyst remediation buttons.

---

## Installation and Setup

### Prerequisites
- **Python 3.10+** added to your system `PATH`
- **Git** (to clone the repository)
- Python packages used by the codebase: `streamlit`, `pandas`, `plotly`, `sqlalchemy`, `scikit-learn`, `numpy`, `reportlab`, `python-docx`

### Clone and Install

```powershell
git clone https://github.com/prasannapbhurke/aegiscloud-soc.git
cd aegiscloud-soc

# Create and activate a virtual environment (recommended)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install required dependencies
pip install streamlit pandas plotly sqlalchemy scikit-learn numpy reportlab python-docx
```

### Environment Variables
No `.env` file or external API keys are required; all configuration constants live in `core/config.py` and data is stored locally in `data/cybersecurity_soc.db`.

### Run Locally

**Option 1 — Windows 1-Click Launcher:**
```bat
run.bat
```
`run.bat` verifies Python, initializes `SOCEngine()`, generates `Cybersecurity_System_Guide.pdf` if missing, opens `http://localhost:8501`, and starts Streamlit.

**Option 2 — Manual Command Line:**
```powershell
# Optional: regenerate the PDF user guide
python generate_pdf.py

# Launch the Streamlit SOC Dashboard
python -m streamlit run app.py --server.port=8501
```

*(No Docker configuration or automated test suite is present in this repository.)*

---

## Usage Guide

Once the dashboard opens at `http://localhost:8501`, use the six navigation tabs in `app.py`:

1. **🚨 Live Threats & Alerts**: Filter alerts by severity, status (`NEW`, `INVESTIGATING`, `MITIGATED`, `FALSE_POSITIVE`), or cloud environment, and perform 1-click triage (`Block IP`, `Revoke IAM`, `Mitigate`, `False Positive`).
2. **🌍 Attack Map & Analytics**: Inspect geographic attack distribution, severity breakdowns, and MITRE ATT&CK analytics rendered with Plotly.
3. **📜 Multi-Cloud Logs**: Browse raw ingested `LogEntry` telemetry and ML anomaly scores across cloud providers.
4. **⚡ Cloud Attack Simulator**: Trigger simulated attacks (CloudTrail tampering, IAM privilege escalation, impossible travel, cryptomining traffic, SSH brute force, SQL injection, XSS) or generate 10 benign cloud logs to observe live detection.
5. **🛡️ SOAR Response Center**: View and unblock quarantined IPs/identities in `BlockedEntity` and inspect the `AuditAction` history.
6. **📘 System Architecture**: Review the embedded system architecture reference directly inside the dashboard.

---

## Project Structure

```text
aegiscloud-soc/
├── core/
│   ├── __init__.py                   # Package version metadata
│   ├── config.py                     # DB paths, cloud constants, MITRE ATT&CK maps, thresholds
│   ├── database.py                   # SQLAlchemy engine, scoped session, init_db & seed logic
│   ├── engine.py                     # SOCEngine orchestrating ingestion, ML, rules, and SOAR
│   ├── ml_detector.py                # IsolationForest behavioral anomaly detector
│   ├── models.py                     # ORM models (LogEntry, SecurityAlert, BlockedEntity, ThreatIntelItem, AuditAction)
│   ├── rules.py                      # MITRE ATT&CK signature & sliding-window rule engine
│   ├── simulator.py                  # CloudSimulator for attack & benign telemetry
│   ├── soar.py                       # SOAREngine automated playbooks & audit logging
│   └── threat_intel.py               # ThreatIntelEngine indicator lookup
├── data/
│   └── cybersecurity_soc.db          # Embedded SQLite database
├── app.py                            # Streamlit SOC / SIEM dashboard UI
├── run.bat                           # Windows 1-click launcher
├── generate_pdf.py                   # ReportLab script to build Cybersecurity_System_Guide.pdf
├── generate_soc_project_report.py    # Script to build PDF & DOCX academic project reports
├── Cybersecurity_System_Guide.pdf    # Generated 9-page system guide
├── Cloud_Cybersecurity_Monitoring_Project_Report.pdf   # Generated project report (PDF)
├── Cloud_Cybersecurity_Monitoring_Project_Report.docx  # Generated project report (DOCX)
├── architecture_diagram.png          # Architecture diagram used in documentation/reports
├── screenshot_dashboard.png          # Dashboard screenshot used in documentation/reports
├── screenshot_incident_feed.png      # Incident feed screenshot used in documentation/reports
├── college_logo.jpg                  # Logo asset used by generate_soc_project_report.py
├── .gitignore                        # Git ignore rules
└── README.md                         # Project documentation
```

---

## Configuration

All tunable detection parameters and database paths are defined in `core/config.py`:

| Constant | Default Value | Purpose |
| :--- | :--- | :--- |
| `DB_PATH` | `data/cybersecurity_soc.db` | Path to the embedded SQLite database |
| `DATABASE_URL` | `sqlite:///.../cybersecurity_soc.db` | SQLAlchemy connection string |
| `BRUTE_FORCE_WINDOW_SECONDS` | `180` | Sliding time window (seconds) for SSH brute-force detection |
| `BRUTE_FORCE_FAILURE_LIMIT` | `4` | Failed login threshold within the window to trigger `RULE-AUTH-001` |
| `IMPOSSIBLE_TRAVEL_KMH_THRESHOLD` | `900.0` | Minimum calculated travel speed (km/h) to trigger `RULE-AUTH-002` |
| `ANOMALY_CONTAMINATION_RATE` | `0.05` | Expected outlier proportion used by `IsolationForest` |

---

## Future Improvements

- Add a `requirements.txt` / `pyproject.toml` for single-command dependency installation.
- Add automated unit and integration tests (e.g., `pytest`) covering `RuleEngine`, `MLAnomalyDetector`, and `SOAREngine`.
- Support live ingestion connectors (AWS CloudTrail S3 polling, syslog/webhook listeners) alongside the built-in simulator.
- Add a `LICENSE` file to explicitly define open-source usage terms.

---

## Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature-name`.
3. Commit your changes: `git commit -m "Add your feature description"`.
4. Push to your branch: `git push origin feature/your-feature-name`.
5. Open a Pull Request describing your changes.

---

## License

No `LICENSE` file is currently included in this repository. All rights remain with the author until a license is added.

---

## Author

**Prasanna Bhurke**
- GitHub: [@prasannapbhurke](https://github.com/prasannapbhurke)
- Email: prasannapbhurke@gmail.com
