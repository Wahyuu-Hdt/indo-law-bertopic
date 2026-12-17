import streamlit as st


def inject_custom_css():
    """Menyuntikkan CSS dashboard analitik modern yang bersih, minimal, dan profesional."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
            color: #0F172A;
        }

        /* Kanvas abu-abu sangat halus agar kartu putih terlihat tegas tanpa shadow berlebihan */
        .stApp {
            background-color: #F6F7F9;
        }

        /* Padding atas cukup lega agar tidak terpotong toolbar Streamlit */
        .block-container {
            padding-top: 2.6rem !important;
            padding-bottom: 3.5rem !important;
            max-width: 1240px;
        }

        /* Sidebar bersih ala SaaS */
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E5E7EB;
        }
        section[data-testid="stSidebar"] a {
            border-radius: 8px !important;
            margin: 2px 6px !important;
            font-size: 0.88rem !important;
            font-weight: 500 !important;
            color: #334155 !important;
            transition: background-color 0.15s ease !important;
        }
        section[data-testid="stSidebar"] a:hover {
            background-color: #F1F5F9 !important;
            color: #0F172A !important;
        }

        /* Page Header (pengganti hero banner gradien) */
        .page-header {
            padding-bottom: 1.1rem;
            margin-bottom: 1.5rem;
            border-bottom: 1px solid #E5E7EB;
        }
        .page-kicker {
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #64748B;
            margin-bottom: 0.35rem;
        }
        .page-title {
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.025em;
            line-height: 1.25;
            color: #0F172A;
            margin: 0 0 0.4rem 0;
        }
        .page-subtitle {
            font-size: 0.92rem;
            line-height: 1.55;
            color: #475569;
            margin: 0;
            max-width: 820px;
        }

        /* Kartu KPI bersih & presisi */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 10px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
            height: 100%;
            transition: border-color 0.15s ease;
        }
        .kpi-card:hover {
            border-color: #CBD5E1;
        }
        .kpi-label {
            font-size: 0.76rem;
            font-weight: 500;
            color: #64748B;
            margin-bottom: 0.45rem;
        }
        .kpi-value {
            font-size: 1.65rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            font-variant-numeric: tabular-nums;
            color: #0F172A;
            line-height: 1.2;
            margin-bottom: 0.4rem;
        }
        .kpi-sub {
            font-size: 0.78rem;
            font-weight: 400;
            color: #64748B;
            line-height: 1.35;
        }

        /* Kartu Konten & Panel */
        .content-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 10px;
            padding: 1.35rem 1.5rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
            margin-bottom: 1rem;
        }
        .content-card h3 {
            margin: 0 0 0.75rem 0;
            font-size: 1.02rem;
            font-weight: 600;
            letter-spacing: -0.01em;
            color: #0F172A;
        }
        .section-heading {
            font-size: 1.05rem;
            font-weight: 600;
            letter-spacing: -0.01em;
            color: #0F172A;
            margin: 1.25rem 0 0.65rem 0;
        }

        /* Item daftar spesifikasi pipeline */
        .spec-row {
            padding: 0.65rem 0;
            border-bottom: 1px solid #F1F5F9;
            font-size: 0.87rem;
            line-height: 1.5;
            color: #334155;
        }
        .spec-row:last-child {
            border-bottom: none;
            padding-bottom: 0;
        }
        .spec-row strong {
            color: #0F172A;
            font-weight: 600;
        }

        /* Keyword chips minimal */
        .kw-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin: 0.45rem 0 0.75rem 0;
        }
        .kw-chip {
            background: #F1F5F9;
            color: #1E293B;
            border: 1px solid #E2E8F0;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: 500;
        }

        /* Tombol Utama yang tegas & elegan */
        .stButton > button[kind="primary"] {
            background-color: #0F172A !important;
            color: #FFFFFF !important;
            border: 1px solid #0F172A !important;
            border-radius: 8px !important;
            font-weight: 500 !important;
            font-size: 0.88rem !important;
            padding: 0.5rem 1.15rem !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08) !important;
            transition: background-color 0.15s ease !important;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #1E293B !important;
            border-color: #1E293B !important;
        }

        /* Tabs bersih ala underline dashboard */
        .stTabs [data-baseweb="tab-list"] {
            gap: 4px;
            background: transparent;
            border-bottom: 1px solid #E5E7EB;
            padding-bottom: 0;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 6px 6px 0 0 !important;
            font-size: 0.86rem !important;
            font-weight: 500 !important;
            color: #64748B !important;
            padding: 8px 14px !important;
        }
        .stTabs [aria-selected="true"] {
            background-color: transparent !important;
            color: #0F172A !important;
            font-weight: 600 !important;
        }

        /* Page link agar tampil seperti kartu navigasi bersih */
        a[data-testid="stPageLink-NavLink"] {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 8px;
            padding: 0.65rem 0.9rem !important;
            margin-bottom: 0.45rem;
            transition: border-color 0.15s ease, background-color 0.15s ease;
        }
        a[data-testid="stPageLink-NavLink"]:hover {
            border-color: #94A3B8;
            background: #F8FAFC;
        }

        /* Dataframe & Expander border halus */
        div[data-testid="stExpander"] {
            background: #FFFFFF;
            border: 1px solid #E5E7EB !important;
            border-radius: 8px !important;
        }

        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand():
    """Menampilkan identitas aplikasi yang minimal dan profesional di sidebar."""
    with st.sidebar:
        st.markdown(
            """
            <div style="
                padding: 0.75rem 0.5rem 1rem 0.5rem;
                margin-bottom: 0.75rem;
                border-bottom: 1px solid #E5E7EB;
            ">
                <div style="font-size: 0.68rem; font-weight: 600; color: #64748B; letter-spacing: 0.08em; text-transform: uppercase;">
                    Indo-Law Analytics
                </div>
                <div style="font-size: 1.02rem; font-weight: 700; color: #0F172A; margin-top: 2px; letter-spacing: -0.015em;">
                    BERTopic Putusan MA RI
                </div>
                <div style="font-size: 0.75rem; color: #64748B; margin-top: 3px;">
                    Multilingual-E5 · UMAP · HDBSCAN
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_hero(badge: str, title: str, subtitle: str):
    """Menampilkan Page Header bersih bergaya dashboard analitik."""
    st.markdown(
        f"""
        <div class="page-header">
            <div class="page-kicker">{badge}</div>
            <div class="page-title">{title}</div>
            <p class="page-subtitle">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str, accent: str = "blue"):
    """Menampilkan kartu KPI minimal tanpa dekorasi berlebihan."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_keyword_chips(keywords: list):
    """Menampilkan kata kunci MMR dalam bentuk tag bersih."""
    if not keywords:
        return
    chips = "".join(f'<span class="kw-chip">{k}</span>' for k in keywords)
    st.markdown(f'<div class="kw-wrap">{chips}</div>', unsafe_allow_html=True)


def style_plotly(fig, height: int = 440):
    """Menyeragamkan tampilan grafik Plotly agar bersih, tajam, dan konsisten."""
    fig.update_layout(
        height=height,
        font=dict(family="Inter, -apple-system, sans-serif", size=12, color="#334155"),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(t=20, b=24, l=12, r=28),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#F1F5F9", zeroline=False, linecolor="#E2E8F0")
    fig.update_yaxes(showgrid=False, linecolor="#E2E8F0")
    return fig
