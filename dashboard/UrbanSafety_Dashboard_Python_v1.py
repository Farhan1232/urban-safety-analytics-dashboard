"""
URBAN SAFETY ANALYTICS DASHBOARD
CivicInsight Analytics  |  Project USA-001  |  Public Safety Data Intelligence

A self-contained, interactive & responsive 5-view dashboard built with
Streamlit + Plotly from three bundled CSV datasets. No external/live data.

RUN:
    pip install -r requirements.txt
    streamlit run UrbanSafety_Dashboard_Python_v1.py

Views: 1 Hotspots · 2 Time-of-Day · 3 Incident Types · 4 Seasonal · 5 Response
"""
import streamlit as st
import UrbanSafety_Charts_v1 as C
from UrbanSafety_Core_v1 import (load_data, monthly_series, NAVY, CIVIC_BLUE, RED,
                          AMBER, GREEN)

st.set_page_config(page_title="Urban Safety Analytics Dashboard",
                   page_icon="🛡️", layout="wide",
                   initial_sidebar_state="expanded")

# ----------------------------------------------------------- Brand styling
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp, button, input {{ font-family:'Inter','Segoe UI',sans-serif; }}
.stApp {{ background:linear-gradient(180deg,#EEF3FA 0%, #F4F7FB 240px); }}
.block-container {{ padding-top:1.1rem; padding-bottom:2rem; max-width:1480px; }}
#MainMenu, footer, header {{ visibility:hidden; }}

/* Header banner */
.us-header {{ background:linear-gradient(110deg,{NAVY} 0%, #1B3358 60%, #244273 100%);
   color:#fff; padding:22px 28px; border-radius:16px; margin-bottom:18px;
   display:flex; justify-content:space-between; align-items:center; gap:16px;
   box-shadow:0 8px 24px rgba(19,33,60,.18); }}
.us-header h1 {{ font-size:26px; font-weight:800; margin:0; color:#fff; letter-spacing:-.02em; }}
.us-header p  {{ margin:5px 0 0; color:#B9C8E0; font-size:13.5px; }}
.us-badge {{ background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.22);
   color:#E9EEF5; padding:8px 14px; border-radius:12px; font-size:12px; font-weight:600;
   text-align:right; line-height:1.5; white-space:nowrap; }}

/* KPI cards */
.kpi {{ position:relative; background:#fff; border:1px solid #E4EAF3; border-radius:16px;
   padding:18px 20px 16px; box-shadow:0 2px 10px rgba(19,33,60,.05);
   overflow:hidden; transition:transform .15s ease, box-shadow .15s ease; height:100%; }}
.kpi:hover {{ transform:translateY(-2px); box-shadow:0 8px 22px rgba(19,33,60,.10); }}
.kpi::before {{ content:''; position:absolute; left:0; top:0; bottom:0; width:5px;
   background:var(--accent,{NAVY}); }}
.kpi .lab {{ font-size:11.5px; color:#6B7C99; font-weight:700; text-transform:uppercase;
   letter-spacing:.06em; }}
.kpi .val {{ font-size:30px; font-weight:800; color:var(--accent,{NAVY}); line-height:1.12;
   margin-top:8px; letter-spacing:-.02em; }}
.kpi .sub {{ font-size:12.5px; color:#7A89A3; margin-top:5px; }}

/* Chart cards (st.container(border=True)) */
div[data-testid="stVerticalBlockBorderWrapper"] {{ background:#fff; border-radius:16px;
   border:1px solid #E4EAF3 !important; box-shadow:0 2px 10px rgba(19,33,60,.05);
   padding:6px 10px; }}

/* Pills */
.pill {{ display:inline-block; padding:3px 11px; border-radius:20px; font-size:11.5px;
   font-weight:700; color:#fff; }}
.riskrow {{ font-size:13.5px; color:#33425e; margin:9px 0; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background:linear-gradient(180deg,{NAVY},#1B3358); }}
section[data-testid="stSidebar"] * {{ color:#E9EEF5 !important; }}
section[data-testid="stSidebar"] .stRadio label {{ font-size:14px; }}

/* Responsive */
@media (max-width:900px) {{
  .us-header {{ flex-direction:column; align-items:flex-start; padding:16px 18px; }}
  .us-header h1 {{ font-size:21px; }}
  .us-badge {{ text-align:left; }}
  .kpi .val {{ font-size:25px; }}
  .block-container {{ padding-left:.6rem; padding-right:.6rem; }}
}}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def get_data():
    return load_data()

inc_all, calls_all, area_risk = get_data()
RC = {"High": RED, "Medium": AMBER, "Low": GREEN}


def kpi(col, label, value, sub="", color=NAVY):
    col.markdown(
        f"<div class='kpi' style='--accent:{color}'><div class='lab'>{label}</div>"
        f"<div class='val'>{value}</div><div class='sub'>{sub}</div></div>",
        unsafe_allow_html=True)


def header(title, subtitle):
    st.markdown(
        f"<div class='us-header'><div><h1>{title}</h1><p>{subtitle}</p></div>"
        f"<div class='us-badge'>CivicInsight Analytics<br>Project USA-001</div></div>",
        unsafe_allow_html=True)


def chart(fig):
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True,
                        config={"displayModeBar": False})


# ----------------------------------------------------------- Sidebar nav
st.sidebar.markdown("## 🛡️ CivicInsight")
st.sidebar.caption("Turning City Data into Community Action")
st.sidebar.markdown("<hr style='border-color:rgba(255,255,255,.15)'>", unsafe_allow_html=True)
view = st.sidebar.radio("DASHBOARD VIEW", [
    "1 · Incident Hotspots",
    "2 · Time-of-Day Trends",
    "3 · Incident Type Breakdown",
    "4 · Seasonal & Monthly Patterns",
    "5 · Emergency Response Performance"])
st.sidebar.markdown("<hr style='border-color:rgba(255,255,255,.15)'>", unsafe_allow_html=True)
st.sidebar.caption(f"📊 {len(inc_all):,} incidents · {len(calls_all):,} calls · "
                   f"{area_risk['Area'].nunique()} areas")

ALL_TYPES = sorted(inc_all["Incident_Type"].dropna().unique())
ALL_AREAS = sorted(inc_all["Area"].dropna().unique())
ALL_MONTHS = sorted(inc_all["MonthYear"].dropna().unique())


# =========================================================== VIEW 1
if view.startswith("1"):
    header("Incident Hotspots",
           "Where safety pressure is highest — incident concentration and risk tier by area")
    c1, c2 = st.columns(2)
    f_type = c1.multiselect("🔎 Incident type", ALL_TYPES, default=ALL_TYPES)
    f_month = c2.multiselect("🔎 Month", ALL_MONTHS, default=ALL_MONTHS)
    inc = inc_all[inc_all["Incident_Type"].isin(f_type) & inc_all["MonthYear"].isin(f_month)]

    ranking = (inc.groupby("Area").size().rename("n").reset_index()
               .merge(area_risk[["Area", "Risk Tier"]], on="Area", how="left")
               .sort_values("n", ascending=False))
    top3 = ranking.head(3)["Area"].tolist()
    k1, k2, k3 = st.columns(3)
    kpi(k1, "Top Risk Area", ranking.iloc[0]["Area"] if len(ranking) else "—",
        f"{int(ranking.iloc[0]['n'])} incidents" if len(ranking) else "", RED)
    kpi(k2, "Top 3 High-Risk Areas", " · ".join(top3), "by incident volume", RED)
    kpi(k3, "Total Incidents", f"{len(inc):,}",
        f"{len(f_type)} types · {len(f_month)} months", NAVY)
    st.write("")
    left, right = st.columns([1.5, 1])
    with left:
        chart(C.fig_area_bar(inc, area_risk))
    with right:
        with st.container(border=True):
            st.markdown("##### 🗺️ Risk Tier Reference")
            for _, r in area_risk.sort_values("Incidents", ascending=False).iterrows():
                st.markdown(
                    f"<div class='riskrow'><span class='pill' style='background:{RC[r['Risk Tier']]}'>"
                    f"{r['Risk Tier']}</span> &nbsp;<b>{r['Area']}</b> — {int(r['Incidents'])} "
                    f"incidents ({r['IncidentsPer1k']}/1k pop)</div>", unsafe_allow_html=True)

# =========================================================== VIEW 2
elif view.startswith("2"):
    header("Time-of-Day Trends",
           "When incidents happen — hour-of-day and day-of-week patterns")
    c1, c2 = st.columns(2)
    f_area = c1.multiselect("🔎 Area", ALL_AREAS, default=ALL_AREAS)
    f_type = c2.multiselect("🔎 Incident type", ALL_TYPES, default=ALL_TYPES)
    inc = inc_all[inc_all["Area"].isin(f_area) & inc_all["Incident_Type"].isin(f_type)]

    by_hour = inc.groupby("Hour").size().reindex(range(24), fill_value=0)
    win = by_hour.rolling(3).sum(); pe = int(win.idxmax())
    k1, k2, k3 = st.columns(3)
    kpi(k1, "Peak 3-Hour Window", f"{pe-2:02d}:00–{pe:02d}:59", f"{int(win.max())} incidents", RED)
    kpi(k2, "Busiest Hour", f"{int(by_hour.idxmax()):02d}:00" if by_hour.sum() else "—",
        f"{int(by_hour.max())} incidents" if by_hour.sum() else "", NAVY)
    kpi(k3, "Busiest Day", inc["DayOfWeek"].value_counts().idxmax() if len(inc) else "—",
        "highest incident count", NAVY)
    st.write("")
    chart(C.fig_hour_heatmap(inc))
    chart(C.fig_dow_bar(inc))

# =========================================================== VIEW 3
elif view.startswith("3"):
    header("Incident Type Breakdown",
           "What kinds of incidents occur — composition and month-over-month trend")
    c1, c2 = st.columns(2)
    f_area = c1.multiselect("🔎 Area", ALL_AREAS, default=ALL_AREAS)
    f_month = c2.multiselect("🔎 Month", ALL_MONTHS, default=ALL_MONTHS)
    inc = inc_all[inc_all["Area"].isin(f_area) & inc_all["MonthYear"].isin(f_month)]
    vc = inc["Incident_Type"].value_counts()
    k1, k2, k3 = st.columns(3)
    kpi(k1, "Most Common Type", vc.index[0].replace("_", " ") if len(vc) else "—",
        f"{int(vc.iloc[0])} incidents ({vc.iloc[0]/vc.sum()*100:.0f}%)" if len(vc) else "", NAVY)
    kpi(k2, "Distinct Types", f"{vc.shape[0]}", "categories present", CIVIC_BLUE)
    kpi(k3, "Total Incidents", f"{len(inc):,}", "all areas · all months", NAVY)
    st.write("")
    a, b = st.columns(2)
    with a: chart(C.fig_type_donut(inc))
    with b: chart(C.fig_type_bar(inc))
    chart(C.fig_type_trend(inc))

# =========================================================== VIEW 4
elif view.startswith("4"):
    header("Seasonal & Monthly Patterns",
           "How incidents change over time — monthly trend and quarterly aggregation")
    c1, c2 = st.columns(2)
    f_type = c1.multiselect("🔎 Incident type", ALL_TYPES, default=ALL_TYPES)
    f_area = c2.multiselect("🔎 Area", ALL_AREAS, default=ALL_AREAS)
    inc = inc_all[inc_all["Incident_Type"].isin(f_type) & inc_all["Area"].isin(f_area)]
    m = monthly_series(inc)
    hi = m.loc[m["Incidents"].idxmax()] if len(m) else None
    lo = m.loc[m["Incidents"].idxmin()] if len(m) else None
    k1, k2, k3 = st.columns(3)
    kpi(k1, "Highest Month", hi["MonthYear"] if hi is not None else "—",
        f"{int(hi['Incidents'])} incidents" if hi is not None else "", RED)
    kpi(k2, "Lowest Month", lo["MonthYear"] if lo is not None else "—",
        f"{int(lo['Incidents'])} incidents" if lo is not None else "", GREEN)
    kpi(k3, "Avg MoM Growth Rate", f"{m['GrowthRate'].dropna().mean():+.1f}%" if len(m) else "—",
        "month-over-month", NAVY)
    st.write("")
    chart(C.fig_monthly_line(inc))
    chart(C.fig_quarter_bar(inc))

# =========================================================== VIEW 5
elif view.startswith("5"):
    header("Emergency Response Performance",
           "How fast emergency services respond — by service type and by area")
    c1, c2 = st.columns(2)
    svc_all = sorted(calls_all["Call_Category"].dropna().unique())
    ar_all = sorted(calls_all["Area"].dropna().unique())
    f_svc = c1.multiselect("🔎 Service category", svc_all, default=svc_all)
    f_area = c2.multiselect("🔎 Area", ar_all, default=ar_all)
    calls = calls_all[calls_all["Call_Category"].isin(f_svc) & calls_all["Area"].isin(f_area)]
    by_svc = calls.groupby("Call_Category")["Response_Time_Minutes"].mean().round(1)
    k1, k2, k3 = st.columns(3)
    kpi(k1, "Avg Response Time", f"{calls['Response_Time_Minutes'].mean():.1f} min"
        if len(calls) else "—", "across all calls", NAVY)
    kpi(k2, "Fastest Service", f"{by_svc.idxmin()} · {by_svc.min():.1f} min"
        if len(by_svc) else "—", "lowest avg response", GREEN)
    kpi(k3, "Slowest Service", f"{by_svc.idxmax()} · {by_svc.max():.1f} min"
        if len(by_svc) else "—", "highest avg response", RED)
    st.write("")
    a, b = st.columns(2)
    with a: chart(C.fig_area_response(calls))
    with b: chart(C.fig_service_area_heat(calls))
    chart(C.fig_service_bar(calls))

st.markdown("<p style='color:#8A98B0;font-size:12px;text-align:center;margin-top:18px'>"
            "Urban Safety Analytics Dashboard · CivicInsight Analytics · "
            "Built from 3 bundled CSV datasets — no external data sources</p>",
            unsafe_allow_html=True)
