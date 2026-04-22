"""
OVERWATCH — Visualization Factories
Chart and map creation utilities using Plotly.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd

# Dark theme for all plots
PLOT_TEMPLATE = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"color": "#94a3b8", "family": "Inter"},
    "margin": {"l": 40, "r": 20, "t": 40, "b": 40},
}


def create_detection_chart(detection_summary):
    """Create detection class distribution chart."""
    by_class = detection_summary.get("by_class", {})
    if not by_class:
        return go.Figure()

    classes = list(by_class.keys())
    if isinstance(list(by_class.values())[0], dict):
        counts = [v.get("count", 0) for v in by_class.values()]
    else:
        counts = list(by_class.values())

    colors = ['#3b82f6', '#06b6d4', '#10b981', '#f59e0b',
              '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6',
              '#f97316', '#6366f1', '#a855f7', '#84cc16']

    fig = go.Figure(data=[go.Bar(
        x=classes,
        y=counts,
        marker_color=colors[:len(classes)],
        marker_line_color='rgba(0,0,0,0)',
        text=counts,
        textposition='outside',
        textfont=dict(color='#f1f5f9', size=11)
    )])

    fig.update_layout(
        **PLOT_TEMPLATE,
        title="Detected Objects by Class",
        xaxis=dict(gridcolor='rgba(59,130,246,0.05)', tickangle=-45),
        yaxis=dict(gridcolor='rgba(59,130,246,0.05)', title="Count"),
        height=350
    )

    return fig


def create_risk_radar(risk_components):
    """Create risk assessment radar chart."""
    categories = list(risk_components.keys())
    values = list(risk_components.values())
    values.append(values[0])  # Close the polygon
    categories.append(categories[0])

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=[c.replace('_', ' ').title() for c in categories],
        fill='toself',
        fillcolor='rgba(59, 130, 246, 0.15)',
        line=dict(color='#3b82f6', width=2),
        marker=dict(size=6, color='#3b82f6')
    ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1],
                gridcolor='rgba(59,130,246,0.1)',
                tickfont=dict(size=9, color='#64748b')
            ),
            angularaxis=dict(
                gridcolor='rgba(59,130,246,0.1)',
                tickfont=dict(size=10, color='#94a3b8')
            ),
            bgcolor='rgba(0,0,0,0)'
        ),
        title="Risk Assessment Profile",
        height=350,
        showlegend=False
    )

    return fig


def create_ndvi_heatmap(ndvi_map, title="NDVI Vegetation Health"):
    """Create NDVI heatmap."""
    fig = go.Figure(data=go.Heatmap(
        z=ndvi_map,
        colorscale=[
            [0, '#8b4513'],    # Brown (barren)
            [0.2, '#daa520'],  # Gold (sparse)
            [0.4, '#9acd32'],  # Yellow-green
            [0.6, '#228b22'],  # Forest green
            [0.8, '#006400'],  # Dark green
            [1.0, '#004d00'],  # Very dark green
        ],
        colorbar=dict(
            title=dict(text="NDVI", font=dict(color='#94a3b8')),
            tickfont=dict(color='#94a3b8')
        ),
        zmin=-0.5, zmax=1.0
    ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title=title,
        height=350,
        xaxis=dict(showticklabels=False),
        yaxis=dict(showticklabels=False, scaleanchor='x')
    )

    return fig


def create_anomaly_heatmap(error_map, title="Anomaly Detection Heatmap"):
    """Create anomaly error heatmap."""
    fig = go.Figure(data=go.Heatmap(
        z=error_map,
        colorscale=[
            [0, 'rgba(10,14,23,0.8)'],
            [0.3, '#1e3a5f'],
            [0.5, '#f59e0b'],
            [0.7, '#ef4444'],
            [1.0, '#ff0000'],
        ],
        colorbar=dict(
            title=dict(text="Error", font=dict(color='#94a3b8')),
            tickfont=dict(color='#94a3b8')
        )
    ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title=title,
        height=350,
        xaxis=dict(showticklabels=False),
        yaxis=dict(showticklabels=False, scaleanchor='x')
    )

    return fig


def create_change_timeline(changes_data, timestamps):
    """Create change detection timeline."""
    fig = go.Figure()

    # Track different change types
    change_types = set()
    for frame_changes in changes_data:
        for change in frame_changes:
            change_types.add(change.get("type", "unknown"))

    colors = {
        "deforestation": "#ef4444",
        "urban_expansion": "#f59e0b",
        "water_change": "#3b82f6",
        "fire_burn_scar": "#ff6600",
        "military_activity": "#ff0000",
        "agricultural_change": "#10b981"
    }

    for ct in change_types:
        severities = []
        for frame_changes in changes_data:
            total_sev = sum(c.get("severity", 0) for c in frame_changes
                          if c.get("type") == ct)
            severities.append(total_sev)

        fig.add_trace(go.Scatter(
            x=timestamps[:len(severities)],
            y=severities,
            name=ct.replace('_', ' ').title(),
            mode='lines+markers',
            line=dict(color=colors.get(ct, '#64748b'), width=2),
            marker=dict(size=6)
        ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title="Change Detection Timeline",
        xaxis=dict(title="Time", gridcolor='rgba(59,130,246,0.05)'),
        yaxis=dict(title="Change Severity", gridcolor='rgba(59,130,246,0.05)'),
        legend=dict(
            bgcolor='rgba(17,24,39,0.8)',
            bordercolor='rgba(59,130,246,0.2)',
            font=dict(color='#94a3b8')
        ),
        height=350
    )

    return fig


def create_density_heatmap(density_data, title="Object Density"):
    """Create density heatmap from grid data."""
    if not density_data:
        return go.Figure()

    density = np.array(density_data)

    fig = go.Figure(data=go.Heatmap(
        z=density,
        colorscale=[
            [0, 'rgba(10,14,23,0.8)'],
            [0.2, '#1a365d'],
            [0.4, '#3b82f6'],
            [0.6, '#06b6d4'],
            [0.8, '#10b981'],
            [1.0, '#f59e0b'],
        ],
        colorbar=dict(
            title=dict(text="Density", font=dict(color='#94a3b8')),
            tickfont=dict(color='#94a3b8')
        )
    ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title=title,
        height=300,
        xaxis=dict(showticklabels=False),
        yaxis=dict(showticklabels=False, scaleanchor='x')
    )

    return fig


def create_nighttime_chart(night_data):
    """Create nighttime intensity distribution chart."""
    intensity = night_data.get("light_intensity", {})
    hist = intensity.get("intensity_histogram", [])
    bins = intensity.get("histogram_bins", [])

    if not hist or not bins:
        return go.Figure()

    fig = go.Figure(data=go.Bar(
        x=[f"{bins[i]:.1f}-{bins[i+1]:.1f}" for i in range(len(hist))],
        y=hist,
        marker_color='#f59e0b',
        marker_line_color='rgba(0,0,0,0)'
    ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title="Light Intensity Distribution",
        xaxis=dict(title="Intensity Range", gridcolor='rgba(59,130,246,0.05)'),
        yaxis=dict(title="Frequency", gridcolor='rgba(59,130,246,0.05)'),
        height=300
    )

    return fig


def create_trend_chart(trend_data):
    """Create multi-metric trend chart."""
    trends = trend_data.get("trends", {})
    timestamps = trend_data.get("timestamps", [])

    if not trends:
        return go.Figure()

    colors = {
        "vegetation_trend": "#10b981",
        "urbanization_trend": "#f59e0b",
        "activity_trend": "#3b82f6",
        "risk_trend": "#ef4444"
    }

    fig = go.Figure()

    for trend_name, trend_info in trends.items():
        data_points = trend_info.get("data_points", [])
        fig.add_trace(go.Scatter(
            x=timestamps[:len(data_points)],
            y=data_points,
            name=trend_name.replace('_', ' ').title(),
            mode='lines+markers',
            line=dict(color=colors.get(trend_name, '#64748b'), width=2),
            marker=dict(size=5)
        ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title="Multi-Metric Trend Analysis",
        xaxis=dict(title="Time", gridcolor='rgba(59,130,246,0.05)'),
        yaxis=dict(title="Score", gridcolor='rgba(59,130,246,0.05)'),
        legend=dict(
            bgcolor='rgba(17,24,39,0.8)',
            bordercolor='rgba(59,130,246,0.2)',
            font=dict(color='#94a3b8')
        ),
        height=350
    )

    return fig


def create_scenario_chart(scenarios):
    """Create scenario comparison chart."""
    scenario_list = scenarios.get("scenarios", [])
    if not scenario_list:
        return go.Figure()

    names = [s["name"] for s in scenario_list]
    risks = [s["risk_at_90_days"] for s in scenario_list]
    probs = [s["probability"] for s in scenario_list]

    colors = ['#3b82f6', '#f59e0b', '#ef4444', '#10b981']

    fig = go.Figure(data=[
        go.Bar(
            name='Risk at 90 Days',
            x=names, y=risks,
            marker_color=colors[:len(names)],
            text=[f"{r:.1%}" for r in risks],
            textposition='outside',
            textfont=dict(color='#f1f5f9')
        ),
        go.Bar(
            name='Probability',
            x=names, y=probs,
            marker_color=['rgba(59,130,246,0.4)', 'rgba(245,158,11,0.4)', 'rgba(239,68,68,0.4)', 'rgba(16,185,129,0.4)'][:len(names)],
            text=[f"{p:.0%}" for p in probs],
            textposition='outside',
            textfont=dict(color='#94a3b8')
        )
    ])

    fig.update_layout(
        **PLOT_TEMPLATE,
        title="Scenario Analysis — 90-Day Outlook",
        barmode='group',
        xaxis=dict(gridcolor='rgba(59,130,246,0.05)'),
        yaxis=dict(title="Score", gridcolor='rgba(59,130,246,0.05)'),
        legend=dict(
            bgcolor='rgba(17,24,39,0.8)',
            bordercolor='rgba(59,130,246,0.2)',
            font=dict(color='#94a3b8')
        ),
        height=350
    )

    return fig


def create_knowledge_graph_viz(graph_data):
    """Create knowledge graph visualization using Plotly."""
    nodes = graph_data.get("nodes", [])
    edges = graph_data.get("edges", [])

    if not nodes:
        return go.Figure()

    # Position nodes using simple force layout
    np.random.seed(42)
    pos = {}
    for i, node in enumerate(nodes):
        center = node.get("center", [0, 0])
        if center and center != [0, 0]:
            pos[node["id"]] = (center[0] + np.random.normal(0, 5),
                              center[1] + np.random.normal(0, 5))
        else:
            angle = 2 * np.pi * i / len(nodes)
            r = 100 + np.random.uniform(0, 50)
            pos[node["id"]] = (128 + r * np.cos(angle),
                              128 + r * np.sin(angle))

    # Edge traces
    edge_x, edge_y = [], []
    for edge in edges:
        src = edge.get("source")
        tgt = edge.get("target")
        if src in pos and tgt in pos:
            x0, y0 = pos[src]
            x1, y1 = pos[tgt]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        mode='lines',
        line=dict(width=0.5, color='rgba(59,130,246,0.2)'),
        hoverinfo='none'
    ))

    # Node traces by type
    type_colors = {
        "building": "#f59e0b", "vehicle": "#10b981",
        "infrastructure": "#3b82f6", "facility": "#ef4444",
        "vessel": "#06b6d4", "aircraft_obj": "#8b5cf6",
        "event": "#ec4899", "natural_feature": "#84cc16",
        "zone": "#64748b"
    }

    for node_type in set(n.get("type", "unknown") for n in nodes):
        type_nodes = [n for n in nodes if n.get("type") == node_type]
        color = type_colors.get(node_type, "#94a3b8")

        node_x = [pos[n["id"]][0] for n in type_nodes if n["id"] in pos]
        node_y = [pos[n["id"]][1] for n in type_nodes if n["id"] in pos]
        node_text = [n.get("label", n["id"]) for n in type_nodes if n["id"] in pos]

        size = 10 if node_type != "event" else 8

        fig.add_trace(go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            marker=dict(size=size, color=color,
                       line=dict(width=1, color='rgba(0,0,0,0.3)')),
            text=node_text,
            textposition='top center',
            textfont=dict(size=8, color='#94a3b8'),
            name=node_type.replace('_', ' ').title()
        ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title="Knowledge Graph",
        showlegend=True,
        legend=dict(
            bgcolor='rgba(17,24,39,0.8)',
            bordercolor='rgba(59,130,246,0.2)',
            font=dict(color='#94a3b8', size=10)
        ),
        xaxis=dict(showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(showticklabels=False, showgrid=False, zeroline=False,
                   scaleanchor='x'),
        height=450
    )

    return fig


def create_activity_heatmap(hourly_data):
    """Create 24-hour activity heatmap."""
    if not hourly_data:
        return go.Figure()

    hours = [d["hour"] for d in hourly_data]
    values = [d["predicted_activity"] for d in hourly_data]

    # Create 7-day heatmap
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    day_factors = [1.0, 1.0, 1.0, 1.0, 1.0, 0.6, 0.4]

    z_data = []
    for factor in day_factors:
        z_data.append([v * factor for v in values])

    fig = go.Figure(data=go.Heatmap(
        z=z_data,
        x=[f"{h:02d}:00" for h in hours],
        y=days,
        colorscale=[
            [0, 'rgba(10,14,23,0.8)'],
            [0.3, '#1a365d'],
            [0.5, '#3b82f6'],
            [0.7, '#f59e0b'],
            [1.0, '#ef4444'],
        ],
        colorbar=dict(
            title=dict(text="Activity", font=dict(color='#94a3b8')),
            tickfont=dict(color='#94a3b8')
        )
    ))

    fig.update_layout(
        **PLOT_TEMPLATE,
        title="Weekly Activity Pattern Forecast",
        height=300,
        xaxis=dict(tickangle=-45)
    )

    return fig
