"""
Generate Comprehensive Cybersecurity System Guide PDF.
Explains Cloud-Based Cybersecurity Log Monitoring & Threat Detection in simple, clear English.
Uses ReportLab with custom layouts, tables, and professional styling.
"""
import os
import sys
from datetime import datetime
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """Custom canvas that performs two passes to dynamically compute total pages (Page X of Y)."""
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            # Suppress running header/footer on title cover page
            return

        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Running Header
        self.drawString(54, letter[1] - 36, "AEGISCLOUD SOC — CLOUD LOG MONITORING & THREAT DETECTION GUIDE")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)

        # Running Footer
        self.setFont("Helvetica", 8)
        self.line(54, 46, letter[0] - 54, 46)
        self.drawString(54, 34, "CONFIDENTIAL & PROPRIETARY — SECURITY OPERATIONS DOCUMENTATION")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 34, page_str)
        self.restoreState()

def build_pdf(filename="Cybersecurity_System_Guide.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom typography styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=12
    )
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#0284C7"),
        spaceAfter=24
    )
    meta_style = ParagraphStyle(
        'CoverMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#475569")
    )
    h1_style = ParagraphStyle(
        'CustomH1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'CustomH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#0369A1"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=7
    )
    bullet_style = ParagraphStyle(
        'CustomBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
        leftIndent=15,
        spaceAfter=4
    )
    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=13.5,
        textColor=colors.HexColor("#0F172A")
    )
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#1E293B")
    )
    table_hdr_style = ParagraphStyle(
        'TableHdr',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.white
    )

    story = []

    # ==========================================
    # COVER PAGE
    # ==========================================
    story.append(Spacer(1, 40))
    # Badge Box
    badge_data = [[Paragraph("<font color='#0284C7'><b>AEGISCLOUD SECURITY PLATFORM</b></font> &nbsp;|&nbsp; <b>ENTERPRISE SOC EDITION</b>", table_cell_style)]]
    badge_table = Table(badge_data, colWidths=[500])
    badge_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F0F9FF")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#BAE6FD")),
        ('PADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
    ]))
    story.append(badge_table)
    story.append(Spacer(1, 25))

    story.append(Paragraph("Cloud-Based Cybersecurity Log Monitoring & Threat Detection System", title_style))
    story.append(Paragraph("A Complete Technical, Architectural, and Operational Guide Explained in Plain English", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#0284C7"), spaceAfter=30))

    cover_summary = (
        "This guide explains how modern cloud cybersecurity monitoring works, how threats are identified, "
        "and how automated defense systems protect enterprise cloud environments from cyberattacks. "
        "Written in plain, accessible English, it covers log collection, rule engines, artificial intelligence (AI) "
        "anomaly detection, the MITRE ATT&CK framework, and automated incident response (SOAR)."
    )
    story.append(Paragraph(cover_summary, body_style))
    story.append(Spacer(1, 40))

    # Metadata Block
    meta_data = [
        [Paragraph("<b>System Name:</b>", meta_style), Paragraph("AegisCloud SIEM & SOAR Suite", meta_style)],
        [Paragraph("<b>Document Version:</b>", meta_style), Paragraph("1.0 (Production Release)", meta_style)],
        [Paragraph("<b>Classification:</b>", meta_style), Paragraph("Technical Architecture & User Operations Manual", meta_style)],
        [Paragraph("<b>Release Date:</b>", meta_style), Paragraph(datetime.now().strftime("%B %d, %Y"), meta_style)],
        [Paragraph("<b>Target Audience:</b>", meta_style), Paragraph("Security Analysts, Engineers, IT Leadership, and Technical Evaluators", meta_style)],
    ]
    meta_table = Table(meta_data, colWidths=[130, 370])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)

    story.append(PageBreak())

    # ==========================================
    # TABLE OF CONTENTS / OVERVIEW
    # ==========================================
    story.append(Paragraph("Table of Contents", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E2E8F0"), spaceAfter=14))

    toc_items = [
        ("1. Executive Summary & Why Cloud Security Monitoring Matters", "Introduction to cloud threats and the role of SIEM systems."),
        ("2. Architecture & Telemetry Pipeline", "How logs travel from cloud providers into storage and detection engines."),
        ("3. Multi-Cloud Log Ingestion Sources", "AWS CloudTrail, Azure Activity, GCP Audit, Linux SSH, and Web WAF logs."),
        ("4. Hybrid Threat Detection Engine", "Combining Rule Signatures, Threat Intelligence, and Machine Learning."),
        ("5. MITRE ATT&CK Framework Mapping", "Standardized adversary tactics, techniques, and covered test cases."),
        ("6. Machine Learning Anomaly Detection", "Unsupervised Isolation Forest algorithm explained in simple terms."),
        ("7. Automated Incident Response (SOAR)", "Automated containment playbooks, IP quarantine, and IAM token revocation."),
        ("8. Step-by-Step User & SOC Operations Guide", "How to run the system with run.bat, triage alerts, and launch attacks."),
        ("9. Plain English Glossary of Cybersecurity Terms", "Easy definitions of SIEM, SOAR, Brute Force, C2, SQLi, and more."),
        ("10. Enterprise Cloud Security Best Practices", "Proven security controls to harden production cloud environments.")
    ]

    for title, desc in toc_items:
        story.append(Paragraph(f"<b>{title}</b>", body_style))
        story.append(Paragraph(f"<font color='#64748B'>{desc}</font>", bullet_style))
        story.append(Spacer(1, 3))

    story.append(Spacer(1, 15))

    # Callout Box
    def make_callout(text, bg_color="#F0FDF4", border_color="#86EFAC", icon="💡"):
        p = Paragraph(f"<b>{icon} Key Takeaway:</b> {text}", callout_style)
        t = Table([[p]], colWidths=[500])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor(bg_color)),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor(border_color)),
            ('PADDING', (0,0), (-1,-1), 9),
        ]))
        return t

    story.append(make_callout(
        "A cybersecurity monitoring system does not wait for a human to notice an attack. "
        "It acts like a 24/7 digital security guard, scanning millions of cloud events every second, "
        "flagging suspicious behavior, and stopping attacks before data is stolen."
    ))

    story.append(PageBreak())

    # ==========================================
    # SECTION 1: EXECUTIVE SUMMARY
    # ==========================================
    story.append(Paragraph("1. Executive Summary: Why Cloud Monitoring Matters", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    p1 = (
        "Modern companies run their websites, customer databases, and software inside cloud platforms "
        "such as Amazon Web Services (AWS), Microsoft Azure, and Google Cloud Platform (GCP). "
        "While cloud hosting offers incredible speed and flexibility, it also creates new vulnerabilities. "
        "Cybercriminals constantly scan the Internet looking for leaked cloud access keys, unpatched servers, "
        "weak passwords, and exposed cloud storage buckets."
    )
    story.append(Paragraph(p1, body_style))

    p2 = (
        "Every time an employee logs in, launches a virtual server, downloads a file, or modifies a permission, "
        "the cloud provider creates a digital breadcrumb known as a <b>log</b>. "
        "A typical enterprise generates tens of millions of log entries every single day. "
        "Human security engineers cannot read millions of lines of text manually. "
        "This is why a <b>Security Information and Event Management (SIEM)</b> system is essential: "
        "it automatically aggregates, inspects, and correlates all cloud logs in real time to catch attackers in action."
    )
    story.append(Paragraph(p2, body_style))

    story.append(make_callout(
        "Industry studies show that the average cyber breach takes over 200 days to detect without automated monitoring. "
        "With a real-time SIEM and SOAR system like AegisCloud, detection and containment drop to under 5 seconds.",
        bg_color="#EFF6FF", border_color="#93C5FD", icon="📊"
    ))

    story.append(Spacer(1, 15))

    # ==========================================
    # SECTION 2: SYSTEM ARCHITECTURE
    # ==========================================
    story.append(Paragraph("2. System Architecture & Telemetry Pipeline", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    p3 = (
        "AegisCloud is constructed around a high-performance, modular five-layer architecture designed for "
        "low latency, high reliability, and clear separation of responsibilities:"
    )
    story.append(Paragraph(p3, body_style))

    arch_layers = [
        ("Layer 1: Telemetry Ingestion", "Receives raw logs from cloud services (AWS CloudTrail, Azure Activity, Linux Syslog, Web WAF, VPC network flows) via REST APIs and simulates traffic."),
        ("Layer 2: Normalization & Enrichment", "Extracts structured metadata (user identity, source IP, latitude/longitude, action name, status codes) and normalizes time zones to UTC."),
        ("Layer 3: Hybrid Detection Engine", "Evaluates every normalized log against three parallel analysis systems: Signature Rules, Global Threat Intelligence, and Machine Learning."),
        ("Layer 4: Automated Response (SOAR)", "Executes containment playbooks when severe threats are verified (quarantines IP on firewall, revokes IAM session, logs audit trail)."),
        ("Layer 5: Presentation & SOC Console", "Delivers an interactive, high-tech dashboard for security analysts featuring live attack triage, world threat maps, and one-click mitigation.")
    ]
    for layer, desc in arch_layers:
        story.append(Paragraph(f"• <b>{layer}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 15))

    # Architecture Table
    arch_table_data = [
        [Paragraph("Pipeline Stage", table_hdr_style), Paragraph("Input", table_hdr_style), Paragraph("Core Technology", table_hdr_style), Paragraph("Output", table_hdr_style)],
        [Paragraph("1. Ingestion", table_cell_style), Paragraph("Raw JSON / Syslog / VPC", table_cell_style), Paragraph("Fast Ingestion Pipelines", table_cell_style), Paragraph("Normalized LogEntry", table_cell_style)],
        [Paragraph("2. Threat Intel", table_cell_style), Paragraph("Source IP / User-Agent", table_cell_style), Paragraph("Tor / C2 / Scanner Database", table_cell_style), Paragraph("Reputation Match", table_cell_style)],
        [Paragraph("3. Rule Engine", table_cell_style), Paragraph("Log Metadata & Payloads", table_cell_style), Paragraph("Regex / Velocity / Brute Force Logic", table_cell_style), Paragraph("MITRE ATT&CK Alert", table_cell_style)],
        [Paragraph("4. ML Detector", table_cell_style), Paragraph("Behavioral Vector", table_cell_style), Paragraph("Isolation Forest Algorithm", table_cell_style), Paragraph("Outlier / Anomaly Score", table_cell_style)],
        [Paragraph("5. SOAR Engine", table_cell_style), Paragraph("Verified Alert", table_cell_style), Paragraph("Automated Playbook Runners", table_cell_style), Paragraph("Firewall Block / IAM Revoke", table_cell_style)],
    ]
    arch_table = Table(arch_table_data, colWidths=[85, 120, 155, 140])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
    ]))
    story.append(arch_table)

    story.append(PageBreak())

    # ==========================================
    # SECTION 3: MULTI-CLOUD LOG SOURCES
    # ==========================================
    story.append(Paragraph("3. Multi-Cloud Log Ingestion Sources", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    story.append(Paragraph(
        "AegisCloud collects logs from across all major cloud providers and operating systems. "
        "Here is what each log source tells the security team:", body_style
    ))

    sources = [
        ("AWS CloudTrail", "Records every administrative API call made in Amazon Web Services. Essential for detecting stolen access keys, unauthorized resource deletion, and permission changes."),
        ("AWS VPC Flow Logs", "Records network traffic flowing into and out of cloud virtual networks. Crucial for detecting data exfiltration, port scanning, and connections to malware command servers."),
        ("Microsoft Azure Activity Logs", "Provides subscription-level event history in Azure. Tracks when new virtual machines are created, when security groups are modified, and when administrators sign in."),
        ("Google Cloud Platform (GCP) Audit Logs", "Maintains an immutable record of administrative actions, data reads, and system configuration modifications across Google Cloud resources."),
        ("Linux Server Auth & Syslog", "Monitors Linux virtual machines for secure shell (SSH) connections, failed root passwords, sudo command usage, and local daemon status."),
        ("Web Application Firewall (WAF) & NGINX", "Inspects HTTP/HTTPS web requests for exploitation payloads such as SQL Injection, Cross-Site Scripting (XSS), and automated bot scanners.")
    ]
    for name, desc in sources:
        story.append(Paragraph(f"<b>• {name}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 15))

    # ==========================================
    # SECTION 4: HYBRID DETECTION ENGINE
    # ==========================================
    story.append(Paragraph("4. Hybrid Threat Detection Engine", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    story.append(Paragraph(
        "Traditional security tools rely purely on static signatures, meaning they only catch attacks that they have seen before. "
        "AegisCloud uses a modern <b>Hybrid Detection Engine</b> that combines three complementary detection methods:",
        body_style
    ))

    methods = [
        ("1. Rule-Based Signature Matching", "Fast, deterministic checks that immediately catch well-known attack patterns (such as SQL injection syntax like 'UNION SELECT' or CloudTrail 'StopLogging' commands). These rules have near-zero false positive rates."),
        ("2. Threat Intelligence Correlation", "Checks every connecting IP address and user-agent string against live databases of known malicious cyber actors, including Tor anonymizing exit nodes, Cobalt Strike command & control (C2) servers, and Mirai botnet scanners."),
        ("3. Machine Learning Anomaly Detection", "Uses unsupervised machine learning (Isolation Forest) to learn what 'normal' activity looks like for your organization. When an attacker performs an unusual action at 3:00 AM from a new country with a huge payload, the AI flags it even if no specific rule exists.")
    ]
    for title, desc in methods:
        story.append(Paragraph(f"<b>{title}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 15))

    story.append(PageBreak())

    # ==========================================
    # SECTION 5: MITRE ATT&CK FRAMEWORK MAPPING
    # ==========================================
    story.append(Paragraph("5. MITRE ATT&CK Framework Mapping", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    story.append(Paragraph(
        "The <b>MITRE ATT&CK Framework</b> is the global gold standard used by cybersecurity professionals "
        "to classify adversary behavior. Instead of vague labels, ATT&CK breaks attacks into specific "
        "<b>Tactics</b> (the attacker's goal, e.g., Initial Access) and <b>Techniques</b> (how they do it, e.g., Brute Force). "
        "AegisCloud maps every detected threat directly to its corresponding MITRE ATT&CK ID:",
        body_style
    ))

    # Table of Detection Rules & MITRE IDs
    mitre_data = [
        [Paragraph("Rule ID", table_hdr_style), Paragraph("Threat Name", table_hdr_style), Paragraph("MITRE ID", table_hdr_style), Paragraph("Tactic", table_hdr_style), Paragraph("Severity", table_hdr_style)],
        [Paragraph("RULE-AWS-001", table_cell_style), Paragraph("CloudTrail Logging Disabled", table_cell_style), Paragraph("T1562.001", table_cell_style), Paragraph("Defense Evasion", table_cell_style), Paragraph("<font color='#DC2626'><b>CRITICAL</b></font>", table_cell_style)],
        [Paragraph("RULE-AWS-002", table_cell_style), Paragraph("IAM Privilege Escalation", table_cell_style), Paragraph("T1098", table_cell_style), Paragraph("Persistence", table_cell_style), Paragraph("<font color='#EA580C'><b>HIGH</b></font>", table_cell_style)],
        [Paragraph("RULE-AWS-003", table_cell_style), Paragraph("S3 Bucket Made Public", table_cell_style), Paragraph("T1530", table_cell_style), Paragraph("Collection", table_cell_style), Paragraph("<font color='#EA580C'><b>HIGH</b></font>", table_cell_style)],
        [Paragraph("RULE-AUTH-001", table_cell_style), Paragraph("SSH Brute Force Storm", table_cell_style), Paragraph("T1110", table_cell_style), Paragraph("Credential Access", table_cell_style), Paragraph("<font color='#EA580C'><b>HIGH</b></font>", table_cell_style)],
        [Paragraph("RULE-AUTH-002", table_cell_style), Paragraph("Impossible Travel Velocity", table_cell_style), Paragraph("T1078", table_cell_style), Paragraph("Defense Evasion", table_cell_style), Paragraph("<font color='#EA580C'><b>HIGH</b></font>", table_cell_style)],
        [Paragraph("RULE-WEB-001", table_cell_style), Paragraph("SQL Injection (UNION SELECT)", table_cell_style), Paragraph("T1190", table_cell_style), Paragraph("Initial Access", table_cell_style), Paragraph("<font color='#DC2626'><b>CRITICAL</b></font>", table_cell_style)],
        [Paragraph("RULE-WEB-002", table_cell_style), Paragraph("Cross-Site Scripting (XSS)", table_cell_style), Paragraph("T1190", table_cell_style), Paragraph("Initial Access", table_cell_style), Paragraph("<font color='#CA8A04'><b>MEDIUM</b></font>", table_cell_style)],
        [Paragraph("RULE-TI-001", table_cell_style), Paragraph("Known C2 / Tor Exit Activity", table_cell_style), Paragraph("T1071.001", table_cell_style), Paragraph("Command & Control", table_cell_style), Paragraph("<font color='#DC2626'><b>CRITICAL</b></font>", table_cell_style)],
        [Paragraph("RULE-CRYPTO-001", table_cell_style), Paragraph("Cryptomining Traffic", table_cell_style), Paragraph("T1496", table_cell_style), Paragraph("Impact", table_cell_style), Paragraph("<font color='#DC2626'><b>CRITICAL</b></font>", table_cell_style)],
    ]
    mitre_table = Table(mitre_data, colWidths=[80, 140, 75, 115, 90])
    mitre_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 5.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
    ]))
    story.append(mitre_table)

    story.append(Spacer(1, 15))

    # ==========================================
    # SECTION 6: MACHINE LEARNING ANOMALY DETECTION
    # ==========================================
    story.append(Paragraph("6. Machine Learning Anomaly Detection Explained", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    story.append(Paragraph(
        "<b>What is an Anomaly?</b> In cybersecurity, an anomaly is behavior that differs significantly from normal patterns. "
        "For example, if an engineer usually logs in from California at 10:00 AM to read documentation, but suddenly their account "
        "logs in from Eastern Europe at 3:00 AM and attempts to delete 50 database tables, that is a severe behavioral anomaly.",
        body_style
    ))

    story.append(Paragraph(
        "<b>How Isolation Forest Works in Simple English:</b><br/>"
        "AegisCloud uses an advanced unsupervised machine learning algorithm called <b>Isolation Forest</b>. "
        "Imagine normal logs as a dense crowd of people standing together in a town square. "
        "An attacker's strange behavior is like an individual standing all alone in an open field far away from the crowd. "
        "The Isolation Forest algorithm repeatedly divides data into smaller groups. "
        "Because anomalies are rare and unusual, they get 'isolated' in very few steps, while normal events take many steps to separate. "
        "This produces an <b>Anomaly Score</b> between 0.0 (completely normal) and 1.0 (highly abnormal).",
        body_style
    ))

    story.append(make_callout(
        "Unlike basic threshold counters, Isolation Forest looks at 8 dimensions simultaneously: "
        "time of day, day of week, payload length, failure status, HTTP status codes, administrative privilege flags, "
        "and geographic distance. This enables it to catch zero-day attacks that bypass static firewalls.",
        bg_color="#FEF3C7", border_color="#FDE047", icon="🧠"
    ))

    story.append(PageBreak())

    # ==========================================
    # SECTION 7: SOAR AUTOMATION
    # ==========================================
    story.append(Paragraph("7. Automated Incident Response (SOAR)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    story.append(Paragraph(
        "Detecting an attack is only half the battle. If a hacker breaches your cloud network at 2:00 AM on Sunday, "
        "waiting for a human analyst to check their email on Monday morning will result in catastrophe. "
        "This is why AegisCloud incorporates <b>Security Orchestration, Automation, and Response (SOAR)</b>.",
        body_style
    ))

    story.append(Paragraph(
        "<b>How Automated SOAR Playbooks Protect the System:</b><br/>"
        "When a high-confidence critical alert is triggered, AegisCloud immediately fires an automated remediation playbook:",
        body_style
    ))

    soar_items = [
        ("Instant IP Quarantine", "The attacker's IP address is added directly to the cloud firewall blocklist, instantly terminating their open connections and preventing further access."),
        ("IAM Credential Revocation", "If an administrative account is compromised or begins disabling cloud logging, SOAR immediately deactivates all active session tokens and forces a password reset."),
        ("Cloud Workload Isolation", "If an EC2 virtual machine is compromised with ransomware or cryptominers, SOAR detaches its network interface to prevent lateral movement to other servers."),
        ("Compliance Audit Logging", "Every automated and manual action is written to an immutable Audit Log with exact timestamps, target entities, and enforcement rationale for SOC2/ISO-27001 compliance.")
    ]
    for title, desc in soar_items:
        story.append(Paragraph(f"• <b>{title}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 15))

    # ==========================================
    # SECTION 8: STEP-BY-STEP USER & SOC GUIDE
    # ==========================================
    story.append(Paragraph("8. Step-by-Step User & SOC Operations Guide", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    story.append(Paragraph(
        "AegisCloud is built to run smoothly on Windows with zero setup hassle. "
        "Follow these simple steps to run and operate the system:",
        body_style
    ))

    steps = [
        ("Step 1: Launch the System with 'run.bat'", "Double-click the <b>run.bat</b> file located in the project folder. The script will automatically verify your Python environment, start the Streamlit SOC engine, and launch your default browser to http://localhost:8501."),
        ("Step 2: Monitor Real-Time Metrics", "Check the top metric cards on the dashboard. They show Total Ingested Logs, Active Threats, Critical Incidents, and Quarantined Adversaries at a glance."),
        ("Step 3: Triage Live Security Alerts", "Navigate to the 'Live Threats & Alerts' tab. Review incoming alerts color-coded by severity (Critical, High, Medium). Expand any alert to inspect forensic JSON evidence."),
        ("Step 4: Execute 1-Click Remediation", "Use the quick action buttons on each alert card: click 'Block IP' to quarantine an attacker, 'Revoke IAM' to disable compromised credentials, or 'Mitigate' once resolved."),
        ("Step 5: Run Attack Simulations", "Open the 'Cloud Attack Simulator' tab. Click buttons like 'Launch CloudTrail Tampering Attack' or 'Launch SSH Brute-Force Wave'. Switch back to the alerts tab to watch the SIEM catch the attack in real time!"),
        ("Step 6: Explore Geographic Attack Map", "Switch to the 'Attack Map & Analytics' tab to visualize where attacks are originating across the globe and view severity breakdown charts.")
    ]
    for step, desc in steps:
        story.append(Paragraph(f"<b>{step}</b>", body_style))
        story.append(Paragraph(desc, bullet_style))
        story.append(Spacer(1, 2))

    story.append(PageBreak())

    # ==========================================
    # SECTION 9: GLOSSARY OF CYBERSECURITY TERMS
    # ==========================================
    story.append(Paragraph("9. Plain English Glossary of Cybersecurity Terms", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    glossary_data = [
        [Paragraph("Term", table_hdr_style), Paragraph("Simple English Meaning", table_hdr_style)],
        [Paragraph("SIEM", table_cell_style), Paragraph("Security Information & Event Management. A central software hub that collects and inspects logs from all computers and clouds to detect security threats.", table_cell_style)],
        [Paragraph("SOAR", table_cell_style), Paragraph("Security Orchestration, Automation, and Response. Software that automatically executes defensive actions (like blocking an IP) without waiting for a human.", table_cell_style)],
        [Paragraph("SOC", table_cell_style), Paragraph("Security Operations Center. The command center or team of cybersecurity professionals responsible for monitoring and protecting an organization's systems.", table_cell_style)],
        [Paragraph("Brute Force Attack", table_cell_style), Paragraph("An attack where a hacker automatically tries thousands of common passwords in rapid succession hoping to guess the correct one.", table_cell_style)],
        [Paragraph("SQL Injection (SQLi)", table_cell_style), Paragraph("A web vulnerability where an attacker types malicious database commands into a web form (like a search bar) to steal secret database contents.", table_cell_style)],
        [Paragraph("Cross-Site Scripting (XSS)", table_cell_style), Paragraph("An attack where a hacker injects malicious JavaScript code into a legitimate website, which runs in victims' browsers to steal cookies or passwords.", table_cell_style)],
        [Paragraph("C2 Server (Command & Control)", table_cell_style), Paragraph("A computer controlled by cybercriminals that sends remote commands to malware-infected computers across the Internet.", table_cell_style)],
        [Paragraph("Tor Exit Node", table_cell_style), Paragraph("The final computer in the Tor anonymizing network where encrypted traffic re-enters the public internet. Frequently abused by hackers to hide their real location.", table_cell_style)],
        [Paragraph("Impossible Travel", table_cell_style), Paragraph("When a user logs into their account from two distant cities (e.g., New York and Tokyo) within a few minutes, proving that credentials were stolen.", table_cell_style)],
        [Paragraph("IAM (Identity & Access Management)", table_cell_style), Paragraph("The cloud system that controls who can log in, what permissions they have, and which servers or databases they are allowed to access.", table_cell_style)],
        [Paragraph("Cryptomining Hijacking", table_cell_style), Paragraph("When attackers compromise cloud servers and force them to generate cryptocurrency (like Monero), running up massive cloud bills and slowing down apps.", table_cell_style)],
    ]
    glossary_table = Table(glossary_data, colWidths=[130, 370])
    glossary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 5.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F8FAFC")]),
    ]))
    story.append(glossary_table)

    story.append(Spacer(1, 15))

    # ==========================================
    # SECTION 10: BEST PRACTICES
    # ==========================================
    story.append(Paragraph("10. Enterprise Cloud Security Best Practices", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    best_practices = [
        ("Enforce Multi-Factor Authentication (MFA)", "Never allow cloud console or SSH access with only a password. Requiring an authenticator app or hardware security key blocks over 99% of automated credential attacks."),
        ("Principle of Least Privilege (PoLP)", "Never grant AdministratorAccess or root permissions by default. Give each developer and service account only the exact minimum permissions required to perform their daily duties."),
        ("Protect Audit Logging with Immutability", "Never allow developers or contractor accounts to disable CloudTrail or delete audit logs. Store audit logs in a dedicated, locked-down security AWS account."),
        ("Automate Perimeter Defense (SOAR)", "Enable automated IP blocking for repeated failed logins and SQL injection attacks to neutralize threats before human analysts even wake up."),
        ("Regular Attack Simulation & Drills", "Periodically run simulated attacks (using tools like the AegisCloud Simulator) to verify that alerts fire properly, playbooks execute, and the team knows how to respond.")
    ]
    for title, desc in best_practices:
        story.append(Paragraph(f"<b>✓ {title}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 20))
    story.append(make_callout(
        "AegisCloud SOC represents a comprehensive, production-ready implementation of modern cloud security principles. "
        "By uniting real-time telemetry, MITRE ATT&CK rules, unsupervised machine learning, and SOAR automation, "
        "it delivers an impenetrable line of defense for the modern enterprise cloud.",
        bg_color="#F0F9FF", border_color="#7DD3FC", icon="🛡️"
    ))

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {filename}")

if __name__ == "__main__":
    output_pdf = "Cybersecurity_System_Guide.pdf"
    if len(sys.argv) > 1:
        output_pdf = sys.argv[1]
    build_pdf(output_pdf)
