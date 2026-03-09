import streamlit as st
import sys, os, time

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from agent.business_agent import run_agent

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Business AI Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

.stApp {
    background-color: #0d0f14;
    color: #e2e8f0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #131620;
    border-right: 1px solid #1e2435;
}

/* Header */
.agent-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0 24px 0;
    border-bottom: 1px solid #1e2435;
    margin-bottom: 24px;
}
.agent-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 22px;
    font-weight: 600;
    color: #38bdf8;
    letter-spacing: -0.5px;
}
.agent-subtitle {
    font-size: 12px;
    color: #64748b;
    font-family: 'IBM Plex Mono', monospace;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* Chat messages */
.user-bubble {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px 12px 2px 12px;
    padding: 14px 18px;
    margin: 8px 0;
    max-width: 75%;
    margin-left: auto;
    color: #e2e8f0;
    font-size: 14px;
    line-height: 1.6;
}
.ai-bubble {
    background: #0f1623;
    border: 1px solid #1e3a5f;
    border-left: 3px solid #38bdf8;
    border-radius: 2px 12px 12px 12px;
    padding: 16px 18px;
    margin: 8px 0;
    max-width: 90%;
    color: #cbd5e1;
    font-size: 14px;
    line-height: 1.8;
    white-space: pre-wrap;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 13px;
}
.msg-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #475569;
    margin-bottom: 6px;
    font-family: 'IBM Plex Mono', monospace;
}

/* KPI cards */
.kpi-card {
    background: #131620;
    border: 1px solid #1e2435;
    border-radius: 8px;
    padding: 16px 20px;
    text-align: center;
}
.kpi-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 26px;
    font-weight: 600;
    color: #38bdf8;
}
.kpi-label {
    font-size: 11px;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 4px;
}

/* Suggestion chips */
.chip-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 8px;
}

/* Input area */
[data-testid="stTextInput"] input {
    background-color: #131620 !important;
    border: 1px solid #1e2435 !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
}

/* Buttons */
.stButton > button {
    background-color: #1e3a5f !important;
    color: #38bdf8 !important;
    border: 1px solid #2563eb !important;
    border-radius: 6px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 12px !important;
    letter-spacing: 0.5px !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background-color: #2563eb !important;
    color: white !important;
}

/* Status badge */
.status-online {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #052e16;
    border: 1px solid #166534;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 11px;
    color: #4ade80;
    font-family: 'IBM Plex Mono', monospace;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 8px 0 20px 0;">
        <div style="font-family:'IBM Plex Mono',monospace; font-size:18px; font-weight:600; color:#38bdf8;">
            📊 BizAgent
        </div>
        <div style="font-size:11px; color:#475569; margin-top:4px; letter-spacing:1px; text-transform:uppercase;">
            AI Business Analyst
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="status-online">● Agent Online</div>', unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("**⚡ Quick Actions**")
    suggestions = [
        ("📋 Executive Report",  "Generate a full executive business report"),
        ("💰 Sales Q1",          "Summarize sales performance for Q1"),
        ("⚠️ Overdue Invoices",  "Which customers have overdue invoices?"),
        ("👥 Customer Health",   "Show me customer analysis and churn risk"),
        ("📦 Product Stock",     "Which products are low on stock?"),
        ("📈 Monthly Growth",    "How did this month compare to last month?"),
    ]

    for label, query in suggestions:
        if st.button(label, use_container_width=True):
            st.session_state["prefill"] = query

    st.markdown("---")
    st.markdown("**🛠 Capabilities**")
    st.markdown("""
    <div style="font-size:12px; color:#64748b; line-height:2;">
    • Sales analysis & KPIs<br>
    • Invoice & collections<br>
    • Customer segmentation<br>
    • Churn risk detection<br>
    • Product performance<br>
    • Executive reporting
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑 Clear Chat", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

    st.markdown("""
    <div style="font-size:10px; color:#334155; margin-top:16px; text-align:center;">
        Powered by LangChain + OpenAI<br>
        <a href="https://github.com/alexv6v6" style="color:#38bdf8;">github.com/alexv6v6</a>
    </div>
    """, unsafe_allow_html=True)

# ── Main area ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="agent-header">
    <div>
        <div class="agent-title">Business AI Agent</div>
        <div class="agent-subtitle">Natural Language Business Intelligence</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Session state
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Render chat history
chat_container = st.container()
with chat_container:
    if not st.session_state["messages"]:
        st.markdown("""
        <div style="text-align:center; padding: 60px 20px; color: #334155;">
            <div style="font-size:48px; margin-bottom:16px;">📊</div>
            <div style="font-family:'IBM Plex Mono',monospace; font-size:16px; color:#475569;">
                Ask me anything about your business
            </div>
            <div style="font-size:13px; color:#334155; margin-top:8px;">
                Sales · Invoices · Customers · Products · Reports
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state["messages"]:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class="msg-label" style="text-align:right;">You</div>
                <div class="user-bubble">{msg["content"]}</div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="msg-label">AI Analyst</div>
                <div class="ai-bubble">{msg["content"]}</div>
                """, unsafe_allow_html=True)

# ── Input area ─────────────────────────────────────────────────────────────────
st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

prefill = st.session_state.pop("prefill", "")
col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_input(
        label="query",
        label_visibility="collapsed",
        placeholder="Ask about sales, invoices, customers, or request a report...",
        value=prefill,
        key="user_input",
    )
with col2:
    send = st.button("Send →", use_container_width=True)

# ── Process query ──────────────────────────────────────────────────────────────
if (send or user_input) and user_input.strip():
    query = user_input.strip()
    st.session_state["messages"].append({"role": "user", "content": query})

    with st.spinner("🤖 Analyzing..."):
        try:
            answer = run_agent(query)
        except Exception as e:
            answer = f"⚠️ Error: {str(e)}"

    st.session_state["messages"].append({"role": "assistant", "content": answer})
    st.rerun()
