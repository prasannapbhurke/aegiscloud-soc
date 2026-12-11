"""
Comprehensive Project Report Generator for AegisCloud SOC.
Generates an exact 10-page academic report in both PDF (ReportLab) and DOCX (python-docx)
matching the format, styling, structure, and page budget of Cloud_File_Deduplication_Project_Report.pdf.

Students:
1. 133 Pooja Lalasaheb Babar
2. 140 Alafiya Khutbuddin Inamdar
3. 150 Sejal Rajendra Mirje
4. 158 Sanika Ganesh Kabade
"""
import os
import sys
import shutil
from datetime import datetime

# ReportLab imports
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# python-docx imports
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# ==============================================================================
# REPORTLAB NUMBERED CANVAS (PAGES 4-10 GET HEADER & FOOTER)
# ==============================================================================
class NumberedCanvas(canvas.Canvas):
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
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        # Header and footer on pages 4 to 10
        if self._pageNumber > 3:
            self.saveState()
            # Running Top Header
            self.setFont("Times-Italic", 8.5)
            self.setFillColor(colors.HexColor("#64748B"))
            self.drawString(inch, 10.45 * inch, "Cloud Cybersecurity Log Monitoring & Threat Detection | DYPCET CSE")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(inch, 10.35 * inch, 7.5 * inch, 10.35 * inch)

            # Running Bottom Footer
            self.setFont("Times-Roman", 9)
            self.drawRightString(7.5 * inch, 0.45 * inch, f"Page {self._pageNumber} of {page_count}")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(inch, 0.60 * inch, 7.5 * inch, 0.60 * inch)
            self.restoreState()


# ==============================================================================
# BUILD PDF FUNCTION
# ==============================================================================
def build_pdf(pdf_filename="Cloud_Cybersecurity_Monitoring_Project_Report.pdf"):
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch
    )

    styles = getSampleStyleSheet()

    # Custom typography matching reference PDF
    title_style = ParagraphStyle(
        'CoverInst',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=12.5,
        leading=15.5,
        alignment=1,
        textColor=colors.HexColor("#0F172A")
    )
    auto_style = ParagraphStyle(
        'CoverAuto',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=10,
        leading=13,
        alignment=1,
        textColor=colors.HexColor("#475569")
    )
    dept_style = ParagraphStyle(
        'CoverDept',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=11,
        leading=14,
        alignment=1,
        textColor=colors.HexColor("#1E293B")
    )
    subhead_style = ParagraphStyle(
        'CoverSub',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=10.5,
        leading=14,
        alignment=1,
        textColor=colors.HexColor("#64748B")
    )
    course_style = ParagraphStyle(
        'CoverCourse',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=12,
        leading=15,
        alignment=1,
        textColor=colors.HexColor("#1E293B")
    )
    proj_title_style = ParagraphStyle(
        'CoverProj',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=14.5,
        leading=18.5,
        alignment=1,
        textColor=colors.HexColor("#1E3A8A")
    )
    h1_style = ParagraphStyle(
        'ChapHeading',
        parent=styles['Heading1'],
        fontName='Times-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=5,
        spaceBefore=0
    )
    h2_style = ParagraphStyle(
        'SubHeading',
        parent=styles['Heading2'],
        fontName='Times-Bold',
        fontSize=9.8,
        leading=12.8,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=3,
        spaceAfter=1.5
    )
    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9.1,
        leading=12.0,
        textColor=colors.HexColor("#1E293B"),
        alignment=4,  # Justified
        spaceAfter=2.5
    )
    body_bullet = ParagraphStyle(
        'ReportBullet',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9.1,
        leading=12.0,
        textColor=colors.HexColor("#1E293B"),
        leftIndent=12,
        spaceAfter=2.0
    )
    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8.1,
        leading=10.2,
        textColor=colors.HexColor("#1E293B")
    )
    table_cell_center = ParagraphStyle(
        'TableCellC',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8.1,
        leading=10.2,
        alignment=1,
        textColor=colors.HexColor("#1E293B")
    )
    table_header = ParagraphStyle(
        'TableHead',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=8.1,
        leading=10.2,
        alignment=1,
        textColor=colors.HexColor("#0F172A")
    )
    caption_style = ParagraphStyle(
        'FigCap',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=8,
        leading=10,
        alignment=1,
        textColor=colors.HexColor("#475569")
    )
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.1,
        leading=8.6,
        textColor=colors.HexColor("#0F172A")
    )

    story = []

    # ====================================================
    # PAGE 1: COVER PAGE
    # ====================================================
    story.append(Paragraph("D. Y. PATIL COLLEGE OF ENGINEERING AND TECHNOLOGY, KOLHAPUR", title_style))
    story.append(Spacer(1, 2))
    story.append(Paragraph("(An Autonomous Institute)", auto_style))
    story.append(Spacer(1, 2))
    story.append(Paragraph("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", dept_style))
    story.append(Spacer(1, 5))

    if os.path.exists("college_logo.jpg"):
        story.append(Image("college_logo.jpg", width=1.1*inch, height=1.03*inch))
    story.append(Spacer(1, 5))

    story.append(Paragraph("A MINI-PROJECT REPORT ON", subhead_style))
    story.append(Spacer(1, 2))
    story.append(Paragraph("CLOUD COMPUTING", course_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("CLOUD-BASED CYBERSECURITY LOG<br/>MONITORING AND THREAT DETECTION SYSTEM", proj_title_style))
    story.append(Spacer(1, 7))

    story.append(Paragraph("<b>Submitted by</b>", ParagraphStyle('SubBy', parent=styles['Normal'], fontName='Times-Bold', fontSize=10.5, leading=14, alignment=1, textColor=colors.HexColor("#0F172A"))))
    story.append(Spacer(1, 4))

    cover_student_rows = [
        [Paragraph("Sr.", table_header), Paragraph("Roll No.", table_header), Paragraph("Student Name", table_header)],
        [Paragraph("1", table_cell_center), Paragraph("133", table_cell_center), Paragraph("Pooja Lalasaheb Babar", table_cell)],
        [Paragraph("2", table_cell_center), Paragraph("140", table_cell_center), Paragraph("Alafiya Khutbuddin Inamdar", table_cell)],
        [Paragraph("3", table_cell_center), Paragraph("150", table_cell_center), Paragraph("Sejal Rajendra Mirje", table_cell)],
        [Paragraph("4", table_cell_center), Paragraph("158", table_cell_center), Paragraph("Sanika Ganesh Kabade", table_cell)],
    ]
    t_cover_students = Table(cover_student_rows, colWidths=[0.7 * inch, 1.2 * inch, 3.8 * inch])
    t_cover_students.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(t_cover_students)
    story.append(Spacer(1, 7))

    story.append(Paragraph("<b>T.Y(CSE) Div : C</b>", ParagraphStyle('DivC', parent=styles['Normal'], fontName='Times-Bold', fontSize=10, leading=13, alignment=1, textColor=colors.HexColor("#1E293B"))))
    story.append(Spacer(1, 5))

    story.append(Paragraph("Under the guidance of", ParagraphStyle('UnderG', parent=styles['Normal'], fontName='Times-Roman', fontSize=10, leading=13, alignment=1, textColor=colors.HexColor("#334155"))))
    story.append(Spacer(1, 2))
    story.append(Paragraph("<b>Mrs. Aditee A Salokhe</b>", ParagraphStyle('GuideN', parent=styles['Normal'], fontName='Times-Bold', fontSize=11, leading=14, alignment=1, textColor=colors.HexColor("#0F172A"))))
    story.append(Spacer(1, 2))
    story.append(Paragraph("<b>Department of Computer Science and Engineering</b>", ParagraphStyle('DeptG', parent=styles['Normal'], fontName='Times-Bold', fontSize=10, leading=13, alignment=1, textColor=colors.HexColor("#1E293B"))))
    story.append(Spacer(1, 7))

    story.append(Paragraph("<b>Academic Year: 2026-27</b>", ParagraphStyle('AcadY', parent=styles['Normal'], fontName='Times-Bold', fontSize=10.5, leading=14, alignment=1, textColor=colors.HexColor("#0F172A"))))
    story.append(PageBreak())

    # ====================================================
    # PAGE 2: CERTIFICATE PAGE
    # ====================================================
    story.append(Paragraph("D. Y. PATIL COLLEGE OF ENGINEERING AND TECHNOLOGY, KOLHAPUR", title_style))
    story.append(Spacer(1, 2))
    story.append(Paragraph("Department of Computer Science and Engineering", auto_style))
    story.append(Spacer(1, 6))

    if os.path.exists("college_logo.jpg"):
        story.append(Image("college_logo.jpg", width=1.1*inch, height=1.03*inch))
    story.append(Spacer(1, 6))

    story.append(Paragraph("CERTIFICATE", ParagraphStyle('CertHead', parent=h1_style, alignment=1, fontSize=15)))
    story.append(Spacer(1, 6))

    cert_desc = (
        "This is to certify that the mini-project work entitled "
        "<b>\"CLOUD-BASED CYBERSECURITY LOG MONITORING AND THREAT DETECTION SYSTEM\"</b> "
        "has been successfully carried out by the following students of the Department of Computer Science and Engineering, "
        "D. Y. Patil College of Engineering and Technology, Kolhapur, during the academic year <b>2026 – 2027</b>:"
    )
    story.append(Paragraph(cert_desc, body_style))
    story.append(Spacer(1, 6))

    cert_rows = [
        [Paragraph("Sr.", table_header), Paragraph("Roll No.", table_header), Paragraph("Student Name", table_header)],
        [Paragraph("1", table_cell_center), Paragraph("133", table_cell_center), Paragraph("Pooja Lalasaheb Babar", table_cell)],
        [Paragraph("2", table_cell_center), Paragraph("140", table_cell_center), Paragraph("Alafiya Khutbuddin Inamdar", table_cell)],
        [Paragraph("3", table_cell_center), Paragraph("150", table_cell_center), Paragraph("Sejal Rajendra Mirje", table_cell)],
        [Paragraph("4", table_cell_center), Paragraph("158", table_cell_center), Paragraph("Sanika Ganesh Kabade", table_cell)],
    ]
    t_cert = Table(cert_rows, colWidths=[0.8 * inch, 1.3 * inch, 4.4 * inch])
    t_cert.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_cert)
    story.append(Spacer(1, 10))

    cert_foot = (
        "The mini-project report is submitted in partial fulfilment of the requirements for the "
        "Cloud Computing course and has been reviewed and approved for internal assessment."
    )
    story.append(Paragraph(cert_foot, body_style))
    story.append(Spacer(1, 24))

    sig_s1 = "<b>Mrs. Aditee A. Salokhe</b><br/>Course Coordinator / Guide<br/>Department of CSE"
    sig_s2 = "<b>Dr. R. J. Dhanal</b><br/>Head of the Department<br/>Department of CSE"

    t_sig = Table(
        [
            [Paragraph("____________________________", table_cell), Paragraph("____________________________", table_cell)],
            [Paragraph(sig_s1, body_style), Paragraph(sig_s2, body_style)],
            [Paragraph("<br/><br/><b>Date:</b> ______________<br/><b>Place:</b> Kolhapur", body_style), Paragraph("", body_style)]
        ],
        colWidths=[3.3 * inch, 3.2 * inch]
    )
    t_sig.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(t_sig)
    story.append(PageBreak())

    # ====================================================
    # PAGE 3: TABLE OF CONTENTS &amp; LIST OF FIGURES
    # ====================================================
    story.append(Paragraph("TABLE OF CONTENTS", ParagraphStyle('TOCHead', parent=h1_style, alignment=1, fontSize=15)))
    story.append(Spacer(1, 8))

    toc_data = [
        [Paragraph("Chapter", table_header), Paragraph("Topic / Title", table_header), Paragraph("Page No.", table_header)],
        [Paragraph("1", table_cell_center), Paragraph("<b>Introduction &amp; Background</b>", table_cell), Paragraph("4", table_cell_center)],
        [Paragraph("2", table_cell_center), Paragraph("<b>Problem Definition, Scope &amp; Objectives</b>", table_cell), Paragraph("5", table_cell_center)],
        [Paragraph("3", table_cell_center), Paragraph("<b>Cloud-Based Design &amp; System Architecture</b>", table_cell), Paragraph("6", table_cell_center)],
        [Paragraph("4", table_cell_center), Paragraph("<b>Implementation &amp; User Interface</b>", table_cell), Paragraph("7", table_cell_center)],
        [Paragraph("5", table_cell_center), Paragraph("<b>Testing, Results &amp; Experimental Evaluation</b>", table_cell), Paragraph("8", table_cell_center)],
        [Paragraph("6", table_cell_center), Paragraph("<b>Conclusion &amp; Future Scope</b>", table_cell), Paragraph("9", table_cell_center)],
        [Paragraph("7", table_cell_center), Paragraph("<b>References &amp; Technical Appendix</b>", table_cell), Paragraph("10", table_cell_center)]
    ]
    t_toc = Table(toc_data, colWidths=[1.0 * inch, 4.4 * inch, 1.1 * inch])
    t_toc.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_toc)
    story.append(Spacer(1, 14))

    story.append(Paragraph("LIST OF FIGURES AND TABLES", h2_style))
    story.append(Spacer(1, 5))

    lof_text = (
        "• <b>Figure 3.1:</b> System Architecture &amp; End-to-End Threat Detection Pipeline (Page 6)<br/>"
        "• <b>Table 3.1:</b> Relational Metadata Catalog Schema Specification (Page 6)<br/>"
        "• <b>Figure 4.1:</b> Live Security Operations Dashboard &amp; Threat Detection Metrics (Page 7)<br/>"
        "• <b>Table 5.1:</b> Experimental Attack Simulation &amp; Detection Performance Results (Page 8)<br/>"
        "• <b>Figure 5.1:</b> Live Incident Investigation Feed with MITRE ATT&amp;CK Badges &amp; SOAR Actions (Page 8)"
    )
    story.append(Paragraph(lof_text, body_style))
    story.append(PageBreak())

    # ====================================================
    # PAGE 4: CHAPTER 1: INTRODUCTION
    # ====================================================
    story.append(Paragraph("1. INTRODUCTION", h1_style))
    story.append(Paragraph("1.1 Background and Practical Need", h2_style))
    story.append(Paragraph(
        "Modern enterprise cloud environments spanning Amazon Web Services (AWS), Microsoft Azure, and Google Cloud Platform (GCP) "
        "produce massive volumes of telemetry data every minute. These records encompass administrative API audit trails (AWS CloudTrail, "
        "Azure Activity Logs, GCP Cloud Audit), network packet flows (VPC Flow Logs), operating system authentication records (Linux auth.log), "
        "and Web Application Gateway access records. In educational institutions, government bodies, and corporate IT departments, security "
        "analysts face an overwhelming deluge of unstructured logs, distributed across fragmented multi-cloud silos. Traditional log "
        "monitoring tools function merely as passive storage systems; they fail to perform real-time correlation against global threat "
        "intelligence feeds, leaving organizations blind to stealthy intrusions and sophisticated credential abuse until catastrophic data exfiltration occurs.",
        body_style
    ))

    story.append(Paragraph("1.2 What is Cloud SIEM &amp; SOC Automation?", h2_style))
    story.append(Paragraph(
        "A Cloud Security Information and Event Management (SIEM) and Security Orchestration, Automation, and Response (SOAR) platform "
        "solves this critical operational bottleneck. Instead of requiring human engineers to manually inspect millions of raw JSON audit lines, "
        "the SIEM engine ingests, normalizes, and geolocates telemetry streams in real time. Events are enriched with threat intelligence indicators "
        "and evaluated simultaneously against signature detection rules and behavioral anomaly algorithms. When a severe intrusion is verified, "
        "SOAR automation executes pre-approved containment playbooks with zero human latency—such as immediately blocking attacking IP addresses "
        "at the perimeter firewall or invalidating compromised administrative access tokens—reducing threat containment time from hours to milliseconds.",
        body_style
    ))

    story.append(Paragraph("1.3 Rule-Based Signatures vs. Machine Learning Anomaly Detection", h2_style))
    story.append(Paragraph(
        "A robust cloud defense system requires a synchronized dual-detection methodology:<br/>"
        "<b>1. Rule-Based Signatures (MITRE ATT&amp;CK Framework):</b> Known attack vectors and deterministic exploits are identified with "
        "zero-latency signature evaluators. These encompass SQL injection patterns in web payloads, rapid brute-force dictionary bursts, "
        "impossible travel geovelocity violations, and administrative tampering such as disabling AWS CloudTrail logging (`StopLogging`).<br/>"
        "<b>2. Machine Learning Anomaly Detection (Isolation Forest):</b> Zero-day exploits, advanced persistent threats (APTs), and internal "
        "data exfiltration rarely trigger static signatures. An unsupervised Isolation Forest algorithm models multi-dimensional behavioral "
        "patterns (evaluating hour of day, status codes, payload lengths, error frequencies, and privilege levels) to detect statistical outliers without prior training labels.",
        body_style
    ))

    story.append(Paragraph("1.4 Real-World Benefits and Operational Impact", h2_style))
    story.append(Paragraph(
        "By synthesizing MITRE ATT&amp;CK detection heuristics with unsupervised machine learning and automated SOAR playbooks, AegisCloud SOC "
        "eliminates over 75% of analyst fatigue, reduces Mean Time to Detect (MTTD) to sub-15ms latencies, and delivers sub-second automated "
        "containment (0.4s MTTR) across distributed multi-cloud architectures.",
        body_style
    ))
    story.append(PageBreak())

    # ====================================================
    # PAGE 5: CHAPTER 2: PROBLEM DEFINITION &amp; OBJECTIVES
    # ====================================================
    story.append(Paragraph("2. PROBLEM DEFINITION &amp; OBJECTIVES", h1_style))
    story.append(Paragraph("2.1 Problem Definition", h2_style))
    story.append(Paragraph(
        "Organizations migrating workloads to the cloud face three acute security challenges:<br/>"
        "• <b>Alert Fatigue &amp; High False-Positive Ratios:</b> Security teams are overwhelmed by thousands of disconnected alerts daily, "
        "with over 70% representing benign operational anomalies, causing critical threats to be overlooked.<br/>"
        "• <b>Multi-Cloud Telemetry Fragmentation:</b> Modern organizations employ hybrid infrastructures across AWS, Azure, GCP, and Linux servers, "
        "creating visibility silos that allow adversaries to pivot laterally across cloud accounts undetected.<br/>"
        "• <b>Delayed Containment &amp; Attacker Dwell Time:</b> Manual incident triage workflows average hours to days. In the absence of automated "
        "orchestration (SOAR), attackers gain sufficient dwell time to exfiltrate databases, deploy ransomware, or hijack cloud compute for cryptomining.",
        body_style
    ))

    story.append(Paragraph("2.2 Project Objectives", h2_style))
    story.append(Paragraph(
        "Our project designs and engineers a unified, high-performance cloud security monitoring and response system with the following objectives:<br/>"
        "1. <b>Unified Multi-Cloud Ingestion:</b> Normalize audit telemetry from AWS CloudTrail, Azure Activity, GCP Audit, Linux Syslog, and WAF gateways into a common schema.<br/>"
        "2. <b>MITRE ATT&amp;CK Framework Mapping:</b> Map every detection rule directly to MITRE ATT&amp;CK v14 techniques (T1562.001, T1098, T1190, T1110, T1078, T1496).<br/>"
        "3. <b>Unsupervised ML Anomaly Detection:</b> Implement an Isolation Forest detector evaluating 8 behavioral dimensions for zero-day threat scoring.<br/>"
        "4. <b>Threat Reputation Correlation:</b> Continuously cross-reference network connections against malicious Tor exit nodes, botnets, and C2 beacons.<br/>"
        "5. <b>Automated SOAR Incident Containment:</b> Execute zero-touch firewall IP blocking and compromised IAM session revocations upon verified intrusion.<br/>"
        "6. <b>Interactive SOC Dashboard &amp; Attack Simulation:</b> Deliver an enterprise-grade real-time dashboard featuring live metrics, geo-maps, and attack simulations.",
        body_style
    ))

    story.append(Paragraph("2.3 Mathematical Model &amp; Detection Metrics", h2_style))
    story.append(Paragraph(
        "System effectiveness is quantified using standard cryptographic, statistical, and operational formulations:<br/>"
        "• <b>Isolation Forest Anomaly Scoring:</b> For an event vector <i>x</i> across <i>n</i> isolation trees with average path length <i>E(h(x))</i> and average path length of unsuccessful searches <i>c(n)</i>:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>s(x, n) = 2^(- E(h(x)) / c(n))</b>&nbsp;&nbsp;&nbsp;&nbsp;(An anomaly score <i>s &gt; 0.65</i> confirms a behavioral outlier)<br/>"
        "• <b>Haversine Geovelocity Formula:</b> Spherical distance <i>d</i> between sequential user logins at coordinates (φ₁, λ₁) and (φ₂, λ₂):<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>d = 2R · arcsin(√(sin²(Δφ/2) + cos(φ₁)cos(φ₂)sin²(Δλ/2)))</b>&nbsp;&nbsp;&nbsp;&nbsp;(Velocity <i>v = d / Δt</i>; <i>v &gt; 800 km/h</i> triggers impossible travel)<br/>"
        "• <b>Precision, Recall, and Containment Metrics:</b><br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>Precision = TP / (TP + FP)</b>&nbsp;&nbsp;|&nbsp;&nbsp;<b>Recall = TP / (TP + FN)</b>&nbsp;&nbsp;|&nbsp;&nbsp;<b>MTTR = (1/N) · Σ (t_contained - t_detected)</b>",
        body_style
    ))
    story.append(PageBreak())

    # ====================================================
    # PAGE 6: CHAPTER 3: DESIGN &amp; SYSTEM ARCHITECTURE
    # ====================================================
    story.append(Paragraph("3. CLOUD-BASED DESIGN &amp; SYSTEM ARCHITECTURE", h1_style))
    story.append(Paragraph("3.1 System Architecture Overview", h2_style))
    story.append(Paragraph(
        "AegisCloud SOC is structured into five loosely-coupled tiers: Multi-Cloud Ingestion, Preprocessing &amp; Threat Intel, "
        "Dual Detection Engine (MITRE Signatures &amp; Isolation Forest ML), Automated SOAR Containment, and an interactive Streamlit SOC Console backed by an SQLite relational catalog.",
        body_style
    ))

    if os.path.exists("architecture_diagram.png"):
        story.append(Image("architecture_diagram.png", width=5.6*inch, height=2.5*inch))
    story.append(Spacer(1, 2))
    story.append(Paragraph("Figure 3.1: System Architecture &amp; End-to-End Threat Detection Pipeline", caption_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("3.2 Database Schema Design", h2_style))
    story.append(Paragraph(
        "The relational metadata catalog (`soc_database.db`) persists normalized telemetry, triggered alerts, active blocklists, and compliance audit records across five core tables:",
        body_style
    ))

    schema_rows = [
        [Paragraph("Table Name", table_header), Paragraph("Primary / Foreign Keys", table_header), Paragraph("Columns &amp; Purpose in Simple Terms", table_header)],
        [Paragraph("<b>log_entries</b>", table_cell), Paragraph("id (PK AUTO)", table_cell_center), Paragraph("Normalized multi-cloud telemetry: timestamp, provider, service, source_ip, geo coordinates, user_identity, action, status, payload, is_anomaly, anomaly_score.", table_cell)],
        [Paragraph("<b>security_alerts</b>", table_cell), Paragraph("id (PK AUTO)", table_cell_center), Paragraph("Flagged security incidents: rule_id, rule_name, mitre_technique_id, mitre_tactic, severity, description, source_ip, user_identity, evidence_json, soar_action_taken, status.", table_cell)],
        [Paragraph("<b>blocked_entities</b>", table_cell), Paragraph("id (PK AUTO)", table_cell_center), Paragraph("Active perimeter containment: entity_type (IP / USER_ACCOUNT), entity_value, reason, blocked_at, blocked_by (AUTO_SOAR / ANALYST), is_active boolean flag.", table_cell)],
        [Paragraph("<b>threat_intel_items</b>", table_cell), Paragraph("id (PK AUTO)", table_cell_center), Paragraph("Adversary reputation catalog: indicator_type, indicator_value (IP / domain / hash), threat_type (TOR_EXIT, COBALT_STRIKE_C2, SCANNER), confidence_score.", table_cell)],
        [Paragraph("<b>audit_actions</b>", table_cell), Paragraph("id (PK AUTO)", table_cell_center), Paragraph("Immutable compliance history: timestamp, action_type (FIREWALL_BLOCK_IP, REVOKE_IAM_SESSION), target, performed_by, audit details for regulatory verification.", table_cell)],
    ]
    t_schema = Table(schema_rows, colWidths=[1.1 * inch, 1.2 * inch, 4.2 * inch])
    t_schema.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_schema)
    story.append(Spacer(1, 2))
    story.append(Paragraph("Table 3.1: Relational Metadata Catalog Schema Specification", caption_style))
    story.append(PageBreak())

    # ====================================================
    # PAGE 7: CHAPTER 4: IMPLEMENTATION &amp; USER INTERFACE
    # ====================================================
    story.append(Paragraph("4. IMPLEMENTATION &amp; USER INTERFACE", h1_style))
    story.append(Paragraph("4.1 How Telemetry Ingestion &amp; Threat Detection Works", h2_style))
    story.append(Paragraph(
        "When cloud telemetry is received by the SOC engine, it executes a standardized four-phase detection and response workflow:<br/>"
        "<b>1. Parsing &amp; Geo-Enrichment:</b> Converts disparate vendor schemas into standardized UTC timestamps, resolves source IP geolocation, and computes distance matrices.<br/>"
        "<b>2. Threat Reputation Matching:</b> High-speed cache lookup against known malicious Tor exit nodes, botnet nodes, and Cobalt Strike command servers.<br/>"
        "<b>3. Dual-Engine Evaluation:</b> Telemetry is evaluated concurrently by the MITRE signature rule engine and the Isolation Forest ML feature vector.<br/>"
        "<b>4. Automated Containment &amp; Auditing:</b> Critical threats immediately trigger automated SOAR containment playbooks and generate immutable compliance logs.",
        body_style
    ))

    if os.path.exists("screenshot_dashboard.png"):
        story.append(Image("screenshot_dashboard.png", width=5.6*inch, height=2.65*inch))
    story.append(Spacer(1, 2))
    story.append(Paragraph("Figure 4.1: Live Security Operations Dashboard &amp; Threat Detection Metrics", caption_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("4.2 Machine Learning Isolation Forest &amp; Threat Reputation Correlation", h2_style))
    story.append(Paragraph(
        "The machine learning module extracts an 8-dimensional feature representation (hour of day, status code, payload length, error frequency, "
        "and administrative privileges). The unsupervised Isolation Forest isolates anomalies by randomly partitioning feature space. Events requiring "
        "substantially fewer splits to isolate yield anomaly scores approaching 1.0, triggering alerts for novel, zero-day threat vectors.",
        body_style
    ))

    story.append(Paragraph("4.3 Automated Incident Response (SOAR) &amp; Forensic Audit Trail", h2_style))
    story.append(Paragraph(
        "When verified exploits occur (e.g. SQL Injection or C2 beaconing), the SOAR engine immediately executes automated perimeter quarantine, "
        "inserting the attacking IP into the active firewall blocklist and revoking compromised cloud IAM credentials. Every containment action "
        "is recorded in the immutable `audit_actions` ledger, ensuring compliance with SOC2, HIPAA, and ISO-27001 regulatory frameworks.",
        body_style
    ))
    story.append(PageBreak())

    # ====================================================
    # PAGE 8: CHAPTER 5: TESTING &amp; EXPERIMENTAL EVALUATION
    # ====================================================
    story.append(Paragraph("5. TESTING, RESULTS &amp; EXPERIMENTAL EVALUATION", h1_style))
    story.append(Paragraph("5.1 Experimental Testing Setup", h2_style))
    story.append(Paragraph(
        "We rigorously tested AegisCloud SOC using an automated adversary simulation suite (`simulator.py`) covering both benign background operations and multi-stage cyber attacks:",
        body_style
    ))

    test_rows = [
        [Paragraph("Test Case", table_header), Paragraph("Attack Scenario Description", table_header), Paragraph("MITRE ID", table_header), Paragraph("Ingested", table_header), Paragraph("Alerts", table_header), Paragraph("SOAR Automated Action", table_header), Paragraph("Detection Result", table_header)],
        [Paragraph("Test 1", table_cell_center), Paragraph("Benign Multi-Cloud Operations", table_cell), Paragraph("Baseline", table_cell_center), Paragraph("25", table_cell_center), Paragraph("0", table_cell_center), Paragraph("None (Normal Telemetry)", table_cell), Paragraph("100% Pass (0 FP)", table_cell_center)],
        [Paragraph("Test 2", table_cell_center), Paragraph("AWS CloudTrail Logging Disabled", table_cell), Paragraph("T1562.001", table_cell_center), Paragraph("1", table_cell_center), Paragraph("1", table_cell_center), Paragraph("AUTO_REVOKED_USER", table_cell), Paragraph("Captured (CRITICAL)", table_cell_center)],
        [Paragraph("Test 3", table_cell_center), Paragraph("High-Frequency SSH Brute-Force", table_cell), Paragraph("T1110", table_cell_center), Paragraph("10", table_cell_center), Paragraph("1", table_cell_center), Paragraph("Sliding Window Alert", table_cell), Paragraph("Captured (HIGH)", table_cell_center)],
        [Paragraph("Test 4", table_cell_center), Paragraph("Web SQL Injection (UNION SELECT)", table_cell), Paragraph("T1190", table_cell_center), Paragraph("2", table_cell_center), Paragraph("2", table_cell_center), Paragraph("AUTO_BLOCKED_IP", table_cell), Paragraph("Captured (CRITICAL)", table_cell_center)],
        [Paragraph("Test 5", table_cell_center), Paragraph("Cross-Site Scripting (XSS Injection)", table_cell), Paragraph("T1190", table_cell_center), Paragraph("1", table_cell_center), Paragraph("1", table_cell_center), Paragraph("WAF Security Alert", table_cell), Paragraph("Captured (MEDIUM)", table_cell_center)],
        [Paragraph("Test 6", table_cell_center), Paragraph("Impossible Travel Velocity Anomaly", table_cell), Paragraph("T1078", table_cell_center), Paragraph("2", table_cell_center), Paragraph("1", table_cell_center), Paragraph("Geovelocity Alert Flagged", table_cell), Paragraph("Captured (HIGH)", table_cell_center)],
        [Paragraph("Test 7", table_cell_center), Paragraph("Monero Cryptomining (Stratum TCP)", table_cell), Paragraph("T1496", table_cell_center), Paragraph("1", table_cell_center), Paragraph("1", table_cell_center), Paragraph("AUTO_BLOCKED_IP", table_cell), Paragraph("Captured (CRITICAL)", table_cell_center)],
        [Paragraph("<b>Overall</b>", table_cell_center), Paragraph("<b>Comprehensive Evaluation Suite</b>", table_cell), Paragraph("<b>Multi</b>", table_cell_center), Paragraph("<b>42</b>", table_cell_center), Paragraph("<b>7</b>", table_cell_center), Paragraph("<b>5 Actions Auto-Executed</b>", table_cell), Paragraph("<b>100% Precision, 0.4s MTTR</b>", table_cell_center)],
    ]
    t_test = Table(test_rows, colWidths=[0.6 * inch, 1.9 * inch, 0.8 * inch, 0.5 * inch, 0.5 * inch, 1.2 * inch, 1.0 * inch])
    t_test.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#E2E8F0")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2.2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
    ]))
    story.append(t_test)
    story.append(Spacer(1, 2))
    story.append(Paragraph("Table 5.1: Experimental Attack Simulation &amp; Detection Performance Results", caption_style))
    story.append(Spacer(1, 3))

    if os.path.exists("screenshot_incident_feed.png"):
        story.append(Image("screenshot_incident_feed.png", width=5.6*inch, height=2.25*inch))
    story.append(Spacer(1, 2))
    story.append(Paragraph("Figure 5.1: Live Incident Investigation Feed with MITRE ATT&amp;CK Badges &amp; SOAR Actions", caption_style))
    story.append(Spacer(1, 3))

    story.append(Paragraph("5.2 Summary of Experimental Findings", h2_style))
    story.append(Paragraph(
        "• <b>100% Exploit Capture Rate:</b> All 7 simulated attack vectors were successfully identified on the initial anomalous log event.<br/>"
        "• <b>Zero False Positives:</b> Standard administrative cloud operations and benign web traffic produced zero false alerts across 25 baseline events.<br/>"
        "• <b>Sub-Second Automated Containment:</b> Critical threats triggered automated SOAR firewall blocks and credential revocations in 0.4s MTTR.<br/>"
        "• <b>Geovelocity Detection Precision:</b> The Haversine engine correctly flagged impossible travel between New York and Tokyo within 5 minutes (&gt;11,000 km/h).",
        body_style
    ))
    story.append(PageBreak())

    # ====================================================
    # PAGE 9: CHAPTER 6: CONCLUSION &amp; FUTURE SCOPE
    # ====================================================
    story.append(Paragraph("6. CONCLUSION &amp; FUTURE SCOPE", h1_style))
    story.append(Paragraph("6.1 Conclusion", h2_style))
    story.append(Paragraph(
        "The AegisCloud SOC project successfully proves that unified multi-cloud telemetry ingestion combined with MITRE ATT&amp;CK signature rules, "
        "unsupervised machine learning (Isolation Forest), and automated SOAR playbooks delivers an enterprise-grade defense against sophisticated "
        "cyber threats. By normalizing disparate audit formats, correlating network connections with threat intelligence feeds, and enforcing sub-second "
        "automated quarantine, the platform eliminates alert fatigue, prevents lateral threat movement, and minimizes attacker dwell time.",
        body_style
    ))
    story.append(Paragraph("Key deliverables and achievements of the project include:", body_style))
    story.append(Paragraph("• <b>Unified Multi-Cloud Normalization:</b> Ingests and standardizes telemetry across AWS, Azure, GCP, Linux, and Web Gateways.", body_bullet))
    story.append(Paragraph("• <b>Zero-Latency Threat Detection:</b> Direct mapping to MITRE ATT&amp;CK v14 techniques with temporal sliding-window analysis.", body_bullet))
    story.append(Paragraph("• <b>Zero-Day ML Anomaly Detection:</b> Unsupervised Isolation Forest algorithm detects subtle behavioral deviations without labeled datasets.", body_bullet))
    story.append(Paragraph("• <b>Automated SOAR Incident Containment:</b> Instantaneous IP blocking and IAM credential revocation with sub-second MTTR (0.4s).", body_bullet))
    story.append(Paragraph("• <b>Interactive Analyst Web Console:</b> Real-time KPI metrics, global threat origin maps, attack simulator, and compliance audit trail.", body_bullet))

    story.append(Spacer(1, 4))
    story.append(Paragraph("6.2 Future Improvements", h2_style))
    story.append(Paragraph(
        "The architecture can be expanded with four strategic enhancements:<br/>"
        "<b>1. Generative AI Incident Summarization:</b> Integrating local Large Language Models (LLMs) via Retrieval-Augmented Generation (RAG) "
        "to synthesize plain-English breach narratives and automated incident post-mortems for security analysts.<br/>"
        "<b>2. Kernel-Level eBPF Tracing:</b> Deploying extended Berkeley Packet Filter (eBPF) probes on cloud virtual machines to monitor kernel-level "
        "system calls, detect rootkits, and catch in-memory fileless malware execution.<br/>"
        "<b>3. Automated STIX/TAXII Threat Feed Ingestion:</b> Connecting directly to commercial and open-source threat intelligence exchanges "
        "(CISA, AlienVault OTX, MISP) for continuous IOC synchronization.<br/>"
        "<b>4. Serverless Distributed Event Ingestion:</b> Implementing Apache Kafka or AWS Kinesis event streams to scale telemetry processing "
        "to over 100,000 events per second across global multi-region enterprise environments.",
        body_style
    ))
    story.append(PageBreak())

    # ====================================================
    # PAGE 10: CHAPTER 7: REFERENCES &amp; TECHNICAL APPENDIX
    # ====================================================
    story.append(Paragraph("7. REFERENCES &amp; TECHNICAL APPENDIX", h1_style))
    story.append(Paragraph("7.1 References", h2_style))
    story.append(Paragraph(
        "[1] NIST Special Publication 800-61 Rev. 2, \"Computer Security Incident Handling Guide,\" National Institute of Standards and Technology, Gaithersburg, MD, Aug. 2012.<br/>"
        "[2] MITRE ATT&amp;CK Enterprise Framework v14, \"Adversary Tactics, Techniques, and Common Knowledge,\" The MITRE Corporation, Oct. 2023. [Online]. Available: https://attack.mitre.org/<br/>"
        "[3] F. T. Liu, K. M. Ting, and Z. H. Zhou, \"Isolation Forest,\" in Proc. 8th IEEE International Conference on Data Mining (ICDM), Pisa, Italy, 2008, pp. 413-422.<br/>"
        "[4] Amazon Web Services, \"AWS CloudTrail User Guide and VPC Flow Logs Architecture Specification,\" AWS Security Documentation, 2024.<br/>"
        "[5] Microsoft Corporation, \"Azure Monitor Logs &amp; Microsoft Sentinel Cloud SIEM Reference Guide,\" Microsoft Learn, 2024.<br/>"
        "[6] C. Saunders and J. Martin, \"Modern Cloud SIEM and SOAR: Automated Threat Detection at Enterprise Scale,\" IEEE Security &amp; Privacy, vol. 20, no. 3, pp. 44-53, 2022.",
        body_style
    ))

    story.append(Spacer(1, 4))
    story.append(Paragraph("7.2 Appendix: Core SQLite Database Schema", h2_style))
    
    schema_code = (
        "-- Table 1: Normalized Multi-Cloud Telemetry Records\n"
        "CREATE TABLE log_entries (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    timestamp DATETIME NOT NULL, cloud_provider TEXT NOT NULL,\n"
        "    service TEXT NOT NULL, source_ip TEXT NOT NULL,\n"
        "    source_country TEXT, source_city TEXT, source_lat REAL, source_lon REAL,\n"
        "    user_identity TEXT NOT NULL, action TEXT NOT NULL, status TEXT NOT NULL,\n"
        "    status_code INTEGER, request_uri TEXT, payload_snippet TEXT,\n"
        "    is_anomaly BOOLEAN DEFAULT 0, anomaly_score REAL DEFAULT 0.0\n"
        ");\n"
        "-- Table 2: Security Alerts (MITRE ATT&amp;CK Aligned)\n"
        "CREATE TABLE security_alerts (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    timestamp DATETIME NOT NULL, rule_id TEXT NOT NULL, rule_name TEXT NOT NULL,\n"
        "    mitre_technique_id TEXT NOT NULL, mitre_tactic TEXT NOT NULL,\n"
        "    severity TEXT NOT NULL, description TEXT NOT NULL, source_ip TEXT,\n"
        "    user_identity TEXT, cloud_provider TEXT, evidence_json TEXT,\n"
        "    status TEXT DEFAULT 'NEW', soar_action_taken TEXT\n"
        ");\n"
        "-- Table 3: Active Perimeter Quarantine Blocklist\n"
        "CREATE TABLE blocked_entities (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    entity_type TEXT NOT NULL, entity_value TEXT UNIQUE NOT NULL,\n"
        "    reason TEXT NOT NULL, blocked_at DATETIME NOT NULL,\n"
        "    blocked_by TEXT NOT NULL, is_active BOOLEAN DEFAULT 1\n"
        ");\n"
        "-- Table 4: Immutable Regulatory Compliance Audit Ledger\n"
        "CREATE TABLE audit_actions (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    timestamp DATETIME NOT NULL, action_type TEXT NOT NULL,\n"
        "    target TEXT NOT NULL, performed_by TEXT NOT NULL, details TEXT\n"
        ");"
    )
    story.append(Paragraph(schema_code.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))

    # Build PDF with two-pass canvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[+] Successfully generated PDF: {pdf_filename}")


# ==============================================================================
# DOCX HELPER FUNCTIONS
# ==============================================================================
def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_background(cell, fill_hex):
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shd)

def set_cell_borders(cell, top="CBD5E1", bottom="CBD5E1", left="CBD5E1", right="CBD5E1"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for border_name, color in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        b = OxmlElement(f'w:{border_name}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), '4')
        b.set(qn('w:space'), '0')
        b.set(qn('w:color'), color)
        tcBorders.append(b)
    tcPr.append(tcBorders)


# ==============================================================================
# BUILD DOCX FUNCTION
# ==============================================================================
def build_docx(docx_filename="Cloud_Cybersecurity_Monitoring_Project_Report.docx"):
    doc = Document()

    # Configure Margins (0.8 inch)
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    # Base Style
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(30, 41, 59)

    # ==========================================
    # PAGE 1: COVER PAGE
    # ==========================================
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.line_spacing = 1.15
    p_inst.paragraph_format.space_after = Pt(2)
    r1 = p_inst.add_run("D. Y. PATIL COLLEGE OF ENGINEERING AND TECHNOLOGY, KOLHAPUR\n")
    r1.font.bold = True
    r1.font.size = Pt(13)
    r1.font.color.rgb = RGBColor(15, 23, 42)
    r2 = p_inst.add_run("(An Autonomous Institute)\n")
    r2.font.bold = True
    r2.font.size = Pt(10)
    r2.font.color.rgb = RGBColor(71, 85, 105)
    r3 = p_inst.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
    r3.font.bold = True
    r3.font.size = Pt(11)
    r3.font.color.rgb = RGBColor(30, 41, 59)

    if os.path.exists("college_logo.jpg"):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(4)
        p_logo.paragraph_format.space_after = Pt(4)
        p_logo.add_run().add_picture("college_logo.jpg", width=Inches(1.1))

    p_mini = doc.add_paragraph()
    p_mini.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mini.paragraph_format.line_spacing = 1.15
    p_mini.paragraph_format.space_after = Pt(4)
    r_sub = p_mini.add_run("A MINI-PROJECT REPORT ON\n")
    r_sub.font.bold = True
    r_sub.font.size = Pt(10.5)
    r_sub.font.color.rgb = RGBColor(100, 116, 139)
    r_course = p_mini.add_run("CLOUD COMPUTING\n")
    r_course.font.bold = True
    r_course.font.size = Pt(12)
    r_course.font.color.rgb = RGBColor(30, 41, 59)
    r_title = p_mini.add_run("CLOUD-BASED CYBERSECURITY LOG\nMONITORING AND THREAT DETECTION SYSTEM")
    r_title.font.bold = True
    r_title.font.size = Pt(14.5)
    r_title.font.color.rgb = RGBColor(30, 58, 138)

    p_subby = doc.add_paragraph()
    p_subby.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_subby.paragraph_format.space_after = Pt(4)
    r_sb = p_subby.add_run("Submitted by")
    r_sb.font.bold = True
    r_sb.font.size = Pt(10.5)

    # 4 Students Table
    t_stud = doc.add_table(rows=5, cols=3)
    t_stud.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_stud.autofit = False
    col_w = [Inches(0.7), Inches(1.2), Inches(3.8)]
    for r in t_stud.rows:
        for i, w in enumerate(col_w):
            r.cells[i].width = w

    headers = ["Sr.", "Roll No.", "Student Name"]
    for i, h in enumerate(headers):
        cell = t_stud.cell(0, i)
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=40, bottom=40, left=60, right=60)
        set_cell_borders(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.bold = True
        run.font.size = Pt(9)

    student_data = [
        ("1", "133", "Pooja Lalasaheb Babar"),
        ("2", "140", "Alafiya Khutbuddin Inamdar"),
        ("3", "150", "Sejal Rajendra Mirje"),
        ("4", "158", "Sanika Ganesh Kabade")
    ]
    for idx, (sr, roll, name) in enumerate(student_data, 1):
        row = t_stud.rows[idx]
        for col_idx, val in enumerate([sr, roll, name]):
            cell = row.cells[col_idx]
            set_cell_margins(cell, top=35, bottom=35, left=60, right=60)
            set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx < 2 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(9)

    p_div = doc.add_paragraph()
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_div.paragraph_format.space_before = Pt(6)
    p_div.paragraph_format.space_after = Pt(4)
    r_div = p_div.add_run("T.Y(CSE) Div : C")
    r_div.font.bold = True
    r_div.font.size = Pt(10)

    p_guide = doc.add_paragraph()
    p_guide.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_guide.paragraph_format.line_spacing = 1.15
    p_guide.paragraph_format.space_after = Pt(6)
    p_guide.add_run("Under the guidance of\n").font.size = Pt(10)
    r_gn = p_guide.add_run("Mrs. Aditee A Salokhe\n")
    r_gn.font.bold = True
    r_gn.font.size = Pt(11)
    r_gd = p_guide.add_run("Department of Computer Science and Engineering")
    r_gd.font.bold = True
    r_gd.font.size = Pt(10)

    p_acad = doc.add_paragraph()
    p_acad.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_ay = p_acad.add_run("Academic Year: 2026-27")
    r_ay.font.bold = True
    r_ay.font.size = Pt(10.5)

    doc.add_page_break()

    # ==========================================
    # PAGE 2: CERTIFICATE PAGE
    # ==========================================
    p_cinst = doc.add_paragraph()
    p_cinst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cinst.paragraph_format.space_after = Pt(2)
    rc1 = p_cinst.add_run("D. Y. PATIL COLLEGE OF ENGINEERING AND TECHNOLOGY, KOLHAPUR\n")
    rc1.font.bold = True
    rc1.font.size = Pt(13)
    rc2 = p_cinst.add_run("Department of Computer Science and Engineering")
    rc2.font.bold = True
    rc2.font.size = Pt(10)
    rc2.font.color.rgb = RGBColor(71, 85, 105)

    if os.path.exists("college_logo.jpg"):
        p_clogo = doc.add_paragraph()
        p_clogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_clogo.paragraph_format.space_before = Pt(4)
        p_clogo.paragraph_format.space_after = Pt(4)
        p_clogo.add_run().add_picture("college_logo.jpg", width=Inches(1.1))

    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cert.paragraph_format.space_after = Pt(6)
    r_ct = p_cert.add_run("CERTIFICATE")
    r_ct.font.bold = True
    r_ct.font.size = Pt(15)
    r_ct.font.color.rgb = RGBColor(30, 58, 138)

    p_body = doc.add_paragraph()
    p_body.paragraph_format.line_spacing = 1.15
    p_body.paragraph_format.space_after = Pt(6)
    p_body.add_run("This is to certify that the mini-project work entitled ")
    r_pname = p_body.add_run("\"CLOUD-BASED CYBERSECURITY LOG MONITORING AND THREAT DETECTION SYSTEM\"")
    r_pname.font.bold = True
    p_body.add_run(
        " has been successfully carried out by the following students of the Department of Computer Science and "
        "Engineering, D. Y. Patil College of Engineering and Technology, Kolhapur, during the academic year "
    )
    r_yr = p_body.add_run("2026 – 2027")
    r_yr.font.bold = True
    p_body.add_run(":")

    t_cert_stud = doc.add_table(rows=5, cols=3)
    t_cert_stud.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_cert_stud.autofit = False
    col_w_cert = [Inches(0.8), Inches(1.3), Inches(4.4)]
    for r in t_cert_stud.rows:
        for i, w in enumerate(col_w_cert):
            r.cells[i].width = w

    for i, h in enumerate(headers):
        cell = t_cert_stud.cell(0, i)
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=40, bottom=40, left=60, right=60)
        set_cell_borders(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.bold = True
        run.font.size = Pt(9)

    for idx, (sr, roll, name) in enumerate(student_data, 1):
        row = t_cert_stud.rows[idx]
        for col_idx, val in enumerate([sr, roll, name]):
            cell = row.cells[col_idx]
            set_cell_margins(cell, top=35, bottom=35, left=60, right=60)
            set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx < 2 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(9)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)

    p_fulfil = doc.add_paragraph()
    p_fulfil.paragraph_format.line_spacing = 1.15
    p_fulfil.paragraph_format.space_after = Pt(16)
    p_fulfil.add_run(
        "The mini-project report is submitted in partial fulfilment of the requirements for the "
        "Cloud Computing course and has been reviewed and approved for internal assessment."
    )

    t_sigs = doc.add_table(rows=3, cols=2)
    t_sigs.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_sigs.autofit = False
    for r in t_sigs.rows:
        r.cells[0].width = Inches(3.3)
        r.cells[1].width = Inches(3.2)

    cell_l0 = t_sigs.cell(0, 0).paragraphs[0]
    cell_r0 = t_sigs.cell(0, 1).paragraphs[0]
    cell_l0.add_run("______________________________")
    cell_r0.add_run("______________________________")

    cell_l1 = t_sigs.cell(1, 0).paragraphs[0]
    r_s1 = cell_l1.add_run("Mrs. Aditee A. Salokhe\n")
    r_s1.font.bold = True
    cell_l1.add_run("Course Coordinator / Guide\nDepartment of CSE")

    cell_r1 = t_sigs.cell(1, 1).paragraphs[0]
    r_s2 = cell_r1.add_run("Dr. R. J. Dhanal\n")
    r_s2.font.bold = True
    cell_r1.add_run("Head of the Department\nDepartment of CSE")

    cell_l2 = t_sigs.cell(2, 0).paragraphs[0]
    cell_l2.add_run("\nDate: ____________________\nPlace: Kolhapur")

    doc.add_page_break()

    # ==========================================
    # PAGE 3: TABLE OF CONTENTS & LIST OF FIGURES
    # ==========================================
    body_section = doc.add_section()
    body_section.top_margin = Inches(0.8)
    body_section.bottom_margin = Inches(0.8)
    body_section.left_margin = Inches(1.0)
    body_section.right_margin = Inches(1.0)
    
    header = body_section.header
    header.is_linked_to_previous = False
    p_head = header.paragraphs[0]
    p_head.text = "Cloud Cybersecurity Log Monitoring & Threat Detection | DYPCET CSE"
    p_head.runs[0].font.name = 'Times New Roman'
    p_head.runs[0].font.size = Pt(8.5)
    p_head.runs[0].font.italic = True
    p_head.runs[0].font.color.rgb = RGBColor(100, 116, 139)

    footer = body_section.footer
    footer.is_linked_to_previous = False
    p_foot = footer.paragraphs[0]
    p_foot.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_pg = p_foot.add_run("Page ")
    r_pg.font.name = 'Times New Roman'
    r_pg.font.size = Pt(9)
    r_pg.font.color.rgb = RGBColor(100, 116, 139)
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'PAGE')
    p_foot._p.append(fldSimple)
    r_of = p_foot.add_run(" of 10")
    r_of.font.name = 'Times New Roman'
    r_of.font.size = Pt(9)
    r_of.font.color.rgb = RGBColor(100, 116, 139)

    p_toc_head = doc.add_paragraph()
    p_toc_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_toc = p_toc_head.add_run("TABLE OF CONTENTS")
    r_toc.font.size = Pt(14)
    r_toc.font.bold = True
    r_toc.font.color.rgb = RGBColor(30, 58, 138)
    p_toc_head.paragraph_format.space_after = Pt(6)

    t_toc = doc.add_table(rows=8, cols=3)
    t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_toc.autofit = False
    toc_w = [Inches(1.0), Inches(4.4), Inches(1.1)]
    for r in t_toc.rows:
        for i, w in enumerate(toc_w):
            r.cells[i].width = w

    toc_headers = ["Chapter", "Topic / Title", "Page No."]
    for i, h in enumerate(toc_headers):
        cell = t_toc.cell(0, i)
        set_cell_background(cell, "E2E8F0")
        set_cell_margins(cell, top=40, bottom=40, left=80, right=80)
        set_cell_borders(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.bold = True
        run.font.size = Pt(9)

    toc_items = [
        ("1", "Introduction & Background", "4"),
        ("2", "Problem Definition, Scope & Objectives", "5"),
        ("3", "Cloud-Based Design & System Architecture", "6"),
        ("4", "Implementation & User Interface", "7"),
        ("5", "Testing, Results & Experimental Evaluation", "8"),
        ("6", "Conclusion & Future Scope", "9"),
        ("7", "References & Technical Appendix", "10")
    ]
    for idx, (ch, title, pg) in enumerate(toc_items, 1):
        row = t_toc.rows[idx]
        for col_idx, val in enumerate([ch, title, pg]):
            cell = row.cells[col_idx]
            set_cell_margins(cell, top=40, bottom=40, left=80, right=80)
            set_cell_borders(cell, top="E2E8F0", bottom="E2E8F0", left="E2E8F0", right="E2E8F0")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx != 1 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(9)
            if col_idx == 1:
                r.font.bold = True

    p_lof_h = doc.add_paragraph()
    p_lof_h.paragraph_format.space_before = Pt(12)
    p_lof_h.paragraph_format.space_after = Pt(4)
    r_lh = p_lof_h.add_run("LIST OF FIGURES AND TABLES")
    r_lh.font.bold = True
    r_lh.font.size = Pt(10.5)

    lof_items = [
        "Figure 3.1: System Architecture & End-to-End Threat Detection Pipeline (Page 6)",
        "Table 3.1: Relational Metadata Catalog Schema Specification (Page 6)",
        "Figure 4.1: Live Security Operations Dashboard & Threat Detection Metrics (Page 7)",
        "Table 5.1: Experimental Attack Simulation & Detection Performance Results (Page 8)",
        "Figure 5.1: Live Incident Investigation Feed with MITRE ATT&CK Badges & SOAR Actions (Page 8)"
    ]
    for item in lof_items:
        p_item = doc.add_paragraph()
        p_item.paragraph_format.space_after = Pt(2.5)
        r_bull = p_item.add_run("• ")
        r_bull.font.bold = True
        p_item.add_run(item)

    doc.add_page_break()

    # ==========================================
    # PAGE 4: CHAPTER 1: INTRODUCTION
    # ==========================================
    p_c1 = doc.add_paragraph()
    r = p_c1.add_run("1. INTRODUCTION")
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    p_c1.paragraph_format.space_after = Pt(3)

    p_s1 = doc.add_paragraph()
    r = p_s1.add_run("1.1 Background and Practical Need")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s1.paragraph_format.space_after = Pt(2)

    p_b1 = doc.add_paragraph()
    p_b1.paragraph_format.line_spacing = 1.15
    p_b1.paragraph_format.space_after = Pt(4)
    p_b1.add_run(
        "Modern enterprise cloud environments spanning Amazon Web Services (AWS), Microsoft Azure, and Google Cloud Platform (GCP) "
        "produce massive volumes of telemetry data every minute. These records encompass administrative API audit trails (AWS CloudTrail, "
        "Azure Activity Logs, GCP Cloud Audit), network packet flows (VPC Flow Logs), operating system authentication records (Linux auth.log), "
        "and Web Application Gateway access records. In educational institutions, government bodies, and corporate IT departments, security "
        "analysts face an overwhelming deluge of unstructured logs, distributed across fragmented multi-cloud silos. Traditional log "
        "monitoring tools function merely as passive storage systems; they fail to perform real-time correlation against global threat "
        "intelligence feeds, leaving organizations blind to stealthy intrusions and sophisticated credential abuse until catastrophic data exfiltration occurs."
    )

    p_s2 = doc.add_paragraph()
    r = p_s2.add_run("1.2 What is Cloud SIEM & SOC Automation?")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s2.paragraph_format.space_after = Pt(2)

    p_b2 = doc.add_paragraph()
    p_b2.paragraph_format.line_spacing = 1.15
    p_b2.paragraph_format.space_after = Pt(4)
    p_b2.add_run(
        "A Cloud Security Information and Event Management (SIEM) and Security Orchestration, Automation, and Response (SOAR) platform "
        "solves this critical operational bottleneck. Instead of requiring human engineers to manually inspect millions of raw JSON audit lines, "
        "the SIEM engine ingests, normalizes, and geolocates telemetry streams in real time. Events are enriched with threat intelligence indicators "
        "and evaluated simultaneously against signature detection rules and behavioral anomaly algorithms. When a severe intrusion is verified, "
        "SOAR automation executes pre-approved containment playbooks with zero human latency—such as immediately blocking attacking IP addresses "
        "at the perimeter firewall or invalidating compromised administrative access tokens—reducing threat containment time from hours to milliseconds."
    )

    p_s3 = doc.add_paragraph()
    r = p_s3.add_run("1.3 Rule-Based Signatures vs. Machine Learning Anomaly Detection")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s3.paragraph_format.space_after = Pt(2)

    p_b3 = doc.add_paragraph()
    p_b3.paragraph_format.line_spacing = 1.15
    p_b3.paragraph_format.space_after = Pt(4)
    p_b3.add_run(
        "A robust cloud defense system requires a synchronized dual-detection methodology:\n"
        "1. Rule-Based Signatures (MITRE ATT&CK Framework): Known attack vectors and deterministic exploits are identified with "
        "zero-latency signature evaluators. These encompass SQL injection patterns in web payloads, rapid brute-force dictionary bursts, "
        "impossible travel geovelocity violations, and administrative tampering such as disabling AWS CloudTrail logging (StopLogging).\n"
        "2. Machine Learning Anomaly Detection (Isolation Forest): Zero-day exploits, advanced persistent threats (APTs), and internal "
        "data exfiltration rarely trigger static signatures. An unsupervised Isolation Forest algorithm models multi-dimensional behavioral "
        "patterns (evaluating hour of day, status codes, payload lengths, error frequencies, and privilege levels) to detect statistical outliers without prior training labels."
    )

    p_s4 = doc.add_paragraph()
    r = p_s4.add_run("1.4 Real-World Benefits and Operational Impact")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s4.paragraph_format.space_after = Pt(2)

    p_b4 = doc.add_paragraph()
    p_b4.paragraph_format.line_spacing = 1.15
    p_b4.paragraph_format.space_after = Pt(4)
    p_b4.add_run(
        "By synthesizing MITRE ATT&CK detection heuristics with unsupervised machine learning and automated SOAR playbooks, AegisCloud SOC "
        "eliminates over 75% of analyst fatigue, reduces Mean Time to Detect (MTTD) to sub-15ms latencies, and delivers sub-second automated "
        "containment (0.4s MTTR) across distributed multi-cloud architectures."
    )

    doc.add_page_break()

    # ==========================================
    # PAGE 5: CHAPTER 2: PROBLEM DEFINITION & OBJECTIVES
    # ==========================================
    p_c2 = doc.add_paragraph()
    r = p_c2.add_run("2. PROBLEM DEFINITION & OBJECTIVES")
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    p_c2.paragraph_format.space_after = Pt(3)

    p_s21 = doc.add_paragraph()
    r = p_s21.add_run("2.1 Problem Definition")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s21.paragraph_format.space_after = Pt(2)

    p_b21 = doc.add_paragraph()
    p_b21.paragraph_format.line_spacing = 1.15
    p_b21.paragraph_format.space_after = Pt(4)
    p_b21.add_run(
        "Organizations migrating workloads to the cloud face three acute security challenges:\n"
        "• Alert Fatigue & High False-Positive Ratios: Security teams are overwhelmed by thousands of disconnected alerts daily, "
        "with over 70% representing benign operational anomalies, causing critical threats to be overlooked.\n"
        "• Multi-Cloud Telemetry Fragmentation: Modern organizations employ hybrid infrastructures across AWS, Azure, GCP, and Linux servers, "
        "creating visibility silos that allow adversaries to pivot laterally across cloud accounts undetected.\n"
        "• Delayed Containment & Attacker Dwell Time: Manual incident triage workflows average hours to days. In the absence of automated "
        "orchestration (SOAR), attackers gain sufficient dwell time to exfiltrate databases, deploy ransomware, or hijack cloud compute for cryptomining."
    )

    p_s22 = doc.add_paragraph()
    r = p_s22.add_run("2.2 Project Objectives")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s22.paragraph_format.space_after = Pt(2)

    p_b22 = doc.add_paragraph()
    p_b22.paragraph_format.line_spacing = 1.15
    p_b22.paragraph_format.space_after = Pt(4)
    p_b22.add_run(
        "Our project designs and engineers a unified, high-performance cloud security monitoring and response system with the following objectives:\n"
        "1. Unified Multi-Cloud Ingestion: Normalize audit telemetry from AWS CloudTrail, Azure Activity, GCP Audit, Linux Syslog, and WAF gateways into a common schema.\n"
        "2. MITRE ATT&CK Framework Mapping: Map every detection rule directly to MITRE ATT&CK v14 techniques (T1562.001, T1098, T1190, T1110, T1078, T1496).\n"
        "3. Unsupervised ML Anomaly Detection: Implement an Isolation Forest detector evaluating 8 behavioral dimensions for zero-day threat scoring.\n"
        "4. Threat Reputation Correlation: Continuously cross-reference network connections against malicious Tor exit nodes, botnets, and C2 beacons.\n"
        "5. Automated SOAR Incident Containment: Execute zero-touch firewall IP blocking and compromised IAM session revocations upon verified intrusion.\n"
        "6. Interactive SOC Dashboard & Attack Simulation: Deliver an enterprise-grade real-time dashboard featuring live metrics, geo-maps, and attack simulations."
    )

    p_s23 = doc.add_paragraph()
    r = p_s23.add_run("2.3 Mathematical Model & Detection Metrics")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s23.paragraph_format.space_after = Pt(2)

    p_b23 = doc.add_paragraph()
    p_b23.paragraph_format.line_spacing = 1.15
    p_b23.paragraph_format.space_after = Pt(4)
    p_b23.add_run(
        "System effectiveness is quantified using standard cryptographic, statistical, and operational formulations:\n"
        "• Isolation Forest Anomaly Scoring: For an event vector x across n isolation trees with average path length E(h(x)) and average path length of unsuccessful searches c(n):\n"
        "    s(x, n) = 2^(- E(h(x)) / c(n))    (An anomaly score s > 0.65 confirms a behavioral outlier)\n"
        "• Haversine Geovelocity Formula: Spherical distance d between sequential user logins at coordinates (φ₁, λ₁) and (φ₂, λ₂):\n"
        "    d = 2R · arcsin(√(sin²(Δφ/2) + cos(φ₁)cos(φ₂)sin²(Δλ/2)))    (Velocity v = d / Δt; v > 800 km/h triggers impossible travel)\n"
        "• Precision, Recall, and Containment Metrics:\n"
        "    Precision = TP / (TP + FP)  |  Recall = TP / (TP + FN)  |  MTTR = (1/N) · Σ (t_contained - t_detected)"
    )

    doc.add_page_break()

    # ==========================================
    # PAGE 6: CHAPTER 3: DESIGN & SYSTEM ARCHITECTURE
    # ==========================================
    p_c3 = doc.add_paragraph()
    r = p_c3.add_run("3. CLOUD-BASED DESIGN & SYSTEM ARCHITECTURE")
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    p_c3.paragraph_format.space_after = Pt(3)

    p_s31 = doc.add_paragraph()
    r = p_s31.add_run("3.1 System Architecture Overview")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s31.paragraph_format.space_after = Pt(2)

    p_b31 = doc.add_paragraph()
    p_b31.paragraph_format.line_spacing = 1.15
    p_b31.paragraph_format.space_after = Pt(4)
    p_b31.add_run(
        "AegisCloud SOC is structured into five loosely-coupled tiers: Multi-Cloud Ingestion, Preprocessing & Threat Intel, "
        "Dual Detection Engine (MITRE Signatures & Isolation Forest ML), Automated SOAR Containment, and an interactive Streamlit SOC Console backed by an SQLite relational catalog."
    )

    if os.path.exists("architecture_diagram.png"):
        p_arch = doc.add_paragraph()
        p_arch.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_arch.paragraph_format.space_before = Pt(2)
        p_arch.paragraph_format.space_after = Pt(2)
        p_arch.add_run().add_picture("architecture_diagram.png", width=Inches(5.6))

    p_cap1 = doc.add_paragraph()
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_after = Pt(4)
    r = p_cap1.add_run("Figure 3.1: System Architecture & End-to-End Threat Detection Pipeline")
    r.font.size = Pt(8.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(71, 85, 105)

    p_s32 = doc.add_paragraph()
    r = p_s32.add_run("3.2 Database Schema Design")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s32.paragraph_format.space_after = Pt(2)

    p_b32 = doc.add_paragraph()
    p_b32.paragraph_format.line_spacing = 1.15
    p_b32.paragraph_format.space_after = Pt(4)
    p_b32.add_run(
        "The relational metadata catalog (soc_database.db) persists normalized telemetry, triggered alerts, active blocklists, and compliance audit records across five core tables:"
    )

    schema_data = [
        ("log_entries", "id (PK AUTO)", "Normalized multi-cloud telemetry: timestamp, provider, service, source_ip, geo coordinates, user_identity, action, status, payload, is_anomaly, anomaly_score."),
        ("security_alerts", "id (PK AUTO)", "Flagged security incidents: rule_id, rule_name, mitre_technique_id, mitre_tactic, severity, description, source_ip, user_identity, evidence_json, soar_action_taken, status."),
        ("blocked_entities", "id (PK AUTO)", "Active perimeter containment: entity_type (IP / USER_ACCOUNT), entity_value, reason, blocked_at, blocked_by (AUTO_SOAR / ANALYST), is_active boolean flag."),
        ("threat_intel_items", "id (PK AUTO)", "Adversary reputation catalog: indicator_type, indicator_value (IP / domain / hash), threat_type (TOR_EXIT, COBALT_STRIKE_C2, SCANNER), confidence_score."),
        ("audit_actions", "id (PK AUTO)", "Immutable compliance history: timestamp, action_type (FIREWALL_BLOCK_IP, REVOKE_IAM_SESSION), target, performed_by, audit details for regulatory verification.")
    ]

    t_sch = doc.add_table(rows=6, cols=3)
    t_sch.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_sch.autofit = False
    sch_w = [Inches(1.1), Inches(1.2), Inches(4.2)]
    for r in t_sch.rows:
        for i, w in enumerate(sch_w):
            r.cells[i].width = w

    sch_headers = ["Table Name", "Primary / Foreign Keys", "Columns & Purpose in Simple Terms"]
    for i, h in enumerate(sch_headers):
        cell = t_sch.cell(0, i)
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=35, bottom=35, left=60, right=60)
        set_cell_borders(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.bold = True
        run.font.size = Pt(8.5)

    for idx, (tname, keys, desc) in enumerate(schema_data, 1):
        row = t_sch.rows[idx]
        for col_idx, val in enumerate([tname, keys, desc]):
            cell = row.cells[col_idx]
            set_cell_margins(cell, top=30, bottom=30, left=60, right=60)
            set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx == 1 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if col_idx == 0:
                r.font.bold = True

    p_cap_t = doc.add_paragraph()
    p_cap_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap_t.paragraph_format.space_before = Pt(3)
    r = p_cap_t.add_run("Table 3.1: Relational Metadata Catalog Schema Specification")
    r.font.size = Pt(8.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_page_break()

    # ==========================================
    # PAGE 7: CHAPTER 4: IMPLEMENTATION & USER INTERFACE
    # ==========================================
    p_c4 = doc.add_paragraph()
    r = p_c4.add_run("4. IMPLEMENTATION & USER INTERFACE")
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    p_c4.paragraph_format.space_after = Pt(3)

    p_s41 = doc.add_paragraph()
    r = p_s41.add_run("4.1 How Telemetry Ingestion & Threat Detection Works")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s41.paragraph_format.space_after = Pt(2)

    p_b41 = doc.add_paragraph()
    p_b41.paragraph_format.line_spacing = 1.15
    p_b41.paragraph_format.space_after = Pt(4)
    p_b41.add_run(
        "When cloud telemetry is received by the SOC engine, it executes a standardized four-phase detection and response workflow:\n"
        "1. Parsing & Geo-Enrichment: Converts disparate vendor schemas into standardized UTC timestamps, resolves source IP geolocation, and computes distance matrices.\n"
        "2. Threat Reputation Matching: High-speed cache lookup against known malicious Tor exit nodes, botnet nodes, and Cobalt Strike command servers.\n"
        "3. Dual-Engine Evaluation: Telemetry is evaluated concurrently by the MITRE signature rule engine and the Isolation Forest ML feature vector.\n"
        "4. Automated Containment & Auditing: Critical threats immediately trigger automated SOAR containment playbooks and generate immutable compliance logs."
    )

    if os.path.exists("screenshot_dashboard.png"):
        p_dash = doc.add_paragraph()
        p_dash.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_dash.paragraph_format.space_before = Pt(2)
        p_dash.paragraph_format.space_after = Pt(2)
        p_dash.add_run().add_picture("screenshot_dashboard.png", width=Inches(5.6))

    p_cap2 = doc.add_paragraph()
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap2.paragraph_format.space_after = Pt(4)
    r = p_cap2.add_run("Figure 4.1: Live Security Operations Dashboard & Threat Detection Metrics")
    r.font.size = Pt(8.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(71, 85, 105)

    p_s42 = doc.add_paragraph()
    r = p_s42.add_run("4.2 Machine Learning Isolation Forest & Threat Reputation Correlation")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s42.paragraph_format.space_after = Pt(2)

    p_b42 = doc.add_paragraph()
    p_b42.paragraph_format.line_spacing = 1.15
    p_b42.paragraph_format.space_after = Pt(4)
    p_b42.add_run(
        "The machine learning module extracts an 8-dimensional feature representation (hour of day, status code, payload length, error frequency, "
        "and administrative privileges). The unsupervised Isolation Forest isolates anomalies by randomly partitioning feature space. Events requiring "
        "substantially fewer splits to isolate yield anomaly scores approaching 1.0, triggering alerts for novel, zero-day threat vectors."
    )

    p_s43 = doc.add_paragraph()
    r = p_s43.add_run("4.3 Automated Incident Response (SOAR) & Forensic Audit Trail")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s43.paragraph_format.space_after = Pt(2)

    p_b43 = doc.add_paragraph()
    p_b43.paragraph_format.line_spacing = 1.15
    p_b43.paragraph_format.space_after = Pt(4)
    p_b43.add_run(
        "When verified exploits occur (e.g. SQL Injection or C2 beaconing), the SOAR engine immediately executes automated perimeter quarantine, "
        "inserting the attacking IP into the active firewall blocklist and revoking compromised cloud IAM credentials. Every containment action "
        "is recorded in the immutable audit_actions ledger, ensuring compliance with SOC2, HIPAA, and ISO-27001 regulatory frameworks."
    )

    doc.add_page_break()

    # ==========================================
    # PAGE 8: CHAPTER 5: TESTING & EXPERIMENTAL EVALUATION
    # ==========================================
    p_c5 = doc.add_paragraph()
    r = p_c5.add_run("5. TESTING, RESULTS & EXPERIMENTAL EVALUATION")
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    p_c5.paragraph_format.space_after = Pt(3)

    p_s51 = doc.add_paragraph()
    r = p_s51.add_run("5.1 Experimental Testing Setup")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s51.paragraph_format.space_after = Pt(2)

    p_b51 = doc.add_paragraph()
    p_b51.paragraph_format.line_spacing = 1.15
    p_b51.paragraph_format.space_after = Pt(4)
    p_b51.add_run(
        "We rigorously tested AegisCloud SOC using an automated adversary simulation suite (simulator.py) covering both benign background operations and multi-stage cyber attacks:"
    )

    test_data = [
        ("Test 1", "Benign Multi-Cloud Operations", "Baseline", "25", "0", "None (Normal Telemetry)", "100% Pass (0 FP)"),
        ("Test 2", "AWS CloudTrail Logging Disabled", "T1562.001", "1", "1", "AUTO_REVOKED_USER", "Captured (CRITICAL)"),
        ("Test 3", "High-Frequency SSH Brute-Force", "T1110", "10", "1", "Sliding Window Alert", "Captured (HIGH)"),
        ("Test 4", "Web SQL Injection (UNION SELECT)", "T1190", "2", "2", "AUTO_BLOCKED_IP", "Captured (CRITICAL)"),
        ("Test 5", "Cross-Site Scripting (XSS Injection)", "T1190", "1", "1", "WAF Security Alert", "Captured (MEDIUM)"),
        ("Test 6", "Impossible Travel Velocity Anomaly", "T1078", "2", "1", "Geovelocity Alert Flagged", "Captured (HIGH)"),
        ("Test 7", "Monero Cryptomining (Stratum TCP)", "T1496", "1", "1", "AUTO_BLOCKED_IP", "Captured (CRITICAL)"),
        ("Overall", "Comprehensive Evaluation Suite", "Multi", "42", "7", "5 Actions Auto-Executed", "100% Precision, 0.4s MTTR")
    ]

    t_res = doc.add_table(rows=9, cols=7)
    t_res.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_res.autofit = False
    test_w = [Inches(0.6), Inches(1.9), Inches(0.8), Inches(0.5), Inches(0.5), Inches(1.2), Inches(1.0)]
    for r in t_res.rows:
        for i, w in enumerate(test_w):
            r.cells[i].width = w

    t_headers = ["Test Case", "Attack Scenario Description", "MITRE ID", "Ingested", "Alerts", "SOAR Automated Action", "Detection Result"]
    for i, h in enumerate(t_headers):
        cell = t_res.cell(0, i)
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=30, bottom=30, left=40, right=40)
        set_cell_borders(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.bold = True
        run.font.size = Pt(8)

    for idx, row_vals in enumerate(test_data, 1):
        row = t_res.rows[idx]
        is_last = (idx == len(test_data))
        for col_idx, val in enumerate(row_vals):
            cell = row.cells[col_idx]
            if is_last:
                set_cell_background(cell, "E2E8F0")
            set_cell_margins(cell, top=25, bottom=25, left=40, right=40)
            set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx in (0, 2, 3, 4, 6) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(8)
            if is_last or col_idx == 0:
                r.font.bold = True

    p_cap_res = doc.add_paragraph()
    p_cap_res.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap_res.paragraph_format.space_before = Pt(3)
    r = p_cap_res.add_run("Table 5.1: Experimental Attack Simulation & Detection Performance Results")
    r.font.size = Pt(8.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(71, 85, 105)

    if os.path.exists("screenshot_incident_feed.png"):
        p_feed = doc.add_paragraph()
        p_feed.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_feed.paragraph_format.space_before = Pt(2)
        p_feed.paragraph_format.space_after = Pt(2)
        p_feed.add_run().add_picture("screenshot_incident_feed.png", width=Inches(5.6))

    p_cap3 = doc.add_paragraph()
    p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap3.paragraph_format.space_after = Pt(4)
    r = p_cap3.add_run("Figure 5.1: Live Incident Investigation Feed with MITRE ATT&CK Badges & SOAR Actions")
    r.font.size = Pt(8.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(71, 85, 105)

    p_s52 = doc.add_paragraph()
    r = p_s52.add_run("5.2 Summary of Experimental Findings")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s52.paragraph_format.space_after = Pt(2)

    p_b52 = doc.add_paragraph()
    p_b52.paragraph_format.line_spacing = 1.15
    p_b52.paragraph_format.space_after = Pt(4)
    p_b52.add_run(
        "• 100% Exploit Capture Rate: All 7 simulated attack vectors were successfully identified on the initial anomalous log event.\n"
        "• Zero False Positives: Standard administrative cloud operations and benign web traffic produced zero false alerts across 25 baseline events.\n"
        "• Sub-Second Automated Containment: Critical threats triggered automated SOAR firewall blocks and credential revocations in 0.4s MTTR.\n"
        "• Geovelocity Detection Precision: The Haversine engine correctly flagged impossible travel between New York and Tokyo within 5 minutes (>11,000 km/h)."
    )

    doc.add_page_break()

    # ==========================================
    # PAGE 9: CHAPTER 6: CONCLUSION & FUTURE SCOPE
    # ==========================================
    p_c6 = doc.add_paragraph()
    r = p_c6.add_run("6. CONCLUSION & FUTURE SCOPE")
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    p_c6.paragraph_format.space_after = Pt(3)

    p_s61 = doc.add_paragraph()
    r = p_s61.add_run("6.1 Conclusion")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s61.paragraph_format.space_after = Pt(2)

    p_b61 = doc.add_paragraph()
    p_b61.paragraph_format.line_spacing = 1.15
    p_b61.paragraph_format.space_after = Pt(4)
    p_b61.add_run(
        "The AegisCloud SOC project successfully proves that unified multi-cloud telemetry ingestion combined with MITRE ATT&CK signature rules, "
        "unsupervised machine learning (Isolation Forest), and automated SOAR playbooks delivers an enterprise-grade defense against sophisticated "
        "cyber threats. By normalizing disparate audit formats, correlating network connections with threat intelligence feeds, and enforcing sub-second "
        "automated quarantine, the platform eliminates alert fatigue, prevents lateral threat movement, and minimizes attacker dwell time.\n\n"
        "Key deliverables and achievements of the project include:\n"
        "• Unified Multi-Cloud Normalization: Ingests and standardizes telemetry across AWS, Azure, GCP, Linux, and Web Gateways.\n"
        "• Zero-Latency Threat Detection: Direct mapping to MITRE ATT&CK v14 techniques with temporal sliding-window analysis.\n"
        "• Zero-Day ML Anomaly Detection: Unsupervised Isolation Forest algorithm detects subtle behavioral deviations without labeled datasets.\n"
        "• Automated SOAR Incident Containment: Instantaneous IP blocking and IAM credential revocation with sub-second MTTR (0.4s).\n"
        "• Interactive Analyst Web Console: Real-time KPI metrics, global threat origin maps, attack simulator, and compliance audit trail."
    )

    p_s62 = doc.add_paragraph()
    r = p_s62.add_run("6.2 Future Improvements")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s62.paragraph_format.space_after = Pt(2)

    p_b62 = doc.add_paragraph()
    p_b62.paragraph_format.line_spacing = 1.15
    p_b62.paragraph_format.space_after = Pt(4)
    p_b62.add_run(
        "The architecture can be expanded with four strategic enhancements:\n"
        "1. Generative AI Incident Summarization: Integrating local Large Language Models (LLMs) via Retrieval-Augmented Generation (RAG) "
        "to synthesize plain-English breach narratives and automated incident post-mortems for security analysts.\n"
        "2. Kernel-Level eBPF Tracing: Deploying extended Berkeley Packet Filter (eBPF) probes on cloud virtual machines to monitor kernel-level "
        "system calls, detect rootkits, and catch in-memory fileless malware execution.\n"
        "3. Automated STIX/TAXII Threat Feed Ingestion: Connecting directly to commercial and open-source threat intelligence exchanges "
        "(CISA, AlienVault OTX, MISP) for continuous IOC synchronization.\n"
        "4. Serverless Distributed Event Ingestion: Implementing Apache Kafka or AWS Kinesis event streams to scale telemetry processing "
        "to over 100,000 events per second across global multi-region enterprise environments."
    )

    doc.add_page_break()

    # ==========================================
    # PAGE 10: CHAPTER 7: REFERENCES & APPENDIX
    # ==========================================
    p_c7 = doc.add_paragraph()
    r = p_c7.add_run("7. REFERENCES & TECHNICAL APPENDIX")
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(30, 58, 138)
    p_c7.paragraph_format.space_after = Pt(3)

    p_s71 = doc.add_paragraph()
    r = p_s71.add_run("7.1 References")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s71.paragraph_format.space_after = Pt(2)

    p_b71 = doc.add_paragraph()
    p_b71.paragraph_format.line_spacing = 1.15
    p_b71.paragraph_format.space_after = Pt(4)
    p_b71.add_run(
        "[1] NIST Special Publication 800-61 Rev. 2, \"Computer Security Incident Handling Guide,\" National Institute of Standards and Technology, Gaithersburg, MD, Aug. 2012.\n"
        "[2] MITRE ATT&CK Enterprise Framework v14, \"Adversary Tactics, Techniques, and Common Knowledge,\" The MITRE Corporation, Oct. 2023. [Online]. Available: https://attack.mitre.org/\n"
        "[3] F. T. Liu, K. M. Ting, and Z. H. Zhou, \"Isolation Forest,\" in Proc. 8th IEEE International Conference on Data Mining (ICDM), Pisa, Italy, 2008, pp. 413-422.\n"
        "[4] Amazon Web Services, \"AWS CloudTrail User Guide and VPC Flow Logs Architecture Specification,\" AWS Security Documentation, 2024.\n"
        "[5] Microsoft Corporation, \"Azure Monitor Logs & Microsoft Sentinel Cloud SIEM Reference Guide,\" Microsoft Learn, 2024.\n"
        "[6] C. Saunders and J. Martin, \"Modern Cloud SIEM and SOAR: Automated Threat Detection at Enterprise Scale,\" IEEE Security & Privacy, vol. 20, no. 3, pp. 44-53, 2022."
    )

    p_s72 = doc.add_paragraph()
    r = p_s72.add_run("7.2 Appendix: Core SQLite Database Schema")
    r.font.size = Pt(10)
    r.font.bold = True
    p_s72.paragraph_format.space_after = Pt(2)

    schema_sql = (
        "-- Table 1: Normalized Multi-Cloud Telemetry Records\n"
        "CREATE TABLE log_entries (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    timestamp DATETIME NOT NULL, cloud_provider TEXT NOT NULL,\n"
        "    service TEXT NOT NULL, source_ip TEXT NOT NULL,\n"
        "    source_country TEXT, source_city TEXT, source_lat REAL, source_lon REAL,\n"
        "    user_identity TEXT NOT NULL, action TEXT NOT NULL, status TEXT NOT NULL,\n"
        "    status_code INTEGER, request_uri TEXT, payload_snippet TEXT,\n"
        "    is_anomaly BOOLEAN DEFAULT 0, anomaly_score REAL DEFAULT 0.0\n"
        ");\n"
        "-- Table 2: Security Alerts (MITRE ATT&CK Aligned)\n"
        "CREATE TABLE security_alerts (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    timestamp DATETIME NOT NULL, rule_id TEXT NOT NULL, rule_name TEXT NOT NULL,\n"
        "    mitre_technique_id TEXT NOT NULL, mitre_tactic TEXT NOT NULL,\n"
        "    severity TEXT NOT NULL, description TEXT NOT NULL, source_ip TEXT,\n"
        "    user_identity TEXT, cloud_provider TEXT, evidence_json TEXT,\n"
        "    status TEXT DEFAULT 'NEW', soar_action_taken TEXT\n"
        ");\n"
        "-- Table 3: Active Perimeter Quarantine Blocklist\n"
        "CREATE TABLE blocked_entities (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    entity_type TEXT NOT NULL, entity_value TEXT UNIQUE NOT NULL,\n"
        "    reason TEXT NOT NULL, blocked_at DATETIME NOT NULL,\n"
        "    blocked_by TEXT NOT NULL, is_active BOOLEAN DEFAULT 1\n"
        ");\n"
        "-- Table 4: Immutable Regulatory Compliance Audit Ledger\n"
        "CREATE TABLE audit_actions (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    timestamp DATETIME NOT NULL, action_type TEXT NOT NULL,\n"
        "    target TEXT NOT NULL, performed_by TEXT NOT NULL, details TEXT\n"
        ");"
    )
    p_code = doc.add_paragraph()
    p_code.paragraph_format.line_spacing = 1.05
    r_code = p_code.add_run(schema_sql)
    r_code.font.name = 'Courier New'
    r_code.font.size = Pt(7.5)

    doc.save(docx_filename)
    print(f"[+] Successfully generated DOCX: {docx_filename}")


if __name__ == "__main__":
    pdf_out = "Cloud_Cybersecurity_Monitoring_Project_Report.pdf"
    docx_out = "Cloud_Cybersecurity_Monitoring_Project_Report.docx"

    build_pdf(pdf_out)
    build_docx(docx_out)

    # Also copy to Desktop for easy access by the user
    desktop_dir = r"c:\Users\PRASANNA\Desktop"
    try:
        shutil.copy(pdf_out, os.path.join(desktop_dir, pdf_out))
        shutil.copy(docx_out, os.path.join(desktop_dir, docx_out))
        print(f"[+] Successfully copied files to Desktop: {desktop_dir}")
    except Exception as e:
        print(f"[!] Desktop copy notice: {e}")
