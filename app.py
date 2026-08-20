import os
import pandas as pd
from git import Repo
from radon.complexity import cc_visit
import streamlit as st
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import requests
import json
import google.genai as genai
import plotly.express as px
import plotly.graph_objects as go
import shutil
import time
import sqlite3
from fpdf import FPDF
from datetime import datetime, timedelta

# --- Database Initialization ---
def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  repo_url TEXT, 
                  repo_name TEXT, 
                  timestamp TEXT, 
                  avg_risk REAL, 
                  critical_files INTEGER)''')
    conn.commit()
    conn.close()

def save_scan(repo_url, avg_risk, critical_files):
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    # Use Indian Standard Time (UTC+5:30)
    ist_time = (datetime.utcnow() + timedelta(hours=5, minutes=30)).strftime('%Y-%m-%d %H:%M:%S')
    
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("INSERT INTO history (repo_url, repo_name, avg_risk, critical_files, timestamp) VALUES (?, ?, ?, ?, ?)", 
              (repo_url, repo_name, avg_risk, critical_files, ist_time))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect('history.db')
    try:
        df = pd.read_sql_query("SELECT id, repo_name, avg_risk, critical_files, timestamp FROM history ORDER BY id DESC LIMIT 10", conn)
    except:
        df = pd.DataFrame()
    conn.close()
    return df

def delete_scan(scan_id):
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("DELETE FROM history WHERE id = ?", (int(scan_id),))
    conn.commit()
    conn.close()

def clear_all_history():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("DELETE FROM history")
    conn.commit()
    conn.close()

init_db()

# --- Configuration & Cyber-Tech Theme ---
st.set_page_config(
    page_title="GitHelp - AI Driven Technical Dept Analyzer", 
    layout="wide", 
    initial_sidebar_state="expanded",
    page_icon="🛡️"
)

# --- Professional Cyber-Tech CSS Theme ---
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    
    /* === INSTITUTIONAL GRADE THEME === */
    :root {
        --bg-primary: #F6F6F2;
        --bg-card: #FFFFFF;
        --accent-primary: #388087;
        --accent-secondary: #6FB3B8;
        --border-color: #BADFE7;
        --text-primary: #388087;
        --text-secondary: #388087;
        --success-bg: #C2EDCE;
        --sidebar-bg: #388087;
        --sidebar-text: #FFFFFF;
        --sidebar-text-muted: #C2EDCE;
    }

    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
    }
    
    /* Main App Background */
    .stApp {
        background-color: var(--bg-primary);
        color: var(--text-primary);
    }
    
    /* === SIDEBAR STYLING === */
    [data-testid="stSidebar"] {
        background-color: var(--sidebar-bg) !important;
        border-right: 1px solid var(--accent-secondary) !important;
    }
    
    [data-testid="stSidebarNav"] {
        background-color: transparent !important;
    }

    [data-testid="stSidebar"] * {
        color: var(--sidebar-text) !important;
    }

    [data-testid="stSidebar"] h1 {
        font-size: 1.25rem !important;
        font-weight: 600 !important;
        margin-bottom: 2rem !important;
    }
    
    [data-testid="stSidebar"] .stTextInput > label,
    [data-testid="stSidebar"] .stSelectbox > label {
        color: var(--sidebar-text-muted) !important;
        font-weight: 500;
        font-size: 13px !important;
    }
    
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--accent-secondary) !important;
        border-radius: 6px !important;
        color: var(--text-primary) !important;
        padding: 6px 12px !important;
    }
    
    [data-testid="stSidebar"] button {
        background-color: var(--bg-card) !important;
        color: var(--accent-primary) !important;
        font-weight: 600 !important;
        border-radius: 6px !important;
        padding: 0.5rem 1rem !important;
        border: 1px solid var(--border-color) !important;
        width: 100% !important;
    }
    
    [data-testid="stSidebar"] button:hover {
        background-color: var(--accent-secondary) !important;
        color: var(--bg-card) !important;
    }
    
    /* === METRIC CARDS === */
    [data-testid="stMetricValue"] {
        color: var(--text-primary) !important;
        font-size: 28px !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: var(--text-primary) !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stMetric"] {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        padding: 1.25rem !important;
        box-shadow: none !important;
    }
    
    /* === HEADERS === */
    h1 {
        color: var(--accent-primary) !important;
        font-weight: 600 !important;
        font-size: 1.8rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    h2, h3 {
        color: var(--accent-primary) !important;
        font-weight: 600 !important;
        margin-top: 2rem !important;
    }
    
    /* === TABLE STYLING === */
    [data-testid="stDataFrame"] {
        border: 1px solid var(--border-color) !important;
        border-radius: 6px !important;
    }
    
    [data-testid="stDataFrame"] thead th {
        background-color: var(--accent-primary) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        padding: 12px !important;
        border-bottom: 1px solid var(--border-color) !important;
    }
    
    [data-testid="stDataFrame"] tbody td {
        background-color: var(--bg-card) !important;
        color: var(--text-primary) !important;
        border-bottom: 1px solid var(--border-color) !important;
        background-clip: padding-box;
    }
    
    [data-testid="stDataFrame"] tbody tr:nth-child(even) td {
        background-color: var(--bg-primary) !important;
    }
    
    /* === AI AUDIT SECTION === */
    .ai-card {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        padding: 1.5rem !important;
        color: var(--text-primary) !important;
        box-shadow: none !important;
    }
    
    .ai-card-header {
        color: var(--accent-primary) !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        border-bottom: 1px solid var(--border-color) !important;
        margin-bottom: 1rem !important;
        padding-bottom: 0.5rem !important;
    }
    
    .ai-card-content code {
        font-family: 'JetBrains Mono', monospace !important;
        background-color: var(--bg-primary) !important;
        padding: 0.2rem 0.4rem !important;
        border-radius: 4px !important;
        color: var(--accent-primary) !important;
    }
    
    /* === BUTTONS (Main) === */
    .stButton > button,
    [data-testid="stDownloadButton"] > button {
        background-color: var(--accent-secondary) !important;
        color: #FFFFFF !important;
        border: 1px solid var(--accent-secondary) !important;
        border-radius: 6px !important;
        font-weight: 500 !important;
        padding: 0.5rem 1rem !important;
        box-shadow: none !important;
        width: auto !important;
    }
    
    .stButton > button:hover,
    [data-testid="stDownloadButton"] > button:hover {
        background-color: var(--accent-primary) !important;
        border-color: var(--accent-primary) !important;
    }

    .stButton > button[kind="primary"] {
        background-color: var(--accent-primary) !important;
        color: #FFFFFF !important;
        border: none !important;
    }
    
    /* === MISC === */
    header[data-testid="stHeader"] {
        background-color: transparent !important;
    }
    
    hr {
        border-color: var(--border-color) !important;
    }
    
    .stSuccess { background-color: var(--success-bg) !important; color: var(--text-primary) !important; border: 1px solid var(--accent-secondary) !important; }
    .stInfo { background-color: var(--border-color) !important; color: var(--text-primary) !important; border: 1px solid var(--accent-secondary) !important; }
    
    /* History Item in Sidebar */
    .history-item {
        background-color: var(--sidebar-bg) !important;
        border: 1px solid var(--accent-secondary) !important;
        border-radius: 6px !important;
        padding: 10px !important;
        margin-bottom: 8px !important;
        color: var(--sidebar-text) !important;
    }
    .history-item b {
        color: var(--success-bg) !important;
    }
    .history-item small {
        color: var(--sidebar-text-muted) !important;
    }

    /* Sidebar Delete Button specifics */
    [data-testid="stSidebar"] div[class*="stHorizontalBlock"] button {
        background-color: transparent !important;
        border: none !important;
        color: #FFB3B3 !important; /* Subtle Red */
        font-size: 1.2rem !important;
        margin-top: 14px !important;
        padding: 0 !important;
        width: 35px !important;
        height: 35px !important;
        border-radius: 50% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: none !important;
    }
    
    [data-testid="stSidebar"] div[class*="stHorizontalBlock"] button:hover {
        background-color: rgba(255, 255, 255, 0.1) !important;
        color: #FFFFFF !important;
        border: none !important;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Gemini AI Function ---
def ask_gemini(file_content, file_name):
    # Limit code size to stay within API token limits
    code_snippet = file_content[:4000]

    prompt = f"""You are a senior software engineer performing a professional code review. Analyze the following code file and provide constructive feedback.

File: {file_name}

Code:
{code_snippet}

Please provide a concise code review (max 200 words) covering:
1. **Code Quality** — highlight specific lines or patterns that could be improved (include code snippets)
2. **Potential Issues** — identify bugs, edge cases, or risky patterns (include code snippets)
3. **Technical Debt** — areas that may cause maintenance problems over time (include code snippets)
4. **Recommendations** — concrete suggestions with example code fixes

Focus on actionable feedback. Be specific and include code examples."""

    try:
        # Configure Gemini with the API key from Streamlit secrets
        api_key = st.secrets.get("GEMINI_API_KEY", "")
        if not api_key or api_key == "your-gemini-api-key-here":
            return (
                "⚠️ **Gemini API key not configured.**\n\n"
                "**For local use:** Add your key to `.streamlit/secrets.toml`\n"
                "**For Streamlit Cloud:** Go to App Settings → Secrets and add:\n"
                "```\nGEMINI_API_KEY = \"your-key-here\"\n```\n"
                "Get a free key at [aistudio.google.com](https://aistudio.google.com)"
            )

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )
        return response.text if response.text else "⚠️ No response received from AI"

    except Exception as e:
        error_msg = str(e)
        if "API_KEY_INVALID" in error_msg or "invalid" in error_msg.lower():
            return "❌ Invalid Gemini API key. Please check your key at [aistudio.google.com](https://aistudio.google.com)"
        elif "quota" in error_msg.lower():
            return "⏱️ Daily quota exceeded (1,500 free requests/day). Try again tomorrow or upgrade your Gemini plan."
        else:
            return f"❌ Gemini Error: {error_msg}"

# --- Complexity Helper for Non-Python Languages ---
def get_proxy_complexity(code, ext):
    # Control flow keywords that indicate complexity
    keywords = ['if ', 'else ', 'for ', 'while ', 'switch ', 'case ', '&&', '||', 'catch', 'try', 
                'elif ', 'foreach ', 'goto ', 'except ']
    
    count = 0
    code_lower = code.lower()
    for kw in keywords:
        count += code_lower.count(kw)
    
    # Weighted baseline: (Keywords / 5) + (LOC / 100)
    # This ensures a non-zero complexity that scales with logic and size
    loc = len(code.splitlines())
    cc = (count / 5) + (loc / 100) + 1
    return round(cc, 1)

# --- Repo Analysis Function with Progress Bar ---
def analyze_repo(url, progress_bar, status_text):
    repo_name = url.split("/")[-1].replace(".git", "")
    base_path = os.path.join(os.getcwd(), "cloned_repos")
    if not os.path.exists(base_path): 
        os.makedirs(base_path)
    path = os.path.join(base_path, repo_name)
    
    # Clean up existing repo if corrupted
    if os.path.exists(path):
        try: 
            Repo(path)
        except: 
            shutil.rmtree(path, ignore_errors=True)
    
    # Clone repository with progress
    if not os.path.exists(path):
        status_text.text("🔄 Cloning repository...")
        progress_bar.progress(10)
        Repo.clone_from(url, path)
        progress_bar.progress(30)
    else:
        progress_bar.progress(30)
    
    status_text.text("� Deep scanning directories...")
    progress_bar.progress(40)
    
    repo_obj = Repo(path)
    data = []
    
    ignored_dirs = {'.git', 'node_modules', '__pycache__', 'venv', '.venv', 'dist', 'build', '.vscode', '.idea', 'vendor'}
    supported_exts = {'.html', '.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.cpp', '.c', '.cs', '.go', '.php', '.rb'}
    
    # Walk through files with pruning
    all_files = []
    for root, dirs, files in os.walk(path):
        # Prune ignored directories in-place
        dirs[:] = [d for d in dirs if d not in ignored_dirs]
        
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in supported_exts:
                all_files.append((root, file, ext))
    total_files = len(all_files)
    if total_files == 0:
        return pd.DataFrame(), path
        
    for idx, (root, file, ext) in enumerate(all_files):
        f_path = os.path.join(root, file)
        rel_path = os.path.relpath(f_path, path)
        
        # Update progress text with current file
        status_text.text(f"🧪 Auditing: {file}")
        
        try:
            with open(f_path, 'r', encoding='utf-8', errors='ignore') as f:
                code = f.read()
            
            loc = len(code.splitlines())
            if loc == 0: continue
            
            # Smart Complexity Logic
            if ext == '.py':
                try:
                    v = cc_visit(code)
                    cc = sum([c.complexity for c in v]) / len(v) if v else 1.0
                except:
                    cc = get_proxy_complexity(code, ext)
            else:
                cc = get_proxy_complexity(code, ext)
            
            commits = len(list(repo_obj.iter_commits(paths=rel_path)))
            
            # Risk Formula Update: (Complexity * 5) + (Commits * 4) + (LOC / 50)
            risk = min(((cc/20 * 40) + (commits/100 * 30) + (loc / 2000 * 30)), 100)
            
            data.append({
                'File': rel_path, 
                'Ext': ext, 
                'Complexity': round(cc, 1), 
                'Commits': commits, 
                'LOC': loc, 
                'Risk': round(risk, 1)
            })
        except: 
            continue
        
        # Update progress bar
        progress = 40 + int((idx / total_files) * 50)
        progress_bar.progress(min(progress, 90))
    
    progress_bar.progress(100)
    status_text.text("✅ Analysis complete!")
    time.sleep(0.5)
    
    return pd.DataFrame(data), path

# --- Sidebar ---
with st.sidebar:
    st.markdown("# 🛡️GitHelp")
    st.markdown("---")
    st.markdown("### Repository Scanner")
    repo_url = st.text_input("GitHub Repository URL", placeholder="https://github.com/user/repo")
    analyze_btn = st.button("🚀 Start Analysis")
    
    st.markdown("---")
    st.markdown("### 🕒 Scan History")
    hist_df = get_history()
    if not hist_df.empty:
        for idx, row in hist_df.iterrows():
            with st.container():
                col1, col2 = st.columns([5, 1])
                with col1:
                    st.markdown(f"""
                    <div class="history-item" style="margin-bottom: 0;">
                        <b>{row['repo_name']}</b><br>
                        <small>Risk: {row['avg_risk']}% | Alerts: {row['critical_files']}</small><br>
                        <small>{row['timestamp']}</small>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    if st.button("🗑️", key=f"del_{row['id']}", help="Delete this scan"):
                        delete_scan(row['id'])
                        st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️ Clear All History", type="secondary", use_container_width=True):
            clear_all_history()
            st.rerun()
    else:
        st.info("No history found.")

    st.markdown("---")
    st.markdown("### About")
    st.markdown("""
    **GitHelp** uses advanced static analysis and AI-powered auditing to identify:
    - 🔍 Code complexity
    - ⚠️ Technical debt
    - 🔐 Security risks
    - 📊 Quality metrics
    
    *Powered by Google Gemini AI*
    """)

# --- Main Dashboard ---
st.markdown("# 🛡️GitHelp - AI-Driven Technical Debt Analyzer")
st.markdown("### Professional Code Quality & Security Analysis Platform")

# --- Analysis Trigger ---
if analyze_btn and repo_url:
    # Create progress indicators
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    df, full_path = analyze_repo(repo_url, progress_bar, status_text)
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    st.session_state['df'], st.session_state['path'] = df, full_path
    st.session_state['repo_url'] = repo_url
    st.session_state['repo_name'] = repo_name
    
    # Clear progress indicators
    progress_bar.empty()
    status_text.empty()
    
    st.success(f"✅ Repository '{repo_name}' analyzed successfully!")
    
    # Save to history
    avg_risk = round(df['Risk'].mean(), 1)
    critical_files = len(df[df['Risk'] > 50])
    save_scan(repo_url, avg_risk, critical_files)
    
    time.sleep(1)
    st.rerun()

# --- Dashboard Display ---
if 'df' in st.session_state:
    df = st.session_state['df']
    
    if len(df) == 0:
        st.warning("⚠️ No supported code files found in this repository.")
    else:
        # === KPI DASHBOARD CONTAINER ===
        st.markdown("---")
        st.markdown("## 📊 Security Dashboard")
        
        kpi_container = st.container()
        with kpi_container:
            c1, c2, c3, c4 = st.columns(4)
            
            with c1:
                st.metric("📁 Files Scanned", len(df))
            
            with c2:
                avg_risk = round(df['Risk'].mean(), 1)
                st.metric("📈 Avg Risk Score", f"{avg_risk}%")
            
            with c3:
                critical_count = len(df[df['Risk'] > 50])
                st.metric("🚨 Critical Alerts", critical_count)
            
            with c4:
                total_loc = df['LOC'].sum()
                st.metric("📝 Total Lines", f"{total_loc:,}")

        # === DOWNLOAD REPORT ===
        def generate_pdf(data):
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(200, 10, txt="GitHelp - AI Driven Technical Dept Analyzer", ln=True, align='C')
            pdf.set_font("Arial", size=12)
            pdf.ln(10)
            
            pdf.cell(200, 10, txt=f"Analysis Summary", ln=True)
            
            # Robust extraction of repo name from URL if missing
            url = st.session_state.get('repo_url', 'N/A')
            repo_display_name = st.session_state.get('repo_name')
            if not repo_display_name and url != 'N/A':
                repo_display_name = url.split("/")[-1].replace(".git", "")
            else:
                repo_display_name = repo_display_name or "Unknown"

            pdf.cell(200, 10, txt=f"- Repository: {repo_display_name}", ln=True)
            pdf.cell(200, 10, txt=f"- URL: {url}", ln=True)
            # Use IST for report date
            ist_now = (datetime.utcnow() + timedelta(hours=5, minutes=30)).strftime('%Y-%m-%d %H:%M:%S')
            pdf.cell(200, 10, txt=f"- Date: {ist_now} (IST)", ln=True)
            pdf.cell(200, 10, txt=f"- Average Risk: {round(data['Risk'].mean(), 1)}%", ln=True)
            pdf.cell(200, 10, txt=f"- Critical Alerts: {len(data[data['Risk'] > 50])}", ln=True)
            pdf.cell(200, 10, txt=f"- Total Lines of Code: {data['LOC'].sum()}", ln=True)
            
            pdf.ln(10)
            pdf.cell(200, 10, txt="Top 10 High-Risk Files:", ln=True)
            pdf.set_font("Arial", 'B', 10)
            pdf.cell(100, 10, "File", 1)
            pdf.cell(30, 10, "Risk %", 1)
            pdf.cell(30, 10, "Complexity", 1)
            pdf.cell(30, 10, "LOC", 1, ln=True)
            
            pdf.set_font("Arial", size=9)
            top_10 = data.sort_values(by='Risk', ascending=False).head(10)
            for _, row in top_10.iterrows():
                pdf.cell(100, 10, str(row['File'])[:50], 1)
                pdf.cell(30, 10, f"{row['Risk']}%", 1)
                pdf.cell(30, 10, f"{row['Complexity']}", 1)
                pdf.cell(30, 10, f"{row['LOC']}", 1, ln=True)
            
            return pdf.output(dest='S').encode('latin-1')

        st.markdown("<br>", unsafe_allow_html=True)
        pdf_bytes = generate_pdf(df)
        st.download_button(
            label="📄 Download Full PDF Report",
            data=pdf_bytes,
            file_name=f"codeguard_audit_{int(time.time())}.pdf",
            mime="application/pdf",
            key=f"dl_btn_{int(time.time())}" # Unique key to refresh data
        )
        
        # === VISUALIZATIONS ===
        st.markdown("---")
        st.markdown("## 📊 Technical Debt Visualization")
        
        col_left, col_right = st.columns([2, 1])
        
        with col_left:
            st.markdown("### 🗺️ Risk Heatmap")
            # Treemap with professional enterprise scale (Light Friendly)
            fig_treemap = px.treemap(
                df, 
                path=['Ext', 'File'], 
                values='Risk', 
                color='Risk',
                color_continuous_scale=[[0, '#dafbe1'], [0.5, '#fff8c5'], [1, '#ffebec']],
                title="Code Risk Distribution"
            )
            fig_treemap.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", color="#1F2328", size=14),
                title_font=dict(size=18, color="#1F2328"),
                margin=dict(t=50, l=0, r=0, b=0)
            )
            fig_treemap.update_traces(
                textfont=dict(size=14, family="Inter, sans-serif", color="#1F2328"),
                textposition="middle center",
                marker=dict(
                    line=dict(color='#D0D7DE', width=1),
                    pad=dict(t=20, l=5, r=5, b=5)
                ),
                texttemplate="<b>%{label}</b><br>Risk: %{value:.1f}",
                hovertemplate="<b>%{label}</b><br>Risk Score: %{value:.1f}<extra></extra>"
            )
            st.plotly_chart(fig_treemap, use_container_width=True)
        
        with col_right:
            st.markdown("### 📊 File Type Distribution")
            custom_colors = ['#0969DA', '#1A7F37', '#9A6700', '#CF222E', '#8250DF', '#2EA043', '#F85149']
            
            fig_pie = px.pie(
                df, 
                names='Ext', 
                hole=0.4,
                color_discrete_sequence=custom_colors
            )
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", color="#1F2328"),
                legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
                margin=dict(t=0, b=0, l=0, r=0)
            )
            fig_pie.update_traces(
                textposition='inside', 
                textinfo='percent+label',
                marker=dict(line=dict(color='#FFFFFF', width=2))
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        # === COMPLEXITY VS RISK SCATTER ===
        st.markdown("---")
        st.markdown("## 📈 Logic Complexity vs. Security Risk")
        
        fig_scatter = px.scatter(
            df, 
            x="Complexity", 
            y="Risk", 
            size="LOC", 
            color="Ext",
            hover_name="File",
            size_max=40,
            color_discrete_sequence=custom_colors,
            template="plotly_white"
        )
        fig_scatter.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Inter, sans-serif", color="#1F2328"),
            xaxis=dict(gridcolor='#D0D7DE', showgrid=True, zeroline=False),
            yaxis=dict(gridcolor='#D0D7DE', showgrid=True, zeroline=False),
            margin=dict(t=50, l=0, r=0, b=0)
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # === HIGH-RISK FILES TABLE ===
        st.markdown("---")
        st.markdown("## ⚠️ Top 10 High-Risk Files")
        
        top_risks = df.sort_values(by='Risk', ascending=False).head(10)
        
        # Add risk level indicator
        def get_risk_emoji(risk):
            if risk >= 70: return "🔴"
            elif risk >= 40: return "🟡"
            else: return "🟢"
        
        top_risks['Status'] = top_risks['Risk'].apply(get_risk_emoji)
        
        # Reorder columns
        display_df = top_risks[['Status', 'File', 'Ext', 'Risk', 'Complexity', 'Commits', 'LOC']]
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Status": st.column_config.TextColumn("Status", width="small"),
                "File": st.column_config.TextColumn("File Path", width="large"),
                "Ext": st.column_config.TextColumn("Type", width="small"),
                "Risk": st.column_config.ProgressColumn("Risk %", format="%.1f%%", min_value=0, max_value=100),
                "Complexity": st.column_config.NumberColumn("Complexity", format="%.1f"),
                "Commits": st.column_config.NumberColumn("Commits", format="%d"),
                "LOC": st.column_config.NumberColumn("Lines", format="%d")
            }
        )
        
        # === AI AUDIT SECTION ===
        st.markdown("---")
        st.markdown("## 🤖 AI-Powered Code Auditor")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            target = st.selectbox(
                "Select a file for deep AI analysis:",
                df['File'].tolist(),
                help="Choose a file to get AI-powered security and quality insights"
            )
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            audit_btn = st.button("🔍 Generate AI Insights", use_container_width=True, type="primary")
        
        if audit_btn:
            file_path = os.path.join(st.session_state['path'], target)
            
            with st.spinner("🤖 AI is analyzing the code..."):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    code_content = f.read()
                
                report = ask_gemini(code_content, target)
            
            # Modern AI Card output
            st.markdown(f"""
            <div class="ai-card">
                <div class="ai-card-header">
                    <span style="margin-right: 10px;">🤖</span> Deep Audit Insights: {target}
                </div>
                <div class="ai-card-content">
            """, unsafe_allow_html=True)
            
            st.markdown(report)
            
            st.markdown("""
                </div>
            </div>
            """, unsafe_allow_html=True)

else:
    # Welcome screen
    st.markdown("---")
    st.info("👈 Enter a GitHub repository URL in the sidebar to begin analysis")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        ### 🔍 Deep Analysis
        Advanced static code analysis with complexity metrics and risk scoring
        """)
    with col2:
        st.markdown("""
        ### 🤖 AI-Powered
        Intelligent code auditing using local LLM for security insights
        """)
    with col3:
        st.markdown("""
        ### 📊 Visual Reports
        Interactive dashboards and charts for better understanding
        """)