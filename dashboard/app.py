import sqlite3
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Palette — dark BI theme
# ---------------------------------------------------------------------------
BG = "#0b0e14"
SURFACE = "#131722"
BORDER = "#232839"
INK = "#eef1f8"
INK_SECONDARY = "#9aa3b8"
MUTED = "#6b7280"
ACCENT = "#3b82f6"
ACCENT_2 = "#22d3ee"
GOOD = "#22c55e"
CRITICAL = "#ef4444"
HIGHLIGHT = "#f5a623"
GRID = "#1e2433"

BLUE_SCALE = ["#1c3f6e", "#1e4f8c", "#2064ab", "#2a78d6", "#4f95e6", "#7ab3ee", "#a9d0f5"]

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "dubai_business.db"

st.set_page_config(page_title="Dubai Business Landscape", layout="wide", page_icon="\U0001F3D9")

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; }}
    .stApp {{ background: {BG}; }}
    #MainMenu, footer, header {{ visibility: hidden; }}
    .block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1280px; }}

    h1, h2, h3 {{ font-family: 'Manrope', sans-serif; color: {INK}; }}

    .hero-title {{
        font-family: 'Manrope', sans-serif; font-weight: 800; font-size: 2.4rem;
        background: linear-gradient(90deg, {INK} 30%, {ACCENT_2} 100%);
        -webkit-background-clip: text; background-clip: text; color: transparent;
        margin-bottom: 4px; letter-spacing: -0.01em;
    }}
    .hero-sub {{ color: {INK_SECONDARY}; font-size: 1.02rem; max-width: 700px; }}
    .section-eyebrow {{
        font-size: 0.72rem; letter-spacing: 0.14em; text-transform: uppercase;
        color: {ACCENT_2}; font-weight: 700; margin: 38px 0 6px;
    }}
    .section-title {{ font-family: 'Manrope', sans-serif; font-weight: 700; font-size: 1.4rem; color: {INK}; margin-bottom: 14px; }}

    div[data-testid="stVerticalBlockBorderWrapper"] > div {{ background: {SURFACE}; }}
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        border: 1px solid {BORDER} !important; border-radius: 12px !important;
        background: {SURFACE};
    }}

    .kpi-label {{ color: {INK_SECONDARY}; font-size: 0.8rem; font-weight: 500; display:flex; align-items:center; gap:8px; }}
    .kpi-icon {{
        width: 30px; height: 30px; border-radius: 8px; display:flex; align-items:center; justify-content:center;
        background: rgba(59,130,246,0.15); font-size: 15px;
    }}
    .kpi-value {{
        font-family: 'Manrope', sans-serif; font-weight: 800; font-size: 2.1rem; color: {INK};
        font-variant-numeric: tabular-nums; letter-spacing: -0.02em; margin-top: 10px;
    }}
    .kpi-delta {{ font-size: 0.82rem; margin-top: 6px; font-variant-numeric: tabular-nums; }}
    .kpi-delta.good {{ color: {GOOD}; }}
    .kpi-delta.neutral {{ color: {MUTED}; }}

    .insight-band {{
        background: linear-gradient(135deg, rgba(59,130,246,0.14), rgba(245,166,35,0.08));
        border: 1px solid rgba(245,166,35,0.35); border-radius: 16px;
        padding: 36px 38px 30px;
    }}
    .insight-quote {{
        font-family: 'Manrope', sans-serif; font-size: 1.4rem; font-weight: 600; line-height: 1.45;
        color: {INK}; max-width: 900px; margin-bottom: 26px;
    }}
    .insight-quote b {{ color: {HIGHLIGHT}; }}
    .insight-stat-label {{ color: {INK_SECONDARY}; font-size: 0.82rem; margin-bottom: 4px; }}
    .insight-stat-value {{
        font-family: 'Manrope', sans-serif; font-weight: 800; font-size: 2.4rem; color: {HIGHLIGHT};
        font-variant-numeric: tabular-nums; letter-spacing: -0.02em; line-height: 1;
    }}
    .insight-stat-delta {{ color: {MUTED}; font-size: 0.82rem; margin-top: 6px; font-variant-numeric: tabular-nums; }}
    .callout-note {{ color: {INK_SECONDARY}; font-size: 0.88rem; margin-top: 20px; border-left: 2px solid {HIGHLIGHT}; padding-left: 14px; }}

    .chip {{
        display:inline-block; border: 1px solid {BORDER}; border-radius: 20px; padding: 5px 14px;
        font-size: 0.78rem; color: {INK_SECONDARY}; background: {SURFACE}; margin: 0 6px 6px 0;
    }}
    div[data-baseweb="tag"] {{ background: {ACCENT} !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)


def plot_layout(fig, height=380):
    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(color=INK_SECONDARY, family="Inter, sans-serif", size=12),
        margin=dict(l=10, r=20, t=40, b=10),
        height=height,
        hoverlabel=dict(bgcolor=BG, font_color=INK, bordercolor=BORDER),
        showlegend=False,
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=BORDER)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=BORDER)
    return fig


def kpi_card(col, icon, label, value, delta=None, delta_kind="good"):
    with col:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="kpi-label"><span class="kpi-icon">{icon}</span>{label}</div>
                <div class="kpi-value">{value}</div>
                {f'<div class="kpi-delta {delta_kind}">{delta}</div>' if delta else ''}
                """,
                unsafe_allow_html=True,
            )


@st.cache_resource
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


conn = get_conn()


@st.cache_data
def load_kpis():
    total = int(pd.read_sql("SELECT COUNT(*) c FROM licenses", conn)["c"][0])
    active = int(pd.read_sql("SELECT SUM(is_active) c FROM licenses", conn)["c"][0])
    sectors = int(pd.read_sql("SELECT COUNT(DISTINCT activity_category_en) c FROM activities", conn)["c"][0])
    max_year = int(pd.read_sql("SELECT MAX(issue_year) y FROM licenses", conn)["y"][0])
    latest_full_year = max_year - 1
    latest_year_count = int(
        pd.read_sql(f"SELECT COUNT(*) c FROM licenses WHERE issue_year = {latest_full_year}", conn)["c"][0]
    )
    return total, active, sectors, latest_full_year, latest_year_count


@st.cache_data
def load_yearly_trend():
    return pd.read_sql(
        "SELECT issue_year, COUNT(*) AS new_licenses FROM licenses "
        "WHERE issue_year BETWEEN 1990 AND 2024 GROUP BY issue_year ORDER BY issue_year",
        conn,
    )


@st.cache_data
def load_license_types():
    return pd.read_sql(
        "SELECT DISTINCT license_type FROM licenses WHERE license_type IS NOT NULL ORDER BY license_type", conn
    )["license_type"].tolist()


@st.cache_data
def load_year_bounds():
    row = pd.read_sql("SELECT MIN(issue_year) lo, MAX(issue_year) hi FROM licenses", conn)
    return int(row["lo"][0]), int(row["hi"][0])


@st.cache_data
def load_top_sectors(license_types, year_lo, year_hi, n=10):
    placeholders = ",".join(["?"] * len(license_types))
    query = f"""
        SELECT sector, COUNT(*) AS licenses
        FROM license_sector
        WHERE license_type IN ({placeholders})
          AND first_year BETWEEN ? AND ?
        GROUP BY sector
        ORDER BY licenses DESC
        LIMIT {n}
    """
    return pd.read_sql(query, conn, params=[*license_types, year_lo, year_hi])


@st.cache_data
def load_sector_5yr_growth():
    query = """
        WITH sector_yearly AS (
            SELECT sector, first_year AS year, COUNT(*) AS new_licenses
            FROM license_sector
            WHERE first_year IN (2019, 2024)
            GROUP BY sector, first_year
        ),
        pivoted AS (
            SELECT sector,
                   SUM(CASE WHEN year = 2019 THEN new_licenses ELSE 0 END) AS licenses_2019,
                   SUM(CASE WHEN year = 2024 THEN new_licenses ELSE 0 END) AS licenses_2024
            FROM sector_yearly
            GROUP BY sector
        )
        SELECT sector, licenses_2019, licenses_2024,
               ROUND(100.0 * (licenses_2024 - licenses_2019) / NULLIF(licenses_2019, 0), 1) AS growth_pct
        FROM pivoted
        WHERE licenses_2019 >= 100
        ORDER BY growth_pct DESC
    """
    return pd.read_sql(query, conn)


@st.cache_data
def load_type_breakdown():
    return pd.read_sql(
        "SELECT license_type, COUNT(*) AS n FROM licenses WHERE license_type IS NOT NULL "
        "GROUP BY license_type ORDER BY n DESC",
        conn,
    )


@st.cache_data
def load_status_breakdown():
    return pd.read_sql(
        "SELECT license_status_desc_en AS status, COUNT(*) AS n FROM licenses GROUP BY status ORDER BY n DESC",
        conn,
    )


total, active, sectors, latest_year, latest_year_count = load_kpis()
yearly = load_yearly_trend()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown('<div class="hero-title">Dubai Business Landscape</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Real, public DED / Dubai Pulse data — 937K+ business licenses, 1956–2025. '
    "What does Dubai's business landscape look like, and which sectors are growing fastest?</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Section 1 — Overview
# ---------------------------------------------------------------------------
st.markdown('<div class="section-eyebrow">Overview</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">The dataset at a glance</div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
kpi_card(c1, "\U0001F4C4", "Total Licenses", f"{total:,}")
kpi_card(c2, "✅", "Active Licenses", f"{active:,}", f"&uarr; {active/total:.1%} of total", "good")
kpi_card(c3, "\U0001F3E2", "Sectors", f"{sectors}")
kpi_card(c4, "\U0001F4C8", f"New in {latest_year}", f"{latest_year_count:,}", "latest complete year", "neutral")

st.write("")
with st.container(border=True):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=yearly["issue_year"], y=yearly["new_licenses"], mode="lines",
        line=dict(color=ACCENT_2, width=3, shape="spline"),
        fill="tozeroy", fillcolor="rgba(34,211,238,0.12)",
        hovertemplate="%{x}: %{y:,} new licenses<extra></extra>",
    ))
    fig.update_layout(title=dict(text="New Business Licenses Issued per Year", font=dict(color=INK, size=15)))
    st.plotly_chart(plot_layout(fig), use_container_width=True, config={"displayModeBar": False})

# ---------------------------------------------------------------------------
# Section 2 — Composition
# ---------------------------------------------------------------------------
st.markdown('<div class="section-eyebrow">Composition</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">License type &amp; status mix</div>', unsafe_allow_html=True)

d1, d2 = st.columns(2)
type_df = load_type_breakdown()
status_df = load_status_breakdown()

with d1:
    with st.container(border=True):
        fig = go.Figure(go.Pie(
            labels=type_df["license_type"], values=type_df["n"], hole=0.62,
            marker=dict(colors=[ACCENT, ACCENT_2, "#6d8fe0", "#8fb3f0"], line=dict(color=SURFACE, width=3)),
            textinfo="label+percent", textfont=dict(color=INK, size=12),
            hovertemplate="%{label}: %{value:,}<extra></extra>",
        ))
        fig.update_layout(title=dict(text="By License Type", font=dict(color=INK, size=15)))
        st.plotly_chart(plot_layout(fig, height=360), use_container_width=True, config={"displayModeBar": False})

with d2:
    with st.container(border=True):
        status_colors = [GOOD if s == "Active" else CRITICAL if s == "Cancelled" else MUTED for s in status_df["status"]]
        fig = go.Figure(go.Pie(
            labels=status_df["status"], values=status_df["n"], hole=0.62,
            marker=dict(colors=status_colors, line=dict(color=SURFACE, width=3)),
            textinfo="percent", textfont=dict(color=INK, size=12),
            hovertemplate="%{label}: %{value:,}<extra></extra>",
        ))
        fig.update_layout(
            title=dict(text="By Status", font=dict(color=INK, size=15)),
            legend=dict(font=dict(color=INK_SECONDARY, size=11)),
            showlegend=True,
        )
        st.plotly_chart(plot_layout(fig, height=360), use_container_width=True, config={"displayModeBar": False})

# ---------------------------------------------------------------------------
# Section 3 — Sector Deep Dive
# ---------------------------------------------------------------------------
st.markdown('<div class="section-eyebrow">Sector Deep Dive</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Top business sectors</div>', unsafe_allow_html=True)

all_types = load_license_types()
year_lo, year_hi = load_year_bounds()

fc1, fc2 = st.columns([1, 2])
with fc1:
    selected_types = st.multiselect("License type", all_types, default=all_types)
with fc2:
    selected_range = st.slider("Year range", min_value=year_lo, max_value=year_hi, value=(2015, year_hi))

if not selected_types:
    st.warning("Select at least one license type.")
else:
    top_sectors = load_top_sectors(tuple(selected_types), selected_range[0], selected_range[1])
    with st.container(border=True):
        n = len(top_sectors)
        bar_colors = [BLUE_SCALE[min(int(i * len(BLUE_SCALE) / n), len(BLUE_SCALE) - 1)] for i in range(n)][::-1]
        fig = go.Figure(go.Bar(
            x=top_sectors["licenses"][::-1], y=top_sectors["sector"][::-1], orientation="h",
            marker=dict(color=bar_colors, line=dict(width=0)),
            text=[f"{v:,}" for v in top_sectors["licenses"][::-1]], textposition="outside",
            textfont=dict(color=INK, size=11),
            hovertemplate="%{y}: %{x:,}<extra></extra>",
        ))
        fig.update_layout(
            title=dict(
                text=f"{', '.join(selected_types)} · {selected_range[0]}–{selected_range[1]}",
                font=dict(color=INK, size=14),
            ),
            margin=dict(l=10, r=60, t=40, b=10),
        )
        fig.update_xaxes(title=None)
        st.plotly_chart(plot_layout(fig, height=440), use_container_width=True, config={"displayModeBar": False})
    with st.expander("Show data table"):
        st.dataframe(top_sectors, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# Section 4 — Key Insight
# ---------------------------------------------------------------------------
st.markdown('<div class="section-eyebrow">Key Insight</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">The headline finding</div>', unsafe_allow_html=True)

growth = load_sector_5yr_growth()
overall_2019 = int(yearly.loc[yearly["issue_year"] == 2019, "new_licenses"].iloc[0])
overall_2024 = int(yearly.loc[yearly["issue_year"] == 2024, "new_licenses"].iloc[0])
overall_growth_pct = round(100 * (overall_2024 - overall_2019) / overall_2019)
re_row = growth[growth["sector"] == "Real Estate,Renting,Bus Servic"].iloc[0]

with st.container():
    st.markdown(
        f"""
        <div class="insight-band">
            <div class="insight-quote">
                Dubai issued <b>{overall_growth_pct}% more</b> new business licenses in 2024 than in 2019 &mdash;
                and <b>Real Estate, Renting &amp; Business Services</b>, already the city's second-largest sector,
                grew even faster at <b>{re_row['growth_pct']:.0f}%</b> over the same five-year window.
            </div>
            <div style="display:flex; gap:48px; flex-wrap:wrap;">
                <div>
                    <div class="insight-stat-label">Overall new-license growth, 2019&rarr;2024</div>
                    <div class="insight-stat-value">+{overall_growth_pct}%</div>
                    <div class="insight-stat-delta">{overall_2019:,} &rarr; {overall_2024:,}</div>
                </div>
                <div>
                    <div class="insight-stat-label">Real Estate / Renting / Bus. Services</div>
                    <div class="insight-stat-value">+{re_row['growth_pct']:.0f}%</div>
                    <div class="insight-stat-delta">{re_row['licenses_2019']:,} &rarr; {re_row['licenses_2024']:,}</div>
                </div>
                <div>
                    <div class="insight-stat-label">Sharpest single-year jump</div>
                    <div class="insight-stat-value">+69.3%</div>
                    <div class="insight-stat-delta">2020 &rarr; 2021</div>
                </div>
            </div>
            <div class="callout-note">The 2021 spike coincides with the UAE's shift to 100%-foreign-business-ownership rules and the run-up to Expo 2020 Dubai.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")
with st.container(border=True):
    colors = [HIGHLIGHT if s == "Real Estate,Renting,Bus Servic" else ACCENT for s in growth["sector"]]
    fig = go.Figure(go.Bar(
        x=growth["growth_pct"][::-1], y=growth["sector"][::-1], orientation="h",
        marker=dict(color=colors[::-1]),
        text=[f"{v:.0f}%" for v in growth["growth_pct"][::-1]], textposition="outside",
        textfont=dict(color=INK, size=11),
        hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        title=dict(text="5-Year Growth in New Activity Registrations by Sector (2019 → 2024)", font=dict(color=INK, size=14)),
        margin=dict(l=10, r=60, t=40, b=10),
    )
    st.plotly_chart(plot_layout(fig, height=440), use_container_width=True, config={"displayModeBar": False})

st.caption(
    "Note: the raw Dubai Pulse export has no area/zone field, so geographic density analysis "
    "isn't possible with this dataset. Data cleaned & merged from three DED files: "
    "license_master, business_activities, and license_activities (the license-activity link table)."
)
