"""
Urban Safety Analytics Dashboard - Shared Plotly chart builders.
CivicInsight Analytics | Project USA-001

Every figure is built here so the interactive Streamlit app and the exported
screenshots stay visually identical. All charts use the approved brand palette,
clear titles, and labelled axes (per the style guide & design direction).
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from UrbanSafety_Core_v1 import (NAVY, CIVIC_BLUE, RED, AMBER, GREEN, COOL_GRAY,
                          DARK_SLATE, RISK_COLORS, CAT_SEQUENCE,
                          MONTH_ORDER, DOW_ORDER, monthly_series)

FONT = "Inter, 'Segoe UI', sans-serif"


def _style(fig, title, height=360):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=NAVY, family=FONT),
                   x=0.01, xanchor="left", y=0.97),
        font=dict(family=FONT, color=DARK_SLATE, size=12),
        paper_bgcolor="white", plot_bgcolor="white",
        margin=dict(l=10, r=10, t=44, b=10), height=height,
        legend=dict(orientation="h", yanchor="bottom", y=-0.18, x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor=COOL_GRAY, tickfont=dict(color=DARK_SLATE))
    fig.update_yaxes(showgrid=True, gridcolor=COOL_GRAY, zeroline=False,
                     tickfont=dict(color=DARK_SLATE))
    return fig


# ----------------------------------------------------------------- View 1
def fig_area_bar(inc, area_risk):
    counts = (inc.groupby("Area").size().rename("Incidents").reset_index())
    counts = counts.merge(area_risk[["Area", "Risk Tier"]], on="Area", how="left")
    counts = counts.sort_values("Incidents", ascending=True)
    fig = go.Figure(go.Bar(
        x=counts["Incidents"], y=counts["Area"], orientation="h",
        marker_color=[RISK_COLORS.get(t, NAVY) for t in counts["Risk Tier"]],
        text=counts["Incidents"], textposition="outside",
        hovertemplate="%{y}: %{x} incidents<extra></extra>"))
    _style(fig, "Incident Count by Area (colour = risk tier)", height=420)
    fig.update_xaxes(title="Number of incidents")
    return fig


# ----------------------------------------------------------------- View 2
def fig_hour_heatmap(inc):
    pivot = (inc.pivot_table(index="DayOfWeek", columns="Hour",
                             values="Incident_ID", aggfunc="count")
                .reindex(DOW_ORDER).fillna(0))
    pivot = pivot.reindex(columns=range(24), fill_value=0)
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=[f"{h:02d}" for h in pivot.columns], y=pivot.index,
        colorscale=[[0, COOL_GRAY], [0.5, CIVIC_BLUE], [1, NAVY]],
        hovertemplate="%{y} %{x}:00 — %{z} incidents<extra></extra>",
        colorbar=dict(title="Count")))
    _style(fig, "Incidents by Hour of Day (00:00–23:00) and Day of Week", height=360)
    fig.update_xaxes(title="Hour of day")
    return fig


def fig_dow_bar(inc):
    d = inc["DayOfWeek"].value_counts().reindex(DOW_ORDER).fillna(0)
    fig = go.Figure(go.Bar(x=d.index, y=d.values, marker_color=CIVIC_BLUE,
                           text=d.values.astype(int), textposition="outside",
                           hovertemplate="%{x}: %{y}<extra></extra>"))
    _style(fig, "Incidents by Day of Week", height=300)
    fig.update_yaxes(title="Incidents")
    return fig


# ----------------------------------------------------------------- View 3
def fig_type_donut(inc):
    c = inc["Incident_Type"].value_counts()
    fig = go.Figure(go.Pie(labels=c.index, values=c.values, hole=0.55,
                           marker=dict(colors=CAT_SEQUENCE),
                           textinfo="percent", sort=False,
                           hovertemplate="%{label}: %{value} (%{percent})<extra></extra>"))
    _style(fig, "Share of Incidents by Type", height=360)
    return fig


def fig_type_bar(inc):
    c = inc["Incident_Type"].value_counts().sort_values()
    fig = go.Figure(go.Bar(x=c.values, y=[t.replace("_", " ") for t in c.index],
                           orientation="h", marker_color=NAVY,
                           text=c.values, textposition="outside",
                           hovertemplate="%{y}: %{x}<extra></extra>"))
    _style(fig, "Incident Count by Type", height=360)
    fig.update_xaxes(title="Incidents")
    return fig


def fig_type_trend(inc):
    """Month-over-month trend line, one line per top incident type."""
    top = inc["Incident_Type"].value_counts().head(4).index
    fig = go.Figure()
    for i, t in enumerate(top):
        s = (inc[inc["Incident_Type"] == t].groupby("MonthYear").size()
             .reset_index(name="n").sort_values("MonthYear"))
        fig.add_trace(go.Scatter(x=s["MonthYear"], y=s["n"], mode="lines+markers",
                                 name=t.replace("_", " "),
                                 line=dict(color=CAT_SEQUENCE[i], width=2)))
    _style(fig, "Monthly Trend by Incident Type (month-over-month)", height=340)
    fig.update_yaxes(title="Incidents")
    return fig


# ----------------------------------------------------------------- View 4
def fig_monthly_line(inc):
    m = monthly_series(inc)
    fig = go.Figure(go.Scatter(
        x=m["MonthYear"], y=m["Incidents"], mode="lines+markers",
        line=dict(color=CIVIC_BLUE, width=3), fill="tozeroy",
        fillcolor="rgba(47,107,255,0.10)",
        hovertemplate="%{x}: %{y} incidents<extra></extra>"))
    _style(fig, "Monthly Incident Trend", height=380)
    fig.update_yaxes(title="Incidents")
    return fig


def fig_quarter_bar(inc):
    q = (inc.groupby("Quarter").size().reindex(["Q1", "Q2", "Q3", "Q4"])
         .fillna(0))
    fig = go.Figure(go.Bar(x=q.index, y=q.values, marker_color=NAVY,
                           text=q.values.astype(int), textposition="outside",
                           hovertemplate="%{x}: %{y}<extra></extra>"))
    _style(fig, "Quarterly Aggregation (Q1–Q4)", height=300)
    fig.update_yaxes(title="Incidents")
    return fig


# ----------------------------------------------------------------- View 5
def fig_area_response(calls):
    r = calls.groupby("Area")["Response_Time_Minutes"].mean().round(1)
    r = r.sort_values()
    mx = r.max()
    colors = [GREEN if v <= 9 else AMBER if v <= 12 else RED for v in r.values]
    fig = go.Figure(go.Bar(x=r.values, y=r.index, orientation="h",
                           marker_color=colors, text=r.values, textposition="outside",
                           hovertemplate="%{y}: %{x} min<extra></extra>"))
    _style(fig, "Average Response Time by Area (min)", height=380)
    fig.update_xaxes(title="Avg response (minutes)", range=[0, mx * 1.15])
    return fig


def fig_service_area_heat(calls):
    p = calls.pivot_table(index="Area", columns="Call_Category",
                          values="Response_Time_Minutes", aggfunc="mean").round(1)
    fig = go.Figure(go.Heatmap(
        z=p.values, x=p.columns, y=p.index,
        colorscale=[[0, GREEN], [0.5, AMBER], [1, RED]],
        text=p.values, texttemplate="%{text}",
        hovertemplate="%{y} — %{x}: %{z} min<extra></extra>",
        colorbar=dict(title="Min")))
    _style(fig, "Avg Response by Service Category and Area (min)", height=380)
    return fig


def fig_service_bar(calls):
    s = calls.groupby("Call_Category")["Response_Time_Minutes"].mean().round(1).sort_values()
    colors = [GREEN if v <= 9 else AMBER if v <= 12 else RED for v in s.values]
    fig = go.Figure(go.Bar(x=s.index, y=s.values, marker_color=colors,
                           text=s.values, textposition="outside",
                           hovertemplate="%{x}: %{y} min<extra></extra>"))
    _style(fig, "Average Response Time by Service", height=300)
    fig.update_yaxes(title="Avg response (minutes)")
    return fig
