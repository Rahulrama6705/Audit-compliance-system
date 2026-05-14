"""
app.py - Enterprise Audit & Compliance Assistant
Streamlit frontend for offline ISO compliance analysis
Uses datasets + knowledge base + rule-based engine + Phi-3 LLM
"""

import streamlit as st
import sys
import os
import json

# Add utils to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.matcher import ComplianceMatcher
from utils.risk_engine import RiskEngine
from utils.iso_mapper import ISOMapper
from utils.prompt_builder import PromptBuilder
from utils.llm_handler import get_llm_handler

# ═══════════════════════════════════════════════════════════════
# STREAMLIT PAGE CONFIG
# ═══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Enterprise Audit & Compliance Assistant",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════
# CUSTOM STYLING
# ═══════════════════════════════════════════════════════════════
st.markdown("""
    <style>
    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    .stButton > button { width: 100%; background-color: #1f77b4; color: white; font-weight: bold; padding: 10px; border-radius: 5px; }
    .stButton > button:hover { background-color: #1557a0; }
    .info-box { background-color: #f0f2f6; padding: 15px; border-radius: 5px; border-left: 5px solid #1f77b4; margin: 10px 0; }
    .warning-box { background-color: #fff3cd; padding: 15px; border-radius: 5px; border-left: 5px solid #ffc107; margin: 10px 0; }
    .error-box { background-color: #f8d7da; padding: 15px; border-radius: 5px; border-left: 5px solid #dc3545; margin: 10px 0; }
    .success-box { background-color: #d4edda; padding: 15px; border-radius: 5px; border-left: 5px solid #28a745; margin: 10px 0; }
    .critical-severity { color: #FF0000; font-weight: bold; }
    .high-severity { color: #FF8800; font-weight: bold; }
    .medium-severity { color: #FFCC00; font-weight: bold; }
    .low-severity { color: #00DD00; font-weight: bold; }
    h1 { color: #1f77b4; text-align: center; }
    h2 { color: #2c3e50; border-bottom: 2px solid #1f77b4; padding-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# INITIALIZE SESSION STATE
# ═══════════════════════════════════════════════════════════════
if "report_generated" not in st.session_state:
    st.session_state.report_generated = False
    st.session_state.report_data = None

# ═══════════════════════════════════════════════════════════════
# LOAD COMPONENTS (CACHED)
# ═══════════════════════════════════════════════════════════════
@st.cache_resource
def load_matcher():
    """Load compliance matcher (cached)"""
    return ComplianceMatcher()

@st.cache_resource
def load_llm():
    """Load LLM handler (cached)"""
    return get_llm_handler()

@st.cache_resource
def load_risk_engine():
    """Load risk engine (cached)"""
    return RiskEngine()

@st.cache_resource
def load_iso_mapper():
    """Load ISO mapper (cached)"""
    return ISOMapper()

@st.cache_resource
def load_prompt_builder():
    """Load prompt builder (cached)"""
    return PromptBuilder()

# Load all components
matcher = load_matcher()
llm = load_llm()
risk_engine = load_risk_engine()
iso_mapper = load_iso_mapper()
prompt_builder = load_prompt_builder()

# ═══════════════════════════════════════════════════════════════
# SIDEBAR - SYSTEM STATUS
# ═══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### ⚙️ System Status")
    
    # LLM health check
    health = llm.health_check()
    if health["ollama_running"] and health["model_available"]:
        st.markdown('<div class="success-box">✅ Ollama running<br>✅ Phi-3 loaded</div>', unsafe_allow_html=True)
        llm_available = True
    else:
        st.markdown('<div class="warning-box">⚠️ Ollama not fully ready</div>', unsafe_allow_html=True)
        llm_available = False
    
    st.markdown("---")
    st.markdown("### 📊 Available Data")
    st.markdown(f"**Industries:** {len(matcher.get_available_industries())}")
    st.markdown(f"**Frameworks:** ISO 27001, ISO 9001")
    st.markdown(f"**Audit Records:** 10,000+")
    
    st.markdown("---")
    st.markdown("### ℹ️ How It Works")
    st.markdown("""
    1. Select industry/department
    2. Describe audit finding/risk
    3. Get instant ISO mapping
    4. View recommendations
    5. Optional: AI-powered insights
    """)
    
    if st.button("🔄 Clear Cache"):
        st.cache_resource.clear()
        llm.clear_cache()
        st.success("Cache cleared!")

# ═══════════════════════════════════════════════════════════════
# MAIN INTERFACE
# ═══════════════════════════════════════════════════════════════
st.markdown("# 📋 Enterprise Audit & Compliance Assistant")
st.markdown("**Offline ISO 27001 & 9001 Compliance Analysis using Real Audit Datasets**")
st.markdown("---")

# ═══════════════════════════════════════════════════════════════
# INPUT FORM
# ═══════════════════════════════════════════════════════════════
col1, col2 = st.columns([2, 1], gap="large")

with col1:
    st.markdown("### 📝 Analysis Input")
    
    # Industry selection
    industries = matcher.get_available_industries()
    industry = st.selectbox(
        "🏢 Select Industry/Department",
        options=industries,
        help="Choose from real audit dataset departments"
    )
    
    # Problem description
    problem = st.text_area(
        "🔍 Audit Finding / Risk / Compliance Issue",
        placeholder="Example: Employees sharing passwords without MFA\n\nDescribe the audit finding, risk, or compliance issue...",
        height=150,
        help="Describe the compliance issue from your audit or risk assessment"
    )
    
    # Generate button
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        generate_btn = st.button("🚀 Analyze & Generate Report", use_container_width=True, type="primary")
    with col_btn2:
        clear_btn = st.button("🗑️ Clear", use_container_width=True)

with col2:
    st.markdown("### 📚 Quick Reference")
    st.info("""
    **Available Industries:**
    - Healthcare
    - Finance
    - Manufacturing
    - IT
    - Retail
    - Legal
    
    **Frameworks:**
    - ISO 27001 (Security)
    - ISO 9001 (Quality)
    """)

if clear_btn:
    st.session_state.report_generated = False
    st.rerun()

# ═══════════════════════════════════════════════════════════════
# REPORT GENERATION
# ═══════════════════════════════════════════════════════════════
if generate_btn:
    if not problem.strip():
        st.error("❌ Please describe the audit finding before analyzing")
    else:
        with st.spinner("🔄 Analyzing compliance requirements from datasets..."):
            # Generate report data (rule-based, no LLM yet)
            report_data = matcher.generate_report_data(industry, problem)
            st.session_state.report_generated = True
            st.session_state.report_data = report_data

# ═══════════════════════════════════════════════════════════════
# DISPLAY REPORT
# ═══════════════════════════════════════════════════════════════
if st.session_state.report_generated and st.session_state.report_data:
    report_data = st.session_state.report_data
    
    st.markdown("---")
    st.markdown("# 📊 Compliance Analysis Report")
    
    # Audit Details
    with st.expander("📋 Audit Details", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Industry", report_data.get("industry", "N/A"))
        with col2:
            severity = report_data.get("severity", "Medium")
            severity_icons = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}
            st.metric("Severity", f"{severity_icons.get(severity, '')} {severity}")
        with col3:
            frameworks = ", ".join(report_data.get("frameworks", {}).keys()) or "ISO 27001"
            st.metric("Framework", frameworks)
        
        st.markdown("**Audit Finding:**")
        st.info(problem)
    
    # CTQ Factors
    with st.expander("🎯 Critical to Quality (CTQ) Factors", expanded=True):
        ctq_list = report_data.get("ctq", [])
        if ctq_list:
            for i, ctq in enumerate(ctq_list, 1):
                st.markdown(f"**{i}. {ctq}**")
        else:
            st.info("No specific CTQ factors identified for this industry")
    
    # Risk Factors
    with st.expander("⚠️ Identified Risk Factors", expanded=True):
        risk_factors = report_data.get("risk_factors", [])
        if risk_factors:
            for i, factor in enumerate(risk_factors, 1):
                st.markdown(f"**{i}. {factor}**")
        else:
            st.info("No specific risk factors identified")
    
    # ISO Frameworks & Clauses
    with st.expander("📚 Applicable ISO Frameworks & Clauses", expanded=True):
        frameworks = report_data.get("frameworks", {})
        if frameworks:
            for framework_name, details in frameworks.items():
                st.markdown(f"### {framework_name}")
                st.markdown(f"**Clause:** `{details.get('clause', 'N/A')}`")
                st.markdown(f"**Category:** {details.get('category', 'N/A')}")
                
                if details.get("controls"):
                    st.markdown("**Related Controls:**")
                    for control in details["controls"][:3]:
                        st.markdown(f"- {control}")
                
                st.markdown(f"**Severity Level:** {details.get('severity', 'Medium')}")
        else:
            st.warning("⚠️ No frameworks matched for this problem")
    
    # Recommendations
    with st.expander("✅ Recommended Actions & Controls", expanded=True):
        recommendations = report_data.get("recommendations", [])
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                st.markdown(f"**{i}. {rec}**")
        else:
            st.info("No specific recommendations available")
    
    # AI-Powered Insights (Optional)
    with st.expander("🤖 AI-Powered Insights (Optional)", expanded=False):
        if llm_available:
            if st.button("Generate AI Analysis"):
                with st.spinner("🤖 Generating AI insights..."):
                    frameworks = report_data.get("frameworks", {})
                    ctq_list = report_data.get("ctq", [])[:3]
                    severity = report_data.get("severity", "Medium")
                    
                    prompt = prompt_builder.build_recommendation_prompt(
                        industry=industry,
                        problem=problem,
                        ctq_list=ctq_list,
                        frameworks=frameworks,
                        severity=severity
                    )
                    
                    llm_response = llm.generate(prompt, use_cache=True)
                    
                    if llm_response:
                        st.success("✅ Analysis generated")
                        st.markdown("**Professional Insights:**")
                        st.info(llm_response)
                    else:
                        st.warning("⚠️ Could not generate AI analysis")
        else:
            st.info("💡 Enable AI insights by starting Ollama:\n```\nollama serve\n```")
    
    # Export Section
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        # JSON Export
        report_json = json.dumps(report_data, indent=2)
        st.download_button(
            label="📥 Export as JSON",
            data=report_json,
            file_name="compliance_report.json",
            mime="application/json",
        )
    
    with col2:
        # Text Export
        report_text = prompt_builder.format_report_output(
            industry=report_data.get("industry", ""),
            problem=problem,
            ctq_list=report_data.get("ctq", []),
            severity=report_data.get("severity", "Medium"),
            frameworks=report_data.get("frameworks", {}),
            recommendations=report_data.get("recommendations", []),
        )
        st.download_button(
            label="📄 Export as Text",
            data=report_text,
            file_name="compliance_report.txt",
            mime="text/plain",
        )
    
    st.markdown("---")
    st.markdown("**Note:** This analysis uses rule-based matching from real audit datasets. For official compliance decisions, consult your compliance officer.")

# ═══════════════════════════════════════════════════════════════
# FOOTER
# ═══════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666; font-size: 12px;'>
    <p>Enterprise Audit & Compliance Assistant | Offline ISO 27001 & ISO 9001</p>
    <p>Powered by Real Audit Datasets + Rule-Based Engine + Phi-3 LLM</p>
    <p>100% Local • Zero Cloud • Privacy First</p>
    </div>
    """, unsafe_allow_html=True)
