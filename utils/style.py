import streamlit as st

# Palet warna BI Dashboard yang konsisten di seluruh grafik
BI_PALETTE = [
    "#2563EB",  # Royal Blue
    "#0D9488",  # Teal
    "#D97706",  # Amber Gold
    "#7C3AED",  # Violet
    "#E11D48",  # Rose
    "#0284C7",  # Sky Blue
    "#059669",  # Emerald
    "#EA580C",  # Orange
]

# Ikon SVG minimalis bergaya Lucide (tanpa emoji)
SVG_ICONS = {
    "docs": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    "layers": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "alert": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    "cpu": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/><path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/></svg>',
    "court": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="22" x2="21" y2="22"/><line x1="6" y1="18" x2="6" y2="11"/><line x1="10" y1="18" x2="10" y2="11"/><line x1="14" y1="18" x2="14" y2="11"/><line x1="18" y1="18" x2="18" y2="11"/><polygon points="12 2 20 7 4 7"/></svg>',
    "clock": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "check": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    "chart": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
    "target": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "gauge": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg>',
}

ACCENT_STYLES = {
    "blue":   {"bar": "#2563EB", "bg": "#EFF6FF", "fg": "#1D4ED8", "pill_bg": "#DBEAFE", "pill_fg": "#1E40AF"},
    "teal":   {"bar": "#0D9488", "bg": "#F0FDFA", "fg": "#0F766E", "pill_bg": "#CCFBF1", "pill_fg": "#115E59"},
    "amber":  {"bar": "#D97706", "bg": "#FFFBEB", "fg": "#B45309", "pill_bg": "#FEF3C7", "pill_fg": "#92400E"},
    "violet": {"bar": "#7C3AED", "bg": "#F5F3FF", "fg": "#6D28D9", "pill_bg": "#EDE9FE", "pill_fg": "#5B21B6"},
    "emerald":{"bar": "#059669", "bg": "#ECFDF5", "fg": "#047857", "pill_bg": "#D1FAE5", "pill_fg": "#065F46"},
    "rose":   {"bar": "#E11D48", "bg": "#FFF1F2", "fg": "#BE123C", "pill_bg": "#FFE4E6", "pill_fg": "#9F1239"},
}


def inject_custom_css():
    """Menyuntikkan CSS BI Dashboard modern: dark navy sidebar, kartu putih terstruktur, aksen warna terukur."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        /* Kanvas dashboard utama */
        .stApp {
            background-color: #F1F5F9;
            color: #0F172A;
        }

        /* Ruang aman atas agar tidak terpotong toolbar Streamlit */
        .block-container {
            padding-top: 2.8rem !important;
            padding-bottom: 3.5rem !important;
            max-width: 1280px;
        }

        /* ================= DARK NAVY SIDEBAR (ALA BI DASHBOARD) ================= */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0F172A 0%, #16223C 100%) !important;
            border-right: 1px solid #1E293B !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
            padding-top: 0.25rem;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
            border-radius: 9px !important;
            margin: 3px 8px !important;
            padding: 0.52rem 0.8rem !important;
            transition: all 0.16s ease !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a span {
            color: #CBD5E1 !important;
            font-weight: 500 !important;
            font-size: 0.88rem !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
            background-color: rgba(56, 189, 248, 0.12) !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover span {
            color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: linear-gradient(90deg, #2563EB 0%, #1D4ED8 100%) !important;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.32);
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] span {
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }
        /* Label, teks & widget filter di sidebar agar kontras tajam di latar navy */
        section[data-testid="stSidebar"] .stMarkdown p,
        section[data-testid="stSidebar"] .stMarkdown strong,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] label p {
            color: #E2E8F0 !important;
        }
        section[data-testid="stSidebar"] [data-baseweb="select"] > div {
            background-color: #1E293B !important;
            border-color: #334155 !important;
            color: #F8FAFC !important;
            border-radius: 8px !important;
        }
        section[data-testid="stSidebar"] [data-baseweb="select"] input {
            color: #F8FAFC !important;
        }
        section[data-testid="stSidebar"] [data-baseweb="tag"] {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] button[kind="header"] {
            color: #CBD5E1 !important;
        }

        /* ================= TOP HEADER BAR ================= */
        .dash-header {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #2563EB;
            border-radius: 12px;
            padding: 1.2rem 1.5rem;
            margin-bottom: 1.35rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 1rem;
            flex-wrap: wrap;
        }
        .dash-header-left {
            flex: 1 1 520px;
        }
        .dash-kicker {
            display: inline-block;
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.07em;
            text-transform: uppercase;
            color: #1D4ED8;
            background: #EFF6FF;
            border: 1px solid #BFDBFE;
            padding: 3px 9px;
            border-radius: 6px;
            margin-bottom: 0.45rem;
        }
        .dash-title {
            font-size: 1.55rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            line-height: 1.25;
            color: #0F172A;
            margin: 0 0 0.3rem 0;
        }
        .dash-subtitle {
            font-size: 0.88rem;
            line-height: 1.5;
            color: #475569;
            margin: 0;
            max-width: 780px;
        }
        .dash-status {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            color: #065F46;
            font-size: 0.76rem;
            font-weight: 600;
            padding: 6px 12px;
            border-radius: 999px;
            white-space: nowrap;
        }
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #10B981;
            display: inline-block;
        }

        /* ================= KPI CARDS (COLOR CODED) ================= */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1.1rem 1.2rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            height: 100%;
            transition: transform 0.16s ease, box-shadow 0.16s ease;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.07);
        }
        .kpi-top {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 8px;
            margin-bottom: 0.55rem;
        }
        .kpi-label {
            font-size: 0.76rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            line-height: 1.3;
        }
        .kpi-icon {
            width: 36px;
            height: 36px;
            border-radius: 9px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }
        .kpi-value {
            font-size: 1.72rem;
            font-weight: 800;
            letter-spacing: -0.025em;
            font-variant-numeric: tabular-nums;
            color: #0F172A;
            line-height: 1.15;
            margin-bottom: 0.5rem;
        }
        .kpi-pill {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 600;
            padding: 3px 9px;
            border-radius: 6px;
            line-height: 1.35;
        }

        /* ================= DASHBOARD PANEL / CHART CARD ================= */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04) !important;
        }
        .panel-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.35rem;
        }
        .panel-title {
            font-size: 0.98rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0;
        }
        .panel-tag {
            font-size: 0.7rem;
            font-weight: 600;
            color: #475569;
            background: #F1F5F9;
            padding: 3px 8px;
            border-radius: 6px;
        }
        .panel-desc {
            font-size: 0.8rem;
            color: #64748B;
            margin: 0 0 0.65rem 0;
        }

        /* Kartu Pipeline Grid */
        .pipe-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
            margin-top: 0.6rem;
        }
        @media (max-width: 768px) {
            .pipe-grid { grid-template-columns: 1fr; }
        }
        .pipe-box {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.8rem 0.95rem;
        }
        .pipe-badge {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 2px 8px;
            border-radius: 5px;
            margin-bottom: 0.4rem;
        }
        .pipe-text {
            font-size: 0.82rem;
            color: #334155;
            line-height: 1.45;
            margin: 0;
        }

        /* Prediction Result Banner & Strength Meter */
        .pred-banner {
            border-radius: 12px;
            padding: 1.15rem 1.35rem;
            margin-bottom: 1rem;
            border: 1px solid;
        }
        .pred-banner-title {
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.25rem;
        }
        .pred-banner-value {
            font-size: 1.18rem;
            font-weight: 800;
            margin: 0;
        }
        .meter-track {
            width: 100%;
            height: 10px;
            background: #E2E8F0;
            border-radius: 999px;
            overflow: hidden;
            margin-top: 0.5rem;
        }
        .meter-fill {
            height: 100%;
            border-radius: 999px;
        }

        /* Keyword chips berwarna halus */
        .kw-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 7px;
            margin: 0.45rem 0 0.85rem 0;
        }
        .kw-chip {
            background: #EFF6FF;
            color: #1E40AF;
            border: 1px solid #BFDBFE;
            padding: 4px 11px;
            border-radius: 7px;
            font-size: 0.8rem;
            font-weight: 600;
        }

        /* Tombol Utama Vibrant Royal Blue */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 9px !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            padding: 0.55rem 1.25rem !important;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25) !important;
            transition: all 0.16s ease !important;
        }
        .stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 16px rgba(37, 99, 235, 0.35) !important;
        }

        /* Segmented Pill Tabs ala Dashboard */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background: #FFFFFF;
            padding: 6px;
            border-radius: 11px;
            border: 1px solid #E2E8F0;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
            color: #475569 !important;
            padding: 7px 14px !important;
        }
        .stTabs [aria-selected="true"] {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
        }
        .stTabs [data-baseweb="tab-highlight"] {
            display: none !important;
        }

        /* Page Link Navigation Cards */
        a[data-testid="stPageLink-NavLink"] {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-left: 3px solid #2563EB;
            border-radius: 9px;
            padding: 0.65rem 0.9rem !important;
            margin-bottom: 0.5rem;
            width: 100%;
            transition: all 0.16s ease;
        }
        a[data-testid="stPageLink-NavLink"]:hover {
            background: #EFF6FF;
            border-color: #93C5FD;
            border-left-color: #1D4ED8;
            transform: translateX(2px);
        }

        div[data-testid="stExpander"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0 !important;
            border-radius: 10px !important;
        }

        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand():
    """Menampilkan identitas brand dengan ikon vektor bersih di dark navy sidebar."""
    with st.sidebar:
        st.markdown(
            """
            <div style="
                display: flex;
                align-items: center;
                gap: 11px;
                padding: 0.65rem 0.5rem 1.05rem 0.5rem;
                margin-bottom: 0.75rem;
                border-bottom: 1px solid #1E293B;
            ">
                <div style="
                    width: 38px;
                    height: 38px;
                    border-radius: 10px;
                    background: linear-gradient(135deg, #2563EB 0%, #0D9488 100%);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: #FFFFFF;
                    flex-shrink: 0;
                    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
                ">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 3v18"/>
                        <path d="m5 8 7-3 7 3"/>
                        <path d="M3 14h6l-3-6-3 6z"/>
                        <path d="M15 14h6l-3-6-3 6z"/>
                    </svg>
                </div>
                <div>
                    <div style="font-size: 0.66rem; font-weight: 700; color: #38BDF8; letter-spacing: 0.09em; text-transform: uppercase;">
                        Indo-Law BI
                    </div>
                    <div style="font-size: 0.98rem; font-weight: 800; color: #FFFFFF; line-height: 1.2;">
                        BERTopic MA RI
                    </div>
                    <div style="font-size: 0.7rem; color: #94A3B8; margin-top: 2px;">
                        E5-Base · UMAP · HDBSCAN
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_hero(badge: str, title: str, subtitle: str, status: str = "Model Aktif · 31 Topik"):
    """Menampilkan Top Bar Header profesional bergaya dashboard analitik."""
    st.markdown(
        f"""
        <div class="dash-header">
            <div class="dash-header-left">
                <div class="dash-kicker">{badge}</div>
                <div class="dash-title">{title}</div>
                <p class="dash-subtitle">{subtitle}</p>
            </div>
            <div class="dash-status">
                <span class="status-dot"></span>
                {status}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    sub: str,
    accent: str = "blue",
    icon: str = "chart",
):
    """Menampilkan kartu KPI berwarna terukur dengan ikon SVG Lucide."""
    st_cfg = ACCENT_STYLES.get(accent, ACCENT_STYLES["blue"])
    svg = SVG_ICONS.get(icon, SVG_ICONS["chart"])
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left: 4px solid {st_cfg['bar']};">
            <div class="kpi-top">
                <div class="kpi-label">{label}</div>
                <div class="kpi-icon" style="background:{st_cfg['bg']}; color:{st_cfg['fg']};">
                    {svg}
                </div>
            </div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-pill" style="background:{st_cfg['pill_bg']}; color:{st_cfg['pill_fg']};">
                {sub}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_panel_header(title: str, tag: str = "", desc: str = ""):
    """Judul rapi di bagian atas setiap kartu grafik/tabel."""
    tag_html = f'<span class="panel-tag">{tag}</span>' if tag else ""
    desc_html = f'<p class="panel-desc">{desc}</p>' if desc else ""
    st.markdown(
        f"""
        <div class="panel-header">
            <div class="panel-title">{title}</div>
            {tag_html}
        </div>
        {desc_html}
        """,
        unsafe_allow_html=True,
    )


def render_keyword_chips(keywords: list):
    """Menampilkan kata kunci MMR dalam bentuk tag berwarna halus."""
    if not keywords:
        return
    chips = "".join(f'<span class="kw-chip">{k}</span>' for k in keywords)
    st.markdown(f'<div class="kw-wrap">{chips}</div>', unsafe_allow_html=True)


def style_plotly(fig, height: int = 420):
    """Menyeragamkan tampilan grafik Plotly agar menyatu dengan kartu dashboard putih."""
    fig.update_layout(
        height=height,
        font=dict(family="Plus Jakarta Sans, -apple-system, sans-serif", size=12, color="#334155"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=16, b=20, l=8, r=28),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_family="Plus Jakarta Sans, sans-serif",
            font_color="#FFFFFF",
        ),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#F1F5F9", zeroline=False, linecolor="#E2E8F0")
    fig.update_yaxes(showgrid=False, linecolor="#E2E8F0")
    return fig
