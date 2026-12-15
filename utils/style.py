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

        /* Latar utama cerah dan bersih */
        .stApp {
            background-color: #F8FAFC;
        }

        /* Rapatkan ruang kosong berlebih di atas halaman */
        .block-container {
            padding-top: 1.6rem !important;
            padding-bottom: 3rem !important;
            max-width: 1200px;
        }

        /* Animasi masuk halus */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(14px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* Sidebar modern */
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

        /* Hero Banner Biru dengan Aksen Kuning */
        .hero-banner {
            background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 55%, #2563EB 100%);
            padding: 2rem 2.25rem;
            border-radius: 20px;
            color: #FFFFFF;
            box-shadow: 0 14px 32px rgba(29, 78, 216, 0.20);
            position: relative;
            overflow: hidden;
            margin-bottom: 1.5rem;
            animation: fadeInUp 0.45s ease-out;
        }
        .hero-banner::after {
            content: "";
            position: absolute;
            top: -50px;
            right: -50px;
            width: 220px;
            height: 220px;
            background: radial-gradient(circle, rgba(250, 204, 21, 0.28) 0%, rgba(250, 204, 21, 0) 70%);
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
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            padding: 5px 12px;
            border-radius: 999px;
            margin-bottom: 0.85rem;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.2;
            margin: 0 0 0.55rem 0;
            color: #FFFFFF;
        }
        .hero-subtitle {
            font-size: 0.96rem;
            line-height: 1.55;
            color: #DBEAFE;
            margin: 0;
            max-width: 820px;
        }

        /* Kartu KPI Modern */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #2563EB;
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
            animation: fadeInUp 0.55s ease-out;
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
            font-size: 0.80rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.15;
            margin-bottom: 0.45rem;
        }
        .kpi-sub {
            display: inline-block;
            font-size: 0.78rem;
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

        /* Kartu Konten Putih */
        .content-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 18px;
            padding: 1.5rem 1.65rem;
            box-shadow: 0 4px 18px rgba(15, 23, 42, 0.04);
            margin-bottom: 1.1rem;
            animation: fadeInUp 0.6s ease-out;
        }
        .content-card h3 {
            margin-top: 0;
            font-size: 1.15rem;
            font-weight: 700;
            color: #0F172A;
            margin-bottom: 0.75rem;
        }

        /* Chip Konfigurasi Pipeline */
        .pipe-item {
            background: #F8FAFC;
            border-left: 3px solid #2563EB;
            border-radius: 0 10px 10px 0;
            padding: 0.65rem 0.9rem;
            margin-bottom: 0.55rem;
            font-size: 0.88rem;
            color: #334155;
        }
        .pipe-item strong {
            color: #0F172A;
        }

        /* Tombol Utama & Tabs lebih sleek */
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
            padding: 8px 16px !important;
        }
        .stTabs [aria-selected="true"] {
            background-color: #EFF6FF !important;
            color: #1D4ED8 !important;
        }

        /* Sembunyikan footer default Streamlit */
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
                <div style="font-size: 0.76rem; color: #DBEAFE; margin-top: 4px;">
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