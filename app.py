import streamlit as st
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from frontend.utils.api_client import APIClient
from frontend.components.ui_components import apply_enterprise_theme, render_hero

st.set_page_config(
    page_title="Enterprise AI Document Intelligence Platform",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_enterprise_theme()

# Session State Initialization
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None

def main():
    if not st.session_state.token:
        render_auth_screen()
    else:
        render_authenticated_home()

def render_auth_screen():
    render_hero(
        title="Enterprise AI Document Intelligence Platform",
        subtitle="Final-Year B.Tech AI/ML Architecture • Hybrid RAG • Transformers • XAI • MLOps • Evaluation",
        badge_text="Enterprise Edition v1.0",
        icon="🏢"
    )

    col1, col2 = st.columns([1.2, 1], gap="large")

    with col1:
        st.markdown("""
        <div style="background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 24px; margin-bottom: 20px;">
            <h3 style="color: #f8fafc; margin-top: 0;">🚀 Architectural Capabilities</h3>
            <ul style="color: #cbd5e1; line-height: 1.8; font-size: 14px; padding-left: 20px;">
                <li><b>Hybrid Retrieval:</b> Dense Semantic Vectors (Qdrant) + Sparse Keyword Matching (BM25 Okapi) with linear &alpha; blending.</li>
                <li><b>Neural Reranker:</b> Cross-Encoder transformer for pairwise deep cross-attention candidate scoring.</li>
                <li><b>Zero-Hallucination RAG:</b> Strict context grounding, faithfulness verification, and exact in-text citation cards.</li>
                <li><b>Explainable AI (XAI):</b> SHAP feature attribution with positive/negative token saliency scores.</li>
                <li><b>Multi-Model ML Benchmark:</b> Scikit-learn, Random Forest, XGBoost, LightGBM, and DistilBERT fine-tuning.</li>
                <li><b>NLP & Privacy Engine:</b> 10-Entity spaCy Named Entity Recognition and automated PII masking.</li>
                <li><b>Evaluation Benchmarks:</b> Ragas & DeepEval metrics (Context Precision, Recall, Faithfulness, Relevancy).</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(6, 182, 212, 0.15) 100%); border: 1px solid rgba(99, 102, 241, 0.3); border-radius: 12px; padding: 16px;">
            <div style="font-weight: 700; color: #818cf8; font-size: 13px; margin-bottom: 6px;">⚡ PRE-CONFIGURED DEMO CREDENTIALS</div>
            <div style="color: #e2e8f0; font-size: 13px;">
                <b>👑 Administrator:</b> <code>admin@enterprise.ai</code> &nbsp;|&nbsp; Pass: <code>Admin@123</code><br/>
                <b>👤 Standard User:</b> <code>user@enterprise.ai</code> &nbsp;|&nbsp; Pass: <code>User@123</code>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        tab_login, tab_register = st.tabs(["🔑 Sign In", "📝 Create Account"])

        with tab_login:
            st.markdown("#### Sign In to Enterprise Workspace")
            email = st.text_input("Corporate Email", value="admin@enterprise.ai", key="login_email")
            password = st.text_input("Password", value="Admin@123", type="password", key="login_pass")

            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                if st.button("🚀 Sign In", type="primary", use_container_width=True):
                    try:
                        data = APIClient.login(email, password)
                        st.session_state.token = data["access_token"]
                        st.session_state.user = data["user"]
                        st.success("Authentication successful!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Sign in failed: {e}")

            with col_btn2:
                if st.button("⚡ Quick User Login", use_container_width=True):
                    try:
                        data = APIClient.login("user@enterprise.ai", "User@123")
                        st.session_state.token = data["access_token"]
                        st.session_state.user = data["user"]
                        st.success("User authenticated!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Quick login failed: {e}")

        with tab_register:
            st.markdown("#### Register Employee Profile")
            reg_name = st.text_input("Full Name", key="reg_name")
            reg_email = st.text_input("Email", key="reg_email")
            reg_pass = st.text_input("Password", type="password", key="reg_pass")
            reg_dept = st.selectbox("Department", ["Engineering", "HR", "Finance", "Legal", "Executive", "Operations", "Research"])
            reg_role = st.selectbox("Role", ["USER", "ADMIN"])

            if st.button("Register Account", use_container_width=True):
                try:
                    user_data = APIClient.register(reg_email, reg_pass, reg_name, reg_role, reg_dept)
                    st.success(f"Registered {user_data['email']} successfully! Please sign in.")
                except Exception as e:
                    st.error(f"Registration failed: {e}")

def render_authenticated_home():
    user = st.session_state.user or {}
    role = user.get("role", "USER")
    email = user.get("email", "")
    full_name = user.get("full_name", email)
    dept = user.get("department", "General")

    with st.sidebar:
        st.markdown(f"""
        <div style="background: linear-gradient(145deg, #1e293b 0%, #0f172a 100%); border: 1px solid rgba(255,255,255,0.1); padding: 18px; border-radius: 12px; margin-bottom: 20px;">
            <div style="font-size: 11px; text-transform: uppercase; color: #94a3b8; font-weight: 700; letter-spacing: 0.05em;">Active Session</div>
            <div style="font-size: 18px; font-weight: 800; color: #ffffff; margin-top: 4px;">{full_name}</div>
            <div style="font-size: 13px; color: #94a3b8; font-family: var(--font-mono);">{email}</div>
            <div style="margin-top: 10px; display: flex; gap: 6px;">
                <span class="badge {'badge-danger' if role=='ADMIN' else 'badge-primary'}">{role}</span>
                <span class="badge badge-cyan">{dept}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.token = None
            st.session_state.user = None
            st.rerun()

    render_hero(
        title=f"Welcome, {full_name}",
        subtitle=f"Enterprise AI Document Intelligence Platform • Active Role: {role} ({dept})",
        badge_text="Operational Session",
        icon="👋"
    )

    st.markdown("### 🧭 Interactive Enterprise Modules")
    
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <div style="font-size: 24px; margin-bottom: 8px;">📊</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Executive Dashboard</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">Live platform KPIs, document category distribution, and latency telemetry.</div>
            <span class="badge badge-primary">Module 1</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="metric-card" style="margin-top: 16px;">
            <div style="font-size: 24px; margin-bottom: 8px;">💬</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Hybrid RAG Chat</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">Conversational QA with grounded synthesis, token streaming, and source citations.</div>
            <span class="badge badge-success">Module 4</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="metric-card" style="margin-top: 16px;">
            <div style="font-size: 24px; margin-bottom: 8px;">🧠</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Model Analytics & XAI</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">Multi-algorithm benchmark leaderboard and live SHAP feature explainability.</div>
            <span class="badge badge-cyan">Module 7</span>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="metric-card">
            <div style="font-size: 24px; margin-bottom: 8px;">📁</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Document Management</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">Multi-format document upload (PDF, DOCX, TXT, CSV), processing & metadata status.</div>
            <span class="badge badge-primary">Module 2</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="metric-card" style="margin-top: 16px;">
            <div style="font-size: 24px; margin-bottom: 8px;">🔎</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Semantic & Hybrid Search</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">Interactive search playground comparing BM25 vs Dense with &alpha; fusion slider.</div>
            <span class="badge badge-warning">Module 5</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="metric-card" style="margin-top: 16px;">
            <div style="font-size: 24px; margin-bottom: 8px;">📈</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">RAG Evaluation Suite</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">Ragas & DeepEval benchmarks with radar chart & hallucination rate metrics.</div>
            <span class="badge badge-danger">Module 8</span>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card">
            <div style="font-size: 24px; margin-bottom: 8px;">🔍</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Document Intelligence</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">ML classification confidence, spaCy 10-class NER badges, and PII masking.</div>
            <span class="badge badge-primary">Module 3</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="metric-card" style="margin-top: 16px;">
            <div style="font-size: 24px; margin-bottom: 8px;">📝</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Summarization & Comparison</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">Hierarchical map-reduce summarizer and 2-document structured diff analyzer.</div>
            <span class="badge badge-success">Module 6</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="metric-card" style="margin-top: 16px;">
            <div style="font-size: 24px; margin-bottom: 8px;">🛡️</div>
            <div style="font-weight: 700; color: #f8fafc; font-size: 16px;">Security & Admin</div>
            <div style="color: #94a3b8; font-size: 13px; margin: 6px 0 12px 0;">RBAC user directory, live security audit trail stream, and system telemetry.</div>
            <span class="badge badge-cyan">Module 9</span>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
