import streamlit as st


def inject_custom_css():
    """Menyuntikkan CSS modern (tema cerah biru-putih-kuning + animasi halus)."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }

        .stApp {
            background-color: #F8FAFC;
        }

        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 3rem !important;
            max-width: 1220px;
        }

        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(12px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%);
            border-right: 1px solid #E2E8F0;
        }
        section[data-testid="stSidebar"] a {
            border-radius: 10px !important;
            margin: 2px 6px !important;
            transition: all 0.2s ease !important;
        }
        section[data-testid="stSidebar"] a:hover {
            background-color: #EFF6FF !important;
            transform: translateX(3px);
        }

        /* Hero Banner */
        .hero-banner {
            background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 55%, #2563EB 100%);
            padding: 1.85rem 2.15rem;
            border-radius: 20px;
            color: #FFFFFF;
            box-shadow: 0 14px 32px rgba(29, 78, 216, 0.20);
            position: relative;
            overflow: hidden;
            margin-bottom: 1.4rem;
            animation: fadeInUp 0.45s ease-out;
        }
        .hero-banner::after {
            content: "";
            position: absolute;
            top: -55px;
            right: -55px;
            width: 220px;
            height: 220px;
            background: radial-gradient(circle, rgba(250, 204, 21, 0.30) 0%, rgba(250, 204, 21, 0) 70%);
            border-radius: 50%;
            pointer-events: none;
        }
        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(250, 204, 21, 0.18);
            border: 1px solid rgba(250, 204, 21, 0.55);
            color: #FEF08A;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 0.75rem;
        }
        .hero-title {
            font-size: 1.9rem;
            font-weight: 800;
            line-height: 1.2;
            margin: 0 0 0.45rem 0;
            color: #FFFFFF;
        }
        .hero-subtitle {
            font-size: 0.94rem;
            line-height: 1.55;
            color: #DBEAFE;
            margin: 0;
            max-width: 840px;
        }

        /* Kartu KPI Modern */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #2563EB;
            border-radius: 16px;
            padding: 1.1rem 1.2rem;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
            animation: fadeInUp 0.5s ease-out;
            height: 100%;
        }
        .kpi-card.accent-yellow {
            border-top-color: #FACC15;
        }
        .kpi-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 12px 26px rgba(37, 99, 235, 0.12);
            border-color: #BFDBFE;
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 700;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 0.3rem;
        }
        .kpi-value {
            font-size: 1.75rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.15;
            margin-bottom: 0.45rem;
        }
        .kpi-sub {
            display: inline-block;
            font-size: 0.76rem;
            font-weight: 600;
            color: #1D4ED8;
            background: #EFF6FF;
            padding: 4px 10px;
            border-radius: 999px;
            line-height: 1.3;
        }
        .kpi-card.accent-yellow .kpi-sub {
            color: #92400E;
            background: #FEF9C3;
        }

        /* Kartu Konten */
        .content-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 18px;
            padding: 1.4rem 1.55rem;
            box-shadow: 0 4px 18px rgba(15, 23, 42, 0.04);
            margin-bottom: 1rem;
            animation: fadeInUp 0.55s ease-out;
        }
        .content-card h3 {
            margin-top: 0;
            font-size: 1.12rem;
            font-weight: 700;
            color: #0F172A;
            margin-bottom: 0.7rem;
        }

        .pipe-item {
            background: #F8FAFC;
            border-left: 3px solid #2563EB;
            border-radius: 0 10px 10px 0;
            padding: 0.6rem 0.85rem;
            margin-bottom: 0.5rem;
            font-size: 0.87rem;
            color: #334155;
        }
        .pipe-item strong {
            color: #0F172A;
        }

        /* Keyword pill untuk MMR */
        .kw-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 0.4rem;
            margin-bottom: 0.6rem;
        }
        .kw-chip {
            background: #EFF6FF;
            color: #1E40AF;
            border: 1px solid #BFDBFE;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
        }

        /* Tombol Utama & Tabs */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #1D4ED8, #2563EB) !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            padding: 0.55rem 1.25rem !important;
            box-shadow: 0 6px 16px rgba(37, 99, 235, 0.25) !important;
            transition: all 0.2s ease !important;
        }
        .stButton > button[kind="primary"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 22px rgba(37, 99, 235, 0.35) !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: #FFFFFF;
            padding: 6px;
            border-radius: 14px;
            border: 1px solid #E2E8F0;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 8px 14px !important;
        }
        .stTabs [aria-selected="true"] {
            background-color: #EFF6FF !important;
            color: #1D4ED8 !important;
        }

        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand():
    """Menampilkan identitas aplikasi di sidebar."""
    with st.sidebar:
        st.markdown(
            """
            <div style="
                background: linear-gradient(135deg, #1E3A8A, #2563EB);
                padding: 1rem 1.1rem;
                border-radius: 14px;
                color: #FFFFFF;
                margin-bottom: 1rem;
                border-bottom: 3px solid #FACC15;
            ">
                <div style="font-size: 0.72rem; font-weight: 700; color: #FEF08A; letter-spacing: 0.05em;">
                    INDO-LAW ANALYTICS
                </div>
                <div style="font-size: 1.05rem; font-weight: 800; margin-top: 2px;">
                    ⚖️ BERTopic MA RI
                </div>
                <div style="font-size: 0.75rem; color: #DBEAFE; margin-top: 4px;">
                    Multilingual-E5 • UMAP • HDBSCAN • MMR
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_hero(badge: str, title: str, subtitle: str):
    """Menampilkan Hero Banner gradien biru-kuning."""
    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-badge">✦ {badge}</div>
            <div class="hero-title">{title}</div>
            <p class="hero-subtitle">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str, accent: str = "blue"):
    """Menampilkan kartu KPI modern tanpa pemotongan teks."""
    cls = "kpi-card accent-yellow" if accent == "yellow" else "kpi-card"
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_keyword_chips(keywords: list):
    """Menampilkan kata kunci MMR dalam bentuk chip modern."""
    if not keywords:
        return
    chips = "".join(f'<span class="kw-chip">{k}</span>' for k in keywords)
    st.markdown(f'<div class="kw-wrap">{chips}</div>', unsafe_allow_html=True)


def style_plotly(fig, height: int = 460):
    """Menyeragamkan tampilan grafik Plotly agar bersih dan menyatu dengan tema."""
    fig.update_layout(
        height=height,
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#1E293B"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.85)",
        margin=dict(t=24, b=24, l=16, r=36),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E2E8F0", zeroline=False)
    fig.update_yaxes(showgrid=False)
    return fig
