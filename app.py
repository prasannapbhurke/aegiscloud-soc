"""
AegisCloud SOC - Cloud-Based Cybersecurity Log Monitoring & Threat Detection System
Interactive Streamlit Dashboard
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
from datetime import datetime, timezone
from pathlib import Path

from core.engine import SOCEngine
from core.simulator import CloudSimulator
from core.database import SessionLocal
from core.models import LogEntry, SecurityAlert, BlockedEntity, AuditAction, ThreatIntelItem
from core.config import MITRE_TACTICS, MITRE_TECHNIQUES

# Page Config
st.set_page_config(
    page_title="AegisCloud | Cloud Cybersecurity SOC & SIEM",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-Tech Cyber SOC CSS
st.markdown("""
<style>
    /* Dark Cybersecurity SOC Palette */
    .stApp {
        background-color: #0b0f19;
        color: #f1f5f9;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    }
    
    /* Top Header Banner */
    .soc-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        padding: 24px 32px;
        border-radius: 12px;
        border: 1px solid #312e81;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .soc-title {
        font-size: 28px;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: #38bdf8;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .soc-subtitle {
        font-size: 14px;
        color: #94a3b8;
        margin-top: 6px;
    }
    .soc-badge-live {
        background: rgba(16, 185, 129, 0.15);
        border: 1px solid #10b981;
        color: #34d399;
        padding: 6px 14px;
        border-radius: 9999px;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.5px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }

    /* Metric Cards */
    .metric-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 10px;
        padding: 18px 20px;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .metric-card:hover {
        border-color: #38bdf8;
        transform: translateY(-2px);
    }
    .metric-val {
        font-size: 30px;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 4px;
    }
    .metric-label {
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        color: #94a3b8;
    }

    /* Severity Badges */
    .badge-critical {
        background: rgba(239, 68, 68, 0.2);
        color: #f87171;
        border: 1px solid #ef4444;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 11px;
    }
    .badge-high {
        background: rgba(249, 115, 22, 0.2);
        color: #fb923c;
        border: 1px solid #f97316;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 11px;
    }
    .badge-medium {
        background: rgba(234, 179, 8, 0.2);
        color: #facc15;
        border: 1px solid #eab308;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 11px;
    }
    .badge-low {
        background: rgba(56, 189, 248, 0.2);
        color: #38bdf8;
        border: 1px solid #38bdf8;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 11px;
    }
    .badge-mitre {
        background: rgba(147, 51, 234, 0.2);
        color: #c084fc;
        border: 1px solid #9333ea;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 11px;
        font-family: monospace;
    }

    /* Alert Row Container */
    .alert-box {
        background: #131b2e;
        border-left: 4px solid #ef4444;
        border-radius: 8px;
        padding: 16px 20px;
        margin-bottom: 12px;
        border-top: 1px solid #1e293b;
        border-right: 1px solid #1e293b;
        border-bottom: 1px solid #1e293b;
    }
    .alert-box.high {
        border-left-color: #f97316;
    }
    .alert-box.medium {
        border-left-color: #eab308;
    }
    .alert-box.low {
        border-left-color: #38bdf8;
    }

    /* Attack Trigger Box */
    .simulator-card {
        background: #111827;
        border: 1px solid #243046;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Engine and Simulator
@st.cache_resource
def get_soc_system():
    engine = SOCEngine()
    sim = CloudSimulator(engine)
    return engine, sim

engine, simulator = get_soc_system()

# Refresh helper
def refresh_data():
    st.rerun()

# Header Banner
st.markdown("""
<div class="soc-header">
    <div>
        <div class="soc-title">🛡️ AegisCloud SOC — Cloud Cybersecurity Monitoring & Threat Detection</div>
        <div class="soc-subtitle">Real-time Multi-Cloud SIEM, Rule-Based & ML Anomaly Detection, MITRE ATT&CK Matrix & SOAR Automation</div>
    </div>
    <div>
        <div class="soc-badge-live">● SOC ENGINE ONLINE</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Retrieve current metrics
stats = engine.get_stats()

# Metric Bar
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val">{stats['total_logs']}</div>
        <div class="metric-label">Total Logs Ingested</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val" style="color: #f87171;">{stats['active_threats']}</div>
        <div class="metric-label">Active Threats</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val" style="color: #ef4444;">{stats['critical_alerts']}</div>
        <div class="metric-label">Critical Incidents</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val" style="color: #fb923c;">{stats['high_alerts']}</div>
        <div class="metric-label">High Severity</div>
    </div>
    """, unsafe_allow_html=True)

with col5:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val" style="color: #34d399;">{stats['blocked_entities']}</div>
        <div class="metric-label">SOAR Quarantined</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# Navigation Tabs
tab_alerts, tab_analytics, tab_logs, tab_simulator, tab_soar, tab_guide = st.tabs([
    "🚨 Live Threats & Alerts",
    "🌍 Attack Map & Analytics",
    "📜 Multi-Cloud Logs",
    "⚡ Cloud Attack Simulator",
    "🛡️ SOAR Response Center",
    "📘 System Architecture"
])

# ==========================================
# TAB 1: LIVE THREATS & INCIDENT TRIAGE
# ==========================================
with tab_alerts:
    st.subheader("🚨 Real-Time Security Alerts & Incident Triage")
    
    # Filter Controls
    f_col1, f_col2, f_col3, f_col4 = st.columns([2, 2, 2, 1])
    with f_col1:
        sev_filter = st.multiselect("Filter Severity", ["CRITICAL", "HIGH", "MEDIUM", "LOW"], default=["CRITICAL", "HIGH", "MEDIUM", "LOW"])
    with f_col2:
        status_filter = st.selectbox("Status", ["All", "NEW", "INVESTIGATING", "MITIGATED", "FALSE_POSITIVE"])
    with f_col3:
        cloud_filter = st.selectbox("Cloud Environment", ["All", "AWS", "Azure", "GCP", "Linux Server", "Web / API Gateway"])
    with f_col4:
        st.write("")
        if st.button("🔄 Refresh Alerts", use_container_width=True):
            st.rerun()

    # Query Alerts
    session = SessionLocal()
    try:
        query = session.query(SecurityAlert).order_by(SecurityAlert.timestamp.desc())
        if sev_filter:
            query = query.filter(SecurityAlert.severity.in_(sev_filter))
        if status_filter != "All":
            query = query.filter(SecurityAlert.status == status_filter)
        if cloud_filter != "All":
            query = query.filter(SecurityAlert.cloud_provider == cloud_filter)
        
        alerts = query.limit(50).all()

        if not alerts:
            st.info("No security alerts matching the current filters. The environment is currently protected.")
        else:
            for alert in alerts:
                sev_class = alert.severity.lower()
                badge_html = f'<span class="badge-{sev_class}">{alert.severity}</span>'
                mitre_html = f'<span class="badge-mitre">{alert.mitre_technique_id} • {alert.mitre_tactic}</span>'
                
                with st.container():
                    st.markdown(f"""
                    <div class="alert-box {sev_class}">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                            <div style="display: flex; align-items: center; gap: 10px;">
                                {badge_html}
                                {mitre_html}
                                <span style="font-weight: 700; font-size: 16px; color: #f8fafc;">{alert.rule_name}</span>
                            </div>
                            <span style="font-size: 12px; color: #94a3b8; font-family: monospace;">{alert.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}</span>
                        </div>
                        <div style="color: #cbd5e1; font-size: 14px; margin-bottom: 10px;">
                            {alert.description}
                        </div>
                        <div style="display: flex; gap: 20px; font-size: 12px; color: #94a3b8; font-family: monospace; margin-bottom: 8px;">
                            <span>🌐 <b>Source IP:</b> {alert.source_ip or 'N/A'}</span>
                            <span>👤 <b>Target / User:</b> {alert.user_identity or 'N/A'}</span>
                            <span>☁️ <b>Provider:</b> {alert.cloud_provider or 'N/A'}</span>
                            <span>📌 <b>Status:</b> <span style="color: #38bdf8; font-weight: 600;">{alert.status}</span></span>
                            {f'<span>🛡️ <b>SOAR:</b> {alert.soar_action_taken}</span>' if alert.soar_action_taken else ''}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # Quick SOAR & Triage Action Row
                    act_col1, act_col2, act_col3, act_col4, act_col5 = st.columns([2, 2, 2, 2, 3])
                    with act_col1:
                        if alert.source_ip and st.button(f"🛡️ Block IP", key=f"blk_{alert.id}"):
                            engine.soar.block_ip(alert.source_ip, f"Manual quarantine from alert {alert.rule_id}", actor="SOC_ANALYST")
                            alert.soar_action_taken = f"BLOCKED_IP_{alert.source_ip}"
                            session.commit()
                            st.success(f"IP {alert.source_ip} blocked in firewall!")
                            st.rerun()
                    with act_col2:
                        if alert.user_identity and alert.user_identity != "anonymous" and st.button(f"🔑 Revoke IAM", key=f"rev_{alert.id}"):
                            engine.soar.revoke_user_identity(alert.user_identity, f"Manual revocation from alert {alert.rule_id}", actor="SOC_ANALYST")
                            alert.soar_action_taken = f"REVOKED_USER_{alert.user_identity}"
                            session.commit()
                            st.warning(f"IAM credentials revoked for {alert.user_identity}!")
                            st.rerun()
                    with act_col3:
                        if alert.status != "MITIGATED" and st.button("✅ Mitigate", key=f"mit_{alert.id}"):
                            alert.status = "MITIGATED"
                            session.commit()
                            st.rerun()
                    with act_col4:
                        if alert.status != "FALSE_POSITIVE" and st.button("⚠️ False Positive", key=f"fp_{alert.id}"):
                            alert.status = "FALSE_POSITIVE"
                            session.commit()
                            st.rerun()
                    with act_col5:
                        with st.expander("🔍 Forensic Evidence JSON"):
                            try:
                                ev_data = json.loads(alert.evidence_json or "{}")
                                st.json(ev_data)
                            except Exception:
                                st.text(alert.evidence_json)
                    st.write("---")
    finally:
        session.close()

# ==========================================
# TAB 2: ATTACK MAP & VISUAL ANALYTICS
# ==========================================
with tab_analytics:
    st.subheader("🌍 Global Attack Vectors & Multi-Cloud Threat Intelligence Analytics")

    session = SessionLocal()
    try:
        # Load Logs into DataFrame
        logs_query = session.query(LogEntry).order_by(LogEntry.timestamp.desc()).limit(300)
        logs_df = pd.read_sql(logs_query.statement, session.bind)
        
        # Load Alerts into DataFrame
        alerts_query = session.query(SecurityAlert).order_by(SecurityAlert.timestamp.desc()).limit(200)
        alerts_df = pd.read_sql(alerts_query.statement, session.bind)
    finally:
        session.close()

    if not logs_df.empty:
        # 1. Geo Threat Map
        geo_df = logs_df.dropna(subset=['source_lat', 'source_lon']).copy()
        if not geo_df.empty:
            # Aggregate events by location
            geo_agg = geo_df.groupby(['source_country', 'source_city', 'source_lat', 'source_lon', 'cloud_provider']).agg(
                event_count=('id', 'count'),
                anomalies=('is_anomaly', 'sum')
            ).reset_index()

            fig_map = px.scatter_geo(
                geo_agg,
                lat='source_lat',
                lon='source_lon',
                color='event_count',
                size='event_count',
                hover_name='source_city',
                hover_data=['source_country', 'cloud_provider', 'anomalies'],
                projection='natural earth',
                title="🗺️ Geographic Distribution of Ingested Telemetry & Adversary Origin",
                color_continuous_scale=px.colors.sequential.Plasma,
                template="plotly_dark"
            )
            fig_map.update_geos(
                bgcolor='#0b0f19',
                showcountries=True,
                countrycolor='#334155',
                showcoastlines=True,
                coastlinecolor='#334155',
                landcolor='#111827',
                showocean=True,
                oceancolor='#090d16'
            )
            fig_map.update_layout(
                paper_bgcolor='#0b0f19',
                plot_bgcolor='#0b0f19',
                margin=dict(l=0, r=0, t=40, b=0),
                height=420
            )
            st.plotly_chart(fig_map, use_container_width=True)

        # 2. Charts Row
        c1, c2 = st.columns(2)
        with c1:
            # Severity Distribution
            if not alerts_df.empty and 'severity' in alerts_df.columns:
                sev_counts = alerts_df['severity'].value_counts().reset_index()
                sev_counts.columns = ['Severity', 'Count']
                color_map = {
                    'CRITICAL': '#ef4444',
                    'HIGH': '#f97316',
                    'MEDIUM': '#eab308',
                    'LOW': '#38bdf8'
                }
                fig_sev = px.pie(
                    sev_counts,
                    names='Severity',
                    values='Count',
                    title="🎯 Threat Alert Severity Breakdown",
                    hole=0.45,
                    color='Severity',
                    color_discrete_map=color_map,
                    template="plotly_dark"
                )
                fig_sev.update_layout(paper_bgcolor='#111827', plot_bgcolor='#111827', margin=dict(t=40, b=20, l=20, r=20))
                st.plotly_chart(fig_sev, use_container_width=True)
            else:
                st.info("No alert severity data available yet.")

        with c2:
            # Cloud Provider Target Distribution
            prov_counts = logs_df['cloud_provider'].value_counts().reset_index()
            prov_counts.columns = ['Cloud Provider', 'Logs']
            fig_prov = px.bar(
                prov_counts,
                x='Cloud Provider',
                y='Logs',
                title="☁️ Multi-Cloud Telemetry Volume",
                color='Cloud Provider',
                color_discrete_sequence=['#38bdf8', '#818cf8', '#a855f7', '#34d399', '#f43f5e'],
                template="plotly_dark"
            )
            fig_prov.update_layout(paper_bgcolor='#111827', plot_bgcolor='#111827', showlegend=False, margin=dict(t=40, b=20, l=20, r=20))
            st.plotly_chart(fig_prov, use_container_width=True)

        # 3. MITRE ATT&CK Tactics Breakdown
        if not alerts_df.empty and 'mitre_tactic' in alerts_df.columns:
            st.write("")
            tactic_counts = alerts_df['mitre_tactic'].value_counts().reset_index()
            tactic_counts.columns = ['MITRE ATT&CK Tactic', 'Alert Count']
            fig_tactic = px.bar(
                tactic_counts,
                x='Alert Count',
                y='MITRE ATT&CK Tactic',
                orientation='h',
                title="🛡️ MITRE ATT&CK Tactics Detected",
                color='Alert Count',
                color_continuous_scale=px.colors.sequential.Viridis,
                template="plotly_dark"
            )
            fig_tactic.update_layout(paper_bgcolor='#111827', plot_bgcolor='#111827', margin=dict(t=40, b=20, l=20, r=20), height=300)
            st.plotly_chart(fig_tactic, use_container_width=True)
    else:
        st.info("Ingesting logs to build analytics visualizations...")

# ==========================================
# TAB 3: MULTI-CLOUD LOG EXPLORER
# ==========================================
with tab_logs:
    st.subheader("📜 Centralized Cloud Log Explorer & Search")
    
    col_s1, col_s2, col_s3, col_s4 = st.columns([3, 2, 2, 1])
    with col_s1:
        search_query = st.text_input("🔍 Search query (IP, user, URI, action, payload)", "")
    with col_s2:
        prov_select = st.selectbox("Cloud Filter", ["All", "AWS", "Azure", "GCP", "Linux Server", "Web / API Gateway"])
    with col_s3:
        status_sel = st.selectbox("Log Status", ["All", "SUCCESS", "FAILURE"])
    with col_s4:
        only_anomalies = st.checkbox("Only Anomaly", False)

    session = SessionLocal()
    try:
        q = session.query(LogEntry).order_by(LogEntry.timestamp.desc())
        if prov_select != "All":
            q = q.filter(LogEntry.cloud_provider == prov_select)
        if status_sel != "All":
            q = q.filter(LogEntry.status == status_sel)
        if only_anomalies:
            q = q.filter(LogEntry.is_anomaly == True)
        if search_query:
            sq = f"%{search_query}%"
            q = q.filter(
                (LogEntry.source_ip.like(sq)) |
                (LogEntry.user_identity.like(sq)) |
                (LogEntry.action.like(sq)) |
                (LogEntry.payload_snippet.like(sq)) |
                (LogEntry.request_uri.like(sq))
            )
        
        filtered_logs = q.limit(100).all()

        if filtered_logs:
            # Build display table
            table_data = []
            for l in filtered_logs:
                table_data.append({
                    "ID": l.id,
                    "Timestamp (UTC)": l.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    "Cloud": l.cloud_provider,
                    "Service": l.service,
                    "IP Address": l.source_ip,
                    "Location": f"{l.source_city}, {l.source_country}",
                    "User / Identity": l.user_identity,
                    "Action": l.action,
                    "Status": l.status,
                    "Anomaly?": "🚨 Anomaly" if l.is_anomaly else "Normal",
                    "Score": f"{l.anomaly_score:.2f}"
                })
            df_display = pd.DataFrame(table_data)
            st.dataframe(df_display, use_container_width=True, height=450)

            # Export Button
            csv_data = df_display.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export Filtered Logs (CSV)",
                data=csv_data,
                file_name="aegiscloud_logs_export.csv",
                mime="text/csv"
            )

            # Log Inspector
            st.write("---")
            st.subheader("🔍 Deep Log Payload Inspector")
            selected_log_id = st.selectbox("Select Log ID to inspect raw telemetry:", [l.id for l in filtered_logs])
            selected_log = next((l for l in filtered_logs if l.id == selected_log_id), None)
            if selected_log:
                ins_c1, ins_c2 = st.columns(2)
                with ins_c1:
                    st.markdown("**Structured Log Metadata:**")
                    st.write({
                        "id": selected_log.id,
                        "timestamp": selected_log.timestamp.isoformat(),
                        "cloud_provider": selected_log.cloud_provider,
                        "service": selected_log.service,
                        "source_ip": selected_log.source_ip,
                        "geo": f"{selected_log.source_city}, {selected_log.source_country} ({selected_log.source_lat}, {selected_log.source_lon})",
                        "user_identity": selected_log.user_identity,
                        "action": selected_log.action,
                        "status": selected_log.status,
                        "status_code": selected_log.status_code,
                        "request_uri": selected_log.request_uri,
                        "user_agent": selected_log.user_agent,
                        "is_anomaly": selected_log.is_anomaly,
                        "anomaly_score": selected_log.anomaly_score
                    })
                with ins_c2:
                    st.markdown("**Raw Log & Payload Content:**")
                    st.code(selected_log.raw_log or "N/A", language="json")
                    if selected_log.payload_snippet:
                        st.markdown("**Payload Snippet:**")
                        st.code(selected_log.payload_snippet)
        else:
            st.info("No logs found matching search criteria.")
    finally:
        session.close()

# ==========================================
# TAB 4: CLOUD ATTACK SIMULATOR
# ==========================================
with tab_simulator:
    st.subheader("⚡ Cloud Cybersecurity Attack Simulator & Threat Generation")
    st.markdown("""
    Use these controls to simulate sophisticated real-world cyber adversary attacks across AWS, Azure, GCP, Linux, and Web Applications.
    Observe how the **Rule Engine**, **Threat Intelligence Feed**, and **Isolation Forest Machine Learning** detect threats in real-time.
    """)

    sim_col1, sim_col2 = st.columns(2)

    with sim_col1:
        st.markdown("### 🎯 Cloud Infrastructure & Identity Attacks")
        
        # 1. AWS CloudTrail Tampering
        st.markdown("""
        <div class="simulator-card">
            <b>1. AWS CloudTrail Evasion (StopLogging)</b><br>
            <span style="font-size: 13px; color: #94a3b8;">MITRE T1562.001: Adversary uses stolen admin credentials to turn off audit logging and blind security analysts.</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch CloudTrail Tampering Attack"):
            res = simulator.simulate_attack_aws_tampering()
            st.success(f"Attack Ingested! Alerts triggered: {res['alerts_triggered']} (Anomaly score: {res['anomaly_score']})")
            st.rerun()

        # 2. AWS IAM Privilege Escalation
        st.markdown("""
        <div class="simulator-card">
            <b>2. AWS IAM Privilege Escalation</b><br>
            <span style="font-size: 13px; color: #94a3b8;">MITRE T1098: Attacker attaches AdministratorAccess policy to an unauthorized backdoor IAM role.</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch IAM Privilege Escalation"):
            res = simulator.simulate_attack_iam_privesc()
            st.success(f"Attack Ingested! Alerts triggered: {res['alerts_triggered']}")
            st.rerun()

        # 3. Impossible Travel Anomaly
        st.markdown("""
        <div class="simulator-card">
            <b>3. Impossible Travel Velocity Anomaly</b><br>
            <span style="font-size: 13px; color: #94a3b8;">MITRE T1078: User logs in from New York, then 5 minutes later logs in from Tokyo (Velocity > 100,000 km/h).</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch Impossible Travel Anomaly"):
            res = simulator.simulate_attack_impossible_travel()
            st.success(f"Simulated sequential logins from NY and Tokyo! Alerts triggered.")
            st.rerun()

        # 4. Cryptomining Malware
        st.markdown("""
        <div class="simulator-card">
            <b>4. Monero Cryptomining Resource Hijacking</b><br>
            <span style="font-size: 13px; color: #94a3b8;">MITRE T1496: Compromised EC2 instance connects to external Stratum mining pool.</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch Cryptominer Traffic Simulation"):
            res = simulator.simulate_attack_cryptominer()
            st.success(f"Cryptominer traffic sent! Alerts triggered: {res['alerts_triggered']}")
            st.rerun()

    with sim_col2:
        st.markdown("### 🌐 Web Application & Network Attacks")

        # 5. SSH Brute Force Storm
        st.markdown("""
        <div class="simulator-card">
            <b>5. SSH Brute-Force Password Storm</b><br>
            <span style="font-size: 13px; color: #94a3b8;">MITRE T1110: Foreign scanner launches rapid burst of failed dictionary logins on port 22.</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch SSH Brute-Force Wave"):
            res = simulator.simulate_attack_ssh_brute_force()
            st.success(f"Dispatched 5 rapid failed login attempts! Auto-quarantined via SOAR.")
            st.rerun()

        # 6. SQL Injection
        st.markdown("""
        <div class="simulator-card">
            <b>6. Web Application SQL Injection (UNION SELECT)</b><br>
            <span style="font-size: 13px; color: #94a3b8;">MITRE T1190: Exploits API Gateway endpoint with SQL syntax to exfiltrate database credentials.</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch Web SQL Injection Attack"):
            res = simulator.simulate_attack_sqli()
            st.success(f"SQLi payload dispatched! Threat Intel + Rule engine triggered.")
            st.rerun()

        # 7. Cross-Site Scripting (XSS)
        st.markdown("""
        <div class="simulator-card">
            <b>7. Stored Cross-Site Scripting (XSS)</b><br>
            <span style="font-size: 13px; color: #94a3b8;">MITRE T1190: Injects JavaScript payload into web comment field to hijack session cookies.</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch XSS Attack Payload"):
            res = simulator.simulate_attack_xss()
            st.success(f"XSS payload dispatched! Rule-based WAF alert triggered.")
            st.rerun()

        # 8. Benign Traffic Generator
        st.markdown("""
        <div class="simulator-card">
            <b>8. Benign Multi-Cloud Enterprise Telemetry</b><br>
            <span style="font-size: 13px; color: #94a3b8;">Generates 10 realistic normal background operations across AWS, Azure, GCP, and Linux.</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🟢 Generate 10 Benign Cloud Logs"):
            for _ in range(10):
                simulator.generate_benign_event()
            st.success("Generated 10 normal cloud events successfully!")
            st.rerun()

# ==========================================
# TAB 5: SOAR AUTOMATION & BLOCKLIST CENTER
# ==========================================
with tab_soar:
    st.subheader("🛡️ Security Orchestration, Automation, and Response (SOAR)")
    st.markdown("""
    When critical threats occur, AegisCloud automatically triggers **SOAR Playbooks** to isolate malicious IPs,
    revoke compromised IAM credentials, and quarantine workloads before data loss occurs.
    """)

    soar_col1, soar_col2 = st.columns([3, 2])

    with soar_col1:
        st.markdown("### ⛔ Active Quarantined Entities (Firewall & IAM Blocklist)")
        session = SessionLocal()
        try:
            blocked_items = session.query(BlockedEntity).filter(BlockedEntity.is_active == True).order_by(BlockedEntity.blocked_at.desc()).all()
            if blocked_items:
                for b in blocked_items:
                    b_col1, b_col2, b_col3 = st.columns([3, 4, 1])
                    with b_col1:
                        st.markdown(f"**`{b.entity_type}`:** `{b.entity_value}`")
                        st.caption(f"Blocked at: {b.blocked_at.strftime('%Y-%m-%d %H:%M:%S')}")
                    with b_col2:
                        st.write(b.reason)
                        st.caption(f"Enforced by: **{b.blocked_by}**")
                    with b_col3:
                        if st.button("Unblock", key=f"unblock_{b.id}"):
                            engine.soar.unblock_entity(b.id)
                            st.success(f"Unblocked {b.entity_value}!")
                            st.rerun()
                    st.write("---")
            else:
                st.info("No entities are currently quarantined.")
        finally:
            session.close()

    with soar_col2:
        st.markdown("### ➕ Manual Quarantine Tool")
        with st.form("manual_block_form"):
            e_type = st.selectbox("Entity Type", ["IP", "USER_ACCOUNT"])
            e_val = st.text_input("Entity Target (e.g. 203.0.113.50 or contractor_alice)")
            e_reason = st.text_input("Reason for Quarantine", "Suspicious reconnaissance or compromised token")
            submit_block = st.form_submit_button("🚨 Enforce Quarantine")
            if submit_block and e_val:
                if e_type == "IP":
                    engine.soar.block_ip(e_val, e_reason, actor="SOC_ANALYST")
                else:
                    engine.soar.revoke_user_identity(e_val, e_reason, actor="SOC_ANALYST")
                st.success(f"Successfully quarantined {e_type} '{e_val}'!")
                st.rerun()

    # Audit Trail of SOAR Actions
    st.write("---")
    st.subheader("📋 SOAR Audit Trail & Compliance Action Log")
    session = SessionLocal()
    try:
        audits = session.query(AuditAction).order_by(AuditAction.timestamp.desc()).limit(20).all()
        if audits:
            audit_records = []
            for a in audits:
                audit_records.append({
                    "Timestamp (UTC)": a.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    "Action Type": a.action_type,
                    "Target": a.target,
                    "Performed By": a.performed_by,
                    "Details": a.details
                })
            st.dataframe(pd.DataFrame(audit_records), use_container_width=True)
        else:
            st.info("No SOAR audit actions logged yet.")
    finally:
        session.close()

# ==========================================
# TAB 6: SYSTEM ARCHITECTURE
# ==========================================
with tab_guide:
    st.subheader("📘 System Architecture & Technical Overview")
    
    st.markdown("""
    ### How AegisCloud Works
    AegisCloud is an enterprise-grade Cloud Security Information & Event Management (**SIEM**) and Security Orchestration, Automation, and Response (**SOAR**) platform.
    
    #### 1. Multi-Cloud Log Ingestion Pipeline
    Ingests real-time structured telemetry from:
    - **AWS CloudTrail & VPC Flow Logs**: Identity management, API calls, S3 permissions, security group modifications.
    - **Azure Activity Logs & Virtual Machines**: Role assignments, resource provisioning.
    - **Google Cloud Platform (GCP) Audit Logs**: IAM policy changes, BigQuery jobs.
    - **Linux Auth & SSH Telemetry**: Failed password attempts, privilege escalation via sudo, SSH key authorizations.
    - **Web Application Firewalls & NGINX**: SQL injection payloads, XSS attacks, path traversals.

    #### 2. Hybrid Threat Detection Engine
    - **Signature & Rule-Based Detection**: Maps directly to the **MITRE ATT&CK Framework** (T1110, T1078, T1190, T1098, T1562, T1530, T1496).
    - **Machine Learning Anomaly Detection**: Unsupervised `IsolationForest` analyzes behavioral features (timing, payload length, status anomalies, admin flags) to detect zero-day threats.
    - **Threat Intelligence Correlation**: Real-time cross-referencing against global threat feeds (Tor exit nodes, C2 command servers, scanner botnets).

    #### 3. Automated Incident Response (SOAR)
    - High-confidence critical exploits immediately trigger automated firewall blocks and IAM credential revocations to contain attacks in under 50 milliseconds.
    """)

