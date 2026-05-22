"""
DataDivas Dashboard - Python/Dash
Converted from R Shiny
Author: Laiba Khalid 23F-0784
"""

import pandas as pd
import numpy as np
from scipy import stats
import plotly.graph_objects as go
import dash
from dash import dcc, html, dash_table, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import statsmodels.api as sm
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# Data Loading
# ─────────────────────────────────────────────
try:
    df = pd.read_excel("data.xlsx")
    print("✅ data.xlsx loaded successfully!")
except FileNotFoundError:
    print("⚠️  data.xlsx not found — using demo data")
    np.random.seed(42)
    n = 200
    df = pd.DataFrame({
        "age":   np.random.normal(52, 12, n).clip(20, 90).astype(int),
        "size":  np.random.normal(28, 10, n).clip(5, 80).round(1),
        "grade": np.random.choice([1, 2, 3], n, p=[0.2, 0.5, 0.3]),
        "nodes": np.random.poisson(2, n),
        "pgr":   np.random.exponential(100, n).round(1),
        "er":    np.random.exponential(120, n).round(1),
    })

numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
freq_cols = [c for c in ["status", "grade", "sex", "therapy", "nodes"] if c in df.columns]
if not freq_cols:
    freq_cols = numeric_cols.copy()

# ─────────────────────────────────────────────
# Colours
# ─────────────────────────────────────────────
PURPLE     = "#9D4EDD"
TEAL       = "#2DD4BF"
SIDEBAR_BG = "#12131C"
CONTENT_BG = "#121624"
CARD_BG    = "#161822"
TEXT_LIGHT = "#F1F5FF"
TEXT_MUTED = "#94A3C8"
ACCENT_RED = "#FB7185"

def to_rgba(hex_color, alpha):
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(22,24,34,0.75)",
    font=dict(family="DM Sans, sans-serif", color=TEXT_LIGHT),
    margin=dict(l=50, r=30, t=50, b=50),
    xaxis=dict(gridcolor="#2D3154", zerolinecolor="#2D3154"),
    yaxis=dict(gridcolor="#2D3154", zerolinecolor="#2D3154"),
)

# ─────────────────────────────────────────────
# App Init
# ─────────────────────────────────────────────
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&display=swap",
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css",
    ],
    suppress_callback_exceptions=True,
)
app.title = "DataDivas"

# Inject CSS via index_string (Dash v4 compatible — no html.Style needed)
app.index_string = """<!DOCTYPE html>
<html>
  <head>
    {%metas%}
    <title>{%title%}</title>
    {%favicon%}
    {%css%}
    <style>
      :root {
        --dd-purple: #9D4EDD;
        --dd-teal: #2DD4BF;
        --dd-rose: #FB7185;
        --dd-bg: #0B0C12;
        --dd-surface: #161822;
        --dd-sidebar: #12131C;
        --dd-text: #F1F5FF;
        --dd-muted: #94A3C8;
        --dd-border: rgba(157, 78, 221, 0.22);
        --dd-radius: 14px;
        --dd-font: 'DM Sans', system-ui, sans-serif;
        --dd-display: 'Outfit', system-ui, sans-serif;
      }
      body {
        margin: 0;
        background: var(--dd-bg);
        background-image:
          radial-gradient(ellipse 120% 80% at 10% -10%, rgba(157, 78, 221, 0.12), transparent 50%),
          radial-gradient(ellipse 90% 60% at 100% 0%, rgba(45, 212, 191, 0.08), transparent 45%);
        font-family: var(--dd-font);
        color: var(--dd-text);
        -webkit-font-smoothing: antialiased;
      }
      * { box-sizing: border-box; }
      ::-webkit-scrollbar { width: 8px; height: 8px; }
      ::-webkit-scrollbar-track { background: #12131C; border-radius: 4px; }
      ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, var(--dd-purple), #6B21A8);
        border-radius: 4px;
      }
      .dd-main-area {
        position: relative;
        background: linear-gradient(180deg, rgba(18, 19, 28, 0.4) 0%, var(--dd-bg) 32%);
      }
      .dd-topbar {
        display: flex;
        align-items: center;
        justify-content: flex-start;
        flex-wrap: wrap;
        gap: 12px;
        background: linear-gradient(135deg, rgba(22, 24, 34, 0.95) 0%, rgba(18, 19, 28, 0.98) 100%);
        border-bottom: 1px solid var(--dd-border);
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.35);
        backdrop-filter: blur(12px);
      }
      .dd-sidebar {
        display: flex;
        flex-direction: column;
        border-right: 1px solid var(--dd-border);
        box-shadow: 4px 0 32px rgba(0, 0, 0, 0.25);
      }
      .dd-sidebar-brand {
        padding: 28px 22px 22px;
        border-bottom: 1px solid var(--dd-border);
        background: linear-gradient(165deg, rgba(157, 78, 221, 0.08) 0%, transparent 55%);
      }
      .dd-sidebar-brand-inner {
        display: flex;
        align-items: center;
        gap: 12px;
      }
      /* Brand tile: matches logo cream background so it sits cleanly on dark sidebar */
      .dd-logo-tile {
        flex-shrink: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(180deg, #fafaf7 0%, #f2efe8 100%);
        border-radius: 12px;
        padding: 7px 12px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.14);
      }
      .dd-sidebar-logo-img {
        display: block;
        max-height: 46px;
        max-width: 128px;
        width: auto;
        height: auto;
        object-fit: contain;
      }
      .dd-app-title {
        font-family: var(--dd-display);
        font-weight: 700;
        font-size: 1.35rem;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #fff 0%, #C4B5FD 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }
      .dd-app-tagline { font-size: 12px; color: var(--dd-muted); margin-top: 2px; font-weight: 500; }
      .dd-sidebar-label {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--dd-muted);
        padding: 16px 22px 8px;
        opacity: 0.85;
      }
      .nav-item-div {
        display: flex;
        align-items: center;
        gap: 10px;
        cursor: pointer;
        color: var(--dd-text);
        margin: 0 10px 4px;
        padding: 12px 14px !important;
        border-radius: 10px !important;
        border-left: none !important;
        transition: background 0.2s ease, color 0.2s ease, transform 0.15s ease, box-shadow 0.2s ease !important;
      }
      .nav-item-div:hover {
        background: rgba(157, 78, 221, 0.15) !important;
        box-shadow: inset 0 0 0 1px rgba(157, 78, 221, 0.25);
      }
      .nav-item-div.active-nav {
        background: linear-gradient(135deg, rgba(157, 78, 221, 0.35) 0%, rgba(45, 212, 191, 0.12) 100%) !important;
        box-shadow: inset 0 0 0 1px rgba(157, 78, 221, 0.45), 0 4px 16px rgba(157, 78, 221, 0.15) !important;
        color: #fff !important;
      }
      .nav-item-div.active-nav i { color: var(--dd-teal) !important; }
      .dd-card {
        border-radius: var(--dd-radius) !important;
        border: 1px solid var(--dd-border) !important;
        background: linear-gradient(165deg, rgba(30, 32, 48, 0.9) 0%, rgba(22, 24, 34, 0.95) 100%) !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.04) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
      }
      .dd-card:hover {
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45), 0 0 0 1px rgba(157, 78, 221, 0.15) !important;
      }
      .dd-card-header {
        padding: 16px 22px 12px;
        border-bottom: 1px solid var(--dd-border);
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .dd-card-header-icon {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(157, 78, 221, 0.2);
        color: var(--dd-teal);
        font-size: 15px;
      }
      .dd-card-title {
        font-family: var(--dd-display);
        font-weight: 600;
        font-size: 13px;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: var(--dd-muted);
      }
      .dd-btn-primary {
        background: linear-gradient(135deg, var(--dd-purple) 0%, #7C3AED 50%, #5B21B6 100%) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 20px !important;
        width: 100%;
        font-family: var(--dd-display) !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        letter-spacing: 0.04em;
        cursor: pointer;
        margin-top: 10px;
        box-shadow: 0 4px 16px rgba(157, 78, 221, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.15);
        transition: transform 0.15s ease, box-shadow 0.2s ease, filter 0.2s ease !important;
      }
      .dd-btn-primary:hover {
        filter: brightness(1.08);
        box-shadow: 0 6px 24px rgba(157, 78, 221, 0.45);
        transform: translateY(-1px);
      }
      .dd-btn-primary:active { transform: translateY(0); }
      .dd-stat-badge {
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
      }
      .dd-stat-badge:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35) !important;
      }
      .dd-hero {
        position: relative;
        overflow: hidden;
        border-radius: 18px;
        padding: 28px 32px 32px;
        margin-bottom: 22px;
        border: 1px solid var(--dd-border);
        background: linear-gradient(135deg, rgba(157, 78, 221, 0.18) 0%, rgba(22, 24, 34, 0.92) 45%, rgba(45, 212, 191, 0.08) 100%);
        box-shadow: 0 16px 48px rgba(0, 0, 0, 0.4);
      }
      .dd-hero::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 55%;
        height: 120%;
        background: radial-gradient(circle, rgba(157, 78, 221, 0.2) 0%, transparent 65%);
        pointer-events: none;
      }
      .dd-hero h1 {
        font-family: var(--dd-display);
        font-size: clamp(1.6rem, 3vw, 2.1rem);
        font-weight: 700;
        letter-spacing: -0.03em;
        margin: 0 0 12px 0;
        position: relative;
        z-index: 1;
      }
      .dd-hero-lead {
        font-size: 1rem;
        line-height: 1.65;
        color: var(--dd-muted);
        max-width: 52ch;
        margin: 0 0 20px 0;
        position: relative;
        z-index: 1;
      }
      .dd-chip-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 8px;
        position: relative;
        z-index: 1;
      }
      .dd-chip {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 10px 14px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 500;
        color: var(--dd-text);
        background: rgba(22, 24, 34, 0.75);
        border: 1px solid rgba(157, 78, 221, 0.25);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
      }
      .dd-chip i { color: var(--dd-teal); font-size: 11px; }
      .dd-control-panel {
        border-radius: var(--dd-radius);
        border: 1px solid var(--dd-border);
        background: linear-gradient(180deg, rgba(22, 24, 34, 0.95) 0%, rgba(18, 19, 28, 0.98) 100%);
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.3);
        padding: 4px;
      }
      .dd-footer-bar {
        margin-top: auto;
        padding: 14px 18px;
        font-size: 11px;
        color: var(--dd-muted);
        border-top: 1px solid var(--dd-border);
        opacity: 0.9;
      }
      .dd-label {
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--dd-muted);
        margin-bottom: 6px;
        margin-top: 12px;
      }
      /* Dash dropdown dark theme */
      .Select-control {
        background: rgba(22, 24, 34, 0.95) !important;
        border: 1px solid var(--dd-border) !important;
        color: var(--dd-text) !important;
        border-radius: 10px !important;
        min-height: 40px !important;
      }
      .Select-menu-outer {
        background: #161822 !important;
        border: 1px solid var(--dd-border) !important;
        border-radius: 10px !important;
        z-index: 9999 !important;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5) !important;
      }
      .Select-option { background: #161822 !important; color: var(--dd-text) !important; }
      .Select-option:hover, .Select-option.is-focused { background: rgba(157, 78, 221, 0.25) !important; }
      .Select-value,
      .Select-value span,
      .Select-value-label,
      .Select--single > .Select-control .Select-value,
      .Select--single > .Select-control .Select-value .Select-value-label,
      .has-value.Select--single > .Select-control .Select-value,
      .has-value.Select--single > .Select-control .Select-value .Select-value-label,
      .Select.has-value.is-clearable.is-searchable.Select--single > .Select-control .Select-value,
      .Select.has-value.is-clearable.is-searchable.Select--single > .Select-control .Select-value .Select-value-label {
        color: #000000 !important;
        opacity: 1 !important;
        -webkit-text-fill-color: #000000 !important;
        font-weight: 600 !important;
      }
      .Select-placeholder {
        color: #000000 !important;
        opacity: 1 !important;
        -webkit-text-fill-color: #000000 !important;
      }
      .Select-arrow-zone .Select-arrow { border-color: var(--dd-muted) transparent transparent !important; }
      .Select-input input { color: #000000 !important; }
      .VirtualizedSelectOption { background: #161822 !important; color: var(--dd-text) !important; }
      input[type=range] { accent-color: var(--dd-purple); }
      .rc-slider-track { background: linear-gradient(90deg, var(--dd-purple), #7C3AED) !important; }
      .rc-slider-handle { border-color: var(--dd-purple) !important; box-shadow: 0 0 0 4px rgba(157, 78, 221, 0.2) !important; }
      /* DataTable dark */
      .dash-table-container .dash-spreadsheet-container .dash-spreadsheet-inner td {
        background: var(--dd-surface) !important;
        color: var(--dd-muted) !important;
        border: 1px solid rgba(157, 78, 221, 0.12) !important;
      }
      .dash-table-container .dash-spreadsheet-container .dash-spreadsheet-inner th {
        background: var(--dd-sidebar) !important;
        color: var(--dd-text) !important;
        border: 1px solid var(--dd-border) !important;
      }
      .previous-page, .next-page, .last-page, .first-page { color: var(--dd-text) !important; }
      .page-number { color: var(--dd-text) !important; }
    </style>
  </head>
  <body>
    {%app_entry%}
    <footer>
      {%config%}
      {%scripts%}
      {%renderer%}
    </footer>
  </body>
</html>"""

# ─────────────────────────────────────────────
# UI Helper Functions
# ─────────────────────────────────────────────
def card(title, children, icon="chart-bar"):
    return html.Div([
        html.Div([
            html.Div(html.I(className=f"fa fa-{icon}"), className="dd-card-header-icon"),
            html.Span(title, className="dd-card-title"),
        ], className="dd-card-header"),
        html.Div(children, style={"padding":"18px 22px 22px"}),
    ], className="dd-card", style={"marginBottom": "18px"})


def stat_badge(value, label, color=PURPLE, icon="circle"):
    return html.Div([
        html.I(className=f"fa fa-{icon}", style={"fontSize":"22px","color":color,"marginBottom":"8px"}),
        html.Div(str(value), style={"fontSize":"28px","fontWeight":"700","color":TEXT_LIGHT,
                                    "fontFamily":"'Outfit',sans-serif","letterSpacing":"-0.02em"}),
        html.Div(label, style={"fontSize":"11px","color":TEXT_MUTED,"letterSpacing":"0.06em",
                               "textTransform":"uppercase","fontWeight":"600"}),
    ], className="dd-stat-badge", style={
        "background":f"linear-gradient(145deg,{CARD_BG},{color}18)",
        "borderRadius":"14px","border":f"1px solid {color}55",
        "padding":"22px 18px","textAlign":"center","flex":"1 1 160px","minWidth":"140px","margin":"0",
        "boxShadow":f"0 8px 24px rgba(0,0,0,0.25), inset 0 1px 0 rgba(255,255,255,0.04)",
    })


def styled_btn(label_text, btn_id, icon="play"):
    return html.Button([
        html.I(className=f"fa fa-{icon}", style={"marginRight":"8px"}),
        label_text,
    ], id=btn_id, n_clicks=0, className="dd-btn-primary")


def mk_dropdown(dd_id, options, value=None):
    opts = [{"label": str(o), "value": o} for o in options]
    val  = value if value is not None else (opts[0]["value"] if opts else None)
    return dcc.Dropdown(
        id=dd_id, options=opts, value=val, clearable=False,
        style={"marginBottom":"12px","fontFamily":"'DM Sans',sans-serif"},
    )


def label(text):
    return html.Div(text, className="dd-label")

# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
NAV_ITEMS = [
    ("dashboard",   "Dashboard Overview",      "gauge"),
    ("graphical",   "Graphical Analysis",       "chart-line"),
    ("descriptive", "Statistical Measures",     "calculator"),
    ("probability", "Probability Distribution", "wave-square"),
    ("frequency",   "Frequency Distribution",   "table-cells-large"),
    ("regression",  "Regression Modeling",      "diagram-project"),
]

sidebar = html.Div([
    html.Div([
        html.Div([
            html.Div(
                html.Img(
                    src=app.get_asset_url("datadivas-logo.png"),
                    alt="DataDivas",
                    className="dd-sidebar-logo-img",
                ),
                className="dd-logo-tile",
            ),
            html.Div([
                html.Div("DataDivas", className="dd-app-title"),
                html.Div("Lung cancer analytics", className="dd-app-tagline"),
            ], style={"flex": "1", "minWidth": 0}),
        ], className="dd-sidebar-brand-inner"),
    ], className="dd-sidebar-brand"),

    html.Div("Workspace", className="dd-sidebar-label"),
    html.Div([
        html.Div([
            html.I(
                className=f"fa fa-{icon}",
                style={"width": "22px", "textAlign": "center", "color": TEAL, "fontSize": "14px"},
            ),
            html.Span(
                label_text,
                style={"fontSize": "13px", "fontWeight": "500", "lineHeight": "1.35"},
            ),
        ], id=f"nav-{tab}", n_clicks=0, className="nav-item-div")
        for tab, label_text, icon in NAV_ITEMS
    ], style={"flex": "1", "overflowY": "auto", "padding": "4px 0 12px"}),

    html.Div([
        html.I(className="fa fa-shield-heart", style={"marginRight": "8px", "color": TEAL}),
        "Research use · explore safely",
    ], className="dd-footer-bar"),
], className="dd-sidebar", style={
    "width": "272px",
    "minWidth": "272px",
    "background": SIDEBAR_BG,
    "height": "100vh",
    "position": "sticky",
    "top": "0",
    "overflow": "hidden",
    "fontFamily": "'DM Sans', sans-serif",
    "display": "flex",
    "flexDirection": "column",
})

# ─────────────────────────────────────────────
# Tab: Dashboard
# ─────────────────────────────────────────────
METHOD_CHIPS = [
    ("chart-line", "Graphical", "Histograms, pies, box & bar charts"),
    ("calculator", "Descriptive", "Full numeric summaries"),
    ("wave-square", "Probability", "Normal, Poisson, Binomial & more"),
    ("table-cells-large", "Frequency", "Tables & class intervals"),
    ("diagram-project", "Regression", "OLS fit & predictions"),
]

tab_dashboard = html.Div([
    html.Div([
        html.Div("Clinical analytics suite", style={
            "display": "inline-block",
            "fontSize": "11px",
            "fontWeight": "700",
            "letterSpacing": "0.12em",
            "textTransform": "uppercase",
            "color": TEAL,
            "marginBottom": "12px",
            "padding": "6px 12px",
            "borderRadius": "999px",
            "background": f"rgba(45,212,191,0.12)",
            "border": f"1px solid rgba(45,212,191,0.35)",
        }),
        html.H1("Welcome to DataDivas"),
        html.P(
            "An interactive workspace for researchers and clinicians to explore lung cancer data "
            "with clear visuals, rigorous statistics, and reproducible summaries—all in one place.",
            className="dd-hero-lead",
        ),
        html.Div([
            html.Span([
                html.I(className="fa fa-bolt", style={"color": TEAL, "marginRight": "6px"}),
                "Pick a module from the sidebar to begin",
            ], style={"fontSize": "13px", "color": TEXT_MUTED, "fontWeight": "500"}),
        ], style={"marginBottom": "14px"}),
        html.Div([
            html.Span([
                html.I(className=f"fa fa-{ico}"),
                html.Span(name, style={"fontWeight": "600", "marginRight": "6px"}),
                html.Span(desc, style={"color": TEXT_MUTED, "fontWeight": "400"}),
            ], className="dd-chip")
            for ico, name, desc in METHOD_CHIPS
        ], className="dd-chip-grid"),
    ], className="dd-hero"),

    html.Div([
        stat_badge(len(df), "Total Patients", PURPLE, "users"),
        stat_badge(round(df["age"].mean(), 1) if "age" in df.columns else "N/A",
                   "Average Age", "#3B82F6", "calendar"),
        stat_badge(round(df["size"].mean(), 1) if "size" in df.columns else "N/A",
                   "Avg Tumor Size (mm)", ACCENT_RED, "chart-simple"),
    ], style={"display": "flex", "marginBottom": "22px", "flexWrap": "wrap", "gap": "12px"}),

    card("Dataset preview", [
        dash_table.DataTable(
            data=df.head(20).to_dict("records"),
            columns=[{"name": c, "id": c} for c in df.columns],
            page_size=8,
            style_table={"overflowX":"auto"},
            style_header={"background":SIDEBAR_BG,"color":TEXT_LIGHT,
                          "fontWeight":"600","border":f"1px solid {PURPLE}44"},
            style_cell={"background":CARD_BG,"color":TEXT_MUTED,
                        "border":f"1px solid {PURPLE}22","fontSize":"13px","padding":"8px 12px"},
            style_data_conditional=[{"if":{"row_index":"odd"},"backgroundColor":"#232640"}],
        )
    ], icon="table"),

])

# ─────────────────────────────────────────────
# Tab: Graphical Analysis
# ─────────────────────────────────────────────
tab_graphical = html.Div([
    html.Div([
        # Controls
        html.Div([
            card("Analysis Controls", [
                label("X-axis Variable"),
                mk_dropdown("g-x", numeric_cols, numeric_cols[0]),
                label("Y-axis Variable"),
                mk_dropdown("g-y", numeric_cols, numeric_cols[1] if len(numeric_cols)>1 else numeric_cols[0]),
                label("Histogram Bins"),
                dcc.Slider(id="g-bins", min=5, max=60, step=5, value=15,
                           marks={5:"5",20:"20",40:"40",60:"60"},
                           tooltip={"placement":"bottom"}),
                label("Plot Type"),
                mk_dropdown("g-type", ["Histogram","Pie Chart","Box Plot","Bar Chart","Multiple Bar Chart"], "Histogram"),
                dcc.Checklist(id="g-trend",
                              options=[{"label":"  Add Trend Line","value":"yes"}],
                              value=["yes"],
                              style={"color":TEXT_MUTED,"fontSize":"13px","marginTop":"8px"}),
                styled_btn("Generate Plot", "g-btn", "chart-bar"),
            ], icon="sliders"),
        ], className="dd-control-panel", style={"width":"288px","minWidth":"288px","alignSelf":"flex-start"}),

        # Plot + table
        html.Div([
            card("Data Visualisation",
                 [dcc.Graph(id="g-plot", style={"height":"400px"})], icon="chart-line"),
            card("Data Table", [
                dash_table.DataTable(
                    id="g-table",
                    data=df.to_dict("records"),
                    columns=[{"name":c,"id":c} for c in df.columns],
                    page_size=6,
                    style_table={"overflowX":"auto"},
                    style_header={"background":SIDEBAR_BG,"color":TEXT_LIGHT,
                                  "fontWeight":"600","border":f"1px solid {PURPLE}44"},
                    style_cell={"background":CARD_BG,"color":TEXT_MUTED,
                                "border":f"1px solid {PURPLE}22","fontSize":"12px","padding":"7px 10px"},
                )
            ], icon="table"),
        ], style={"flex":"1"}),
    ], style={"display":"flex","gap":"18px"}),
])

# ─────────────────────────────────────────────
# Tab: Statistical Measures
# ─────────────────────────────────────────────
tab_descriptive = html.Div([
    html.Div([
        html.Div([
            card("Variable Selection", [
                label("Select Variable"),
                mk_dropdown("s-var", numeric_cols, numeric_cols[0]),
                styled_btn("Calculate Statistics", "s-btn", "calculator"),
            ], icon="sliders"),
        ], className="dd-control-panel", style={"width":"288px","minWidth":"288px","alignSelf":"flex-start"}),

        html.Div([
            html.Div(id="s-badges",
                     style={"display":"flex","flexWrap":"wrap","gap":"10px","marginBottom":"18px"}),
            card("Distribution Plot",
                 [dcc.Graph(id="s-plot", style={"height":"340px"})], icon="chart-bar"),
            card("Detailed Summary", [
                html.Pre(id="s-summary", style={
                    "color":TEAL,"fontFamily":"monospace","fontSize":"13px",
                    "background":"#0F1117","padding":"16px","borderRadius":"8px",
                    "maxHeight":"220px","overflowY":"auto","margin":"0",
                })
            ], icon="list"),
        ], style={"flex":"1"}),
    ], style={"display":"flex","gap":"18px"}),
])

# ─────────────────────────────────────────────
# Tab: Probability Distribution
# ─────────────────────────────────────────────
tab_probability = html.Div([
    html.Div([
        html.Div([
            card("Distribution Analysis", [
                label("Select Variable"),
                mk_dropdown("p-var", numeric_cols, numeric_cols[0]),
                label("Distribution Type"),
                mk_dropdown("p-type", ["Normal","Poisson","Binomial","Hypergeometric"], "Normal"),
                styled_btn("Analyze Distribution", "p-btn", "wave-square"),
            ], icon="sliders"),
        ], className="dd-control-panel", style={"width":"288px","minWidth":"288px","alignSelf":"flex-start"}),

        html.Div([
            card("Distribution Plot",
                 [dcc.Graph(id="p-plot", style={"height":"380px"})], icon="chart-area"),
            card("Distribution Statistics", [
                html.Pre(id="p-summary", style={
                    "color":TEAL,"fontFamily":"monospace","fontSize":"13px",
                    "background":"#0F1117","padding":"16px","borderRadius":"8px","margin":"0",
                })
            ], icon="list"),
        ], style={"flex":"1"}),
    ], style={"display":"flex","gap":"18px"}),
])

# ─────────────────────────────────────────────
# Tab: Frequency Distribution
# ─────────────────────────────────────────────
tab_frequency = html.Div([
    html.Div([
        html.Div([
            card("Frequency Analysis Controls", [
                label("Select Variable"),
                mk_dropdown("freq-var", freq_cols, freq_cols[0] if freq_cols else None),
                styled_btn("Generate Frequency Table", "freq-btn", "table-list"),
            ], icon="sliders"),
        ], className="dd-control-panel", style={"width":"288px","minWidth":"288px","alignSelf":"flex-start"}),

        html.Div([
            card("Frequency Distribution Table", [
                dash_table.DataTable(
                    id="freq-table",
                    columns=[{"name":"Category","id":"Category"},
                             {"name":"Frequency","id":"Frequency"},
                             {"name":"Percentage (%)","id":"Percentage (%)"}],
                    data=[],
                    page_size=10,
                    style_table={"overflowX":"auto"},
                    style_header={"background":SIDEBAR_BG,"color":TEXT_LIGHT,
                                  "fontWeight":"600","border":f"1px solid {PURPLE}44"},
                    style_cell={"background":CARD_BG,"color":TEXT_MUTED,
                                "border":f"1px solid {PURPLE}22","fontSize":"13px","padding":"8px 12px"},
                    style_data_conditional=[{"if":{"row_index":"odd"},"backgroundColor":"#232640"}],
                )
            ], icon="table-cells-large"),
        ], style={"flex":"1"}),
    ], style={"display":"flex","gap":"18px"}),
])

# ─────────────────────────────────────────────
# Tab: Regression Modeling
# ─────────────────────────────────────────────
age_min = int(df["age"].min()) if "age" in df.columns else 20
age_max = int(df["age"].max()) if "age" in df.columns else 90

tab_regression = html.Div([
    html.Div([
        html.Div([
            card("Regression Parameters", [
                label("Predictor (X)"),
                mk_dropdown("r-x", numeric_cols, "age" if "age" in numeric_cols else numeric_cols[0]),
                label("Response (Y)"),
                mk_dropdown("r-y", numeric_cols, "size" if "size" in numeric_cols else
                            (numeric_cols[1] if len(numeric_cols)>1 else numeric_cols[0])),
                label("Prediction Value"),
                dcc.Slider(id="r-age", min=age_min, max=age_max, step=1, value=50,
                           marks={age_min:str(age_min), age_max:str(age_max)},
                           tooltip={"placement":"bottom"}),
                styled_btn("Calculate Regression", "r-btn", "calculator"),
            ], icon="sliders"),
        ], className="dd-control-panel", style={"width":"288px","minWidth":"288px","alignSelf":"flex-start"}),

        html.Div([
            card("Regression Plot",
                 [dcc.Graph(id="r-scatter", style={"height":"380px"})], icon="diagram-project"),
            card("Prediction Results & Residuals", [
                html.Pre(id="r-results", style={
                    "color":TEAL,"fontFamily":"monospace","fontSize":"13px",
                    "background":"#0F1117","padding":"16px","borderRadius":"8px",
                    "marginBottom":"16px","margin":"0 0 16px 0",
                }),
                dcc.Graph(id="r-residuals", style={"height":"280px"}),
            ], icon="list"),
        ], style={"flex":"1"}),
    ], style={"display":"flex","gap":"18px"}),
])

TAB_CONTENT = {
    "dashboard":   tab_dashboard,
    "graphical":   tab_graphical,
    "descriptive": tab_descriptive,
    "probability": tab_probability,
    "frequency":   tab_frequency,
    "regression":  tab_regression,
}

# ─────────────────────────────────────────────
# Layout
# ─────────────────────────────────────────────
app.layout = html.Div([
    dcc.Store(id="active-tab", data="dashboard"),

    html.Div([
        sidebar,

        html.Div([
            html.Div([
                html.Div([
                    html.Div(id="page-heading", children="Dashboard Overview", style={
                        "fontSize": "clamp(1.15rem, 2vw, 1.35rem)",
                        "fontWeight": "700",
                        "color": TEXT_LIGHT,
                        "fontFamily": "'Outfit',sans-serif",
                        "letterSpacing": "-0.02em",
                    }),
                    html.Div(
                        "Lung cancer data · statistical exploration",
                        style={"fontSize": "13px", "color": TEXT_MUTED, "marginTop": "4px", "fontWeight": "500"},
                    ),
                ]),
            ], className="dd-topbar", style={"padding": "18px 28px"}),

            html.Div(
                id="page-content",
                className="dd-main-area",
                style={
                    "padding": "26px 28px 40px",
                    "overflowY": "auto",
                    "flex": "1",
                    "maxWidth": "1480px",
                    "width": "100%",
                    "margin": "0 auto",
                },
            ),
        ], style={
            "flex": "1",
            "display": "flex",
            "flexDirection": "column",
            "minHeight": "100vh",
            "background": CONTENT_BG,
            "overflow": "hidden",
        }),
    ], style={"display": "flex", "height": "100vh", "overflow": "hidden"}),
])

# ─────────────────────────────────────────────
# Callbacks
# ─────────────────────────────────────────────

# ── Navigation ──
@app.callback(
    Output("active-tab", "data"),
    [Input(f"nav-{tab}", "n_clicks") for tab, _, _ in NAV_ITEMS],
    prevent_initial_call=False,
)
def switch_tab(*args):
    ctx = callback_context
    if not ctx.triggered:
        return "dashboard"
    for tab, _, _ in NAV_ITEMS:
        if f"nav-{tab}" in ctx.triggered[0]["prop_id"]:
            return tab
    return "dashboard"


@app.callback(
    [Output(f"nav-{tab}", "className") for tab, _, _ in NAV_ITEMS],
    Input("active-tab", "data"),
)
def highlight_nav(active):
    return ["nav-item-div active-nav" if tab == active else "nav-item-div" for tab, _, _ in NAV_ITEMS]


@app.callback(
    Output("page-content", "children"),
    Output("page-heading", "children"),
    Input("active-tab", "data"),
)
def render_page(tab):
    titles = {t: l for t, l, _ in NAV_ITEMS}
    return TAB_CONTENT.get(tab, tab_dashboard), titles.get(tab, "Dashboard")


# ── Graphical Analysis ──
@app.callback(
    Output("g-plot", "figure"),
    Input("g-btn", "n_clicks"),
    State("g-x", "value"),
    State("g-y", "value"),
    State("g-bins", "value"),
    State("g-type", "value"),
    State("g-trend", "value"),
    prevent_initial_call=True,
)
def update_graph(_, x_col, y_col, bins, plot_type, trend):
    fig = go.Figure()

    if plot_type == "Histogram":
        col = df[x_col].dropna()
        fig.add_trace(go.Histogram(x=col, nbinsx=bins, name=x_col,
                                   marker_color=PURPLE, opacity=0.75))
        kde_x = np.linspace(col.min(), col.max(), 200)
        kde   = stats.gaussian_kde(col)
        scale = len(col) * (col.max() - col.min()) / bins
        fig.add_trace(go.Scatter(x=kde_x, y=kde(kde_x)*scale, mode="lines",
                                 line=dict(color=TEAL, width=2), name="KDE"))
        fig.update_layout(title=f"Distribution of {x_col}",
                          xaxis_title=x_col, yaxis_title="Count")

    elif plot_type == "Pie Chart":
        pie_data = df[x_col].dropna().round(0).astype(int).value_counts().sort_values(ascending=False)
        if len(pie_data) > 8:
            top = pie_data.iloc[:8]
            other_sum = pie_data.iloc[8:].sum()
            pie_data = pd.concat([top, pd.Series({"Other": other_sum})])
        fig.add_trace(go.Pie(
            labels=[str(v) for v in pie_data.index],
            values=pie_data.values,
            hole=0.35,
            marker=dict(colors=[PURPLE, TEAL, ACCENT_RED, "#3B82F6", "#10B981", "#F59E0B", "#A855F7", "#EC4899", "#64748B"]),
        ))
        fig.update_layout(title=f"Proportion of {x_col} values")

    elif plot_type == "Box Plot":
        fig.add_trace(go.Box(y=df[x_col], name=x_col, marker_color=PURPLE,
                             boxmean="sd", fillcolor=to_rgba(PURPLE, 0.33), line_color=TEAL))
        fig.update_layout(title=f"Box Plot of {x_col}", yaxis_title=x_col)

    elif plot_type == "Bar Chart":
        sub = df[[x_col, y_col]].dropna().copy()
        if sub[x_col].nunique() <= 12:
            bar_df = sub.groupby(x_col, as_index=False)[y_col].mean().sort_values(x_col)
            x_vals = bar_df[x_col].astype(str)
            y_vals = bar_df[y_col]
            x_title = x_col
        else:
            sub["x_bin"] = pd.cut(sub[x_col], bins=8, duplicates="drop")
            bar_df = sub.groupby("x_bin", as_index=False)[y_col].mean()
            x_vals = bar_df["x_bin"].astype(str)
            y_vals = bar_df[y_col]
            x_title = f"{x_col} (binned)"

        fig.add_trace(go.Bar(x=x_vals, y=y_vals, marker_color=PURPLE, name=f"Mean {y_col}"))
        fig.update_layout(title=f"Bar Chart: Mean {y_col} by {x_col}",
                          xaxis_title=x_title, yaxis_title=f"Mean {y_col}")

    elif plot_type == "Multiple Bar Chart":
        sub = df[[x_col, y_col]].dropna().copy()
        if sub[x_col].nunique() <= 10:
            grp = sub.groupby(x_col)[y_col]
            labels = grp.mean().index.astype(str)
        else:
            sub["x_bin"] = pd.cut(sub[x_col], bins=6, duplicates="drop")
            grp = sub.groupby("x_bin")[y_col]
            labels = grp.mean().index.astype(str)

        fig.add_trace(go.Bar(x=labels, y=grp.mean().values, name="Mean", marker_color=PURPLE))
        fig.add_trace(go.Bar(x=labels, y=grp.median().values, name="Median", marker_color=TEAL))
        fig.update_layout(
            title=f"Multiple Bar Chart: {y_col} by {x_col}",
            xaxis_title=f"{x_col} groups",
            yaxis_title=y_col,
            barmode="group",
        )

    fig.update_layout(**PLOT_LAYOUT)
    return fig


@app.callback(
    Output("freq-table", "data"),
    Input("freq-btn", "n_clicks"),
    State("freq-var", "value"),
    prevent_initial_call=True,
)
def update_frequency_table(_, var):
    if var is None or var not in df.columns:
        return []

    col = df[var].dropna()
    if col.empty:
        return []

    # Show class intervals for quantitative variables.
    if pd.api.types.is_numeric_dtype(col) and col.nunique() > 10:
        k = int(np.ceil(1 + 3.322 * np.log10(len(col))))  # Sturges rule
        k = max(5, min(12, k))
        binned = pd.cut(col, bins=k, include_lowest=True, duplicates="drop")
        counts = binned.value_counts().sort_index()
        class_labels = []
        for interval in counts.index:
            left = float(interval.left)
            right = float(interval.right)
            class_labels.append(f"{left:.2f} - {right:.2f}")
        category_values = class_labels
    else:
        counts = col.astype(str).value_counts().sort_values(ascending=False)
        category_values = counts.index.astype(str).tolist()

    pct = (counts / counts.sum() * 100).round(2)
    freq_df = pd.DataFrame({
        "Category": category_values,
        "Frequency": counts.values.astype(int),
        "Percentage (%)": pct.values,
    })
    return freq_df.to_dict("records")


# ── Statistical Measures ──
@app.callback(
    Output("s-badges", "children"),
    Output("s-plot", "figure"),
    Output("s-summary", "children"),
    Input("s-btn", "n_clicks"),
    State("s-var", "value"),
    prevent_initial_call=True,
)
def update_stats(_, var):
    col = df[var].dropna()
    n   = len(col)
    mean, sd = col.mean(), col.std()
    mn, med, mx = col.min(), col.median(), col.max()

    badges = [
        stat_badge(n,             "Sample Size", PURPLE,     "hashtag"),
        stat_badge(round(mean,2), "Mean",        "#3B82F6",  "calculator"),
        stat_badge(round(sd,2),   "Std Dev",     ACCENT_RED, "chart-line"),
        stat_badge(round(mn,2),   "Minimum",     TEAL,       "arrow-down"),
        stat_badge(round(med,2),  "Median",      "#F59E0B",  "equals"),
        stat_badge(round(mx,2),   "Maximum",     "#10B981",  "arrow-up"),
    ]

    kde_x = np.linspace(mn - sd, mx + sd, 200)
    kde   = stats.gaussian_kde(col)

    fig = go.Figure()
    fig.add_trace(go.Histogram(x=col, nbinsx=30, name=var,
                               marker_color=PURPLE, opacity=0.65,
                               histnorm="probability density"))
    fig.add_trace(go.Scatter(x=kde_x, y=kde(kde_x), mode="lines",
                             line=dict(color=TEAL, width=2), name="KDE"))
    fig.add_vline(x=mean, line_dash="dash", line_color=ACCENT_RED,
                  annotation_text="Mean", annotation_font_color=ACCENT_RED)
    fig.add_vline(x=med,  line_dash="dash", line_color="#3B82F6",
                  annotation_text="Median", annotation_font_color="#3B82F6")
    fig.update_layout(title=f"Distribution of {var}", xaxis_title=var,
                      yaxis_title="Density", **PLOT_LAYOUT)

    summary = (
        f"Summary for: {var}\n"
        f"{'─'*32}\n"
        f"Count  : {n}\n"
        f"Mean   : {mean:.4f}\n"
        f"Std    : {sd:.4f}\n"
        f"Min    : {mn:.4f}\n"
        f"25%    : {col.quantile(0.25):.4f}\n"
        f"50%    : {col.quantile(0.50):.4f}\n"
        f"75%    : {col.quantile(0.75):.4f}\n"
        f"Max    : {mx:.4f}"
    )
    return badges, fig, summary


# ── Probability Distribution ──
@app.callback(
    Output("p-plot", "figure"),
    Output("p-summary", "children"),
    Input("p-btn", "n_clicks"),
    State("p-var", "value"),
    State("p-type", "value"),
    prevent_initial_call=True,
)
def update_prob(_, var, dist_type):
    col  = df[var].dropna().values
    mean, sd = col.mean(), col.std()
    fig  = go.Figure()
    dist_details = ""

    if dist_type == "Normal":
        xr  = np.linspace(col.min()-sd, col.max()+sd, 200)
        kde = stats.gaussian_kde(col)
        fig.add_trace(go.Histogram(x=col, nbinsx=30, histnorm="probability density",
                                   marker_color=PURPLE, opacity=0.55, name="Data"))
        fig.add_trace(go.Scatter(x=xr, y=kde(xr), mode="lines",
                                 line=dict(color=TEAL, width=2), name="KDE"))
        fig.add_trace(go.Scatter(x=xr, y=stats.norm.pdf(xr, mean, sd), mode="lines",
                                 line=dict(color=ACCENT_RED, width=2, dash="dash"),
                                 name="Normal Fit"))
        fig.update_layout(title=f"Normal Distribution vs Actual – {var}")
        dist_details = f"Distribution   : Normal\nParameters     : mu={mean:.4f}, sigma={sd:.4f}\n"

    elif dist_type == "Poisson":
        x_int = np.clip(np.rint(col), 0, None).astype(int)
        lam = max(float(x_int.mean()), 1e-6)
        k = np.arange(0, max(x_int.max(), int(lam + 4 * np.sqrt(lam))) + 1)
        obs = pd.Series(x_int).value_counts().sort_index()
        obs_prob = obs / obs.sum()
        fig.add_trace(go.Bar(x=obs_prob.index, y=obs_prob.values, name="Observed PMF",
                             marker_color=PURPLE, opacity=0.70))
        fig.add_trace(go.Scatter(x=k, y=stats.poisson.pmf(k, mu=lam), mode="lines+markers",
                                 line=dict(color=TEAL, width=2), name="Poisson PMF"))
        fig.update_layout(title=f"Poisson Distribution Fit – {var}",
                          xaxis_title=f"{var} (integer classes)",
                          yaxis_title="Probability")
        dist_details = f"Distribution   : Poisson\nParameter      : lambda={lam:.4f}\n"

    elif dist_type == "Binomial":
        x_int = np.clip(np.rint(col), 0, None).astype(int)
        m = float(x_int.mean())
        v = float(x_int.var())
        x_max = int(x_int.max())
        # Method-of-moments can yield huge n when p is forced toward 0.01; plotting
        # np.arange(0, n+1) then freezes the browser. Cap n for the fitted PMF only.
        MAX_BINOM_N = 500
        if m <= 0:
            p = 0.5
            n_trials = max(x_max, 1)
        else:
            p_mm = 1 - (v / m)
            p_mm = float(np.clip(p_mm, 0.01, 0.99))
            n_trials = max(int(round(m / p_mm)), x_max, 1)
        n_uncapped = n_trials
        n_trials = int(min(n_trials, MAX_BINOM_N))
        p = float(np.clip(m / n_trials, 0.01, 0.99)) if n_trials > 0 else 0.5
        k = np.arange(0, n_trials + 1)
        obs = pd.Series(x_int).value_counts().sort_index()
        obs_prob = obs / obs.sum()
        fig.add_trace(go.Bar(x=obs_prob.index, y=obs_prob.values, name="Observed PMF",
                             marker_color=PURPLE, opacity=0.70))
        fig.add_trace(go.Scatter(x=k, y=stats.binom.pmf(k, n=n_trials, p=p), mode="lines+markers",
                                 line=dict(color=TEAL, width=2), name="Binomial PMF"))
        fig.update_layout(title=f"Binomial Distribution Fit – {var}",
                          xaxis_title=f"{var} (integer classes)",
                          yaxis_title="Probability")
        cap_note = f" (display cap: n≤{MAX_BINOM_N}" + (f", raw n was {n_uncapped}" if n_uncapped > MAX_BINOM_N else "") + ")\n"
        dist_details = f"Distribution   : Binomial\nParameters     : n={n_trials}, p={p:.4f}{cap_note}"

    elif dist_type == "Hypergeometric":
        x_int = np.clip(np.rint(col), 0, None).astype(int)
        draw_size = max(1, int(np.median(x_int)) + 1)
        population_size = max(40, int(x_int.max() * 4 + draw_size + 10))
        success_in_pop = int(np.clip(round((x_int.mean() / max(draw_size, 1)) * population_size),
                                     1, population_size - 1))
        draw_size = int(np.clip(draw_size, 1, population_size - 1))
        low, high = stats.hypergeom.support(population_size, success_in_pop, draw_size)
        k = np.arange(low, high + 1)
        obs = pd.Series(x_int).value_counts().sort_index()
        obs_prob = obs / obs.sum()
        fig.add_trace(go.Bar(x=obs_prob.index, y=obs_prob.values, name="Observed PMF",
                             marker_color=PURPLE, opacity=0.70))
        fig.add_trace(go.Scatter(
            x=k,
            y=stats.hypergeom.pmf(k, M=population_size, n=success_in_pop, N=draw_size),
            mode="lines+markers",
            line=dict(color=TEAL, width=2),
            name="Hypergeometric PMF",
        ))
        fig.update_layout(title=f"Hypergeometric Distribution Fit – {var}",
                          xaxis_title=f"{var} (integer classes)",
                          yaxis_title="Probability")
        dist_details = (
            f"Distribution   : Hypergeometric\n"
            f"Parameters     : M={population_size}, n={success_in_pop}, N={draw_size}\n"
        )

    fig.update_layout(**PLOT_LAYOUT)

    sw_stat, sw_p = stats.shapiro(col[:5000])
    skewness  = stats.skew(col)
    kurtosis  = stats.kurtosis(col)
    summary = (
        f"Distribution Summary for: {var}\n"
        f"{'─'*36}\n"
        f"{dist_details}"
        f"Sample Size    : {len(col)}\n"
        f"Mean           : {mean:.4f}\n"
        f"Std Deviation  : {sd:.4f}\n"
        f"Median         : {np.median(col):.4f}\n"
        f"Skewness       : {skewness:.4f}\n"
        f"Excess Kurtosis: {kurtosis:.4f}\n"
        f"Range          : {col.max()-col.min():.4f}\n"
        f"IQR            : {np.percentile(col,75)-np.percentile(col,25):.4f}\n\n"
        f"Shapiro-Wilk Test:\n"
        f"  W       : {sw_stat:.4f}\n"
        f"  p-value : {sw_p:.4f}\n"
        f"  Result  : {'Likely normal (p > 0.05)' if sw_p > 0.05 else 'Not normal (p ≤ 0.05)'}"
    )
    return fig, summary


# ── Regression Modeling ──
@app.callback(
    Output("r-scatter",  "figure"),
    Output("r-results",  "children"),
    Output("r-residuals","figure"),
    Input("r-btn", "n_clicks"),
    State("r-x",   "value"),
    State("r-y",   "value"),
    State("r-age", "value"),
    prevent_initial_call=True,
)
def update_regression(_, x_col, y_col, pred_val):
    sub   = df[[x_col, y_col]].dropna()
    X     = sm.add_constant(sub[x_col])
    model = sm.OLS(sub[y_col], X).fit()
    intercept, slope = model.params

    xr       = np.linspace(sub[x_col].min(), sub[x_col].max(), 200)
    pred_line = intercept + slope * xr

    xr_sm   = sm.add_constant(pd.DataFrame({x_col: xr}))
    pred_ci = model.get_prediction(xr_sm).summary_frame(alpha=0.05)

    pt_df   = sm.add_constant(pd.DataFrame({x_col: [pred_val]}), has_constant="add")
    pt_pred = model.get_prediction(pt_df).summary_frame(alpha=0.05)
    pt_y    = pt_pred["mean"].values[0]
    pt_lo   = pt_pred["mean_ci_lower"].values[0]
    pt_hi   = pt_pred["mean_ci_upper"].values[0]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=sub[x_col], y=sub[y_col], mode="markers",
                             marker=dict(color=PURPLE, size=7, opacity=0.7), name="Data"))
    fig.add_trace(go.Scatter(
        x=np.concatenate([xr, xr[::-1]]),
        y=np.concatenate([pred_ci["mean_ci_upper"], pred_ci["mean_ci_lower"][::-1]]),
        fill="toself", fillcolor=to_rgba(TEAL, 0.20),
        line=dict(color="rgba(0,0,0,0)"), name="95% CI"))
    fig.add_trace(go.Scatter(x=xr, y=pred_line, mode="lines",
                             line=dict(color=TEAL, width=2), name="Regression Line"))
    fig.add_vline(x=pred_val, line_dash="dash", line_color=ACCENT_RED)
    fig.add_trace(go.Scatter(x=[pred_val], y=[pt_y], mode="markers",
                             marker=dict(color=ACCENT_RED, size=12, symbol="star"),
                             name=f"Prediction"))
    fig.add_annotation(x=float(sub[x_col].max())*0.75, y=float(sub[y_col].max())*0.9,
                       text=f"y = {intercept:.3f} + {slope:.3f}·x",
                       showarrow=False, font=dict(color=TEXT_LIGHT, size=13))
    fig.update_layout(title=f"{y_col} vs {x_col} – Regression",
                      xaxis_title=x_col, yaxis_title=y_col, **PLOT_LAYOUT)

    res_fig = go.Figure()
    res_fig.add_trace(go.Scatter(x=model.fittedvalues, y=model.resid, mode="markers",
                                 marker=dict(color=PURPLE, size=6, opacity=0.7), name="Residuals"))
    res_fig.add_hline(y=0, line_dash="dash", line_color=ACCENT_RED)
    res_fig.update_layout(title="Residual Plot", xaxis_title="Fitted Values",
                          yaxis_title="Residuals", **PLOT_LAYOUT)

    results = (
        f"Regression Summary\n"
        f"{'─'*36}\n"
        f"Formula    : {y_col} ~ {x_col}\n"
        f"Intercept  : {intercept:.4f}\n"
        f"Slope      : {slope:.4f}\n"
        f"R²         : {model.rsquared:.4f}\n"
        f"Adj. R²    : {model.rsquared_adj:.4f}\n"
        f"F-stat     : {model.fvalue:.4f}  (p = {model.f_pvalue:.4e})\n\n"
        f"Prediction for {x_col} = {pred_val}\n"
        f"{'─'*36}\n"
        f"Point Estimate : {pt_y:.4f}\n"
        f"95% CI         : [{pt_lo:.4f}, {pt_hi:.4f}]"
    )
    return fig, results, res_fig


# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 DataDivas is starting...")
    print("📌 Open your browser at: http://localhost:8050\n")
    app.run(debug=False, port=8050)
