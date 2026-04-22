"""
OVERWATCH — Premium Dark UI Styles
Military/intelligence-grade command center aesthetic.
"""

def get_main_css(theme="dark"):
    bg_gradient = "linear-gradient(135deg, #0a0e17 0%, #0f1724 50%, #0a0e17 100%)" if theme == "dark" else "linear-gradient(135deg, #f8fafc 0%, #e2e8f0 50%, #f1f5f9 100%)"
    text_color = "#f1f5f9" if theme == "dark" else "#0f172a"
    sidebar_bg = "linear-gradient(180deg, #0d1117 0%, #111827 100%)" if theme == "dark" else "linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%)"
    card_bg = "rgba(17, 24, 39, 0.7)" if theme == "dark" else "rgba(255, 255, 255, 0.9)"
    border_col = "rgba(59, 130, 246, 0.15)" if theme == "dark" else "rgba(59, 130, 246, 0.3)"
    muted_text = "#94a3b8" if theme == "dark" else "#475569"
    radio_bg = "rgba(17, 24, 39, 0.5)" if theme == "dark" else "rgba(241, 245, 249, 0.8)"
    
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* === GLOBAL === */
    .stApp {{
        background: {bg_gradient};
        color: {text_color};
        font-family: 'Inter', sans-serif;
    }}

    /* Hide Streamlit defaults */
    #MainMenu, footer {{ visibility: hidden; }}
    .stDeployButton {{ display: none; }}

    /* === SIDEBAR === */
    section[data-testid="stSidebar"] {{
        background: {sidebar_bg};
        border-right: 1px solid {border_col};
    }}

    section[data-testid="stSidebar"] .stRadio > label {{
        color: {muted_text} !important;
        font-weight: 500;
    }}

    section[data-testid="stSidebar"] .stRadio > div > label {{
        background: {radio_bg};
        border: 1px solid rgba(59, 130, 246, 0.1);
        border-radius: 8px;
        padding: 8px 12px;
        margin: 3px 0;
        transition: all 0.3s ease;
    }}

    section[data-testid="stSidebar"] .stRadio > div > label:hover {{
        background: rgba(59, 130, 246, 0.1);
        border-color: rgba(59, 130, 246, 0.3);
    }}

    section[data-testid="stSidebar"] .stRadio > div > label[data-checked="true"],
    section[data-testid="stSidebar"] .stRadio > div [aria-checked="true"] ~ label {{
        background: rgba(59, 130, 246, 0.15) !important;
        border-color: #3b82f6 !important;
        color: {text_color} !important;
    }}

    /* === METRICS & CARDS === */
    div[data-testid="stMetric"] {{
        background: {card_bg};
        backdrop-filter: blur(10px);
        border: 1px solid {border_col};
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }}

    div[data-testid="stMetric"]:hover {{
        border-color: rgba(59, 130, 246, 0.4);
        box-shadow: 0 4px 20px rgba(59, 130, 246, 0.15);
        transform: translateY(-2px);
    }}

    div[data-testid="stMetric"] label {{
        color: {muted_text} !important;
        font-size: 0.75rem !important;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: {text_color} !important;
        font-weight: 700;
        font-size: 1.5rem !important;
    }}

    /* === TABS === */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background: {radio_bg};
        border-radius: 12px;
        padding: 4px;
    }}

    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        border-radius: 8px;
        color: {muted_text};
        font-weight: 500;
        padding: 8px 16px;
        transition: all 0.3s ease;
    }}

    .stTabs [data-baseweb="tab"]:hover {{
        background: rgba(59, 130, 246, 0.1);
        color: {text_color};
    }}

    .stTabs [aria-selected="true"] {{
        background: rgba(59, 130, 246, 0.2) !important;
        color: #3b82f6 !important;
    }}

    /* === EXPANDER === */
    .streamlit-expanderHeader {{
        background: {radio_bg};
        border: 1px solid rgba(59, 130, 246, 0.1);
        border-radius: 8px;
        color: {text_color} !important;
        font-weight: 500;
    }}

    /* === HEADINGS === */
    h1, h2, h3, h4 {{
        color: {text_color} !important;
        font-family: 'Inter', sans-serif !important;
    }}

    h1 {{ font-weight: 800 !important; letter-spacing: -0.5px; }}
    h2 {{ font-weight: 700 !important; }}
    h3 {{ font-weight: 600 !important; color: {muted_text} !important; }}

    /* === BUTTONS === */
    .stButton > button {{
        background: linear-gradient(135deg, #3b82f6, #2563eb);
        color: #fff;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 8px 20px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
    }}

    .stButton > button:hover {{
        background: linear-gradient(135deg, #2563eb, #1d4ed8);
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(59, 130, 246, 0.4);
    }}

    /* === SELECTBOX === */
    .stSelectbox > div > div {{
        background: {card_bg};
        border: 1px solid {border_col};
        border-radius: 8px;
        color: {text_color};
    }}

    /* === DATAFRAME === */
    .stDataFrame {{
        border-radius: 12px;
        overflow: hidden;
    }}

    /* === DIVIDER === */
    hr {{
        border-color: {border_col};
    }}

    /* === CUSTOM CLASSES === */
    .glass-card {{
        background: {card_bg};
        backdrop-filter: blur(12px);
        border: 1px solid {border_col};
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
    }}

    .alert-critical {{
        background: rgba(239, 68, 68, 0.15);
        border-left: 4px solid #ef4444;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }}

    .alert-high {{
        background: rgba(245, 158, 11, 0.15);
        border-left: 4px solid #f59e0b;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }}

    .alert-medium {{
        background: rgba(234, 179, 8, 0.1);
        border-left: 4px solid #eab308;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }}

    .alert-low {{
        background: rgba(16, 185, 129, 0.1);
        border-left: 4px solid #10b981;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }}

    .status-badge {{
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    .threat-critical {{ background: rgba(239, 68, 68, 0.2); color: #ef4444; }}
    .threat-high {{ background: rgba(245, 158, 11, 0.2); color: #f59e0b; }}
    .threat-elevated {{ background: rgba(234, 179, 8, 0.2); color: #eab308; }}
    .threat-low {{ background: rgba(16, 185, 129, 0.2); color: #10b981; }}

    /* === AGENT LOG === */
    .agent-log {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        background: rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.1);
        border-radius: 8px;
        padding: 12px;
        max-height: 300px;
        overflow-y: auto;
    }}

    .agent-log-entry {{
        padding: 4px 0;
        border-bottom: 1px solid rgba(150, 150, 150, 0.1);
    }}

    /* === RADAR / SCAN LINE ANIMATION === */
    @keyframes scan {{
        0% {{ transform: translateX(-100%); }}
        100% {{ transform: translateX(100%); }}
    }}

    .scan-line {{
        position: relative;
        overflow: hidden;
    }}

    .scan-line::after {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 30%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(59, 130, 246, 0.1), transparent);
        animation: scan 3s linear infinite;
    }}

    /* === PULSE ANIMATION === */
    @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.5; }}
    }}

    .pulse {{
        animation: pulse 2s ease-in-out infinite;
    }}

    /* === GLOW === */
    .glow-blue {{
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.3),
                    inset 0 0 15px rgba(59, 130, 246, 0.05);
    }}

    .glow-red {{
        box-shadow: 0 0 15px rgba(239, 68, 68, 0.3),
                    inset 0 0 15px rgba(239, 68, 68, 0.05);
    }}

    .glow-green {{
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.3),
                    inset 0 0 15px rgba(16, 185, 129, 0.05);
    }}

    /* === SCROLLBAR === */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: rgba(0, 0, 0, 0.1); }}
    ::-webkit-scrollbar-thumb {{
        background: rgba(59, 130, 246, 0.3);
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: rgba(59, 130, 246, 0.5);
    }}

    /* === PLOTLY OVERRIDES === */
    .js-plotly-plot .plotly .modebar {{ display: none !important; }}

    /* === MARKDOWN === */
    .stMarkdown p {{ color: {text_color}; line-height: 1.6; }}
    .stMarkdown strong {{ color: {text_color}; }}
    .stMarkdown code {{
        background: rgba(59, 130, 246, 0.1);
        color: #3b82f6;
        padding: 2px 6px;
        border-radius: 4px;
    }}
    </style>
    """


def get_header_html(title="🛰️ OVERWATCH", subtitle="Autonomous Satellite Imagery Intelligence System"):
    return f"""
    <div style="
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(6, 182, 212, 0.05));
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    ">
        <h1 style="margin: 0; font-size: 2.2rem; font-weight: 900;
            background: linear-gradient(135deg, #3b82f6, #06b6d4);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -1px;">{title}</h1>
        <p style="margin: 4px 0 0 0; color: #64748b; font-size: 0.9rem;
            font-weight: 500; letter-spacing: 1px; text-transform: uppercase;">
            {subtitle}</p>
    </div>
    """


def get_threat_badge(level):
    colors = {
        "CRITICAL": ("#ef4444", "rgba(239, 68, 68, 0.15)"),
        "HIGH": ("#f59e0b", "rgba(245, 158, 11, 0.15)"),
        "ELEVATED": ("#eab308", "rgba(234, 179, 8, 0.15)"),
        "MEDIUM": ("#eab308", "rgba(234, 179, 8, 0.15)"),
        "LOW": ("#10b981", "rgba(16, 185, 129, 0.15)"),
        "NONE": ("#64748b", "rgba(100, 116, 139, 0.15)")
    }
    color, bg = colors.get(level, colors["NONE"])
    return f"""
    <span style="
        display: inline-block;
        background: {bg};
        color: {color};
        padding: 4px 14px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        border: 1px solid {color}33;
    ">{level}</span>
    """


def get_metric_card(label, value, delta=None, icon="📊", color="#3b82f6"):
    delta_html = ""
    if delta is not None:
        d_color = "#10b981" if delta >= 0 else "#ef4444"
        d_arrow = "↑" if delta >= 0 else "↓"
        delta_html = f'<span style="color: {d_color}; font-size: 0.8rem; font-weight: 600;">{d_arrow} {abs(delta):.1f}%</span>'

    return f"""
    <div style="
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(10px);
        border: 1px solid {color}26;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    ">
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
            <span style="font-size: 1.2rem;">{icon}</span>
            <span style="color: #64748b; font-size: 0.75rem; font-weight: 600;
                text-transform: uppercase; letter-spacing: 0.5px;">{label}</span>
        </div>
        <div style="display: flex; align-items: baseline; gap: 8px;">
            <span style="font-size: 1.8rem; font-weight: 800; color: {color};">{value}</span>
            {delta_html}
        </div>
    </div>
    """


def get_alert_html(severity, message, timestamp="", alert_type=""):
    colors = {
        "CRITICAL": ("#ef4444", "rgba(239, 68, 68, 0.1)"),
        "HIGH": ("#f59e0b", "rgba(245, 158, 11, 0.1)"),
        "MEDIUM": ("#eab308", "rgba(234, 179, 8, 0.08)"),
        "LOW": ("#10b981", "rgba(16, 185, 129, 0.08)")
    }
    icons = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}

    color, bg = colors.get(severity, colors["LOW"])
    icon = icons.get(severity, "⚪")

    return f"""
    <div style="
        background: {bg};
        border-left: 3px solid {color};
        border-radius: 0 8px 8px 0;
        padding: 10px 14px;
        margin: 6px 0;
    ">
        <div style="display: flex; align-items: center; gap: 8px;">
            <span>{icon}</span>
            <span style="font-weight: 600; color: {color}; font-size: 0.75rem;
                text-transform: uppercase;">{severity}</span>
            <span style="color: #64748b; font-size: 0.7rem;">{alert_type}</span>
            <span style="margin-left: auto; color: #475569; font-size: 0.7rem;">{timestamp}</span>
        </div>
        <p style="margin: 4px 0 0 0; color: #cbd5e1; font-size: 0.85rem;">{message}</p>
    </div>
    """
