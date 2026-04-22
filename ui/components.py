"""
OVERWATCH — UI Components
Reusable Streamlit components for the command center.
"""

import streamlit as st
import numpy as np
from datetime import datetime


def render_status_bar(threat_level, alerts_count, objects_detected, regions_analyzed):
    """Render the top status bar."""
    threat_colors = {
        "CRITICAL": "#ef4444", "HIGH": "#f59e0b",
        "ELEVATED": "#eab308", "LOW": "#10b981", "NONE": "#64748b"
    }
    color = threat_colors.get(threat_level, "#64748b")

    st.markdown(f"""
    <div style="
        background: rgba(17, 24, 39, 0.8);
        border: 1px solid {color}33;
        border-radius: 12px;
        padding: 12px 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    ">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div style="width: 10px; height: 10px; border-radius: 50%;
                background: {color}; box-shadow: 0 0 10px {color};
                animation: pulse 2s ease-in-out infinite;"></div>
            <span style="color: {color}; font-weight: 700; font-size: 0.85rem;
                text-transform: uppercase; letter-spacing: 1px;">
                THREAT LEVEL: {threat_level}</span>
        </div>
        <div style="display: flex; gap: 24px;">
            <span style="color: #94a3b8; font-size: 0.8rem;">
                🚨 <strong style="color: #f1f5f9;">{alerts_count}</strong> Active Alerts</span>
            <span style="color: #94a3b8; font-size: 0.8rem;">
                🎯 <strong style="color: #f1f5f9;">{objects_detected}</strong> Objects</span>
            <span style="color: #94a3b8; font-size: 0.8rem;">
                🗺️ <strong style="color: #f1f5f9;">{regions_analyzed}</strong> Regions</span>
            <span style="color: #475569; font-size: 0.8rem;">
                ⏱️ {datetime.now().strftime('%H:%M:%S UTC')}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_section_header(title, icon="📊", subtitle=None):
    """Render a section header."""
    sub_html = f'<p style="color: #64748b; font-size: 0.8rem; margin: 2px 0 0 0;">{subtitle}</p>' \
        if subtitle else ""

    st.markdown(f"""
    <div style="margin: 20px 0 12px 0;">
        <h2 style="margin: 0; font-size: 1.3rem; font-weight: 700;
            color: #f1f5f9 !important;">
            {icon} {title}
        </h2>
        {sub_html}
    </div>
    """, unsafe_allow_html=True)


def render_finding_card(finding, index=0):
    """Render an intelligence finding card."""
    sig = finding.get("significance", "LOW")
    colors = {
        "CRITICAL": "#ef4444", "HIGH": "#f59e0b",
        "MEDIUM": "#eab308", "LOW": "#10b981"
    }
    color = colors.get(sig, "#64748b")

    details = finding.get("details", finding.get("metric", ""))
    recommendation = finding.get("recommendation", "")
    rec_html = f'<p style="color: #94a3b8; font-size: 0.75rem; font-style: italic; margin: 4px 0 0 0;">💡 {recommendation}</p>' \
        if recommendation else ""

    st.markdown(f"""
    <div style="
        background: rgba(17, 24, 39, 0.5);
        border-left: 3px solid {color};
        border-radius: 0 8px 8px 0;
        padding: 12px 16px;
        margin: 6px 0;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span style="font-weight: 600; color: #f1f5f9; font-size: 0.85rem;">
                {finding.get('finding', 'Finding')}
            </span>
            <span style="background: {color}22; color: {color}; padding: 2px 10px;
                border-radius: 10px; font-size: 0.65rem; font-weight: 700;
                text-transform: uppercase;">{sig}</span>
        </div>
        <p style="color: #94a3b8; font-size: 0.8rem; margin: 4px 0 0 0;">{details}</p>
        {rec_html}
    </div>
    """, unsafe_allow_html=True)


def render_agent_card(agent_name, status="complete", significance="LOW",
                      finding_count=0, confidence=0.85):
    """Render an agent status card."""
    sig_colors = {
        "CRITICAL": "#ef4444", "HIGH": "#f59e0b",
        "MEDIUM": "#eab308", "LOW": "#10b981"
    }
    color = sig_colors.get(significance, "#64748b")

    agent_icons = {
        "Image Analyst": "🔍",
        "Geospatial Analyst": "🗺️",
        "Environmental Analyst": "🌿",
        "Pattern Analyst": "📊",
        "Threat Assessor": "🚨",
        "Strategic Briefer": "📋"
    }
    icon = agent_icons.get(agent_name, "🤖")

    st.markdown(f"""
    <div style="
        background: rgba(17, 24, 39, 0.6);
        border: 1px solid {color}33;
        border-radius: 10px;
        padding: 14px;
        margin: 4px 0;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span style="font-weight: 600; color: #f1f5f9; font-size: 0.85rem;">
                {icon} {agent_name}
            </span>
            <span style="background: {color}22; color: {color}; padding: 2px 8px;
                border-radius: 8px; font-size: 0.65rem; font-weight: 700;">{significance}</span>
        </div>
        <div style="display: flex; gap: 16px; margin-top: 8px;">
            <span style="color: #64748b; font-size: 0.75rem;">
                📝 {finding_count} findings</span>
            <span style="color: #64748b; font-size: 0.75rem;">
                🎯 {confidence:.0%} conf.</span>
            <span style="color: #10b981; font-size: 0.75rem;">
                ✅ {status}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_risk_gauge(score, label="Risk Score"):
    """Render a risk score gauge."""
    if score > 0.7:
        color = "#ef4444"
        level = "CRITICAL"
    elif score > 0.5:
        color = "#f59e0b"
        level = "HIGH"
    elif score > 0.3:
        color = "#eab308"
        level = "MODERATE"
    else:
        color = "#10b981"
        level = "LOW"

    pct = min(score * 100, 100)

    st.markdown(f"""
    <div style="
        background: rgba(17, 24, 39, 0.6);
        border: 1px solid rgba(59, 130, 246, 0.1);
        border-radius: 10px;
        padding: 14px;
    ">
        <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
            <span style="color: #94a3b8; font-size: 0.8rem; font-weight: 500;">{label}</span>
            <span style="color: {color}; font-weight: 700; font-size: 0.85rem;">{score:.1%} — {level}</span>
        </div>
        <div style="
            background: rgba(0, 0, 0, 0.3);
            border-radius: 6px;
            height: 8px;
            overflow: hidden;
        ">
            <div style="
                width: {pct}%;
                height: 100%;
                background: linear-gradient(90deg, #10b981, #eab308, #f59e0b, #ef4444);
                background-size: 400% 100%;
                background-position: {pct}% 0;
                border-radius: 6px;
                transition: width 1s ease;
            "></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_progress_bar(label, value, max_value=1.0, color="#3b82f6"):
    """Render a styled progress bar."""
    pct = min(value / max_value * 100, 100) if max_value > 0 else 0

    st.markdown(f"""
    <div style="margin: 6px 0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 3px;">
            <span style="color: #94a3b8; font-size: 0.75rem;">{label}</span>
            <span style="color: {color}; font-size: 0.75rem; font-weight: 600;">{value:.1%}</span>
        </div>
        <div style="background: rgba(0, 0, 0, 0.3); border-radius: 4px; height: 5px;">
            <div style="width: {pct}%; height: 100%; background: {color};
                border-radius: 4px;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
