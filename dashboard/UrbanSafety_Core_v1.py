"""
Urban Safety Analytics Dashboard - Core data layer.
CivicInsight Analytics | Project USA-001

This module loads the three bundled CSV datasets, cleans them, builds the
required calculated fields (Risk Tier, Hour, Month, Quarter, growth rate) and
exposes aggregation helpers used by both the Streamlit dashboard and the
screenshot/report generators. No external/live data sources are used.
"""
from pathlib import Path
import pandas as pd

# ----------------------------------------------------------------------------
# Brand palette (from CivicInsight_StyleGuide.png)
# ----------------------------------------------------------------------------
NAVY      = "#13213C"   # core headers, navigation, title bars
CIVIC_BLUE= "#2F6BFF"   # interactive highlights, primary actions
RED        = "#D94A4A"  # high risk / slow response
AMBER      = "#F2B544"  # medium risk / caution
GREEN      = "#2F9E67"  # low risk / efficient response
COOL_GRAY = "#E9EEF5"   # cards, panels, surfaces
DARK_SLATE= "#1E293B"   # body text and axis labels

RISK_COLORS = {"High": RED, "Medium": AMBER, "Low": GREEN}
# Consistent, civic categorical palette for incident/service types
CAT_SEQUENCE = [NAVY, CIVIC_BLUE, "#5B8DEF", AMBER, GREEN, RED, "#7A8CA3", "#0E7C86"]

def _find_data_dir():
    """Locate the bundled data folder whether it sits beside this file or one level up."""
    here = Path(__file__).resolve().parent
    for cand in (here / "data", here.parent / "data", here.parent.parent / "data"):
        if cand.exists():
            return cand
    return here / "data"

DATA_DIR = _find_data_dir()
INCIDENTS_CSV = DATA_DIR / "UrbanSafety_Incidents_v1.csv"
CALLS_CSV     = DATA_DIR / "UrbanSafety_EmergencyCalls_v1.csv"
AREAS_CSV     = DATA_DIR / "UrbanSafety_AreaDemographics_v1.csv"

MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DOW_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]
SEVERITY_WEIGHT = {"High": 3, "Medium": 2, "Low": 1}


def _clean_text(s: pd.Series) -> pd.Series:
    """Trim whitespace and drop empty/malformed text to NA (cleaned in-tool)."""
    s = s.astype("string").str.strip()
    return s.replace({"": pd.NA, "nan": pd.NA, "NaN": pd.NA, "null": pd.NA, "None": pd.NA})


def load_data():
    """Load, clean, relate the three CSVs and add all calculated fields.

    Returns: (incidents, calls, areas, area_risk) DataFrames.
    """
    # ---------------- Incidents ----------------
    inc = pd.read_csv(INCIDENTS_CSV)
    for c in ["Incident_Type", "Area", "Severity", "Reported_By"]:
        inc[c] = _clean_text(inc[c])
    # Parse date + time -> chronological datetime
    inc["Date"] = pd.to_datetime(inc["Date"], errors="coerce")
    inc["Time"] = inc["Time"].astype("string").str.strip()
    inc["Datetime"] = pd.to_datetime(
        inc["Date"].dt.strftime("%Y-%m-%d") + " " + inc["Time"], errors="coerce")
    # Drop rows with no usable date or core dimension (malformed-value cleaning)
    inc = inc.dropna(subset=["Date", "Incident_Type", "Area"]).copy()
    # ---- Calculated fields ----
    inc["Hour"] = inc["Datetime"].dt.hour
    # Fallback hour from the Time string when datetime failed but time is valid
    inc["Hour"] = inc["Hour"].fillna(
        pd.to_numeric(inc["Time"].str.slice(0, 2), errors="coerce"))
    inc["Month"] = inc["Date"].dt.strftime("%b")
    inc["MonthNum"] = inc["Date"].dt.month
    inc["Year"] = inc["Date"].dt.year
    inc["MonthYear"] = inc["Date"].dt.to_period("M").astype("string")
    inc["Quarter"] = "Q" + inc["Date"].dt.quarter.astype("string")
    inc["DayOfWeek"] = inc["Date"].dt.day_name()
    inc["Tier"] = inc["Severity"].map(SEVERITY_WEIGHT)

    # ---------------- Areas / demographics ----------------
    areas = pd.read_csv(AREAS_CSV)
    areas["Area"] = _clean_text(areas["Area"])

    # ---------------- Risk Tier (calculated, per area) ----------------
    # Severity-weighted incident score per area -> rank into High / Medium / Low.
    # Top 3 areas = High, next 3 = Medium, bottom 2 = Low (8 areas total).
    score = (inc.assign(w=inc["Severity"].map(SEVERITY_WEIGHT))
                .groupby("Area", as_index=False)
                .agg(Incidents=("Incident_ID", "count"),
                     RiskScore=("w", "sum"),
                     HighSeverity=("Severity", lambda s: (s == "High").sum())))
    score = score.sort_values("RiskScore", ascending=False).reset_index(drop=True)
    tiers = ["High"] * 3 + ["Medium"] * 3 + ["Low"] * (len(score) - 6)
    score["Risk Tier"] = tiers[:len(score)]
    area_risk = score.merge(areas, on="Area", how="left")
    area_risk["IncidentsPer1k"] = (area_risk["Incidents"] /
                                   area_risk["Population"] * 1000).round(2)

    # map tier back onto incident rows
    inc = inc.merge(score[["Area", "Risk Tier"]], on="Area", how="left")

    # ---------------- Emergency calls ----------------
    calls = pd.read_csv(CALLS_CSV)
    for c in ["Call_Category", "Area", "Resolution_Status"]:
        calls[c] = _clean_text(calls[c])
    calls["Response_Time_Minutes"] = pd.to_numeric(
        calls["Response_Time_Minutes"], errors="coerce")
    calls["Call_Date"] = pd.to_datetime(calls["Call_Date"], errors="coerce")
    # Clean: drop missing area/category and invalid (<=0) response times
    calls = calls.dropna(subset=["Area", "Call_Category", "Response_Time_Minutes"])
    calls = calls[calls["Response_Time_Minutes"] > 0].copy()
    calls["Month"] = calls["Call_Date"].dt.strftime("%b")
    calls["MonthYear"] = calls["Call_Date"].dt.to_period("M").astype("string")

    return inc, calls, area_risk


def growth_rate(monthly_counts: pd.Series) -> pd.Series:
    """Month-over-month growth rate (%) calculated field."""
    return (monthly_counts.pct_change() * 100).round(1)


def monthly_series(inc: pd.DataFrame) -> pd.DataFrame:
    """Ordered monthly incident counts with MoM growth-rate field."""
    m = (inc.groupby("MonthYear").size().rename("Incidents").reset_index()
            .sort_values("MonthYear"))
    m["GrowthRate"] = growth_rate(m["Incidents"])
    return m


if __name__ == "__main__":
    inc, calls, area_risk = load_data()
    print("Incidents (clean):", len(inc), "| Calls (clean):", len(calls))
    print("\n--- AREA RISK TIERS ---")
    print(area_risk[["Area", "Incidents", "HighSeverity", "RiskScore",
                     "IncidentsPer1k", "Risk Tier"]].to_string(index=False))
    print("\n--- INCIDENT TYPES ---")
    print(inc["Incident_Type"].value_counts().to_string())
    peak = inc.groupby("Hour").size()
    print("\nPeak hour:", int(peak.idxmax()), "with", int(peak.max()), "incidents")
    win = peak.rolling(3).sum()
    print("Peak 3-hour window ends at hour:", int(win.idxmax()),
          "->", f"{int(win.idxmax())-2:02d}:00-{int(win.idxmax()):02d}:59",
          "total", int(win.max()))
    print("\nBusiest day of week:",
          inc["DayOfWeek"].value_counts().idxmax())
    m = monthly_series(inc)
    print("Highest month:", m.loc[m.Incidents.idxmax(), "MonthYear"],
          int(m.Incidents.max()))
    print("Lowest month:", m.loc[m.Incidents.idxmin(), "MonthYear"],
          int(m.Incidents.min()))
    print("\n--- RESPONSE TIME by service ---")
    print(calls.groupby("Call_Category")["Response_Time_Minutes"].mean().round(2).to_string())
    print("Avg response overall:", round(calls["Response_Time_Minutes"].mean(), 2))
    print("\n--- RESPONSE by area ---")
    print(calls.groupby("Area")["Response_Time_Minutes"].mean().round(2).sort_values(ascending=False).to_string())
