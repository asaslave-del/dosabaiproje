import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os, io, json, hashlib
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ==============================================================================
# --- 0. SAYFA KONFIGURASYON & SESSION STATE ---
# ==============================================================================
st.set_page_config(
    page_title="DOSAB Textile OS v2.0",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Session state initialization
if 'alert_log' not in st.session_state:
    st.session_state.alert_log = []
if 'analysis_history' not in st.session_state:
    st.session_state.analysis_history = []
if 'saved_scenarios' not in st.session_state:
    st.session_state.saved_scenarios = []
if 'lab_dip_requests' not in st.session_state:
    st.session_state.lab_dip_requests = []
if 'recete_arsiv' not in st.session_state:
    st.session_state.recete_arsiv = []
if 'atik_kayitlari' not in st.session_state:
    st.session_state.atik_kayitlari = []
if 'vardiya_kayitlari' not in st.session_state:
    st.session_state.vardiya_kayitlari = []

# ==============================================================================
# --- 1. MODERN UI TASARIMI ---
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Outfit:wght@300;400;500;600;700&display=swap');

    :root {
        --bg-primary: #060a10;
        --bg-secondary: #0d1117;
        --bg-card: #161b22;
        --bg-card-hover: #1c2333;
        --border: #21262d;
        --accent: #00e676;
        --accent-dim: rgba(0,230,118,0.12);
        --danger: #f85149;
        --warning: #d29922;
        --info: #58a6ff;
        --text-primary: #e6edf3;
        --text-secondary: #8b949e;
    }

    .main { background: var(--bg-primary) !important; }
    .stApp { background: var(--bg-primary) !important; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #080c14 100%) !important;
        border-right: 1px solid var(--border);
    }
    section[data-testid="stSidebar"] .stMarkdown h1 {
        font-family: 'Outfit', sans-serif !important;
        background: linear-gradient(135deg, #00e676, #00bcd4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    /* Metrics */
    [data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.6rem !important;
        font-weight: 700 !important;
        color: var(--accent) !important;
    }
    [data-testid="stMetricLabel"] {
        font-family: 'Outfit', sans-serif !important;
        color: var(--text-secondary) !important;
        font-size: 0.85rem !important;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    [data-testid="stMetricDelta"] > div {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Cards */
    .eng-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 16px;
        transition: all 0.2s ease;
    }
    .eng-card:hover {
        border-color: var(--accent);
        background: var(--bg-card-hover);
        box-shadow: 0 0 20px rgba(0,230,118,0.06);
    }
    .eng-card h3 {
        font-family: 'Outfit', sans-serif;
        color: var(--accent);
        font-weight: 600;
        margin-bottom: 12px;
        font-size: 1.1rem;
    }
    .eng-card p, .eng-card li {
        font-family: 'Outfit', sans-serif;
        color: var(--text-secondary);
        line-height: 1.65;
    }

    /* Status badges */
    .badge-ok { background: rgba(0,230,118,0.15); color: #00e676; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; font-family: 'Outfit'; }
    .badge-warn { background: rgba(210,153,34,0.15); color: #d29922; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; font-family: 'Outfit'; }
    .badge-danger { background: rgba(248,81,73,0.15); color: #f85149; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; font-family: 'Outfit'; }

    /* Alert box */
    .alert-box {
        background: linear-gradient(135deg, rgba(248,81,73,0.08), rgba(248,81,73,0.03));
        border-left: 3px solid var(--danger);
        border-radius: 0 8px 8px 0;
        padding: 16px 20px;
        margin: 10px 0;
        font-family: 'Outfit', sans-serif;
    }
    .alert-box-warn {
        background: linear-gradient(135deg, rgba(210,153,34,0.08), rgba(210,153,34,0.03));
        border-left: 3px solid var(--warning);
        border-radius: 0 8px 8px 0;
        padding: 16px 20px;
        margin: 10px 0;
        font-family: 'Outfit', sans-serif;
    }
    .alert-box-info {
        background: linear-gradient(135deg, rgba(88,166,255,0.08), rgba(88,166,255,0.03));
        border-left: 3px solid var(--info);
        border-radius: 0 8px 8px 0;
        padding: 16px 20px;
        margin: 10px 0;
        font-family: 'Outfit', sans-serif;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--border); }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        background: transparent;
        border-radius: 8px 8px 0 0;
        color: var(--text-secondary);
        font-family: 'Outfit', sans-serif;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: var(--bg-card) !important;
        color: var(--accent) !important;
        border-bottom: 2px solid var(--accent) !important;
    }

    /* Section headers */
    .section-header {
        font-family: 'Outfit', sans-serif;
        color: var(--text-primary);
        font-weight: 600;
        font-size: 1.4rem;
        margin: 24px 0 8px 0;
        padding-bottom: 8px;
        border-bottom: 1px solid var(--border);
    }

    /* DPP passport */
    .dpp-passport {
        background: linear-gradient(145deg, #0d1117, #161b22);
        border: 2px solid var(--accent);
        border-radius: 16px;
        padding: 32px;
        position: relative;
        overflow: hidden;
    }
    .dpp-passport::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 100%;
        height: 100%;
        background: radial-gradient(circle, rgba(0,230,118,0.05) 0%, transparent 70%);
    }

    /* Hide streamlit defaults */
    footer {visibility: hidden;}
    header {visibility: hidden;}
    #MainMenu {visibility: hidden;}

    /* Dataframe styling */
    .stDataFrame { border-radius: 8px; overflow: hidden; }

    /* Smooth transitions for all interactive elements */
    button, .stSelectbox, .stSlider, .stNumberInput { transition: all 0.2s ease; }

    /* Chat input styling */
    .stChatInput > div { border-color: var(--border) !important; border-radius: 12px !important; }
    .stChatInput > div:focus-within { border-color: var(--accent) !important; box-shadow: 0 0 0 2px rgba(0,230,118,0.15) !important; }

    /* Selectbox styling */
    .stSelectbox > div > div { border-radius: 8px !important; }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-primary); }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--accent); }

    /* Sidebar navigation items */
    section[data-testid="stSidebar"] .stSelectbox label { color: var(--accent) !important; font-family: 'JetBrains Mono'; font-size: 0.75rem; letter-spacing: 2px; text-transform: uppercase; }
</style>
""", unsafe_allow_html=True)


# ==============================================================================
# --- 2. KAPSAMLI VERI TABANI ---
# ==============================================================================

@st.cache_data
def load_full_database():
    file_path = "PRO_ESLESME_RAPORU.csv"
    if os.path.exists(file_path):
        df_csv = pd.read_csv(file_path)
        # UYUM sutunu string olabilir ("%68.3" gibi) - temizle ve numerik yap
        if 'UYUM' in df_csv.columns:
            df_csv['UYUM'] = df_csv['UYUM'].astype(str).str.replace('%', '', regex=False)
            df_csv['UYUM'] = pd.to_numeric(df_csv['UYUM'], errors='coerce').fillna(50)
        # Sutun adi normalizasyonu (CSV'de SEKTÖR veya SEKTOR olabilir)
        df_csv.columns = [c.replace('Ö', 'O').replace('ö', 'o').replace('Ü', 'U').replace('ü', 'u')
                          .replace('Ş', 'S').replace('ş', 's').replace('Ç', 'C').replace('ç', 'c')
                          .replace('İ', 'I').replace('ı', 'i').replace('Ğ', 'G').replace('ğ', 'g')
                          for c in df_csv.columns]
    else:
        # Demo verisi - gercek ortamda CSV'den yuklenir
        df_csv = pd.DataFrame({
            'SATICI': ['Tekstil A.S.', 'Tekstil A.S.', 'Boya Kimya Ltd.', 'Boya Kimya Ltd.', 'Iplik Sanayi', 'Iplik Sanayi', 'Dokuma Fab.', 'Dokuma Fab.', 'Konfeksiyon Plus', 'Konfeksiyon Plus'],
            'ALICI': ['Boya Kimya Ltd.', 'Geri Donusum A.S.', 'Tekstil A.S.', 'Enerji Uretim', 'Dokuma Fab.', 'Boya Kimya Ltd.', 'Konfeksiyon Plus', 'Tekstil A.S.', 'Tekstil A.S.', 'Lojistik Co.'],
            'UYUM': [92, 87, 88, 78, 95, 82, 91, 76, 85, 70],
            'NEDEN': ['Atik Boya', 'Elyaf Hurda', 'Kimyasal Fazla', 'Isil Atik', 'Iplik Atik', 'Boya Banyosu', 'Kumas Parca', 'Dokuma Atik', 'Kesim Atik', 'Ambalaj'],
            'SEKTOR': ['BOYA_APRE', 'BOYA_APRE', 'BOYA_APRE', 'BOYA_APRE', 'IPLIK', 'IPLIK', 'DOKUMA', 'DOKUMA', 'KONFEKSIYON', 'KONFEKSIYON']
        })

    # Kapsamli Kimyasal ve Hammadde Veritabani
    master_data = pd.DataFrame({
        'Bilesen': [
            'Pamuk (Konvansiyonel)', 'Pamuk (Organik)', 'Polyester', 'Geri Donusturulmus Polyester', 'Naylon 6.6', 'Viskon', 'Tencel', 'Kenevir', 'Yun', 'Ipek',
            'Formaldehit', 'Azo Boyar Madde', 'PFAS (PFOA)', 'Anilin', 'Kursun', 'Kadmiyum', 'Civa',
            'Reaktif Mavi', 'Dispers Kirmizi', 'Asit Sarisi', 'Pigment Siyah', 'Kukurt Boyasi', 'Direkt Boya',
            'EDTA (Iyon Tutucu)', 'Silikon Yumusatici', 'Enzim (Anti-Peroksit)', 'Soda Kulu', 'Asetik Asit', 'Islatici', 'Kirik Onleyici'
        ],
        'Kategori': [
            'Dogal Elyaf', 'Surdurulebilir Elyaf', 'Sentetik Elyaf', 'Dongusel Elyaf', 'Sentetik Elyaf', 'Yapay Elyaf', 'Yapay Elyaf', 'Surdurulebilir Elyaf', 'Hayvansal Lif', 'Hayvansal Lif',
            'Yasakli Kimyasal', 'Yasakli Kimyasal', 'Yasakli Kimyasal', 'Riskli Kimyasal', 'Agir Metal', 'Agir Metal', 'Agir Metal',
            'Boyar Madde', 'Boyar Madde', 'Boyar Madde', 'Boyar Madde', 'Boyar Madde', 'Boyar Madde',
            'Yardimci Kimyasal', 'Bitim Islemi', 'Enzim', 'Bazik Madde', 'Asidik Madde', 'Yardimci Kimyasal', 'Yardimci Kimyasal'
        ],
        'Durum': [
            'Uygun', 'Uygun', 'Riskli', 'Uygun', 'Riskli', 'Uygun', 'Uygun', 'Uygun', 'Uygun', 'Uygun',
            'Yasakli', 'Yasakli', 'Yasakli', 'Riskli', 'Yasakli', 'Yasakli', 'Yasakli',
            'Uygun', 'Uygun', 'Uygun', 'Uygun', 'Riskli', 'Riskli',
            'Uygun', 'Uygun', 'Uygun', 'Uygun', 'Uygun', 'Uygun', 'Uygun'
        ],
        'Risk_Skoru': [5, 0, 25, 10, 20, 15, 5, 0, 5, 5, 100, 100, 100, 75, 100, 100, 100, 10, 15, 12, 10, 35, 40, 5, 15, 2, 0, 0, 5, 5],
        'Karbon_Ayak_Izi': [2.1, 1.1, 9.5, 3.2, 7.8, 3.5, 2.8, 1.2, 13.5, 25.0, 8.5, 12.0, 25.0, 6.4, 30.0, 45.0, 60.0, 4.2, 5.8, 5.0, 5.5, 7.1, 6.0, 2.2, 3.8, 0.8, 0.5, 0.6, 1.5, 1.2],
        'Su_Tuketimi_L_KG': [10000, 7000, 60, 45, 150, 3000, 2500, 2000, 5000, 8000, 50, 100, 200, 40, 500, 600, 800, 80, 60, 70, 40, 120, 100, 20, 50, 10, 5, 5, 20, 15],
        'Yok_Olma_Yil': [0.5, 0.4, 200, 150, 40, 0.6, 0.6, 0.4, 2, 1, 15, 50, 500, 20, 1000, 2000, 3000, 10, 30, 15, 15, 25, 20, 3, 12, 0.5, 0.1, 0.2, 3, 2],
        'ZDHC_Limit_ppm': ['-', '-', '-', '-', '-', '-', '-', '-', '-', '-', 75, 0, 0, 100, 90, 5, 2, '-', '-', '-', '-', '-', '-', '-', '-', '-', '-', '-', '-', '-'],
        'REACH_Limit_ppm': ['-', '-', '-', '-', '-', '-', '-', '-', '-', '-', 75, 0, 0.025, 50, 90, 5, 2, '-', '-', '-', '-', '-', '-', '-', '-', '-', '-', '-', '-', '-'],
        'Alternatif': [
            '-', '-', 'rPET Polyester', '-', 'Bio-Naylon', '-', '-', '-', '-', '-',
            'DMDHEU (Dusuk Formaldehit)', 'Reaktif Boyar Madde', 'C6 Fluorokarbon veya Silikon', 'Sulfonik Asit Turevi', 'Demir Oksit', 'Cinko Oksit', 'Selenyum',
            '-', '-', '-', '-', 'Reaktif Boya', 'Reaktif Boya',
            '-', '-', '-', '-', '-', '-', '-'
        ],
        'Aciklama': [
            'Dogal pamuk lifi', 'GOTS sertifikali organik', 'Petrol turevi sentetik', 'PET siselerden geri kazanim', 'Yuksek mukavemetli sentetik', 'Odun selulozu bazli', 'Surdurulebilir liyosel', 'Dusuk su tuketimli dogal', 'Hayvansal protein lif', 'Dogal luks lif',
            'Kanserojen - IARC Grup 1', 'EU REACH Ek XVII yasak', 'Kalici organik kirletici (POP)', 'Cilt tahrisi ve allerjen', 'Toksik birikim - cocuklarda IQ', 'Bobrek ve kemik hasari', 'Sinir sistemi ve merkezi', 
            'Selulozik lif boyasi', 'PES ve PA lif boyasi', 'Yun ve ipek boyasi', 'Tekstil baski boyasi', 'Indirgeyici bazli boya', 'Kolay uygulama cellulosic',
            'Iyon tutucu yardimci', 'Yumusatici apre maddesi', 'Peroksit giderici enzim', 'pH dengeleyici bazik', 'Notralizasyon asit', 'Yuzey aktif ajan', 'Proses yardimcisi'
        ]
    })
    return df_csv, master_data

df_csv, master_df = load_full_database()


# ==============================================================================
# --- 3. GERCEKCI MUHENDISLIK HESAPLAMA MOTORLARI ---
# ==============================================================================

# Makine Parkuru: Gercek muhendislik parametreleri
MAKINE_PARKURU = {
    "HT Boya Kazani (Overflow)": {
        "el_kw": 45, "isi_kcal_h": 120000, "su_l_h": 5000,
        "banyo_orani": "1:8", "max_sicaklik": 135, "basinc_bar": 3.5,
        "verimlilik_mevcut": 0.72, "verimlilik_hedef": 0.88,
        "cozum": "Baca gazi ekonomizoru ile %15 buhar tasarrufu ve banyo orani optimizasyonu (1:8 -> 1:5).",
        "yatirim_eur": 35000, "tasarruf_oran": 0.18
    },
    "Ramoz Makinesi (8 Kabin)": {
        "el_kw": 180, "isi_kcal_h": 850000, "su_l_h": 0,
        "max_sicaklik": 220, "basinc_bar": 0,
        "verimlilik_mevcut": 0.68, "verimlilik_hedef": 0.85,
        "cozum": "Atik isi geri kazanim unitesi (Hava-Hava) ile taze havayi on isitma. Kabin izolasyonu iyilestirme.",
        "yatirim_eur": 55000, "tasarruf_oran": 0.22
    },
    "Kontinu Yikama Hatti": {
        "el_kw": 65, "isi_kcal_h": 300000, "su_l_h": 12000,
        "max_sicaklik": 95, "basinc_bar": 0,
        "verimlilik_mevcut": 0.60, "verimlilik_hedef": 0.82,
        "cozum": "Karsi akim prensibi ve akilli debi kontrolu ile %40 su tasarrufu. Atik su isi geri kazanimi.",
        "yatirim_eur": 42000, "tasarruf_oran": 0.35
    },
    "Rotasyon Baski Makinesi": {
        "el_kw": 35, "isi_kcal_h": 150000, "su_l_h": 2500,
        "max_sicaklik": 160, "basinc_bar": 0,
        "verimlilik_mevcut": 0.75, "verimlilik_hedef": 0.88,
        "cozum": "Blanket yikama suyunu filtrasyonla kaba yikamada geri kullanma. Otomatik pasta besleme.",
        "yatirim_eur": 28000, "tasarruf_oran": 0.15
    },
    "Sanfor Makinesi": {
        "el_kw": 55, "isi_kcal_h": 200000, "su_l_h": 500,
        "max_sicaklik": 130, "basinc_bar": 2.0,
        "verimlilik_mevcut": 0.78, "verimlilik_hedef": 0.90,
        "cozum": "Buhar kapani denetimi ve otomatik nem kontrolu ile enerji verimliligi.",
        "yatirim_eur": 18000, "tasarruf_oran": 0.12
    },
    "Iplik Bukum (Ring)": {
        "el_kw": 250, "isi_kcal_h": 0, "su_l_h": 0,
        "max_sicaklik": 0, "basinc_bar": 0,
        "verimlilik_mevcut": 0.70, "verimlilik_hedef": 0.92,
        "cozum": "IE4 sinifi yuksek verimli motor ve inverter (Surucu) donusumu. Enerji izleme sistemi.",
        "yatirim_eur": 65000, "tasarruf_oran": 0.25
    },
    "Dokuma Tezgahi (Air-jet)": {
        "el_kw": 12, "isi_kcal_h": 0, "su_l_h": 0,
        "max_sicaklik": 0, "basinc_bar": 6.0,
        "verimlilik_mevcut": 0.82, "verimlilik_hedef": 0.93,
        "cozum": "Basincli hava sizinti yonetimi ve nozul basinc optimizasyonu. VSD kompresor.",
        "yatirim_eur": 22000, "tasarruf_oran": 0.14
    },
    "Buharlama (Steamer)": {
        "el_kw": 25, "isi_kcal_h": 400000, "su_l_h": 1000,
        "max_sicaklik": 105, "basinc_bar": 1.5,
        "verimlilik_mevcut": 0.65, "verimlilik_hedef": 0.83,
        "cozum": "Kabin izolasyonunun iyilestirilmesi ve kondens geri kazanimi. Flash buhar degerlendirilmesi.",
        "yatirim_eur": 30000, "tasarruf_oran": 0.20
    }
}

# Sektor Katsayilari (gercekci muhendislik degerleri)
SEKTOR_KATSAYILAR = {
    "IPLIK":        {"co2_ton_atik": 2.1, "su_m3_ton": 150, "bertaraf_tl_ton": 3200, "gelir_tl_ton": 9500, "enerji_kwh_ton": 2800},
    "BOYA_APRE":    {"co2_ton_atik": 0.8, "su_m3_ton": 250, "bertaraf_tl_ton": 6500, "gelir_tl_ton": 6200, "enerji_kwh_ton": 4500},
    "DOKUMA":       {"co2_ton_atik": 1.5, "su_m3_ton": 40,  "bertaraf_tl_ton": 2500, "gelir_tl_ton": 8000, "enerji_kwh_ton": 1800},
    "KONFEKSIYON":  {"co2_ton_atik": 1.2, "su_m3_ton": 20,  "bertaraf_tl_ton": 2000, "gelir_tl_ton": 14500, "enerji_kwh_ton": 900}
}

# Enerji Birim Fiyatlari (2026 Turkiye Sanayi)
ENERJI_FIYAT = {
    "elektrik_tl_kwh": 4.80,
    "dogalgaz_tl_m3": 12.50,
    "buhar_tl_ton": 680,
    "su_tl_m3": 42.0,
    "isi_kcal_to_m3_gaz": 1 / 8250,  # 1 m3 dogalgaz = ~8250 kcal
    "karbon_eur_ton": 98,  # EU ETS tahmini
    "eur_tl": 38.5
}

# Zamana Bagli Elektrik Tarifesi (TOU - Time of Use)
TOU_TARIFE = {
    "puant": {"saat": "17:00-22:00", "carpan": 1.80, "aciklama": "Puant (en pahali)"},
    "gun": {"saat": "06:00-17:00", "carpan": 1.00, "aciklama": "Gunduz (normal)"},
    "gece": {"saat": "22:00-06:00", "carpan": 0.50, "aciklama": "Gece (indirimli)"},
}

# Reaktif Guc Parametreleri
REAKTIF_GUC = {
    "hedef_cos_phi": 0.98,
    "ceza_esik_cos_phi": 0.90,
    "enduktif_ceza_oran": 0.20,  # %20 ceza
    "kapasitif_ceza_oran": 0.15,  # %15 ceza
    "kompanzasyon_pano_fiyat_kvar": 65,  # EUR/kVAr
}

# DOSAB Fabrika Veritabani (orneklendirilmis gercekci veriler)
# DOSAB Fabrika Veritabani (orneklendirilmis gercekci veriler)
# Temel fabrikalar + CSV'den otomatik eklenenler
DOSAB_FABRIKALAR_TEMEL = {
    "Nilfer Tekstil Boya A.S.": {
        "sektor": "BOYA_APRE", "konum_lat": 40.2205, "konum_lon": 28.8760,
        "uretim_ton_ay": 350, "calisan": 120, "ihracat_pct": 65,
        "atik_profili": {"boya_camuru": 15, "elyaf_atik": 8, "kimyasal_atik": 3, "ambalaj": 5},
        "enerji_profili": {"elektrik_kwh_ay": 285000, "dogalgaz_m3_ay": 42000, "su_m3_ay": 8500},
        "sertifikalar": ["OEKO-TEX", "ISO 14001"], "makine_yasi_ort": 12
    },
    "Bursa Iplik Sanayi Ltd.": {
        "sektor": "IPLIK", "konum_lat": 40.2150, "konum_lon": 28.8820,
        "uretim_ton_ay": 500, "calisan": 200, "ihracat_pct": 45,
        "atik_profili": {"iplik_atik": 25, "elyaf_atik": 18, "toz_atik": 8, "ambalaj": 12},
        "enerji_profili": {"elektrik_kwh_ay": 680000, "dogalgaz_m3_ay": 15000, "su_m3_ay": 3200},
        "sertifikalar": ["ISO 9001", "BCI"], "makine_yasi_ort": 8
    },
    "Marmara Dokuma Fab.": {
        "sektor": "DOKUMA", "konum_lat": 40.2180, "konum_lon": 28.8700,
        "uretim_ton_ay": 280, "calisan": 150, "ihracat_pct": 70,
        "atik_profili": {"dokuma_atik": 12, "hasar_kumas": 6, "cozgu_atik": 4, "ambalaj": 8},
        "enerji_profili": {"elektrik_kwh_ay": 420000, "dogalgaz_m3_ay": 5000, "su_m3_ay": 1800},
        "sertifikalar": ["GOTS", "GRS", "OEKO-TEX"], "makine_yasi_ort": 6
    },
    "Osmangazi Konfeksiyon Plus": {
        "sektor": "KONFEKSIYON", "konum_lat": 40.2230, "konum_lon": 28.8650,
        "uretim_ton_ay": 180, "calisan": 280, "ihracat_pct": 80,
        "atik_profili": {"kesim_atik": 22, "iplik_atik": 3, "ambalaj": 10, "aksesuar_atik": 2},
        "enerji_profili": {"elektrik_kwh_ay": 165000, "dogalgaz_m3_ay": 8000, "su_m3_ay": 900},
        "sertifikalar": ["OEKO-TEX", "GOTS", "Fair Trade"], "makine_yasi_ort": 5
    },
    "DOSAB Geri Donusum Merkezi": {
        "sektor": "GERI_KAZANIM", "konum_lat": 40.2170, "konum_lon": 28.8780,
        "uretim_ton_ay": 600, "calisan": 45, "ihracat_pct": 30,
        "atik_profili": {},
        "enerji_profili": {"elektrik_kwh_ay": 95000, "dogalgaz_m3_ay": 2000, "su_m3_ay": 500},
        "sertifikalar": ["ISO 14001", "Cevre Lisansi"], "makine_yasi_ort": 4
    },
    "Yesil Enerji Uretim A.S.": {
        "sektor": "ENERJI", "konum_lat": 40.2120, "konum_lon": 28.8900,
        "uretim_ton_ay": 0, "calisan": 25, "ihracat_pct": 0,
        "atik_profili": {},
        "enerji_profili": {"elektrik_kwh_ay": 12000, "dogalgaz_m3_ay": 85000, "su_m3_ay": 15000},
        "sertifikalar": ["ISO 50001"], "makine_yasi_ort": 3
    },
}

def fabrika_profili_uret(fab_adi, sektor):
    """CSV'den gelen fabrikalar icin sektore gore gercekci profil uret"""
    import random
    random.seed(hash(fab_adi) % 2**32)  # Ayni fabrika her seferinde ayni profili alsin

    # Sektor bazli baz degerler
    sektor_baz = {
        "BOYA_APRE": {"uretim": (150, 500), "calisan": (60, 200), "ihracat": (40, 80),
                       "el_kwh_ton": (700, 1000), "gaz_m3_ton": (100, 150), "su_m3_ton": (20, 30),
                       "atik_tipler": ["boya_camuru", "elyaf_atik", "kimyasal_atik", "ambalaj"],
                       "atik_araligi": (2, 20), "sertifika_havuzu": ["OEKO-TEX", "ISO 14001", "GOTS", "ZDHC"],
                       "makine_yas": (5, 18)},
        "IPLIK": {"uretim": (200, 800), "calisan": (80, 300), "ihracat": (30, 60),
                   "el_kwh_ton": (1000, 1500), "gaz_m3_ton": (20, 40), "su_m3_ton": (5, 10),
                   "atik_tipler": ["iplik_atik", "elyaf_atik", "toz_atik", "ambalaj"],
                   "atik_araligi": (5, 30), "sertifika_havuzu": ["ISO 9001", "BCI", "OEKO-TEX", "GRS"],
                   "makine_yas": (4, 15)},
        "DOKUMA": {"uretim": (150, 450), "calisan": (80, 250), "ihracat": (50, 85),
                    "el_kwh_ton": (1200, 1800), "gaz_m3_ton": (10, 25), "su_m3_ton": (4, 8),
                    "atik_tipler": ["dokuma_atik", "hasar_kumas", "cozgu_atik", "ambalaj"],
                    "atik_araligi": (3, 15), "sertifika_havuzu": ["GOTS", "GRS", "OEKO-TEX", "ISO 9001"],
                    "makine_yas": (3, 12)},
        "KONFEKSIYON": {"uretim": (100, 350), "calisan": (150, 500), "ihracat": (60, 90),
                         "el_kwh_ton": (400, 700), "gaz_m3_ton": (30, 60), "su_m3_ton": (2, 5),
                         "atik_tipler": ["kesim_atik", "iplik_atik", "ambalaj", "aksesuar_atik"],
                         "atik_araligi": (2, 25), "sertifika_havuzu": ["OEKO-TEX", "GOTS", "Fair Trade", "ISO 14001"],
                         "makine_yas": (3, 10)},
    }
    # Default profil
    baz = sektor_baz.get(sektor, sektor_baz["BOYA_APRE"])

    uretim = random.randint(*baz["uretim"])
    calisan = random.randint(*baz["calisan"])

    # Koordinatlar DOSAB civarinda rastgele
    lat = 40.2100 + random.uniform(0, 0.02)
    lon = 28.8600 + random.uniform(0, 0.04)

    # Enerji profili uretimle orantili
    el_kwh = uretim * random.randint(*baz["el_kwh_ton"])
    gaz_m3 = uretim * random.randint(*baz["gaz_m3_ton"])
    su_m3 = uretim * random.randint(*baz["su_m3_ton"])

    # Atik profili
    atik_profili = {}
    for atik_tip in baz["atik_tipler"]:
        atik_profili[atik_tip] = random.randint(*baz["atik_araligi"])

    # Rastgele 1-3 sertifika
    sert_sayisi = random.randint(1, min(3, len(baz["sertifika_havuzu"])))
    sertifikalar = random.sample(baz["sertifika_havuzu"], sert_sayisi)

    return {
        "sektor": sektor,
        "konum_lat": round(lat, 4),
        "konum_lon": round(lon, 4),
        "uretim_ton_ay": uretim,
        "calisan": calisan,
        "ihracat_pct": random.randint(*baz["ihracat"]),
        "atik_profili": atik_profili,
        "enerji_profili": {"elektrik_kwh_ay": el_kwh, "dogalgaz_m3_ay": gaz_m3, "su_m3_ay": su_m3},
        "sertifikalar": sertifikalar,
        "makine_yasi_ort": random.randint(*baz["makine_yas"])
    }

def build_dosab_fabrikalar(df_csv):
    """CSV'deki tum unique fabrikalari DOSAB_FABRIKALAR'a ekle"""
    fabrikalar = dict(DOSAB_FABRIKALAR_TEMEL)

    # CSV'deki tum unique SATICI ve ALICI isimleri
    tum_firmalar = set()
    firma_sektor = {}

    if 'SATICI' in df_csv.columns:
        for _, row in df_csv.iterrows():
            satici = str(row.get('SATICI', '')).strip()
            alici = str(row.get('ALICI', '')).strip()
            sektor = str(row.get('SEKTOR', 'BOYA_APRE')).strip()

            if satici and satici != 'nan':
                tum_firmalar.add(satici)
                if satici not in firma_sektor:
                    firma_sektor[satici] = sektor
            if alici and alici != 'nan':
                tum_firmalar.add(alici)
                if alici not in firma_sektor:
                    firma_sektor[alici] = sektor

    # Temel fabrikalarla ayni isimde olanlari atla, gerisini ekle
    for firma in sorted(tum_firmalar):
        if firma not in fabrikalar:
            sektor = firma_sektor.get(firma, "BOYA_APRE")
            fabrikalar[firma] = fabrika_profili_uret(firma, sektor)

    return fabrikalar

DOSAB_FABRIKALAR = build_dosab_fabrikalar(df_csv)

# Simbiyoz Esleme Matrisi - Temel + CSV'den otomatik
SIMBIYOZ_ESLESME_TEMEL = [
    {"kaynak": "Nilfer Tekstil Boya A.S.", "hedef": "DOSAB Geri Donusum Merkezi", "atik_turu": "Boya Camuru", "miktar_ton_ay": 15, "deger_tl_ton": 450, "co2_tasarruf_ton": 0.8, "mesafe_km": 2.3},
    {"kaynak": "Nilfer Tekstil Boya A.S.", "hedef": "Yesil Enerji Uretim A.S.", "atik_turu": "Isil Atik Su (85°C)", "miktar_ton_ay": 850, "deger_tl_ton": 12, "co2_tasarruf_ton": 0.15, "mesafe_km": 4.1},
    {"kaynak": "Bursa Iplik Sanayi Ltd.", "hedef": "DOSAB Geri Donusum Merkezi", "atik_turu": "Elyaf Atik", "miktar_ton_ay": 25, "deger_tl_ton": -350, "co2_tasarruf_ton": 1.2, "mesafe_km": 1.8},
    {"kaynak": "Bursa Iplik Sanayi Ltd.", "hedef": "Marmara Dokuma Fab.", "atik_turu": "Iplik Atik (Regen)", "miktar_ton_ay": 10, "deger_tl_ton": -200, "co2_tasarruf_ton": 0.9, "mesafe_km": 2.5},
    {"kaynak": "Marmara Dokuma Fab.", "hedef": "Osmangazi Konfeksiyon Plus", "atik_turu": "Kumas Parca (2. Kalite)", "miktar_ton_ay": 6, "deger_tl_ton": -500, "co2_tasarruf_ton": 1.5, "mesafe_km": 1.2},
    {"kaynak": "Marmara Dokuma Fab.", "hedef": "DOSAB Geri Donusum Merkezi", "atik_turu": "Cozgu Atik", "miktar_ton_ay": 4, "deger_tl_ton": -280, "co2_tasarruf_ton": 0.7, "mesafe_km": 1.5},
    {"kaynak": "Osmangazi Konfeksiyon Plus", "hedef": "DOSAB Geri Donusum Merkezi", "atik_turu": "Kesim Atik", "miktar_ton_ay": 22, "deger_tl_ton": -400, "co2_tasarruf_ton": 1.3, "mesafe_km": 2.0},
    {"kaynak": "Osmangazi Konfeksiyon Plus", "hedef": "Bursa Iplik Sanayi Ltd.", "atik_turu": "Iplik Atik (Open-End)", "miktar_ton_ay": 3, "deger_tl_ton": -150, "co2_tasarruf_ton": 0.5, "mesafe_km": 3.2},
    {"kaynak": "Nilfer Tekstil Boya A.S.", "hedef": "Marmara Dokuma Fab.", "atik_turu": "Kondens Suyu (60°C)", "miktar_ton_ay": 200, "deger_tl_ton": 8, "co2_tasarruf_ton": 0.1, "mesafe_km": 1.9},
    {"kaynak": "Bursa Iplik Sanayi Ltd.", "hedef": "Yesil Enerji Uretim A.S.", "atik_turu": "Toz Atik (Brikete)", "miktar_ton_ay": 8, "deger_tl_ton": -120, "co2_tasarruf_ton": 0.4, "mesafe_km": 3.8},
]

def build_simbiyoz_eslesme(df_csv):
    """CSV'deki SATICI-ALICI-NEDEN verilerinden simbiyoz eslesmelerini uret"""
    import random
    eslesmeler = list(SIMBIYOZ_ESLESME_TEMEL)
    mevcut_ciftler = set((s['kaynak'], s['hedef']) for s in eslesmeler)

    # Atik turune gore deger ve CO2 tahminleri
    atik_deger_map = {
        "Atik Boya": {"deger": 450, "co2": 0.8, "miktar": (5, 20)},
        "Elyaf Hurda": {"deger": -350, "co2": 1.2, "miktar": (10, 40)},
        "Kimyasal Fazla": {"deger": 200, "co2": 0.5, "miktar": (3, 15)},
        "Isil Atik": {"deger": 12, "co2": 0.15, "miktar": (100, 1000)},
        "Iplik Atik": {"deger": -200, "co2": 0.9, "miktar": (5, 25)},
        "Boya Banyosu": {"deger": 300, "co2": 0.6, "miktar": (10, 50)},
        "Kumas Parca": {"deger": -500, "co2": 1.5, "miktar": (3, 15)},
        "Dokuma Atik": {"deger": -280, "co2": 0.7, "miktar": (5, 20)},
        "Kesim Atik": {"deger": -400, "co2": 1.3, "miktar": (10, 30)},
        "Ambalaj": {"deger": -100, "co2": 0.3, "miktar": (5, 15)},
    }

    if 'SATICI' in df_csv.columns and 'ALICI' in df_csv.columns:
        for _, row in df_csv.iterrows():
            kaynak = str(row.get('SATICI', '')).strip()
            hedef = str(row.get('ALICI', '')).strip()
            neden = str(row.get('NEDEN', 'Atik')).strip()
            uyum = float(row.get('UYUM', 50))

            if not kaynak or not hedef or kaynak == 'nan' or hedef == 'nan':
                continue
            if (kaynak, hedef) in mevcut_ciftler:
                continue

            random.seed(hash(kaynak + hedef) % 2**32)
            atik_info = atik_deger_map.get(neden, {"deger": -200, "co2": 0.6, "miktar": (5, 20)})

            eslesmeler.append({
                "kaynak": kaynak,
                "hedef": hedef,
                "atik_turu": neden,
                "miktar_ton_ay": random.randint(*atik_info["miktar"]),
                "deger_tl_ton": atik_info["deger"],
                "co2_tasarruf_ton": atik_info["co2"],
                "mesafe_km": round(random.uniform(0.8, 5.0), 1),
                "uyum_skoru": uyum
            })
            mevcut_ciftler.add((kaynak, hedef))

    return eslesmeler

SIMBIYOZ_ESLESME = build_simbiyoz_eslesme(df_csv)

# CBAM CN Kod Eslesmesi (AB Kombine Nomanklaturu)
CBAM_CN_KODLARI = {
    "5208": {"tanim": "Pamuklu dokuma kumas (<200 g/m2)", "varsayilan_emisyon_tco2_ton": 3.8, "risk": "Orta", "ab_sinir": 2.5},
    "5209": {"tanim": "Pamuklu dokuma kumas (>=200 g/m2)", "varsayilan_emisyon_tco2_ton": 4.2, "risk": "Orta", "ab_sinir": 2.8},
    "5210": {"tanim": "Pamuk-sentetik karisim dokuma", "varsayilan_emisyon_tco2_ton": 5.1, "risk": "Yuksek", "ab_sinir": 3.2},
    "5407": {"tanim": "Sentetik filament kumas", "varsayilan_emisyon_tco2_ton": 7.8, "risk": "Cok Yuksek", "ab_sinir": 4.5},
    "5408": {"tanim": "Yapay filament kumas (viskon)", "varsayilan_emisyon_tco2_ton": 5.5, "risk": "Yuksek", "ab_sinir": 3.5},
    "5512": {"tanim": "Polyester kesik elyaf kumas", "varsayilan_emisyon_tco2_ton": 8.2, "risk": "Cok Yuksek", "ab_sinir": 4.8},
    "5513": {"tanim": "PES-pamuk karisim (<170 g/m2)", "varsayilan_emisyon_tco2_ton": 6.1, "risk": "Yuksek", "ab_sinir": 3.8},
    "5514": {"tanim": "PES-pamuk karisim (>=170 g/m2)", "varsayilan_emisyon_tco2_ton": 6.5, "risk": "Yuksek", "ab_sinir": 4.0},
    "5515": {"tanim": "Diger sentetik kesik elyaf kumas", "varsayilan_emisyon_tco2_ton": 7.0, "risk": "Yuksek", "ab_sinir": 4.2},
    "6104": {"tanim": "Kadinlar icin orme takim/ceket", "varsayilan_emisyon_tco2_ton": 9.5, "risk": "Cok Yuksek", "ab_sinir": 5.0},
    "6109": {"tanim": "T-shirt, atlet (orme)", "varsayilan_emisyon_tco2_ton": 8.8, "risk": "Cok Yuksek", "ab_sinir": 4.5},
    "6110": {"tanim": "Kazak, hirka (orme)", "varsayilan_emisyon_tco2_ton": 10.2, "risk": "Cok Yuksek", "ab_sinir": 5.5},
    "6203": {"tanim": "Erkekler icin dokuma takim/pantolon", "varsayilan_emisyon_tco2_ton": 11.5, "risk": "Cok Yuksek", "ab_sinir": 6.0},
    "6204": {"tanim": "Kadinlar icin dokuma takim/etek", "varsayilan_emisyon_tco2_ton": 10.8, "risk": "Cok Yuksek", "ab_sinir": 5.8},
}

# BAT (Best Available Techniques) Referans Degerleri - Tekstil BREF
BAT_REFERANS = {
    "su_tuketimi": {
        "birim": "L/kg kumas",
        "bat_alt": 20, "bat_ust": 80, "turkiye_ort": 150, "en_iyi": 15,
        "kaynak": "EU BREF Textiles 2023", "aciklama": "Boyama ve bitim islemi dahil toplam su tuketimi"
    },
    "enerji_yogunluk": {
        "birim": "kWh/kg kumas",
        "bat_alt": 3.0, "bat_ust": 8.0, "turkiye_ort": 12.5, "en_iyi": 2.5,
        "kaynak": "EU BREF Textiles 2023", "aciklama": "Elektrik + isil enerji toplam"
    },
    "karbon_yogunluk": {
        "birim": "kg CO2/kg kumas",
        "bat_alt": 1.5, "bat_ust": 5.0, "turkiye_ort": 8.0, "en_iyi": 1.2,
        "kaynak": "EU BREF Textiles 2023 + IPCC EF", "aciklama": "Scope 1+2 toplam"
    },
    "atiksu_koi": {
        "birim": "mg/L COD",
        "bat_alt": 50, "bat_ust": 250, "turkiye_ort": 800, "en_iyi": 30,
        "kaynak": "EU BREF / SKKY Tablo 10.3", "aciklama": "Aritma cikis KOI degeri"
    },
    "atiksu_renk": {
        "birim": "Pt-Co",
        "bat_alt": 20, "bat_ust": 100, "turkiye_ort": 400, "en_iyi": 10,
        "kaynak": "SKKY Tablo 10.3", "aciklama": "Aritma cikis renk"
    },
    "boya_fiksaj_orani": {
        "birim": "%",
        "bat_alt": 85, "bat_ust": 98, "turkiye_ort": 70, "en_iyi": 99,
        "kaynak": "EU BREF Textiles 2023", "aciklama": "Boyar madde kumas uzerine fiksaj orani"
    },
    "rft_orani": {
        "birim": "%",
        "bat_alt": 85, "bat_ust": 98, "turkiye_ort": 65, "en_iyi": 99,
        "kaynak": "Sektör ortalamalari", "aciklama": "Right First Time - ilk seferde dogru boyama"
    },
    "atik_yogunluk": {
        "birim": "kg atik/ton urun",
        "bat_alt": 10, "bat_ust": 50, "turkiye_ort": 85, "en_iyi": 8,
        "kaynak": "EU BREF / DOSAB", "aciklama": "Toplam kati atik yogunlugu"
    },
}

# Scope 1+2+3 Emisyon Faktorleri
EMISYON_FAKTORLERI = {
    "scope1": {
        "dogalgaz_kgco2_m3": 2.024,  # IPCC 2006, Turkiye grid
        "dizel_kgco2_lt": 2.68,
        "lpg_kgco2_kg": 2.98,
        "fuel_oil_kgco2_lt": 3.15,
    },
    "scope2": {
        "elektrik_kgco2_kwh": 0.478,  # Turkiye 2024 grid EF (TEİAS)
    },
    "scope3": {
        "pamuk_kgco2_kg": 5.9,  # cradle-to-gate
        "polyester_kgco2_kg": 9.5,
        "viskon_kgco2_kg": 7.2,
        "naylon_kgco2_kg": 11.0,
        "yun_kgco2_kg": 22.0,
        "geri_donusum_pes_kgco2_kg": 3.2,
        "organik_pamuk_kgco2_kg": 3.8,
        "tencel_kgco2_kg": 4.5,
        "su_km3_kgco2": 0.344,  # su temini ve aritma
        "kimyasal_ort_kgco2_kg": 3.5,  # ortalama kimyasal
        "nakliye_kgco2_tonkm": 0.062,  # karayolu
        "ambalaj_kgco2_kg": 1.8,
    }
}

# Su Ayak Izi Faktorleri (ISO 14046)
SU_AYAK_IZI = {
    "boyama_lt_kg": {"mavi": 80, "gri": 250, "yesil": 0},  # reaktif boyama
    "yikama_lt_kg": {"mavi": 40, "gri": 120, "yesil": 0},
    "agartma_lt_kg": {"mavi": 30, "gri": 80, "yesil": 0},
    "bitim_lt_kg": {"mavi": 15, "gri": 40, "yesil": 0},
    "hammadde_pamuk_lt_kg": {"mavi": 1500, "gri": 600, "yesil": 4200},
    "hammadde_pes_lt_kg": {"mavi": 10, "gri": 50, "yesil": 0},
    "hammadde_viskon_lt_kg": {"mavi": 300, "gri": 150, "yesil": 2800},
}

# Lojistik Maliyet Parametreleri
LOJISTIK = {
    "yakit_tl_km": 18.5,  # kamyon yakit maliyeti
    "iscilik_tl_saat": 350,
    "ortalama_hiz_kmh": 30,  # OSB ici
    "min_yukleme_ton": 5,
    "forklift_tl_saat": 250,
    "yukleme_sure_dk": 45,
}


# ==============================================================================
# --- 4. ALERT / UYARI SISTEMI ---
# ==============================================================================

def check_alerts(firma, sektor, atik_ton, master_df, secilenler=None):
    """Otomatik uyari uretici"""
    alerts = []
    k = SEKTOR_KATSAYILAR.get(sektor, SEKTOR_KATSAYILAR["BOYA_APRE"])

    # Atik esik kontrolu
    if atik_ton > 100:
        alerts.append({
            "seviye": "KRITIK",
            "baslik": "Yuksek Atik Miktari",
            "mesaj": f"{atik_ton} ton/ay atik uretimi sektor ortalamasinin uzerinde. Kaynak azaltma stratejisi gerekli.",
            "aksiyon": "Uretim hattinda sifir atik denetimi baslatin."
        })
    elif atik_ton > 60:
        alerts.append({
            "seviye": "UYARI",
            "baslik": "Atik Miktari Yukselen Trend",
            "mesaj": f"{atik_ton} ton/ay - dikkat esigi.",
            "aksiyon": "Atik kaynaklarinin haritalanmasi ve proses optimizasyonu."
        })

    # Enerji yogunlugu kontrolu
    enerji_yogunluk = atik_ton * k['enerji_kwh_ton']
    if enerji_yogunluk > 150000:
        alerts.append({
            "seviye": "UYARI",
            "baslik": "Yuksek Enerji Yogunlugu",
            "mesaj": f"Tahmini aylik enerji: {enerji_yogunluk:,.0f} kWh. Verimlilik auditi onerilir.",
            "aksiyon": "ISO 50001 enerji yonetim sistemi kurulumu."
        })

    # Kimyasal uyari
    if secilenler:
        tehlikeli = master_df[(master_df['Bilesen'].isin(secilenler)) & (master_df['Durum'] == 'Yasakli')]
        if len(tehlikeli) > 0:
            alerts.append({
                "seviye": "KRITIK",
                "baslik": "Yasakli Kimyasal Tespit",
                "mesaj": f"{len(tehlikeli)} adet yasakli madde: {', '.join(tehlikeli['Bilesen'].tolist())}",
                "aksiyon": "Derhal ZDHC Gateway uyumlu alternatiflere gecis plani hazirlatin."
            })

    # CBAM uyarisi
    karbon_yuku = atik_ton * k['co2_ton_atik']
    if karbon_yuku > 50:
        alerts.append({
            "seviye": "BILGI",
            "baslik": "CBAM Vergi Riski",
            "mesaj": f"Tahmini karbon salimi {karbon_yuku:.0f} ton CO2/ay. AB ihracatinda ek vergi yuku dogabilir.",
            "aksiyon": "Karbon ayak izi azaltma yol haritasi olusturun."
        })

    return alerts

def render_alerts(alerts):
    """Uyarilari goruntuler"""
    for a in alerts:
        if a['seviye'] == 'KRITIK':
            st.markdown(f"""<div class="alert-box">
                <strong style="color: #f85149;">🚨 {a['seviye']}: {a['baslik']}</strong><br>
                <span style="color: #e6edf3;">{a['mesaj']}</span><br>
                <em style="color: #8b949e;">Aksiyon: {a['aksiyon']}</em>
            </div>""", unsafe_allow_html=True)
        elif a['seviye'] == 'UYARI':
            st.markdown(f"""<div class="alert-box-warn">
                <strong style="color: #d29922;">⚠️ {a['seviye']}: {a['baslik']}</strong><br>
                <span style="color: #e6edf3;">{a['mesaj']}</span><br>
                <em style="color: #8b949e;">Aksiyon: {a['aksiyon']}</em>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="alert-box-info">
                <strong style="color: #58a6ff;">ℹ️ {a['seviye']}: {a['baslik']}</strong><br>
                <span style="color: #e6edf3;">{a['mesaj']}</span><br>
                <em style="color: #8b949e;">Aksiyon: {a['aksiyon']}</em>
            </div>""", unsafe_allow_html=True)

    # Session state'e kaydet
    for a in alerts:
        a['zaman'] = datetime.now().strftime('%Y-%m-%d %H:%M')
        if a not in st.session_state.alert_log:
            st.session_state.alert_log.append(a)


# ==============================================================================
# --- 5. PROFESYONEL PDF RAPOR MOTORU ---
# ==============================================================================

def generate_professional_pdf(firma, sektor, atik_ton, makine_analiz=None, kimyasal_analiz=None, cbam_data=None):
    """Cok sayfalik profesyonel PDF rapor"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                            topMargin=2*cm, bottomMargin=2*cm,
                            leftMargin=2.5*cm, rightMargin=2.5*cm)

    styles = getSampleStyleSheet()
    
    # Ozel stiller
    styles.add(ParagraphStyle(name='RaporBaslik', fontSize=22, leading=28,
                              textColor=colors.HexColor('#00e676'), fontName='Helvetica-Bold',
                              spaceAfter=20, alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='AltBaslik', fontSize=14, leading=18,
                              textColor=colors.HexColor('#8b949e'), fontName='Helvetica',
                              spaceAfter=12, alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='BolumBaslik', fontSize=14, leading=18,
                              textColor=colors.HexColor('#00e676'), fontName='Helvetica-Bold',
                              spaceBefore=20, spaceAfter=10))
    styles.add(ParagraphStyle(name='Govde', fontSize=10, leading=14,
                              textColor=colors.HexColor('#333333'), fontName='Helvetica',
                              spaceAfter=8))
    styles.add(ParagraphStyle(name='KucukNot', fontSize=8, leading=10,
                              textColor=colors.HexColor('#999999'), fontName='Helvetica-Oblique'))

    story = []
    k = SEKTOR_KATSAYILAR.get(sektor, SEKTOR_KATSAYILAR["BOYA_APRE"])

    # ===== KAPAK SAYFASI =====
    story.append(Spacer(1, 80))
    story.append(Paragraph("DOSAB TEXTILE OS", styles['RaporBaslik']))
    story.append(Paragraph("Muhendislik Analiz Raporu v2.0", styles['AltBaslik']))
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="60%", thickness=2, color=colors.HexColor('#00e676'),
                            spaceAfter=20, spaceBefore=10, hAlign='CENTER'))
    story.append(Spacer(1, 20))

    # Kapak bilgi tablosu
    kapak_data = [
        ['Rapor Tarihi', datetime.now().strftime('%d.%m.%Y - %H:%M')],
        ['Analiz Edilen Fabrika', firma],
        ['Sektor', sektor],
        ['Aylik Atik Miktari', f'{atik_ton} Ton'],
        ['Rapor ID', hashlib.md5(f"{firma}{datetime.now()}".encode()).hexdigest()[:12].upper()]
    ]
    t = Table(kapak_data, colWidths=[160, 280])
    t.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (1,0), (1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 11),
        ('TEXTCOLOR', (0,0), (0,-1), colors.HexColor('#333333')),
        ('TEXTCOLOR', (1,0), (1,-1), colors.HexColor('#555555')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('LINEBELOW', (0,0), (-1,-2), 0.5, colors.HexColor('#cccccc')),
    ]))
    story.append(t)

    # ===== SAYFA 2: FINANSAL OZET =====
    story.append(PageBreak())
    story.append(Paragraph("1. Finansal Analiz Ozeti", styles['BolumBaslik']))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#00e676'), spaceAfter=12))

    gelir = atik_ton * k['gelir_tl_ton']
    bertaraf = atik_ton * k['bertaraf_tl_ton']
    toplam = gelir + bertaraf
    co2 = atik_ton * k['co2_ton_atik']
    su = atik_ton * k['su_m3_ton']

    story.append(Paragraph(f"Simbiyoz gelir potansiyeli aylik {gelir:,.0f} TL olarak hesaplanmistir. "
                           f"Bertaraf maliyeti tasarrufu {bertaraf:,.0f} TL ile toplam ekonomik fayda "
                           f"aylik {toplam:,.0f} TL seviyesindedir.", styles['Govde']))
    story.append(Paragraph(f"Karbon tasarrufu: {co2:.1f} ton CO2/ay | Su tasarrufu: {su:,.0f} m3/ay", styles['Govde']))

    finansal_tablo = [
        ['Kalem', 'Aylik', 'Yillik'],
        ['Simbiyoz Geliri', f'{gelir:,.0f} TL', f'{gelir*12:,.0f} TL'],
        ['Bertaraf Tasarrufu', f'{bertaraf:,.0f} TL', f'{bertaraf*12:,.0f} TL'],
        ['Toplam Ekonomik Fayda', f'{toplam:,.0f} TL', f'{toplam*12:,.0f} TL'],
        ['Karbon Ofset', f'{co2:.1f} ton', f'{co2*12:.1f} ton'],
        ['Su Kazanici', f'{su:,.0f} m3', f'{su*12:,.0f} m3'],
    ]
    ft = Table(finansal_tablo, colWidths=[200, 130, 130])
    ft.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#00e676')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dddddd')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f5f5f5')]),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#e8f5e9')),
    ]))
    story.append(Spacer(1, 10))
    story.append(ft)

    # 12 Aylik Projeksiyon
    story.append(Spacer(1, 20))
    story.append(Paragraph("12 Aylik Kumulatif Projeksiyon", styles['BolumBaslik']))
    proj_data = [['Ay', 'Kumulatif Gelir (TL)', 'Kumulatif CO2 (ton)', 'Kumulatif Su (m3)']]
    for i in range(1, 13):
        proj_data.append([
            f'Ay {i}',
            f'{toplam * i:,.0f}',
            f'{co2 * i:.1f}',
            f'{su * i:,.0f}'
        ])
    pt = Table(proj_data, colWidths=[60, 150, 120, 120])
    pt.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dddddd')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f0f0f0')]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(pt)

    # ===== SAYFA 3: ENERJI ANALIZI =====
    if makine_analiz:
        story.append(PageBreak())
        story.append(Paragraph("2. Enerji Verimlilik Analizi", styles['BolumBaslik']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#00e676'), spaceAfter=12))
        
        story.append(Paragraph(f"Makine: {makine_analiz['makine']}", styles['Govde']))
        story.append(Paragraph(f"Adet: {makine_analiz['adet']} | Calisma: {makine_analiz['saat']} saat/gun", styles['Govde']))
        story.append(Paragraph(f"Gunluk Elektrik: {makine_analiz['elektrik']:,.0f} kWh", styles['Govde']))
        story.append(Paragraph(f"Gunluk Isi: {makine_analiz['isi']:,.0f} kcal", styles['Govde']))
        story.append(Paragraph(f"Potansiyel Aylik Tasarruf: {makine_analiz['tasarruf']:,.0f} TL", styles['Govde']))
        story.append(Paragraph(f"Muhendislik Onerisi: {makine_analiz['cozum']}", styles['Govde']))

    # ===== SAYFA 4: CBAM ANALIZI =====
    if cbam_data:
        story.append(PageBreak())
        story.append(Paragraph("3. CBAM Karbon Vergisi Analizi", styles['BolumBaslik']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#00e676'), spaceAfter=12))
        
        story.append(Paragraph(f"Yillik AB Ihracat: {cbam_data['ihracat_ton']} ton", styles['Govde']))
        story.append(Paragraph(f"Urun Karbon Yogunlugu: {cbam_data['karbon_yogunluk']:.1f} kg CO2/kg", styles['Govde']))
        story.append(Paragraph(f"Tahmini CBAM Vergi Yuku: EUR {cbam_data['vergi']:,.2f}", styles['Govde']))
        story.append(Paragraph(f"TL Karsiligi: {cbam_data['vergi'] * ENERJI_FIYAT['eur_tl']:,.0f} TL", styles['Govde']))

    # ===== SON SAYFA: SORUMLULUK =====
    story.append(PageBreak())
    story.append(Spacer(1, 100))
    story.append(Paragraph("Bu rapor DOSAB TEXTILE OS v2.0 sistemi tarafindan dijital olarak uretilmistir.", styles['KucukNot']))
    story.append(Paragraph(f"Rapor ID: {hashlib.md5(f'{firma}{datetime.now()}'.encode()).hexdigest()[:12].upper()}", styles['KucukNot']))
    story.append(Paragraph("Rapordaki hesaplamalar sektor ortalamalarindan turetilmis tahmini degerlerdir.", styles['KucukNot']))
    story.append(Paragraph("Kesin sonuclar icin saha olcumu ve bagimsiz denetim onerilir.", styles['KucukNot']))

    doc.build(story)
    buffer.seek(0)
    return buffer


# ==============================================================================
# --- 5.5 YERLESIK AI CEVAP SISTEMI (OFFLINE FALLBACK) ---
# ==============================================================================
def yerlesik_cevap_uret(soru):
    """OpenAI API olmadan anahtar kelime bazli cevap uret"""
    soru_lower = soru.lower()

    cevaplar = {
        "cbam": """CBAM (Carbon Border Adjustment Mechanism), AB'nin 2026'da baslattigi karbon sinirda duzenleme mekanizmasidir.

AB'ye ihrac edilen tekstil urunlerinin karbon ayak izine gore vergi hesaplanir. Formul:
CBAM Vergisi = Toplam Emisyon (tCO2) x EU ETS Fiyati (€/ton) - Yerel Karbon Vergisi

Ornek: 450 ton/yil pamuklu kumas ihracati (CN 5208):
- Emisyon: 450 x 3.8 = 1,710 tCO2
- Vergi: 1,710 x €98 = ~€167,580/yil
- TL karsiligi: ~₺6.4 milyon/yil

Platformumuzun CBAM modulunde CN kod bazli detayli hesaplama yapabilir, farkli yesil yatirim senaryolarinin vergi yukune etkisini simule edebilirsiniz.""",

        "su ayak": """Su ayak izi, bir urunun uretimi icin harcanan toplam su miktaridir (ISO 14046).

3 kategoride olculur:
- Mavi Su: Cekilmis taze su (nehir, kuyu) — boyamada ~80 L/kg
- Gri Su: Kirliligi asimile etmek icin gereken su — boyamada ~250 L/kg
- Yesil Su: Yagmur suyu/toprak nemi — pamuk yetistirmede ~4,200 L/kg

Ortalama pamuklu kumas: ~6,300 L/kg toplam su ayak izi
Polyester kumas: ~60 L/kg (cok daha dusuk)

Azaltim yontemleri: Kontra-akim yikama (%30 azalma), MBR membran teknolojisi (%50), dusuk banyo oranli boyama (%40). Platformumuzun Su Ayak Izi modulunde detayli hesaplama ve senaryo analizi yapabilirsiniz.""",

        "esanjor": """Tekstil boyahanelerinde 6 tip isi esanjoru kullanilir:

1. Plakali Esanjor (Alfa Laval M-serisi): %85 verim, sivi-sivi, en yaygin, 45 €/kW
2. Borulu Esanjor (Shell & Tube): %70 verim, buhar/sivi, dayanikli, 35 €/kW
3. Hava-Hava Ekonomizer: %60 verim, ramoz baca gazi icin, 55 €/kW
4. Isil Tekerlek (Munters/Klingenburg): %75 verim, gaz-gaz, 65 €/kW
5. Kondens Geri Kazanim (Spirax Sarco): %90 verim, en ucuz, 30 €/kW
6. Isil Boru (Heat Pipe): %78 verim, 25 yil omur, 70 €/kW

Boyahane icin en etkili: Boya kazani atik suyundan (95°C) taze su isitmak icin PLAKALI ESANJOR. Tipik amortisman: 1.5-3 yil. Heat Recovery modulumuzde boyutlandirma ve ROI hesabi yapabilirsiniz.""",

        "scope": """Karbon ayak izi 3 scope'ta olculur (GHG Protocol):

Scope 1 — Dogrudan emisyonlar (fabrikanizdan):
  Dogalgaz yakma: 2.024 kgCO2/m3
  Dizel: 2.68 kgCO2/lt

Scope 2 — Satin alinan enerji:
  Turkiye elektrik: 0.478 kgCO2/kWh

Scope 3 — Deger zinciri (en buyuk pay):
  Pamuk hammadde: 5.9 kgCO2/kg
  Polyester: 9.5 kgCO2/kg
  Naylon: 11.0 kgCO2/kg
  Yun: 22.0 kgCO2/kg

Ortalama boyahane: ~350 tCO2/ay toplam. Scope 3 genellikle %50-70'ini olusturur. Karbon Ayak Izi modulumuzde detayli hesaplama ve azaltim yol haritasi oluşturabilirsiniz.""",

        "dpp": """Dijital Urun Pasaportu (DPP), AB'nin 2027'de zorunlu kilacagi bir duzenlemedir.

Her tekstil urununde QR kod ile erisilen dijital kimlik bulunacak:
- Hammadde kokeni ve izlenebilirlik
- Kimyasal icerik (ZDHC/REACH uyumu)
- Karbon ayak izi
- Su ayak izi
- Geri donusum talimatlari
- Uretim yeri ve tarihi

DPP modulumuz otomatik pasaport olusturur: SHA-256 blockchain hash, QR kod, tum surdurulebilirlik verilerini tek dokumanda birlestirir. Henuz gercek blockchain'e yazmiyoruz ama hash algoritmasi gercek.""",

        "reaktif": """Reaktif boyama parametreleri (pamuk/viskon icin):

Banyo orani: 1:8 (en optimum maliyet/kalite) — 1:6 da mumkun ama egalizasyon zorlaşır
Sicaklik: 60°C (soğuk pad-batch) veya 80°C (egzoz)
Sure: 60 dk (orta ton), 90 dk (koyu ton)
pH: 10.5-11.5 (alkali fiksaj icin)

Kimyasal dozajlar (renk derinliğine gore):
- Acik ton (%0.5-1): Tuz 30 g/L, Soda 8 g/L
- Orta ton (%1-3): Tuz 50 g/L, Soda 15 g/L
- Koyu ton (%3-6): Tuz 70 g/L, Soda 20 g/L

AI Lab modulumuzde lif tipine gore otomatik recete onerisi alabilirsiniz.""",

        "enerji": """Turkiye 2026 sanayi enerji fiyatlari:
- Elektrik: 4.80 TL/kWh
- Dogalgaz: 12.50 TL/m3
- Su: 42 TL/m3

Zamana Bagli Tarife (TOU):
- Gece (22:00-06:00): x0.50 — en ucuz
- Gunduz (06:00-17:00): x1.00 — normal
- Puant (17:00-22:00): x1.80 — en pahali

Tavsiye: Agir enerji tuketen prosesleri (boyama, kurutma) gece vardiyasina kaydir → %30-40 elektrik tasarrufu. Energy Vardiya modulumuzde TOU hesabi ve reaktif guc analizi yapabilirsiniz.""",

        "platform": """DOSAB Textile OS v2.0, Bursa DOSAB Organize Sanayi Bolgesi tekstil fabrikalari icin gelistirilmis kapsamli bir AI destekli surdurulebilirlik platformudur.

14 modulu kapsar: Stratejik karar destek, yesil uyum, enerji verimlilik, CBAM, AI boya lab, atik yonetimi, isi geri kazanim, vardiya takip, su ayak izi, karbon ayak izi, BAT benchmark, maliyet dashboard, dijital urun pasaportu, uyari merkezi.

Teknik altyapi: Python, Streamlit, Plotly, Pandas, ReportLab, OpenAI API.
Toplam: 3,800+ satir kod.

Gelistirici: Ugur Ozan Geyve, Ege Universitesi Tekstil Muhendisligi ogrencisi (Izmir). Bu platform kisisel bir proje olarak gelistirilmistir.""",

        "bat": """BAT (Best Available Techniques), AB'nin tekstil sektoru icin belirledighi en iyi kullanilabilir tekniklerdir.

EU BREF Textiles 2023 referans degerleri:
- Su tuketimi: BAT 20-80 L/kg, Turkiye ort. 150 L/kg
- Enerji yogunluk: BAT 3-8 kWh/kg, TR ort. 12.5 kWh/kg
- Atiksu KOI: BAT 50-250 mg/L, TR ort. 800 mg/L
- Boya fiksaj orani: BAT %85-98, TR ort. %70
- RFT orani: BAT %85-98, TR ort. %65

BAT Benchmark modulumuzde fabrikanizi bu degerlerle karsilastirip iyilestirme onerileri alabilirsiniz.""",
    }

    # Anahtar kelime eslestirme
    for anahtar, cevap in cevaplar.items():
        if anahtar in soru_lower:
            return cevap

    # Genel fallback
    return f"""Sorunuzu aldim: "{soru}"

Bu konu hakkinda detayli bilgi icin ilgili modullere goz atmanizi oneririm. Platform 14 modulden olusmaktadir ve her biri farkli bir alani kapsar:

- CBAM ve karbon vergisi icin → Karbon Ekonomisi & CBAM modulu
- Enerji maliyetleri icin → Enerji & Verimlilik veya Energy Vardiya modulu
- Su tuketimi icin → Su Ayak Izi (ISO 14046) modulu
- Boya recete ve renk icin → AI Lab & Production modulu
- Isil geri kazanim icin → Heat Recovery modulu
- Genel maliyet ozeti icin → Maliyet Dashboard modulu

Daha spesifik bir soru sorarsaniz (ornegin "CBAM vergisi nasil hesaplaniyor?" veya "su ayak izimi nasil azaltabilirim?") daha detayli cevap verebilirim.

NOT: OpenAI API anahtari tanimlandiginda yapay zeka destekli detayli cevaplar alinabilir."""

st.sidebar.markdown("<h1 style='text-align: center;'>DOSAB TEXTILE OS</h1>", unsafe_allow_html=True)
st.sidebar.caption("v2.0 — Muhendislik Platformu")
st.sidebar.markdown("---")

menu = st.sidebar.selectbox("MODUL", [
    "Genel Bakis",
    "AI Asistan",
    "Stratejik Karar Destek",
    "Yesil Uyum & RSL (LCA)",
    "Enerji & Verimlilik",
    "Karbon Ekonomisi & CBAM",
    "AI Lab & Production",
    "Waste ID",
    "Heat Recovery",
    "Energy Vardiya",
    "Su Ayak Izi",
    "Karbon Ayak Izi (Scope)",
    "BAT Benchmark",
    "Maliyet Dashboard",
    "Dijital Urun Pasaportu",
    "Uyari Merkezi"
], format_func=lambda x: {
    "Genel Bakis": "🏠 Genel Bakis",
    "AI Asistan": "🤖 AI Asistan",
    "Stratejik Karar Destek": "♻️ Stratejik Karar Destek",
    "Yesil Uyum & RSL (LCA)": "🌿 Yesil Uyum & RSL (LCA)",
    "Enerji & Verimlilik": "⚡ Enerji & Verimlilik",
    "Karbon Ekonomisi & CBAM": "💶 Karbon Ekonomisi & CBAM",
    "AI Lab & Production": "🧪 AI Lab & Production",
    "Waste ID": "🗑️ Waste ID & Atik Yonetimi",
    "Heat Recovery": "🔥 Heat Recovery",
    "Energy Vardiya": "⚡ Energy Vardiya Takip",
    "Su Ayak Izi": "💧 Su Ayak Izi (ISO 14046)",
    "Karbon Ayak Izi (Scope)": "🌍 Karbon Ayak Izi (Scope 1+2+3)",
    "BAT Benchmark": "📊 BAT Benchmark",
    "Maliyet Dashboard": "💰 Maliyet Dashboard",
    "Dijital Urun Pasaportu": "🆔 Dijital Urun Pasaportu",
    "Uyari Merkezi": "🔔 Uyari Merkezi"
}[x])

firmalar = sorted(df_csv['SATICI'].unique().tolist())
secilen_firma = st.sidebar.selectbox("Fabrika:", firmalar)
firma_verisi = df_csv[df_csv['SATICI'] == secilen_firma].iloc[0]
sektor = firma_verisi.get('SEKTOR', 'BOYA_APRE')
atik_miktari = st.sidebar.slider("Aylik Atik (Ton):", 1, 200, 40)

st.sidebar.markdown("---")
st.sidebar.caption(f"Sektor: {sektor}")
k = SEKTOR_KATSAYILAR.get(sektor, SEKTOR_KATSAYILAR["BOYA_APRE"])

# Otomatik alert calistir
auto_alerts = check_alerts(secilen_firma, sektor, atik_miktari, master_df)


# ==============================================================================
# --- GENEL BAKIS (LANDING PAGE) ---
# ==============================================================================
if menu == "Genel Bakis":

    # Hero Section - ayrı st.markdown çağrılarıyla
    st.markdown("""<div style="
        background: linear-gradient(135deg, #060a10 0%, #0d1117 30%, #0a1628 60%, #0d1117 100%);
        border: 1px solid #21262d;
        border-radius: 20px;
        padding: 60px 48px;
        margin-bottom: 32px;
        position: relative;
        overflow: hidden;
    ">
    <div style="position: absolute; top: -100px; right: -100px; width: 400px; height: 400px;
         background: radial-gradient(circle, rgba(0,230,118,0.06) 0%, transparent 70%); pointer-events: none;"></div>
    <div style="position: absolute; bottom: -80px; left: -80px; width: 300px; height: 300px;
         background: radial-gradient(circle, rgba(88,166,255,0.04) 0%, transparent 70%); pointer-events: none;"></div>
    <p style="font-family: JetBrains Mono, monospace; color: #00e676; font-size: 0.85rem;
       letter-spacing: 3px; text-transform: uppercase; margin-bottom: 12px;">DOSAB Textile OS v2.0</p>
    <h1 style="font-family: Outfit, sans-serif; color: #e6edf3; font-weight: 700;
        font-size: 2.8rem; line-height: 1.2; margin-bottom: 16px; letter-spacing: -1px;">
        Tekstil Fabrikalari icin AI Destekli<br>Surdurulebilirlik Karar Destek Platformu
    </h1>
    <p style="font-family: Outfit, sans-serif; color: #8b949e; font-size: 1.1rem; line-height: 1.7;
       max-width: 700px; margin-bottom: 28px;">
        CBAM karbon vergisi, Dijital Urun Pasaportu (DPP), enerji verimliligi, su ayak izi ve
        endustriyel simbiyoz — hepsini tek platformda yonetin. DOSAB Organize Sanayi Bolgesi
        tekstil fabrikalari icin tasarlanmistir.
    </p>
    </div>""", unsafe_allow_html=True)

    # İstatistik kutuları - ayrı columns ile
    fab_sayisi = len(DOSAB_FABRIKALAR)
    sim_sayisi = len(SIMBIYOZ_ESLESME)

    stat1, stat2, stat3, stat4 = st.columns(4)
    stat1.metric("Modul", "14")
    stat2.metric("Fabrika", f"{fab_sayisi}")
    stat3.metric("Simbiyoz Eslesmesi", f"{sim_sayisi}")
    stat4.metric("Satir Kod", "4,200+")

    # Neden Bu Platform?
    st.markdown("<p class='section-header'>Neden Bu Platforma Ihtiyac Var?</p>", unsafe_allow_html=True)

    prob_col1, prob_col2, prob_col3 = st.columns(3)
    with prob_col1:
        st.markdown("""<div class="eng-card" style="border-top: 3px solid #f85149;">
            <h3 style="color: #f85149;">💶 CBAM Karbon Vergisi</h3>
            <p><strong style="color:#e6edf3;">2026'da basladi.</strong> AB'ye ihrac eden her tekstil fabrikasi
            urunlerinin karbon ayak izine gore vergi odeyecek. Hazirliklari fabrika %90'i hala tamamlamadi.
            Ortalama boyahane icin yillik <strong style="color:#f85149;">€50,000 - €200,000</strong> ek maliyet.</p>
        </div>""", unsafe_allow_html=True)
    with prob_col2:
        st.markdown("""<div class="eng-card" style="border-top: 3px solid #d29922;">
            <h3 style="color: #d29922;">🆔 Dijital Urun Pasaportu</h3>
            <p><strong style="color:#e6edf3;">2027'de zorunlu.</strong> AB pazarina satilan her tekstil urununde
            QR kodla erisilen dijital kimlik zorunlu olacak. Hammadde kokeninden karbon izine, kimyasal
            icerigindan geri donusum talimatina kadar <strong style="color:#d29922;">tam izlenebilirlik</strong>.</p>
        </div>""", unsafe_allow_html=True)
    with prob_col3:
        st.markdown("""<div class="eng-card" style="border-top: 3px solid #58a6ff;">
            <h3 style="color: #58a6ff;">⚡ Enerji & Su Krizi</h3>
            <p><strong style="color:#e6edf3;">Maliyetler yukseliyor.</strong> Tekstil boyahane sektoru Turkiye'nin
            en fazla su ve enerji tuketen endustri kollarindan biri. Ortalama boyahane
            <strong style="color:#58a6ff;">ayda 8,000+ m3 su</strong> ve <strong style="color:#58a6ff;">285,000+ kWh elektrik</strong> harcamakta.</p>
        </div>""", unsafe_allow_html=True)

    # Modül haritası
    st.markdown("<p class='section-header'>Platform Modulleri</p>", unsafe_allow_html=True)

    moduller = [
        {"ikon": "♻️", "ad": "Stratejik Karar Destek", "aciklama": "DOSAB fabrika simbiyozu, finansal simulasyon, lojistik analiz", "renk": "#00e676"},
        {"ikon": "🌿", "ad": "Yesil Uyum & RSL", "aciklama": "ZDHC/REACH kimyasal risk kontrolu, LCA yasam dongusu", "renk": "#00e676"},
        {"ikon": "⚡", "ad": "Enerji & Verimlilik", "aciklama": "Makine bazli enerji analizi, isil denge, tasarruf onerisi", "renk": "#58a6ff"},
        {"ikon": "💶", "ad": "CBAM & Karbon Ekonomisi", "aciklama": "CN kod bazli CBAM vergi hesabi, senaryo simulasyonu", "renk": "#f85149"},
        {"ikon": "🧪", "ad": "AI Lab & Production", "aciklama": "Boya recete AI, Delta E renk olcum, bakim etiketi", "renk": "#d29922"},
        {"ikon": "🗑️", "ad": "Waste ID", "aciklama": "EWC kodlu atik siniflandirma, geri kazanim gelir hesabi", "renk": "#8b949e"},
        {"ikon": "🔥", "ad": "Heat Recovery", "aciklama": "Isil akim envanter, esanjor secimi, pinch analizi", "renk": "#f85149"},
        {"ikon": "⚡", "ad": "Energy Vardiya", "aciklama": "TOU tarife, reaktif guc, vardiya bazli maliyet", "renk": "#58a6ff"},
        {"ikon": "💧", "ad": "Su Ayak Izi", "aciklama": "ISO 14046 mavi/gri/yesil su hesabi, azaltim senaryolari", "renk": "#58a6ff"},
        {"ikon": "🌍", "ad": "Karbon Ayak Izi", "aciklama": "GHG Protocol Scope 1+2+3, hotspot analizi", "renk": "#00e676"},
        {"ikon": "📊", "ad": "BAT Benchmark", "aciklama": "EU BREF tekstil en iyi teknik karsilastirma", "renk": "#d29922"},
        {"ikon": "💰", "ad": "Maliyet Dashboard", "aciklama": "Tum modullerin finansal ozeti, birim maliyet", "renk": "#00e676"},
        {"ikon": "🆔", "ad": "Dijital Urun Pasaportu", "aciklama": "AB DPP uyumlu urun kimligi, QR kod, blockchain hash", "renk": "#d29922"},
        {"ikon": "🔔", "ad": "Uyari Merkezi", "aciklama": "Otomatik esik alarmlar, aksiyon takibi", "renk": "#f85149"},
    ]

    # 3'lu grid
    for row_start in range(0, len(moduller), 3):
        cols = st.columns(3)
        for i, col in enumerate(cols):
            idx = row_start + i
            if idx < len(moduller):
                m = moduller[idx]
                col.markdown(f"""<div class="eng-card" style="min-height: 120px; border-left: 3px solid {m['renk']};">
                    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
                        <span style="font-size: 1.5rem;">{m['ikon']}</span>
                        <h3 style="margin: 0; font-size: 1rem; color: {m['renk']};">{m['ad']}</h3>
                    </div>
                    <p style="margin: 0; font-size: 0.88rem;">{m['aciklama']}</p>
                </div>""", unsafe_allow_html=True)

    # Teknoloji Stack
    st.markdown("<p class='section-header'>Teknik Altyapi</p>", unsafe_allow_html=True)
    st.markdown("""<div class="eng-card">
        <div style="display: flex; flex-wrap: wrap; gap: 16px; justify-content: center;">
            <span style="background: rgba(88,166,255,0.1); color: #58a6ff; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">Python 3.11+</span>
            <span style="background: rgba(248,81,73,0.1); color: #f85149; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">Streamlit</span>
            <span style="background: rgba(0,230,118,0.1); color: #00e676; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">Plotly</span>
            <span style="background: rgba(210,153,34,0.1); color: #d29922; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">Pandas / NumPy</span>
            <span style="background: rgba(88,166,255,0.1); color: #58a6ff; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">OpenAI API</span>
            <span style="background: rgba(248,81,73,0.1); color: #f85149; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">ReportLab PDF</span>
            <span style="background: rgba(0,230,118,0.1); color: #00e676; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">ISO 14046 / GHG Protocol</span>
            <span style="background: rgba(210,153,34,0.1); color: #d29922; padding: 8px 16px; border-radius: 8px; font-family: 'JetBrains Mono'; font-size: 0.85rem;">EU BREF / CBAM</span>
        </div>
    </div>""", unsafe_allow_html=True)

    # Iletisim
    st.markdown("""<div style="text-align: center; padding: 32px 0; color: #8b949e; font-family: Outfit, sans-serif;">
        <p style="font-size: 0.9rem;">Gelistirici: <strong style="color: #e6edf3;">Ugur Ozan Geyve</strong> — Tekstil Muhendisligi Ogrencisi, Ege Universitesi / Izmir</p>
    </div>""", unsafe_allow_html=True)


# ==============================================================================
# --- AI ASISTAN ---
# ==============================================================================
elif menu == "AI Asistan":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🤖 AI Asistan</h1>", unsafe_allow_html=True)

    st.markdown("""<div class="eng-card" style="border-top: 3px solid #00e676;">
        <h3>DOSAB Textile OS Yapay Zeka Asistani</h3>
        <p>Platform hakkinda her turlu sorunuzu sorabilirsiniz. CBAM vergi hesabi nasil calisiyor?
        Su ayak izi nedir? Bir boyahanenin karbon ayak izi nasil azaltilir? Hangi esanjor tipini secmeliyim?
        Sistem hakkinda teknik ve is sureci sorulariniz icin buradayim.</p>
    </div>""", unsafe_allow_html=True)

    # AI context - tum platform bilgisi
    SISTEM_BILGISI = """Sen DOSAB Textile OS v2.0 platformunun yapay zeka asistanisin. Bu platform Bursa DOSAB Organize Sanayi Bolgesi'ndeki tekstil fabrikalari icin gelistirilmis AI destekli surdurulebilirlik ve operasyon yonetim sistemidir.

PLATFORM MODULLERI:
1. Stratejik Karar Destek: DOSAB fabrikalar arasi atik-hammadde simbiyoz eslesmesi. Bir fabrikanin atigi diger fabrikanin hammaddesi. Sankey diagramiyla gorsellestirme, finansal simulasyon, lojistik maliyet analizi, sektor benchmark karsilastirma.
2. Yesil Uyum & RSL: ZDHC/REACH kimyasal risk kontrolu. Yasakli maddeler (formaldehit, azo boyar madde, PFAS, agir metaller), riskli maddeler ve alternatifleri.
3. Enerji & Verimlilik: Makine bazli enerji analizi (Jet HT Boya, Ramoz, Santrifuj, Kasar, Orme vb.). Her makinenin elektrik tuketimi, isil gucu, verimlilik analizi ve iyilestirme onerisi.
4. CBAM & Karbon Ekonomisi: AB Karbon Sinirda Duzenleme Mekanizmasi. CN kod (5208-6204) bazli emisyon hesabi, ETS fiyati (98 EUR/ton CO2), yesil yatirim senaryo simulasyonu, ROI hesaplama, gonullu karbon kredi piyasasi.
5. AI Lab & Production: Lab Dip talep yonetimi, AI recete onerisi (lif tipine gore boya sinifi, dozaj, sicaklik, sure), Delta E renk olcum (CIELab/CIE76), bakim etiketi (ISO 3758) uretimi.
6. Waste ID: EWC kod bazli atik siniflandirma, bertaraf vs geri kazanim karsilastirmasi, yillik maliyet/gelir hesabi.
7. Heat Recovery: Isil akim envanter (boya kazani atik suyu, ramoz baca gazi, yikama suyu, kondens), esanjor boyutlandirma (Alfa Laval plakali, borulu, ekonomizer, isil tekerlek, kondens GK, isil boru), Pinch analizi.
8. Energy Vardiya: TOU (zamana bagli) tarife hesabi (puant x1.8, gunduz x1.0, gece x0.5), reaktif guc analizi (cos phi, kVAr, ceza hesabi, kompanzasyon panosu yatirimi).
9. Su Ayak Izi: ISO 14046 uyumlu mavi/gri/yesil su ayak izi. Proses bazli analiz (boyama, yikama, agartma, bitim). Hammadde karsilastirma (pamuk 6300 L/kg, PES 60 L/kg). Azaltim senaryolari (kontra-akim yikama, MBR, dusuk banyo orani, ozon, yagmur suyu).
10. Karbon Ayak Izi: GHG Protocol - Scope 1 (dogalgaz 2.024 kgCO2/m3, dizel 2.68 kgCO2/lt), Scope 2 (elektrik 0.478 kgCO2/kWh Turkiye grid), Scope 3 (pamuk 5.9, PES 9.5, viskon 7.2, naylon 11.0, yun 22.0, geri don. PES 3.2 kgCO2/kg). Hotspot analizi, azaltim yol haritasi (GES, I-REC, biyogaz, isi GK vb.).
11. BAT Benchmark: EU BREF Textiles 2023 referans degerleri. Su tuketimi BAT 20-80 L/kg, TR ort 150 L/kg. Enerji yogunluk BAT 3-8 kWh/kg, TR ort 12.5. RFT orani BAT %85-98, TR ort %65.
12. Maliyet Dashboard: Tum modullerin finansal ozeti. Aylik elektrik/dogalgaz/su/atik maliyeti, tasarruf potansiyeli, birim maliyet (TL/kg), 12 aylik projeksiyon.
13. Dijital Urun Pasaportu: AB DPP zorunlulugu (2027). QR kod, blockchain hash (SHA-256), tam urun kimligi.
14. Uyari Merkezi: Otomatik esik alarmlari (atik limiti, enerji asimi, maliyet alami).

ONEMLI TEKNIK BILGILER:
- Turkiye 2026 enerji fiyatlari: Elektrik 4.80 TL/kWh, Dogalgaz 12.50 TL/m3, Su 42 TL/m3
- EU ETS karbon fiyati: ~98 EUR/ton CO2
- EUR/TL: 38.5
- Turkiye grid emisyon faktoru: 0.478 kgCO2/kWh (TEIAS)
- Ortalama bir DOSAB boyahanesi: 300 ton/ay uretim, 285,000 kWh/ay elektrik, 42,000 m3/ay dogalgaz, 8,500 m3/ay su
- CBAM 2026'da raporlama, 2027'de vergilendirme basliyor
- DPP 2027'de zorunlu

Bu bilgilerle kullanicinin tum sorularina detayli, teknik ve anlasilir cevaplar ver. Turkce yaz. Cevaplarini kisa ve net tut."""

    # Chat gecmisi
    if 'ai_messages' not in st.session_state:
        st.session_state.ai_messages = []

    # Mesaj gecmisi goster
    for msg in st.session_state.ai_messages:
        if msg['role'] == 'user':
            st.markdown(f"""<div style="background: rgba(88,166,255,0.08); border: 1px solid rgba(88,166,255,0.2);
                border-radius: 12px; padding: 14px 18px; margin: 8px 0; margin-left: 60px;">
                <span style="color: #58a6ff; font-weight: 600; font-family: 'Outfit'; font-size: 0.8rem;">SIZ</span><br>
                <span style="color: #e6edf3; font-family: 'Outfit';">{msg['content']}</span>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div style="background: rgba(0,230,118,0.05); border: 1px solid rgba(0,230,118,0.15);
                border-radius: 12px; padding: 14px 18px; margin: 8px 0; margin-right: 60px;">
                <span style="color: #00e676; font-weight: 600; font-family: 'Outfit'; font-size: 0.8rem;">🤖 DOSAB AI</span><br>
                <span style="color: #e6edf3; font-family: 'Outfit';">{msg['content']}</span>
            </div>""", unsafe_allow_html=True)

    # Soru girisi
    soru = st.chat_input("Sorunuzu yazin... (ornek: CBAM vergisi nasil hesaplaniyor?)")

    if soru:
        st.session_state.ai_messages.append({"role": "user", "content": soru})

        # OpenAI API ile cevap
        try:
            import openai
            # .env dosyasindan oku
            api_key = os.environ.get("OPENAI_API_KEY", "")
            if not api_key:
                try:
                    api_key = st.secrets.get("OPENAI_API_KEY", "")
                except:
                    api_key = ""
            if not api_key:
                # .env dosyasini manuel oku (python-dotenv gerektirmez)
                env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
                if os.path.exists(env_path):
                    with open(env_path, 'r') as ef:
                        for line in ef:
                            if line.strip().startswith('OPENAI_API_KEY='):
                                api_key = line.strip().split('=', 1)[1].strip()
                                break

            if api_key:
                client = openai.OpenAI(api_key=api_key)
                messages = [{"role": "system", "content": SISTEM_BILGISI}]
                # Son 10 mesaji gonder (context window)
                for m in st.session_state.ai_messages[-10:]:
                    messages.append({"role": m['role'], "content": m['content']})

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages,
                    max_tokens=1000,
                    temperature=0.7
                )
                cevap = response.choices[0].message.content
            else:
                # API key yoksa yerlesik cevap sistemi
                cevap = yerlesik_cevap_uret(soru)

        except ImportError:
            cevap = yerlesik_cevap_uret(soru)
        except Exception as e:
            cevap = yerlesik_cevap_uret(soru)

        st.session_state.ai_messages.append({"role": "assistant", "content": cevap})
        st.rerun()

    # Ornek sorular
    if not st.session_state.ai_messages:
        st.markdown("<p class='section-header'>Ornek Sorular</p>", unsafe_allow_html=True)
        ornek_cols = st.columns(2)
        ornekler = [
            "CBAM vergisi bir boyahane icin ne kadar tutar?",
            "Su ayak izimi nasil azaltabilirim?",
            "Hangi esanjor tipini secmeliyim?",
            "Scope 1, 2, 3 emisyon farki nedir?",
            "DPP icin ne zaman hazir olmam gerek?",
            "Reaktif boyama icin optimum banyo orani nedir?",
        ]
        for i, ornek in enumerate(ornekler):
            col = ornek_cols[i % 2]
            col.markdown(f"""<div class="eng-card" style="cursor: pointer; padding: 12px 16px;">
                <span style="color: #58a6ff; font-size: 0.9rem;">💬 {ornek}</span>
            </div>""", unsafe_allow_html=True)


# ==============================================================================
# --- MODUL 1: STRATEJIK KARAR DESTEK ---
# ==============================================================================
elif menu == "Stratejik Karar Destek":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>♻️ Stratejik Karar Destek</h1>", unsafe_allow_html=True)

    # Alerts
    if auto_alerts:
        with st.expander("🔔 Aktif Uyarilar", expanded=True):
            render_alerts(auto_alerts)

    # Hesaplamalar
    gelir = atik_miktari * k['gelir_tl_ton']
    bertaraf = atik_miktari * k['bertaraf_tl_ton']
    toplam = gelir + bertaraf
    co2_ofset = atik_miktari * k['co2_ton_atik']
    su_kazanc = atik_miktari * k['su_m3_ton']
    enerji_tasarruf = atik_miktari * k['enerji_kwh_ton'] * ENERJI_FIYAT['elektrik_tl_kwh'] * 0.12

    # KPI'lar
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Aylik Gelir", f"₺{gelir:,.0f}", delta=f"+{gelir*0.05:,.0f} trend")
    c2.metric("Bertaraf Tasarrufu", f"₺{bertaraf:,.0f}")
    c3.metric("Toplam Ekonomik Fayda", f"₺{toplam:,.0f}")
    c4.metric("CO2 Tasarrufu", f"{co2_ofset:.1f} Ton")
    c5.metric("Su Kazanici", f"{su_kazanc:,.0f} m³")

    st.markdown("---")

    tab_str1, tab_str2, tab_str3, tab_str4, tab_str5 = st.tabs([
        "DOSAB Simbiyoz Agi", "Finansal Simulasyon", "Lojistik Analiz",
        "Sektor Benchmark", "12 Aylik Projeksiyon"
    ])

    # ---- TAB 1: DOSAB SIMBIYOZ AGI ----
    with tab_str1:
        st.markdown("""<div class="eng-card">
            <h3>🏭 DOSAB Endustriyel Simbiyoz Agi</h3>
            <p>Organize Sanayi Bolgesi icerisindeki fabrikalarin atik-hammadde eslesmelerini gorsellestirin.
            Bir fabrikanin atigi, diger fabrikanin hammaddesi olabilir.</p>
        </div>""", unsafe_allow_html=True)

        # Fabrika secimi
        secili_dosab = st.selectbox("Fabrika Sec:", list(DOSAB_FABRIKALAR.keys()), key="dosab_fab")
        fab_info = DOSAB_FABRIKALAR[secili_dosab]

        # Fabrika karti
        fb1, fb2, fb3 = st.columns(3)
        fb1.metric("Uretim", f"{fab_info['uretim_ton_ay']} ton/ay")
        fb2.metric("Calisan", f"{fab_info['calisan']}")
        fb3.metric("Ihracat", f"%{fab_info['ihracat_pct']}")

        # Simbiyoz eslesmeleri
        kaynak_eslesmeler = [s for s in SIMBIYOZ_ESLESME if s['kaynak'] == secili_dosab]
        hedef_eslesmeler = [s for s in SIMBIYOZ_ESLESME if s['hedef'] == secili_dosab]

        st.markdown("<p class='section-header'>Giden Akimlar (Bu Fabrikanin Atiklari)</p>", unsafe_allow_html=True)
        if kaynak_eslesmeler:
            giden_df = pd.DataFrame(kaynak_eslesmeler)
            giden_df['Aylik Deger (TL)'] = giden_df['miktar_ton_ay'] * giden_df['deger_tl_ton']
            giden_df['Yillik CO2 (ton)'] = giden_df['miktar_ton_ay'] * giden_df['co2_tasarruf_ton'] * 12
            st.dataframe(giden_df[['hedef', 'atik_turu', 'miktar_ton_ay', 'deger_tl_ton', 'Aylik Deger (TL)', 'mesafe_km', 'Yillik CO2 (ton)']].rename(
                columns={'hedef': 'Hedef Fabrika', 'atik_turu': 'Atik Turu', 'miktar_ton_ay': 'Ton/Ay', 'deger_tl_ton': 'TL/Ton', 'mesafe_km': 'Mesafe (km)'}
            ), use_container_width=True, hide_index=True)
        else:
            st.caption("Bu fabrika icin giden simbiyoz akimi tanimli degil.")

        st.markdown("<p class='section-header'>Gelen Akimlar (Bu Fabrikanin Ald iklari)</p>", unsafe_allow_html=True)
        if hedef_eslesmeler:
            gelen_df = pd.DataFrame(hedef_eslesmeler)
            gelen_df['Aylik Deger (TL)'] = gelen_df['miktar_ton_ay'] * gelen_df['deger_tl_ton']
            st.dataframe(gelen_df[['kaynak', 'atik_turu', 'miktar_ton_ay', 'deger_tl_ton', 'Aylik Deger (TL)', 'mesafe_km']].rename(
                columns={'kaynak': 'Kaynak Fabrika', 'atik_turu': 'Malzeme', 'miktar_ton_ay': 'Ton/Ay', 'deger_tl_ton': 'TL/Ton', 'mesafe_km': 'Mesafe (km)'}
            ), use_container_width=True, hide_index=True)
        else:
            st.caption("Bu fabrika icin gelen simbiyoz akimi tanimli degil.")

        # Simbiyoz agi gorsellestirme - Sankey diagram
        st.markdown("<p class='section-header'>DOSAB Simbiyoz Agi (Sankey)</p>", unsafe_allow_html=True)
        all_nodes = list(set([s['kaynak'] for s in SIMBIYOZ_ESLESME] + [s['hedef'] for s in SIMBIYOZ_ESLESME]))
        node_colors = ['#00e676' if secili_dosab in n else '#58a6ff' for n in all_nodes]
        fig_sankey = go.Figure(go.Sankey(
            node=dict(pad=15, thickness=20, label=[n[:20] for n in all_nodes],
                      color=node_colors, line=dict(color='#21262d', width=0.5)),
            link=dict(
                source=[all_nodes.index(s['kaynak']) for s in SIMBIYOZ_ESLESME],
                target=[all_nodes.index(s['hedef']) for s in SIMBIYOZ_ESLESME],
                value=[s['miktar_ton_ay'] for s in SIMBIYOZ_ESLESME],
                label=[s['atik_turu'] for s in SIMBIYOZ_ESLESME],
                color=['rgba(0,230,118,0.3)' if s['kaynak'] == secili_dosab or s['hedef'] == secili_dosab else 'rgba(88,166,255,0.15)' for s in SIMBIYOZ_ESLESME]
            )
        ))
        fig_sankey.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit', size=11), height=450)
        st.plotly_chart(fig_sankey, use_container_width=True)

        # Radar - fabrika performansi
        st.markdown("<p class='section-header'>Fabrika Surdurulebilirlik Profili</p>", unsafe_allow_html=True)
        # Dinamik skor hesapla
        sert_skor = min(95, len(fab_info['sertifikalar']) * 25)
        enerji_skor = min(95, max(20, 100 - fab_info['enerji_profili']['elektrik_kwh_ay'] / fab_info['uretim_ton_ay'] * 0.08)) if fab_info['uretim_ton_ay'] > 0 else 50
        su_skor = min(95, max(20, 100 - fab_info['enerji_profili']['su_m3_ay'] / max(1, fab_info['uretim_ton_ay']) * 0.3)) if fab_info['uretim_ton_ay'] > 0 else 50
        atik_toplam = sum(fab_info['atik_profili'].values())
        atik_skor = min(95, max(20, 100 - atik_toplam * 0.8))
        simbiyoz_skor = min(95, len(kaynak_eslesmeler) * 20 + len(hedef_eslesmeler) * 15)
        makine_skor = min(95, max(20, 100 - fab_info['makine_yasi_ort'] * 4))

        fig_radar = go.Figure(data=go.Scatterpolar(
            r=[sert_skor, enerji_skor, su_skor, atik_skor, simbiyoz_skor, makine_skor],
            theta=['Sertifika', 'Enerji Verim.', 'Su Verim.', 'Atik Yonetimi', 'Simbiyoz Agi', 'Makine Modernlik'],
            fill='toself', line_color='#00e676', fillcolor='rgba(0,230,118,0.15)'
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100], gridcolor='#21262d'),
                       angularaxis=dict(gridcolor='#21262d'), bgcolor='#0d1117'),
            paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'), height=380, margin=dict(t=30, b=30)
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # ---- TAB 2: FINANSAL SIMULASYON ----
    with tab_str2:
        st.markdown("""<div class="eng-card">
            <h3>💰 Simbiyoz Finansal Simulasyon</h3>
            <p>Simbiyoz agina katilmanin yillik finansal etkisini hesaplayin. Gelir, maliyet tasarrufu,
            lojistik gider ve karbon kredi potansiyelini icerir.</p>
        </div>""", unsafe_allow_html=True)

        # Tum eslesmelerden finansal hesap
        toplam_simbiyoz_gelir = 0
        toplam_simbiyoz_maliyet = 0
        toplam_co2_kazanc = 0
        toplam_lojistik = 0
        fin_detay = []

        for s in kaynak_eslesmeler + hedef_eslesmeler:
            aylik_deger = s['miktar_ton_ay'] * s['deger_tl_ton']
            yillik_deger = aylik_deger * 12
            mesafe_maliyet = s['mesafe_km'] * LOJISTIK['yakit_tl_km'] * (s['miktar_ton_ay'] / max(1, LOJISTIK['min_yukleme_ton'])) * 4  # 4 sefer/ay
            yillik_lojistik = mesafe_maliyet * 12
            yillik_co2 = s['miktar_ton_ay'] * s['co2_tasarruf_ton'] * 12

            if aylik_deger < 0:
                toplam_simbiyoz_gelir += abs(yillik_deger)
            else:
                toplam_simbiyoz_maliyet += yillik_deger
            toplam_lojistik += yillik_lojistik
            toplam_co2_kazanc += yillik_co2

            is_kaynak = s['kaynak'] == secili_dosab
            fin_detay.append({
                "Yon": "Giden" if is_kaynak else "Gelen",
                "Partner": s['hedef'] if is_kaynak else s['kaynak'],
                "Malzeme": s['atik_turu'],
                "Yillik Deger (TL)": yillik_deger,
                "Lojistik (TL/yil)": round(yillik_lojistik),
                "CO2 (ton/yil)": round(yillik_co2, 1)
            })

        if fin_detay:
            st.dataframe(pd.DataFrame(fin_detay), use_container_width=True, hide_index=True)

        # Karbon kredi geliri
        karbon_kredi_gelir = toplam_co2_kazanc * 18 * ENERJI_FIYAT['eur_tl']  # 18 EUR/ton

        net_fayda = toplam_simbiyoz_gelir - toplam_simbiyoz_maliyet - toplam_lojistik + karbon_kredi_gelir

        st.markdown("<p class='section-header'>Yillik Finansal Ozet</p>", unsafe_allow_html=True)
        fn1, fn2, fn3, fn4, fn5 = st.columns(5)
        fn1.metric("Simbiyoz Geliri", f"₺{toplam_simbiyoz_gelir:,.0f}")
        fn2.metric("Simbiyoz Maliyeti", f"₺{toplam_simbiyoz_maliyet:,.0f}")
        fn3.metric("Lojistik Gideri", f"₺{toplam_lojistik:,.0f}")
        fn4.metric("Karbon Kredi", f"₺{karbon_kredi_gelir:,.0f}")
        fn5.metric("NET FAYDA", f"₺{net_fayda:,.0f}", delta="Kar" if net_fayda > 0 else "Zarar")

        # Pasta grafik
        fig_fin = go.Figure(go.Pie(
            values=[toplam_simbiyoz_gelir, toplam_simbiyoz_maliyet, toplam_lojistik, karbon_kredi_gelir],
            labels=['Simbiyoz Geliri', 'Simbiyoz Maliyeti', 'Lojistik', 'Karbon Kredi'],
            hole=0.55, marker=dict(colors=['#00e676', '#f85149', '#d29922', '#58a6ff']),
            textinfo='label+percent'
        ))
        fig_fin.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'), height=350,
                              annotations=[dict(text=f'₺{net_fayda:,.0f}', x=0.5, y=0.5,
                                               font=dict(size=16, color='#00e676' if net_fayda > 0 else '#f85149', family='JetBrains Mono'), showarrow=False)])
        st.plotly_chart(fig_fin, use_container_width=True)

    # ---- TAB 3: LOJISTIK ANALIZ ----
    with tab_str3:
        st.markdown("""<div class="eng-card">
            <h3>🚛 Lojistik Maliyet Analizi</h3>
            <p>Fabrikalar arasi mesafe, tasima maliyeti ve optimum rota hesaplama. DOSAB OSB ici mesafeler baz alinmistir.</p>
        </div>""", unsafe_allow_html=True)

        # Mesafe matrisi
        st.markdown("<p class='section-header'>Fabrikalar Arasi Mesafe ve Maliyet Matrisi</p>", unsafe_allow_html=True)
        fab_isimleri = list(DOSAB_FABRIKALAR.keys())
        mesafe_data = []
        for s in SIMBIYOZ_ESLESME:
            sefer_ay = max(1, s['miktar_ton_ay'] / LOJISTIK['min_yukleme_ton'])
            yakit = s['mesafe_km'] * LOJISTIK['yakit_tl_km'] * sefer_ay
            iscilik_saat = (s['mesafe_km'] / LOJISTIK['ortalama_hiz_kmh'] + LOJISTIK['yukleme_sure_dk'] / 60) * sefer_ay
            iscilik_tl = iscilik_saat * LOJISTIK['iscilik_tl_saat']
            forklift = LOJISTIK['forklift_tl_saat'] * (LOJISTIK['yukleme_sure_dk'] / 60) * sefer_ay
            toplam_loj = yakit + iscilik_tl + forklift
            maliyet_ton = toplam_loj / max(1, s['miktar_ton_ay'])

            mesafe_data.append({
                "Kaynak": s['kaynak'][:20], "Hedef": s['hedef'][:20],
                "Malzeme": s['atik_turu'], "Mesafe (km)": s['mesafe_km'],
                "Ton/Ay": s['miktar_ton_ay'], "Sefer/Ay": round(sefer_ay, 1),
                "Yakit (TL)": round(yakit), "Iscilik (TL)": round(iscilik_tl),
                "Forklift (TL)": round(forklift), "Toplam (TL/ay)": round(toplam_loj),
                "TL/Ton": round(maliyet_ton, 1)
            })

        loj_df = pd.DataFrame(mesafe_data)
        st.dataframe(loj_df, use_container_width=True, hide_index=True)

        # Mesafe vs maliyet scatter
        fig_loj = go.Figure()
        fig_loj.add_trace(go.Scatter(
            x=loj_df['Mesafe (km)'], y=loj_df['Toplam (TL/ay)'],
            mode='markers+text', text=loj_df['Malzeme'],
            textposition='top center', textfont=dict(size=9, color='#8b949e'),
            marker=dict(size=loj_df['Ton/Ay'] * 2 + 8, color='#58a6ff', opacity=0.7,
                        line=dict(width=1, color='#00e676'))
        ))
        fig_loj.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                              font=dict(color='#8b949e', family='Outfit'), height=400,
                              xaxis=dict(title='Mesafe (km)', gridcolor='#21262d'),
                              yaxis=dict(title='Aylik Lojistik Maliyet (TL)', gridcolor='#21262d'))
        st.plotly_chart(fig_loj, use_container_width=True)

    # ---- TAB 4: SEKTOR BENCHMARK ----
    with tab_str4:
        st.markdown("""<div class="eng-card">
            <h3>📊 Sektor Bazli Benchmark Karsilastirma</h3>
            <p>Secili fabrikanin performansini sektor ortalamasi ve BAT (En Iyi Kullanilabilir Teknik) degerleriyle karsilastirin.</p>
        </div>""", unsafe_allow_html=True)

        if fab_info['uretim_ton_ay'] > 0:
            fab_su_kg = fab_info['enerji_profili']['su_m3_ay'] * 1000 / (fab_info['uretim_ton_ay'] * 1000)
            fab_enerji_kg = fab_info['enerji_profili']['elektrik_kwh_ay'] / (fab_info['uretim_ton_ay'] * 1000)
            fab_atik_kg_ton = sum(fab_info['atik_profili'].values()) * 1000 / fab_info['uretim_ton_ay']
        else:
            fab_su_kg = 0
            fab_enerji_kg = 0
            fab_atik_kg_ton = 0

        bench_data = []
        for metric_key, metric_val in BAT_REFERANS.items():
            if metric_key == "su_tuketimi":
                fab_deger = fab_su_kg
            elif metric_key == "enerji_yogunluk":
                fab_deger = fab_enerji_kg
            elif metric_key == "atik_yogunluk":
                fab_deger = fab_atik_kg_ton
            else:
                fab_deger = metric_val['turkiye_ort'] * 0.85  # Tahmini

            bat_ort = (metric_val['bat_alt'] + metric_val['bat_ust']) / 2

            # Daha dusuk daha iyi mi, daha yuksek mi?
            if metric_key in ['boya_fiksaj_orani', 'rft_orani']:
                durum = "Iyi" if fab_deger >= bat_ort else ("Orta" if fab_deger >= metric_val['turkiye_ort'] * 0.7 else "Zayif")
            else:
                durum = "Iyi" if fab_deger <= bat_ort else ("Orta" if fab_deger <= metric_val['turkiye_ort'] else "Zayif")

            bench_data.append({
                "Metrik": metric_key.replace('_', ' ').title(),
                "Birim": metric_val['birim'],
                "Fabrika": round(fab_deger, 1),
                "BAT Aralik": f"{metric_val['bat_alt']} - {metric_val['bat_ust']}",
                "TR Ortalama": metric_val['turkiye_ort'],
                "En Iyi": metric_val['en_iyi'],
                "Durum": durum
            })

        bench_df = pd.DataFrame(bench_data)
        st.dataframe(bench_df, use_container_width=True, hide_index=True)

        # Gorsel karsilastirma (bullet chart benzeri)
        st.markdown("<p class='section-header'>Gorsel Karsilastirma</p>", unsafe_allow_html=True)
        fig_bench = go.Figure()
        for i, row in bench_df.iterrows():
            bat_vals = row['BAT Aralik'].split(' - ')
            bat_low = float(bat_vals[0])
            bat_high = float(bat_vals[1])
            renk = '#00e676' if row['Durum'] == 'Iyi' else ('#d29922' if row['Durum'] == 'Orta' else '#f85149')
            fig_bench.add_trace(go.Bar(name=row['Metrik'], x=[row['Fabrika']], y=[row['Metrik']],
                                        orientation='h', marker_color=renk, showlegend=False,
                                        text=f"{row['Fabrika']} {row['Birim']}", textposition='outside'))

        fig_bench.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                font=dict(color='#8b949e', family='Outfit'), height=450,
                                xaxis=dict(gridcolor='#21262d'), yaxis=dict(gridcolor='#21262d'),
                                barmode='group')
        st.plotly_chart(fig_bench, use_container_width=True)

    # ---- TAB 5: 12 AYLIK PROJEKSIYON ----
    with tab_str5:
        st.markdown("<p class='section-header'>12 Aylik Kumulatif Projeksiyon</p>", unsafe_allow_html=True)
        aylar = list(range(1, 13))
        buyume = [1 + 0.02 * i for i in aylar]
        proj_gelir = [toplam * b for b in buyume]
        proj_kum = np.cumsum(proj_gelir)
        proj_co2 = np.cumsum([co2_ofset * b for b in buyume])

        fig_proj = make_subplots(specs=[[{"secondary_y": True}]])
        fig_proj.add_trace(go.Bar(x=aylar, y=proj_gelir, name='Aylik Gelir (TL)',
                                  marker_color='#00e676', opacity=0.7), secondary_y=False)
        fig_proj.add_trace(go.Scatter(x=aylar, y=proj_kum.tolist(), name='Kumulatif (TL)',
                                      line=dict(color='#58a6ff', width=3)), secondary_y=False)
        fig_proj.add_trace(go.Scatter(x=aylar, y=proj_co2.tolist(), name='CO2 Kumulatif (Ton)',
                                      line=dict(color='#d29922', width=2, dash='dot')), secondary_y=True)
        fig_proj.update_layout(
            paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
            font=dict(color='#8b949e', family='Outfit'), height=450,
            legend=dict(orientation='h', y=-0.15),
            xaxis=dict(title='Ay', gridcolor='#21262d'),
            yaxis=dict(title='TL', gridcolor='#21262d'),
            yaxis2=dict(title='Ton CO2', gridcolor='#21262d')
        )
        st.plotly_chart(fig_proj, use_container_width=True)


# ==============================================================================
# --- MODUL 2: YESIL UYUM & RSL ---
# ==============================================================================
elif menu == "Yesil Uyum & RSL (LCA)":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🌿 Yesil Uyumluluk & LCA</h1>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Recete Denetcisi", "LCA Etki Matrisi", "ZDHC / REACH Uyum"])

    with tab1:
        secilenler = st.multiselect("Recete Bilesenlerini Secin:", master_df['Bilesen'].tolist(),
                                     default=['Pamuk (Konvansiyonel)', 'Reaktif Mavi'])
        analiz_df = master_df[master_df['Bilesen'].isin(secilenler)]

        # Kimyasal uyari tetikle
        kim_alerts = check_alerts(secilen_firma, sektor, atik_miktari, master_df, secilenler)
        if kim_alerts:
            render_alerts([a for a in kim_alerts if 'Kimyasal' in a.get('baslik', '')])

        # Renk kodlu tablo
        def color_durum(val):
            if val == 'Yasakli':
                return 'background-color: rgba(248,81,73,0.2); color: #f85149; font-weight: bold'
            elif val == 'Riskli':
                return 'background-color: rgba(210,153,34,0.2); color: #d29922; font-weight: bold'
            return 'background-color: rgba(0,230,118,0.1); color: #00e676'

        if len(analiz_df) > 0:
            display_cols = ['Bilesen', 'Kategori', 'Durum', 'Risk_Skoru', 'ZDHC_Limit_ppm', 'REACH_Limit_ppm', 'Alternatif', 'Aciklama']
            styled = analiz_df[display_cols].style.applymap(color_durum, subset=['Durum'])
            st.dataframe(styled, use_container_width=True, hide_index=True)

            # Risk skoru gauge
            avg_risk = analiz_df['Risk_Skoru'].mean()
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=avg_risk,
                title={'text': "Recete Risk Skoru", 'font': {'color': '#e6edf3', 'family': 'Outfit'}},
                delta={'reference': 25, 'increasing': {'color': '#f85149'}, 'decreasing': {'color': '#00e676'}},
                gauge={
                    'axis': {'range': [0, 100], 'tickcolor': '#8b949e'},
                    'bar': {'color': '#00e676' if avg_risk < 30 else '#d29922' if avg_risk < 60 else '#f85149'},
                    'steps': [
                        {'range': [0, 30], 'color': 'rgba(0,230,118,0.15)'},
                        {'range': [30, 60], 'color': 'rgba(210,153,34,0.15)'},
                        {'range': [60, 100], 'color': 'rgba(248,81,73,0.15)'}
                    ],
                    'threshold': {'line': {'color': '#f85149', 'width': 3}, 'thickness': 0.8, 'value': 60}
                }
            ))
            fig_gauge.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e'), height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)

        # AI Oneriler
        st.markdown("<p class='section-header'>AI Surdurulebilirlik Danismani</p>", unsafe_allow_html=True)
        
        ai_oneri_var = False
        if 'Pamuk (Konvansiyonel)' in secilenler:
            ai_oneri_var = True
            st.markdown("""<div class="alert-box-warn">
                <strong style="color: #d29922;">💡 Surdurulebilirlik Onerisi</strong><br>
                Konvansiyonel Pamuk yerine <b>GOTS Sertifikali Organik Pamuk</b> veya <b>Rejeneratif Pamuk</b> tercih ederek
                tarimsal su tuketimini %30, pestisit kullanimini %91 azaltabilirsiniz. Karbon ayak izi: 2.1 → 1.1 kg CO2/kg.
            </div>""", unsafe_allow_html=True)
        if 'Polyester' in secilenler and 'Geri Donusturulmus Polyester' not in secilenler:
            ai_oneri_var = True
            st.markdown("""<div class="alert-box-info">
                <strong style="color: #58a6ff;">♻️ Dongusellik Firsati</strong><br>
                Ham polyester yerine <b>rPET elyaf</b> kullanarak karbon ayak izinizi kg basina 6.3 kg CO2 dusurmeniz mumkun.
                Ayrica CBAM vergi yukunu %15-20 azaltir.
            </div>""", unsafe_allow_html=True)
        if 'Naylon 6.6' in secilenler:
            ai_oneri_var = True
            st.markdown("""<div class="alert-box-info">
                <strong style="color: #58a6ff;">🔄 Alternatif Elyaf</strong><br>
                Naylon 6.6 yerine <b>Bio-bazli Naylon (PA 6.10)</b> veya <b>geri donusturulmus naylon</b> kullanarak
                karbon ayak izini %40 azaltabilirsiniz. Econyl gibi markalar deniz atiklarindan uretim yapmaktadir.
            </div>""", unsafe_allow_html=True)
        if 'Kukurt Boyasi' in secilenler or 'Direkt Boya' in secilenler:
            ai_oneri_var = True
            st.markdown("""<div class="alert-box-warn">
                <strong style="color: #d29922;">🎨 Boya Gecis Onerisi</strong><br>
                Kukurt ve direkt boyalar dusuk hasliklari ve yuksek kimyasal yuku nedeniyle risklidir.
                <b>Reaktif boyalar</b>a gecis yaparak hem hasligi artirin hem ZDHC uyumunu saglayin.
            </div>""", unsafe_allow_html=True)
        
        yasakli = analiz_df[analiz_df['Durum'] == 'Yasakli']
        if len(yasakli) > 0:
            ai_oneri_var = True
            alternatifler = yasakli[yasakli['Alternatif'] != '-'][['Bilesen', 'Alternatif']].to_dict('records')
            alt_text = "<br>".join([f"• <b>{a['Bilesen']}</b> → {a['Alternatif']}" for a in alternatifler])
            st.markdown(f"""<div class="alert-box">
                <strong style="color: #f85149;">🚨 Yasakli Kimyasal - Alternatif Onerileri</strong><br>
                {alt_text if alt_text else 'Alternatif bilgisi icin ZDHC Gateway veritabanini kontrol edin.'}
            </div>""", unsafe_allow_html=True)

        riskli = analiz_df[analiz_df['Durum'] == 'Riskli']
        if len(riskli) > 0 and len(yasakli) == 0:
            ai_oneri_var = True
            st.markdown(f"""<div class="alert-box-warn">
                <strong style="color: #d29922;">⚠️ Riskli Bilesen Uyarisi</strong><br>
                Recetenizde {len(riskli)} adet riskli bilesen mevcut: <b>{', '.join(riskli['Bilesen'].tolist())}</b>.
                Bu bilesenler su an yasakli olmasa da gelecek ZDHC/REACH guncellemelerinde kisitlanabilir.
                Alternatif arastirmasi baslatmaniz onerilir.
            </div>""", unsafe_allow_html=True)
        
        # Genel analiz ozeti - her zaman goster
        if len(analiz_df) > 0:
            toplam_karbon = analiz_df['Karbon_Ayak_Izi'].sum()
            toplam_su = analiz_df['Su_Tuketimi_L_KG'].sum()
            ort_risk = analiz_df['Risk_Skoru'].mean()
            st.markdown(f"""<div class="eng-card">
                <h3>📊 Recete Ozet Analizi</h3>
                <p><b>{len(secilenler)}</b> bilesen secildi | 
                Toplam Karbon Yuku: <b>{toplam_karbon:.1f}</b> kg CO2/kg | 
                Toplam Su Yuku: <b>{toplam_su:,.0f}</b> L/kg | 
                Ortalama Risk: <b>{ort_risk:.0f}</b>/100</p>
                <p>{'✅ Recete genel olarak uyumlu gorunuyor.' if ort_risk < 25 else '⚠️ Recete risk seviyesi orta-yuksek. Optimizasyon onerilir.' if ort_risk < 50 else '🚨 Recete yuksek risk tasiyor. Acil revizyon gerekli.'}</p>
            </div>""", unsafe_allow_html=True)
        elif not ai_oneri_var:
            st.info("Bilesen secimi yaparak AI tabanli surdurulebilirlik onerilerini goruntuleyebilirsiniz.")

    with tab2:
        st.markdown("<p class='section-header'>Yasam Dongusu Etki Matrisi</p>", unsafe_allow_html=True)

        fig_lca = px.scatter(master_df, x='Karbon_Ayak_Izi', y='Yok_Olma_Yil',
                             size='Su_Tuketimi_L_KG', color='Durum',
                             color_discrete_map={'Uygun': '#00e676', 'Riskli': '#d29922', 'Yasakli': '#f85149'},
                             hover_name='Bilesen', text='Bilesen',
                             labels={'Karbon_Ayak_Izi': 'Karbon Salimi (kg CO2/kg)', 'Yok_Olma_Yil': 'Dogada Yok Olma (Yil)'},
                             height=650)
        fig_lca.update_traces(textposition='top center', textfont_size=8)
        fig_lca.update_layout(
            paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
            font=dict(color='#8b949e', family='Outfit'),
            xaxis=dict(gridcolor='#21262d', type='log'),
            yaxis=dict(gridcolor='#21262d', type='log'),
            legend=dict(orientation='h', y=-0.1)
        )
        st.plotly_chart(fig_lca, use_container_width=True)

    with tab3:
        st.markdown("<p class='section-header'>ZDHC / REACH Uyum Tablosu</p>", unsafe_allow_html=True)
        yasakli_df = master_df[master_df['Durum'].isin(['Yasakli', 'Riskli'])].sort_values('Risk_Skoru', ascending=False)
        st.dataframe(yasakli_df[['Bilesen', 'Kategori', 'Durum', 'Risk_Skoru', 'ZDHC_Limit_ppm', 'REACH_Limit_ppm', 'Alternatif']],
                     use_container_width=True, hide_index=True)

        # Uyum skoru
        total = len(master_df)
        uygun = len(master_df[master_df['Durum'] == 'Uygun'])
        uyum_oran = uygun / total * 100

        fig_donut = go.Figure(go.Pie(
            values=[uygun, len(master_df[master_df['Durum'] == 'Riskli']), len(master_df[master_df['Durum'] == 'Yasakli'])],
            labels=['Uygun', 'Riskli', 'Yasakli'],
            hole=0.65,
            marker=dict(colors=['#00e676', '#d29922', '#f85149']),
            textinfo='label+percent'
        ))
        fig_donut.update_layout(
            paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'),
            height=350,
            annotations=[dict(text=f'{uyum_oran:.0f}%<br>Uyum', x=0.5, y=0.5,
                            font=dict(size=20, color='#00e676', family='Outfit'), showarrow=False)]
        )
        st.plotly_chart(fig_donut, use_container_width=True)


# ==============================================================================
# --- MODUL 3: ENERJI & VERIMLILIK ---
# ==============================================================================
elif menu == "Enerji & Verimlilik":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>⚡ Enerji & Verimlilik Analizi</h1>", unsafe_allow_html=True)

    tab_e1, tab_e2, tab_e3 = st.tabs(["Makine Analizi", "Fabrika Genel Gorunum", "Yatirim ROI"])

    with tab_e1:
        c1, c2 = st.columns([1, 1.3])
        with c1:
            st.markdown("<p class='section-header'>Makine Parametreleri</p>", unsafe_allow_html=True)
            makine_adi = st.selectbox("Makine Unitesi:", list(MAKINE_PARKURU.keys()))
            makine_sayisi = st.number_input("Adet:", min_value=1, value=2)
            calisma_saati = st.slider("Gunluk Calisma (Saat):", 1, 24, 16)
            kapasite_oran = st.slider("Kapasite Kullanim Orani (%):", 30, 100, 75)

            m = MAKINE_PARKURU[makine_adi]
            kap_fak = kapasite_oran / 100

            t_elektrik = m['el_kw'] * makine_sayisi * calisma_saati * kap_fak
            t_isi = m['isi_kcal_h'] * makine_sayisi * calisma_saati * kap_fak
            t_su = m['su_l_h'] * makine_sayisi * calisma_saati * kap_fak

            # Maliyet hesaplama
            maliyet_el = t_elektrik * ENERJI_FIYAT['elektrik_tl_kwh']
            maliyet_gaz = t_isi * ENERJI_FIYAT['isi_kcal_to_m3_gaz'] * ENERJI_FIYAT['dogalgaz_tl_m3']
            maliyet_su = (t_su / 1000) * ENERJI_FIYAT['su_tl_m3']
            toplam_gunluk = maliyet_el + maliyet_gaz + maliyet_su

            st.markdown("---")
            mc1, mc2, mc3 = st.columns(3)
            mc1.metric("Elektrik", f"{t_elektrik:,.0f} kWh", f"₺{maliyet_el:,.0f}")
            mc2.metric("Isil Enerji", f"{t_isi:,.0f} kcal", f"₺{maliyet_gaz:,.0f}")
            mc3.metric("Su", f"{t_su:,.0f} L", f"₺{maliyet_su:,.0f}")
            st.metric("Gunluk Toplam Maliyet", f"₺{toplam_gunluk:,.0f}", delta=f"Aylik: ₺{toplam_gunluk*26:,.0f}")

        with c2:
            st.markdown("<p class='section-header'>Muhendislik Cozum Onerisi</p>", unsafe_allow_html=True)

            # Tasarruf hesaplama
            tasarruf_el = maliyet_el * m['tasarruf_oran']
            tasarruf_gaz = maliyet_gaz * m['tasarruf_oran'] * 1.1  # Isi geri kazanim daha etkili
            tasarruf_su = maliyet_su * m['tasarruf_oran'] * 0.8
            toplam_tasarruf_gun = tasarruf_el + tasarruf_gaz + tasarruf_su
            toplam_tasarruf_ay = toplam_tasarruf_gun * 26

            st.markdown(f"""<div class="eng-card">
                <h3>🛠️ {makine_adi}</h3>
                <p>{m['cozum']}</p>
                <p><b>Mevcut Verimlilik:</b> %{m['verimlilik_mevcut']*100:.0f} → <b>Hedef:</b> %{m['verimlilik_hedef']*100:.0f}</p>
                <p><b>Tahmini Yatirim:</b> EUR {m['yatirim_eur']:,} (~₺{m['yatirim_eur'] * ENERJI_FIYAT['eur_tl']:,.0f})</p>
            </div>""", unsafe_allow_html=True)

            st.metric("Aylik Tasarruf Potansiyeli", f"₺{toplam_tasarruf_ay:,.0f}")
            amortisman = (m['yatirim_eur'] * ENERJI_FIYAT['eur_tl']) / (toplam_tasarruf_ay * 12) if toplam_tasarruf_ay > 0 else 99
            st.metric("Amortisman Suresi", f"{amortisman:.1f} Yil")

            # Verimlilik gostergesi
            fig_eff = go.Figure(go.Indicator(
                mode="gauge+number",
                value=m['verimlilik_mevcut'] * 100,
                title={'text': 'Mevcut Verimlilik', 'font': {'color': '#e6edf3', 'family': 'Outfit', 'size': 14}},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': '#00e676'},
                    'steps': [
                        {'range': [0, 50], 'color': 'rgba(248,81,73,0.2)'},
                        {'range': [50, 75], 'color': 'rgba(210,153,34,0.2)'},
                        {'range': [75, 100], 'color': 'rgba(0,230,118,0.2)'}
                    ],
                    'threshold': {'line': {'color': '#58a6ff', 'width': 3}, 'thickness': 0.8, 'value': m['verimlilik_hedef']*100}
                }
            ))
            fig_eff.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e'), height=250)
            st.plotly_chart(fig_eff, use_container_width=True)

            # Session'a kaydet (PDF icin)
            st.session_state['makine_analiz'] = {
                'makine': makine_adi, 'adet': makine_sayisi, 'saat': calisma_saati,
                'elektrik': t_elektrik, 'isi': t_isi, 'su': t_su,
                'tasarruf': toplam_tasarruf_ay, 'cozum': m['cozum']
            }

    with tab_e2:
        st.markdown("<p class='section-header'>Fabrika Enerji Yuku Dagilimi</p>", unsafe_allow_html=True)

        # Tum makinelerin enerji karsilastirmasi
        makine_isimleri = list(MAKINE_PARKURU.keys())
        el_values = [v['el_kw'] for v in MAKINE_PARKURU.values()]
        isi_values = [v['isi_kcal_h'] / 1000 for v in MAKINE_PARKURU.values()]

        fig_fabrika = make_subplots(rows=1, cols=2, subplot_titles=("Elektrik (kW)", "Isil Enerji (Mcal/h)"),
                                    specs=[[{"type": "pie"}, {"type": "bar"}]])
        fig_fabrika.add_trace(go.Pie(labels=makine_isimleri, values=el_values, hole=0.4,
                                     marker=dict(colors=px.colors.sequential.Emrld)), row=1, col=1)
        fig_fabrika.add_trace(go.Bar(x=makine_isimleri, y=isi_values,
                                     marker_color='#d29922'), row=1, col=2)
        fig_fabrika.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                  font=dict(color='#8b949e', family='Outfit'), height=450,
                                  showlegend=False)
        fig_fabrika.update_xaxes(tickangle=45, gridcolor='#21262d')
        fig_fabrika.update_yaxes(gridcolor='#21262d')
        st.plotly_chart(fig_fabrika, use_container_width=True)

        # Toplam fabrika maliyeti
        st.markdown("<p class='section-header'>Tahmini Fabrika Toplam Enerji Maliyeti (16h/gun, 2 adet)</p>", unsafe_allow_html=True)
        total_el = sum([v['el_kw'] * 2 * 16 for v in MAKINE_PARKURU.values()])
        total_isi = sum([v['isi_kcal_h'] * 2 * 16 for v in MAKINE_PARKURU.values()])
        total_su = sum([v['su_l_h'] * 2 * 16 for v in MAKINE_PARKURU.values()])

        f_el = total_el * ENERJI_FIYAT['elektrik_tl_kwh']
        f_gaz = total_isi * ENERJI_FIYAT['isi_kcal_to_m3_gaz'] * ENERJI_FIYAT['dogalgaz_tl_m3']
        f_su = (total_su / 1000) * ENERJI_FIYAT['su_tl_m3']

        fc1, fc2, fc3, fc4 = st.columns(4)
        fc1.metric("Gunluk Elektrik", f"₺{f_el:,.0f}")
        fc2.metric("Gunluk Dogalgaz", f"₺{f_gaz:,.0f}")
        fc3.metric("Gunluk Su", f"₺{f_su:,.0f}")
        fc4.metric("Gunluk Toplam", f"₺{f_el+f_gaz+f_su:,.0f}", delta=f"Aylik: ₺{(f_el+f_gaz+f_su)*26:,.0f}")

    with tab_e3:
        st.markdown("<p class='section-header'>Yatirim Geri Donus Analizi</p>", unsafe_allow_html=True)

        # Tum makineler icin ROI tablosu
        roi_data = []
        for name, specs in MAKINE_PARKURU.items():
            yat_tl = specs['yatirim_eur'] * ENERJI_FIYAT['eur_tl']
            gun_el = specs['el_kw'] * 2 * 16 * ENERJI_FIYAT['elektrik_tl_kwh']
            gun_gaz = specs['isi_kcal_h'] * 2 * 16 * ENERJI_FIYAT['isi_kcal_to_m3_gaz'] * ENERJI_FIYAT['dogalgaz_tl_m3']
            gun_su = (specs['su_l_h'] * 2 * 16 / 1000) * ENERJI_FIYAT['su_tl_m3']
            ay_tasarruf = (gun_el + gun_gaz + gun_su) * specs['tasarruf_oran'] * 26
            roi = yat_tl / (ay_tasarruf * 12) if ay_tasarruf > 0 else 99

            roi_data.append({
                "Makine": name,
                "Yatirim (TL)": f"{yat_tl:,.0f}",
                "Aylik Tasarruf (TL)": f"{ay_tasarruf:,.0f}",
                "Yillik Tasarruf (TL)": f"{ay_tasarruf*12:,.0f}",
                "ROI (Yil)": f"{roi:.1f}",
                "Oncelik": "YUKSEK" if roi < 2 else "ORTA" if roi < 4 else "DUSUK"
            })

        st.dataframe(pd.DataFrame(roi_data), use_container_width=True, hide_index=True)


# ==============================================================================
# --- MODUL 4: KARBON EKONOMISI & CBAM ---
# ==============================================================================
elif menu == "Karbon Ekonomisi & CBAM":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>💶 Karbon Ekonomisi & CBAM</h1>", unsafe_allow_html=True)

    tab_c1, tab_c2, tab_c3 = st.tabs(["CBAM Hesaplayici", "Senaryo Simulasyonu", "Karbon Kredi Piyasasi"])

    with tab_c1:
        c_a, c_b = st.columns(2)
        with c_a:
            st.markdown("<p class='section-header'>Urun & CN Kod Eslesmesi</p>", unsafe_allow_html=True)
            secili_cn = st.selectbox("CN Kodu (AB Kombine Nomanklaturu):",
                [f"{kod} - {info['tanim']}" for kod, info in CBAM_CN_KODLARI.items()], key="cbam_cn")
            cn_kod = secili_cn.split(" - ")[0]
            cn_info = CBAM_CN_KODLARI[cn_kod]

            ihracat_ton = st.number_input("Yillik AB Ihracat (Ton):", value=450, step=50)
            kullanim_modu = st.radio("Emisyon Hesaplama:", ["Varsayilan Deger (AB Default)", "Ozel Deger (Fabrika Olcumu)"], key="cbam_mod")

            if kullanim_modu == "Varsayilan Deger (AB Default)":
                k_iz_oran = cn_info['varsayilan_emisyon_tco2_ton']
                st.info(f"CN {cn_kod} icin AB varsayilan emisyon: **{k_iz_oran} tCO2/ton**")
            else:
                k_iz_oran = st.slider("Fabrika Olcumu (tCO2/ton):", 0.5, 15.0, cn_info['varsayilan_emisyon_tco2_ton'], 0.1)

            ets_fiyat = st.number_input("EU ETS Fiyati (EUR/ton CO2):", value=98, step=5)

            # CBAM formulu
            toplam_emisyon = ihracat_ton * k_iz_oran
            yerel_karbon_vergisi = toplam_emisyon * 2.5
            cbam_vergi = max(0, toplam_emisyon * ets_fiyat - yerel_karbon_vergisi)

            # AB sinir degeriyle karsilastirma
            ab_sinir_emisyon = ihracat_ton * cn_info['ab_sinir']
            fazla_emisyon = max(0, toplam_emisyon - ab_sinir_emisyon)

            st.markdown(f"""<div class="eng-card">
                <h3>CBAM Vergi Hesabi</h3>
                <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                    <tr><td style='color:#8b949e; padding:5px 0;'>CN Kodu</td><td style='text-align:right; font-weight:600;'>{cn_kod}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Risk Seviyesi</td><td style='text-align:right; color:{"#f85149" if "Yuksek" in cn_info["risk"] else "#d29922"};'>{cn_info['risk']}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Toplam Emisyon</td><td style='text-align:right; font-weight:600;'>{toplam_emisyon:,.1f} tCO2</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>AB Benchmark</td><td style='text-align:right;'>{ab_sinir_emisyon:,.1f} tCO2</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Fazla Emisyon</td><td style='text-align:right; color:#f85149;'>{fazla_emisyon:,.1f} tCO2</td></tr>
                    <tr><td colspan='2'><hr style='border-color:#21262d;'></td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>CBAM Vergi Yuku</td><td style='text-align:right; color:#f85149; font-weight:700; font-size:1.2rem;'>€{cbam_vergi:,.0f}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>TL Karsiligi</td><td style='text-align:right; font-weight:600;'>₺{cbam_vergi * ENERJI_FIYAT["eur_tl"]:,.0f}</td></tr>
                </table>
            </div>""", unsafe_allow_html=True)

            st.session_state['cbam_data'] = {'ihracat_ton': ihracat_ton, 'karbon_yogunluk': k_iz_oran, 'vergi': cbam_vergi, 'cn_kod': cn_kod}

        with c_b:
            st.markdown("<p class='section-header'>Vergi Yuku Dagilimi</p>", unsafe_allow_html=True)
            
            # Aylik dagilim grafiği
            aylar_label = ['Oca', 'Sub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Agu', 'Eyl', 'Eki', 'Kas', 'Ara']
            # Mevsimsel ihracat dagılımı (yaz aylari daha yogun)
            mevsim = [0.07, 0.07, 0.08, 0.09, 0.09, 0.10, 0.10, 0.10, 0.09, 0.08, 0.07, 0.06]
            aylik_vergi = [cbam_vergi * m for m in mevsim]

            fig_cbam = go.Figure()
            fig_cbam.add_trace(go.Bar(x=aylar_label, y=aylik_vergi, marker_color='#f85149', opacity=0.8, name='CBAM Vergi'))
            fig_cbam.add_trace(go.Scatter(x=aylar_label, y=np.cumsum(aylik_vergi).tolist(),
                                          line=dict(color='#58a6ff', width=3), name='Kumulatif', yaxis='y2'))
            fig_cbam.update_layout(
                paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                font=dict(color='#8b949e', family='Outfit'), height=380,
                yaxis=dict(title='EUR/Ay', gridcolor='#21262d'),
                yaxis2=dict(title='Kumulatif EUR', overlaying='y', side='right', gridcolor='#21262d'),
                xaxis=dict(gridcolor='#21262d'),
                legend=dict(orientation='h', y=-0.15)
            )
            st.plotly_chart(fig_cbam, use_container_width=True)

    with tab_c2:
        st.markdown("<p class='section-header'>Yesil Yatirim Senaryo Simulasyonu</p>", unsafe_allow_html=True)
        st.caption("Farkli yatirim senaryolarinin CBAM vergi yukune etkisini karsilastirin.")

        inv_col1, inv_col2 = st.columns(2)
        with inv_col1:
            yatirim_1 = st.number_input("Senaryo A - Yatirim (EUR):", value=100000, step=25000)
            azalma_1 = st.slider("Senaryo A - Emisyon Azalma (%):", 5, 50, 15)
        with inv_col2:
            yatirim_2 = st.number_input("Senaryo B - Yatirim (EUR):", value=300000, step=25000)
            azalma_2 = st.slider("Senaryo B - Emisyon Azalma (%):", 10, 70, 35)

        yillar = list(range(2026, 2036))
        # ETS fiyat tahmini: yillik %8 artis
        ets_proj = [ets_fiyat * (1.08 ** (y - 2026)) for y in yillar]

        mevcut_yuk = [toplam_emisyon * p for p in ets_proj]
        senaryo_a = [toplam_emisyon * (1 - azalma_1/100) * p for p in ets_proj]
        senaryo_b = [toplam_emisyon * (1 - azalma_2/100) * p for p in ets_proj]

        # Kumulatif tasarruf
        kum_a = np.cumsum([m - a for m, a in zip(mevcut_yuk, senaryo_a)]).tolist()
        kum_b = np.cumsum([m - b for m, b in zip(mevcut_yuk, senaryo_b)]).tolist()

        fig_inv = make_subplots(rows=1, cols=2, subplot_titles=("Yillik CBAM Yuku (EUR)", "Kumulatif Tasarruf (EUR)"))

        fig_inv.add_trace(go.Scatter(x=yillar, y=mevcut_yuk, name='Mevcut', line=dict(color='#f85149', width=2)), row=1, col=1)
        fig_inv.add_trace(go.Scatter(x=yillar, y=senaryo_a, name=f'Senaryo A (-{azalma_1}%)', line=dict(color='#d29922', width=2)), row=1, col=1)
        fig_inv.add_trace(go.Scatter(x=yillar, y=senaryo_b, name=f'Senaryo B (-{azalma_2}%)', line=dict(color='#00e676', width=2)), row=1, col=1)

        fig_inv.add_trace(go.Bar(x=yillar, y=kum_a, name='Tasarruf A', marker_color='#d29922', opacity=0.6), row=1, col=2)
        fig_inv.add_trace(go.Bar(x=yillar, y=kum_b, name='Tasarruf B', marker_color='#00e676', opacity=0.6), row=1, col=2)
        # Yatirim cizgisi
        fig_inv.add_hline(y=yatirim_1, line_dash="dash", line_color="#d29922", row=1, col=2, annotation_text=f"Yatirim A: €{yatirim_1:,}")
        fig_inv.add_hline(y=yatirim_2, line_dash="dash", line_color="#00e676", row=1, col=2, annotation_text=f"Yatirim B: €{yatirim_2:,}")

        fig_inv.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                              font=dict(color='#8b949e', family='Outfit'), height=420,
                              legend=dict(orientation='h', y=-0.2))
        fig_inv.update_xaxes(gridcolor='#21262d')
        fig_inv.update_yaxes(gridcolor='#21262d')
        st.plotly_chart(fig_inv, use_container_width=True)

        # ROI hesapla
        roi_a_yil = None
        roi_b_yil = None
        for i, val in enumerate(kum_a):
            if val >= yatirim_1:
                roi_a_yil = yillar[i]
                break
        for i, val in enumerate(kum_b):
            if val >= yatirim_2:
                roi_b_yil = yillar[i]
                break

        rc1, rc2 = st.columns(2)
        rc1.metric("Senaryo A Amortisman", f"{roi_a_yil}" if roi_a_yil else "10+ yil")
        rc2.metric("Senaryo B Amortisman", f"{roi_b_yil}" if roi_b_yil else "10+ yil")

    with tab_c3:
        st.markdown("<p class='section-header'>Gonullu Karbon Kredi Piyasasi</p>", unsafe_allow_html=True)
        st.markdown("""<div class="eng-card">
            <h3>Karbon Kredi Satis Potansiyeli</h3>
            <p>Atik yonetimi ve enerji verimliligi projeleriniz ile elde edilen karbon tasarruflarini
            gonullu karbon piyasasinda satabilirsiniz (VCS, Gold Standard).</p>
        </div>""", unsafe_allow_html=True)

        karbon_kredi_ton = atik_miktari * k['co2_ton_atik'] * 12  # Yillik
        kredi_fiyat = st.slider("Karbon Kredi Fiyati (EUR/ton):", 5, 50, 18)
        potansiyel_gelir = karbon_kredi_ton * kredi_fiyat

        kc1, kc2, kc3 = st.columns(3)
        kc1.metric("Yillik Karbon Tasarrufu", f"{karbon_kredi_ton:.0f} ton CO2")
        kc2.metric("Kredi Satis Geliri", f"€{potansiyel_gelir:,.0f}")
        kc3.metric("TL Karsiligi", f"₺{potansiyel_gelir * ENERJI_FIYAT['eur_tl']:,.0f}")


# ==============================================================================
# --- MODUL 5: AI LAB & PRODUCTION ---
# ==============================================================================
elif menu == "AI Lab & Production":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🧪 AI Lab & Production</h1>", unsafe_allow_html=True)

    # ---- BOYA RECETE VERITABANI ----
    BOYA_KIMYASALLARI = {
        "Reaktif Mavi BF": {"tip": "Reaktif", "fiyat_kg": 185, "co2_kg": 4.2, "uyum": "ZDHC Level 3", "lif": ["Pamuk", "Viskon", "Tencel", "Modal"], "max_sicaklik": 80, "ph_range": "10.5-11.5"},
        "Reaktif Kirmizi RB": {"tip": "Reaktif", "fiyat_kg": 210, "co2_kg": 4.8, "uyum": "ZDHC Level 3", "lif": ["Pamuk", "Viskon", "Tencel"], "max_sicaklik": 80, "ph_range": "10.5-11.5"},
        "Reaktif Sari GL": {"tip": "Reaktif", "fiyat_kg": 165, "co2_kg": 3.9, "uyum": "ZDHC Level 3", "lif": ["Pamuk", "Viskon"], "max_sicaklik": 80, "ph_range": "10.5-11.5"},
        "Reaktif Siyah WNN": {"tip": "Reaktif", "fiyat_kg": 145, "co2_kg": 5.5, "uyum": "ZDHC Level 2", "lif": ["Pamuk", "Viskon", "Tencel"], "max_sicaklik": 80, "ph_range": "10.5-11.5"},
        "Dispers Mavi SE-2R": {"tip": "Dispers", "fiyat_kg": 220, "co2_kg": 5.8, "uyum": "ZDHC Level 3", "lif": ["Polyester", "PA"], "max_sicaklik": 130, "ph_range": "4.5-5.5"},
        "Dispers Kirmizi FB": {"tip": "Dispers", "fiyat_kg": 240, "co2_kg": 6.1, "uyum": "ZDHC Level 2", "lif": ["Polyester"], "max_sicaklik": 130, "ph_range": "4.5-5.5"},
        "Dispers Sari SE-6G": {"tip": "Dispers", "fiyat_kg": 195, "co2_kg": 5.2, "uyum": "ZDHC Level 3", "lif": ["Polyester", "PA"], "max_sicaklik": 130, "ph_range": "4.5-5.5"},
        "Asit Mavi N-RL": {"tip": "Asit", "fiyat_kg": 175, "co2_kg": 5.0, "uyum": "ZDHC Level 2", "lif": ["Yun", "Ipek", "PA"], "max_sicaklik": 98, "ph_range": "3.5-5.0"},
        "Kup Indigo": {"tip": "Kup", "fiyat_kg": 120, "co2_kg": 7.2, "uyum": "ZDHC Level 2", "lif": ["Pamuk"], "max_sicaklik": 60, "ph_range": "11.0-12.5"},
        "Pigment Beyaz TiO2": {"tip": "Pigment", "fiyat_kg": 85, "co2_kg": 3.0, "uyum": "ZDHC Level 3", "lif": ["Hepsi"], "max_sicaklik": 150, "ph_range": "-"},
    }

    YARDIMCI_KIMYASALLAR = {
        "Soda Kulu (Na2CO3)": {"fiyat_kg": 12, "dozaj_gl": 15, "amac": "pH tampon / alkali"},
        "Kostik (NaOH 50%)": {"fiyat_kg": 18, "dozaj_gl": 3, "amac": "Alkali fiksaj"},
        "Tuz (NaCl)": {"fiyat_kg": 5, "dozaj_gl": 60, "amac": "Elektrolit (reaktif boya)"},
        "Glauber Tuzu (Na2SO4)": {"fiyat_kg": 8, "dozaj_gl": 50, "amac": "Elektrolit (reaktif boya)"},
        "Asetik Asit": {"fiyat_kg": 22, "dozaj_gl": 1.5, "amac": "pH ayari / notralizasyon"},
        "Islatici (non-iyonik)": {"fiyat_kg": 45, "dozaj_gl": 1.0, "amac": "Yuzey aktif"},
        "Egalize Maddesi": {"fiyat_kg": 65, "dozaj_gl": 1.5, "amac": "Duz boyama"},
        "Dispersiyon Maddesi": {"fiyat_kg": 55, "dozaj_gl": 2.0, "amac": "Dispers boya icin"},
        "Sabunlama Maddesi": {"fiyat_kg": 38, "dozaj_gl": 2.0, "amac": "Boya sonrasi yikama"},
        "Yumusatici (silikon)": {"fiyat_kg": 48, "dozaj_gl": 20, "amac": "Bitim islemi - tutum"},
        "Anti-peroksit Enzim": {"fiyat_kg": 95, "dozaj_gl": 0.5, "amac": "Peroksit giderme"},
    }

    # Lif tipi -> uygun boya sinifi eslesmesi
    LIF_BOYA_UYUM = {
        "Pamuk 100%": {"boya_sinifi": "Reaktif", "banyo_orani": "1:8", "sicaklik": 60, "sure_dk": 60, "tuz_gerek": True},
        "Polyester 100%": {"boya_sinifi": "Dispers", "banyo_orani": "1:10", "sicaklik": 130, "sure_dk": 45, "tuz_gerek": False},
        "Pamuk/Polyester 65/35": {"boya_sinifi": "Reaktif + Dispers (2 banyo)", "banyo_orani": "1:10", "sicaklik": 130, "sure_dk": 90, "tuz_gerek": True},
        "Viskon 100%": {"boya_sinifi": "Reaktif", "banyo_orani": "1:10", "sicaklik": 60, "sure_dk": 60, "tuz_gerek": True},
        "Yun 100%": {"boya_sinifi": "Asit", "banyo_orani": "1:15", "sicaklik": 98, "sure_dk": 60, "tuz_gerek": False},
        "PA (Naylon)": {"boya_sinifi": "Asit / Dispers", "banyo_orani": "1:10", "sicaklik": 98, "sure_dk": 45, "tuz_gerek": False},
        "Tencel/Liyosel": {"boya_sinifi": "Reaktif", "banyo_orani": "1:10", "sicaklik": 60, "sure_dk": 50, "tuz_gerek": True},
        "Pamuk/Elastan 95/5": {"boya_sinifi": "Reaktif", "banyo_orani": "1:10", "sicaklik": 60, "sure_dk": 60, "tuz_gerek": True},
    }

    # Care label sembolleri (unicode/text bazli)
    YIKAMA_TALIMATLARI = {
        "Normal Yikama 40°C": {"sembol": "🫧 40°C", "kod": "40N", "aciklama": "Normal programda 40 derecede yikanabilir"},
        "Hassas Yikama 30°C": {"sembol": "🫧 30°C ~", "kod": "30D", "aciklama": "Hassas programda 30 derecede yikanabilir"},
        "Normal Yikama 60°C": {"sembol": "🫧 60°C", "kod": "60N", "aciklama": "Normal programda 60 derecede yikanabilir"},
        "Elde Yikama": {"sembol": "✋🫧", "kod": "HW", "aciklama": "Sadece elde yikanabilir"},
        "Yikama Yasak": {"sembol": "🫧🚫", "kod": "DNW", "aciklama": "Yikanamaz"},
        "Agartma Uygun": {"sembol": "△", "kod": "BL", "aciklama": "Her turlu agartici kullanilabilir"},
        "Klorlu Agartma Yasak": {"sembol": "△ XX", "kod": "NCBL", "aciklama": "Klorlu agartici kullanilamaz"},
        "Agartma Yasak": {"sembol": "△🚫", "kod": "NBL", "aciklama": "Agartma yapilamaz"},
        "Dusuk Sicaklik Kurutma": {"sembol": "◻ •", "kod": "TDL", "aciklama": "Dusuk sicaklikta kurutma"},
        "Normal Kurutma": {"sembol": "◻ ••", "kod": "TDN", "aciklama": "Normal kurutma"},
        "Kurutma Yasak": {"sembol": "◻🚫", "kod": "NTD", "aciklama": "Makine kurutmasi yasak"},
        "Dusuk Sicaklik Utu (110°C)": {"sembol": "🔥 •", "kod": "I1", "aciklama": "Dusuk sicaklik utu - sentetik"},
        "Orta Sicaklik Utu (150°C)": {"sembol": "🔥 ••", "kod": "I2", "aciklama": "Orta sicaklik utu - yun, ipek"},
        "Yuksek Sicaklik Utu (200°C)": {"sembol": "🔥 •••", "kod": "I3", "aciklama": "Yuksek sicaklik utu - pamuk, keten"},
        "Utu Yasak": {"sembol": "🔥🚫", "kod": "NI", "aciklama": "Utuleneme"},
        "Kuru Temizleme (P)": {"sembol": "◯ P", "kod": "DCP", "aciklama": "Perkloretilen ile kuru temizleme"},
        "Kuru Temizleme (F)": {"sembol": "◯ F", "kod": "DCF", "aciklama": "Hidrokarbon ile kuru temizleme"},
        "Kuru Temizleme Yasak": {"sembol": "◯🚫", "kod": "NDC", "aciklama": "Kuru temizleme yapilamaz"},
    }

    # ---- TABLAR ----
    tab_lab, tab_dye, tab_label = st.tabs(["🔬 Lab Dip", "🎨 Dye Right", "🏷️ AI Label"])

    # ================================================================
    # TAB 1: LAB DIP
    # ================================================================
    with tab_lab:
        st.markdown("<p class='section-header'>Lab Dip Yonetim Sistemi</p>", unsafe_allow_html=True)

        sub_lab1, sub_lab2, sub_lab3 = st.tabs(["Yeni Lab Dip Talebi", "Renk Olcum & Onay", "Talep Takip"])

        with sub_lab1:
            st.markdown("""<div class="eng-card">
                <h3>📋 Lab Dip Talep Formu</h3>
                <p>Musteri renk talebini girin, sistem otomatik olarak lif tipine uygun recete onerisi uretecektir.</p>
            </div>""", unsafe_allow_html=True)

            lc1, lc2 = st.columns(2)
            with lc1:
                musteri_ad = st.text_input("Musteri Adi:", "Fashion Brand GmbH", key="ld_musteri")
                renk_referans = st.text_input("Renk Referansi:", "Pantone 19-4052 TCX (Classic Blue)", key="ld_renk")
                lif_tipi = st.selectbox("Lif/Kumas Tipi:", list(LIF_BOYA_UYUM.keys()), key="ld_lif")
                hedef_gramaj = st.number_input("Kumas Gramaji (g/m2):", value=180, step=10, key="ld_gramaj")

            with lc2:
                renk_tonu = st.selectbox("Renk Derinligi:", ["Acik Ton (0.5-1%)", "Orta Ton (1-3%)", "Koyu Ton (3-6%)", "Cok Koyu (6%+)"], index=1, key="ld_ton")
                hedef_haslik = st.selectbox("Hedef Haslik:", ["Standard (3-4)", "Iyi (4)", "Yuksek (4-5)", "Premium (5)"], index=1, key="ld_haslik")
                oncelik = st.selectbox("Oncelik:", ["Normal (5 is gunu)", "Acil (2 is gunu)", "Super Acil (24 saat)"], key="ld_oncelik")
                ozel_not = st.text_area("Ozel Not:", "Musteri oeko-tex sertifikali urun istiyor", height=80, key="ld_not")

            # AI RECETE ONERISI
            if st.button("🤖 AI Recete Onerisi Uret", key="btn_ai_recete", use_container_width=True):
                lif_bilgi = LIF_BOYA_UYUM[lif_tipi]

                # Renk derinligine gore dozaj hesapla
                ton_map = {"Acik Ton (0.5-1%)": 0.75, "Orta Ton (1-3%)": 2.0, "Koyu Ton (3-6%)": 4.5, "Cok Koyu (6%+)": 7.0}
                boya_yuzde = ton_map[renk_tonu]

                # Uygun boyalari filtrele
                hedef_sinif = lif_bilgi['boya_sinifi'].split(' ')[0].split('/')[0].strip()
                uygun_boyalar = {k: v for k, v in BOYA_KIMYASALLARI.items() if v['tip'] == hedef_sinif}

                st.markdown("<p class='section-header'>🧪 AI Recete Onerisi</p>", unsafe_allow_html=True)

                # Proses parametreleri
                st.markdown(f"""<div class="eng-card">
                    <h3>Proses Parametreleri</h3>
                    <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                        <tr><td style='color:#8b949e; padding:4px 0;'>Boya Sinifi</td><td style='text-align:right; font-weight:600;'>{lif_bilgi['boya_sinifi']}</td></tr>
                        <tr><td style='color:#8b949e; padding:4px 0;'>Banyo Orani</td><td style='text-align:right; font-weight:600;'>{lif_bilgi['banyo_orani']}</td></tr>
                        <tr><td style='color:#8b949e; padding:4px 0;'>Boyama Sicakligi</td><td style='text-align:right; font-weight:600;'>{lif_bilgi['sicaklik']}°C</td></tr>
                        <tr><td style='color:#8b949e; padding:4px 0;'>Boyama Suresi</td><td style='text-align:right; font-weight:600;'>{lif_bilgi['sure_dk']} dk</td></tr>
                        <tr><td style='color:#8b949e; padding:4px 0;'>Boya Konsantrasyonu</td><td style='text-align:right; font-weight:600;'>%{boya_yuzde} (owf)</td></tr>
                        <tr><td style='color:#8b949e; padding:4px 0;'>Tuz Gereksinimi</td><td style='text-align:right; font-weight:600;'>{'Evet' if lif_bilgi['tuz_gerek'] else 'Hayir'}</td></tr>
                    </table>
                </div>""", unsafe_allow_html=True)

                # Recete detayi
                recete_items = []

                # Boyar madde
                if uygun_boyalar:
                    boya_adi = list(uygun_boyalar.keys())[0]
                    boya_info = uygun_boyalar[boya_adi]
                    recete_items.append({"Kimyasal": boya_adi, "Dozaj": f"%{boya_yuzde} owf", "Fiyat/kg": f"₺{boya_info['fiyat_kg']}", "Rol": "Ana boyar madde", "ZDHC": boya_info['uyum']})

                # Yardimci kimyasallar - lif tipine gore VE RENK DERINLIGINE GORE
                # Tuz dozaji renk derinligine bagli (endustri standardi)
                tuz_dozaj_map = {"Acik Ton (0.5-1%)": 30, "Orta Ton (1-3%)": 50, "Koyu Ton (3-6%)": 70, "Cok Koyu (6%+)": 80}
                soda_dozaj_map = {"Acik Ton (0.5-1%)": 8, "Orta Ton (1-3%)": 15, "Koyu Ton (3-6%)": 20, "Cok Koyu (6%+)": 25}
                kostik_dozaj_map = {"Acik Ton (0.5-1%)": 1.5, "Orta Ton (1-3%)": 3, "Koyu Ton (3-6%)": 4, "Cok Koyu (6%+)": 5}
                asetik_dozaj_map = {"Acik Ton (0.5-1%)": 1.0, "Orta Ton (1-3%)": 1.5, "Koyu Ton (3-6%)": 2.0, "Cok Koyu (6%+)": 2.5}

                if lif_bilgi['tuz_gerek']:
                    recete_items.append({"Kimyasal": "Tuz (NaCl)", "Dozaj": f"{tuz_dozaj_map[renk_tonu]} g/L", "Fiyat/kg": "₺5", "Rol": "Elektrolit - boya cekimini arttirir", "ZDHC": "Uygun"})
                    recete_items.append({"Kimyasal": "Soda Kulu (Na2CO3)", "Dozaj": f"{soda_dozaj_map[renk_tonu]} g/L", "Fiyat/kg": "₺12", "Rol": "Alkali fiksaj - kovalent bag olusumu", "ZDHC": "Uygun"})
                    recete_items.append({"Kimyasal": "Kostik (NaOH 50%)", "Dozaj": f"{kostik_dozaj_map[renk_tonu]} g/L", "Fiyat/kg": "₺18", "Rol": "pH yukseltme (>11 fiksaj icin)", "ZDHC": "Uygun"})
                else:
                    recete_items.append({"Kimyasal": "Asetik Asit", "Dozaj": f"{asetik_dozaj_map[renk_tonu]} g/L", "Fiyat/kg": "₺22", "Rol": "pH dusurme (4.5-5.5 dispers icin)", "ZDHC": "Uygun"})
                    recete_items.append({"Kimyasal": "Dispersiyon Maddesi", "Dozaj": "2 g/L", "Fiyat/kg": "₺55", "Rol": "Dispers boya dagitici", "ZDHC": "Uygun"})
                    if hedef_s >= 130:
                        recete_items.append({"Kimyasal": "Carrier (Tasiyici)", "Dozaj": "3 g/L", "Fiyat/kg": "₺75", "Rol": "PES elyaf sisirici (HT alternatif)", "ZDHC": "ZDHC Level 2"})

                recete_items.append({"Kimyasal": "Egalize Maddesi", "Dozaj": "1.5 g/L", "Fiyat/kg": "₺65", "Rol": "Duz boyama", "ZDHC": "Uygun"})
                recete_items.append({"Kimyasal": "Islatici (non-iyonik)", "Dozaj": "1 g/L", "Fiyat/kg": "₺45", "Rol": "Islatma", "ZDHC": "Uygun"})
                recete_items.append({"Kimyasal": "Sabunlama Maddesi", "Dozaj": "2 g/L", "Fiyat/kg": "₺38", "Rol": "Boya sonrasi", "ZDHC": "Uygun"})

                recete_df = pd.DataFrame(recete_items)
                st.dataframe(recete_df, use_container_width=True, hide_index=True)

                # Maliyet tahmini
                st.markdown("<p class='section-header'>Maliyet Tahmini (100 kg kumas icin)</p>", unsafe_allow_html=True)
                banyo_litre = 100 * int(lif_bilgi['banyo_orani'].split(':')[1])  # ornek 1:8 -> 800L
                boya_maliyet = (boya_yuzde / 100) * 100 * (list(uygun_boyalar.values())[0]['fiyat_kg'] if uygun_boyalar else 180)
                kimyasal_maliyet = banyo_litre * 0.12  # ortalama yardimci maliyet
                enerji_maliyet = lif_bilgi['sicaklik'] * 0.8 * ENERJI_FIYAT['elektrik_tl_kwh'] * 0.05
                su_maliyet = (banyo_litre / 1000) * ENERJI_FIYAT['su_tl_m3'] * 3  # 3 banyo (boyama + 2 yikama)
                toplam_maliyet = boya_maliyet + kimyasal_maliyet + enerji_maliyet + su_maliyet

                mc1, mc2, mc3, mc4, mc5 = st.columns(5)
                mc1.metric("Boyar Madde", f"₺{boya_maliyet:,.0f}")
                mc2.metric("Yardimci Kim.", f"₺{kimyasal_maliyet:,.0f}")
                mc3.metric("Enerji", f"₺{enerji_maliyet:,.0f}")
                mc4.metric("Su", f"₺{su_maliyet:,.0f}")
                mc5.metric("TOPLAM / 100kg", f"₺{toplam_maliyet:,.0f}", delta=f"₺{toplam_maliyet/100:.2f}/kg")

                # Sicaklik-zaman profili
                st.markdown("<p class='section-header'>Sicaklik-Zaman Profili</p>", unsafe_allow_html=True)
                hedef_s = lif_bilgi['sicaklik']
                sure = lif_bilgi['sure_dk']
                # Tipik boya egrisi: isitma -> tutma -> sogutma
                zaman_pts = [0, 10, 20, 20 + sure * 0.2, 20 + sure * 0.8, 20 + sure, 20 + sure + 15, 20 + sure + 30]
                sicaklik_pts = [30, 40, hedef_s * 0.7, hedef_s, hedef_s, hedef_s, hedef_s * 0.5, 40]

                fig_profil = go.Figure()
                fig_profil.add_trace(go.Scatter(x=zaman_pts, y=sicaklik_pts, mode='lines+markers',
                                                line=dict(color='#f85149', width=3), fill='tozeroy',
                                                fillcolor='rgba(248,81,73,0.1)', name='Sicaklik'))
                # Kimyasal ekleme noktalari
                fig_profil.add_annotation(x=5, y=35, text="Islatici + Egalize", showarrow=True, arrowcolor='#00e676', font=dict(color='#00e676', size=10))
                fig_profil.add_annotation(x=20, y=hedef_s * 0.7, text="Boya Ekleme", showarrow=True, arrowcolor='#58a6ff', font=dict(color='#58a6ff', size=10))
                if lif_bilgi['tuz_gerek']:
                    fig_profil.add_annotation(x=20 + sure * 0.2, y=hedef_s, text="Tuz + Alkali", showarrow=True, arrowcolor='#d29922', font=dict(color='#d29922', size=10))
                fig_profil.add_annotation(x=20 + sure + 15, y=hedef_s * 0.5, text="Sabunlama", showarrow=True, arrowcolor='#00e676', font=dict(color='#00e676', size=10))

                fig_profil.update_layout(
                    paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                    font=dict(color='#8b949e', family='Outfit'), height=350,
                    xaxis=dict(title='Zaman (dk)', gridcolor='#21262d'),
                    yaxis=dict(title='Sicaklik (°C)', gridcolor='#21262d'),
                    showlegend=False
                )
                st.plotly_chart(fig_profil, use_container_width=True)

                # Talebi kaydet
                yeni_talep = {
                    "id": f"LD-{datetime.now().strftime('%y%m%d%H%M')}",
                    "musteri": musteri_ad,
                    "renk": renk_referans,
                    "lif": lif_tipi,
                    "durum": "Recete Hazirlandi",
                    "tarih": datetime.now().strftime('%d.%m.%Y'),
                    "oncelik": oncelik.split(' ')[0],
                    "maliyet_kg": f"₺{toplam_maliyet/100:.2f}"
                }
                if yeni_talep not in st.session_state.lab_dip_requests:
                    st.session_state.lab_dip_requests.append(yeni_talep)

                # Recete arsivine kaydet
                arsiv_kayit = {
                    "id": yeni_talep['id'],
                    "lif": lif_tipi,
                    "renk": renk_referans,
                    "ton": renk_tonu,
                    "boya_sinifi": lif_bilgi['boya_sinifi'],
                    "boya_yuzde": boya_yuzde,
                    "sicaklik": lif_bilgi['sicaklik'],
                    "sure": lif_bilgi['sure_dk'],
                    "maliyet_100kg": toplam_maliyet,
                    "tarih": datetime.now().strftime('%d.%m.%Y'),
                    "sonuc": "Beklemede"
                }
                st.session_state.recete_arsiv.append(arsiv_kayit)

        with sub_lab2:
            st.markdown("""<div class="eng-card">
                <h3>📏 Renk Olcum & Delta E Analizi</h3>
                <p>Spektrofotometre olcum degerlerini girerek hedef renge uygunlugu kontrol edin.</p>
            </div>""", unsafe_allow_html=True)

            oc1, oc2 = st.columns(2)
            with oc1:
                st.markdown("**Hedef Renk (CIELab)**")
                hedef_L = st.number_input("L* (Aydinlik):", value=29.85, step=0.1, key="h_L")
                hedef_a = st.number_input("a* (Kirmizi-Yesil):", value=3.24, step=0.1, key="h_a")
                hedef_b = st.number_input("b* (Sari-Mavi):", value=-35.64, step=0.1, key="h_b")

            with oc2:
                st.markdown("**Olcum Sonucu (CIELab)**")
                olcum_L = st.number_input("L* (Aydinlik):", value=30.12, step=0.1, key="o_L")
                olcum_a = st.number_input("a* (Kirmizi-Yesil):", value=3.58, step=0.1, key="o_a")
                olcum_b = st.number_input("b* (Sari-Mavi):", value=-35.21, step=0.1, key="o_b")

            # Delta E hesaplama (CIE76 formulu)
            delta_L = olcum_L - hedef_L
            delta_a = olcum_a - hedef_a
            delta_b = olcum_b - hedef_b
            delta_E = (delta_L**2 + delta_a**2 + delta_b**2) ** 0.5

            st.markdown("---")
            de_col1, de_col2, de_col3, de_col4 = st.columns(4)
            de_col1.metric("ΔL*", f"{delta_L:+.2f}", "Acik" if delta_L > 0 else "Koyu")
            de_col2.metric("Δa*", f"{delta_a:+.2f}", "Kirmizi" if delta_a > 0 else "Yesil")
            de_col3.metric("Δb*", f"{delta_b:+.2f}", "Sari" if delta_b > 0 else "Mavi")

            # Delta E degerlendirme
            if delta_E <= 0.5:
                de_status = "MUKEMMEL"
                de_color = "#00e676"
                de_karar = "ONAYLANDI"
            elif delta_E <= 1.0:
                de_status = "IYI"
                de_color = "#00e676"
                de_karar = "ONAYLANDI"
            elif delta_E <= 2.0:
                de_status = "KABUL EDILEBILIR"
                de_color = "#d29922"
                de_karar = "KOSULLU ONAY"
            else:
                de_status = "RED"
                de_color = "#f85149"
                de_karar = "REDDEDILDI - TEKRAR DENE"

            de_col4.metric("ΔE*", f"{delta_E:.2f}")

            st.markdown(f"""<div class="{'alert-box' if delta_E > 2 else 'alert-box-warn' if delta_E > 1 else 'alert-box-info'}">
                <strong style="color: {de_color}; font-size: 1.2rem;">Karar: {de_karar}</strong><br>
                <span style="color: #e6edf3;">Delta E = {delta_E:.2f} — Degerlendirme: {de_status}</span><br>
                <em style="color: #8b949e;">ΔE ≤ 0.5: Mukemmel | ≤ 1.0: Iyi | ≤ 2.0: Kabul edilebilir | > 2.0: Reddedilir</em>
            </div>""", unsafe_allow_html=True)

            # Haslik degerleri
            st.markdown("<p class='section-header'>Haslik Test Sonuclari</p>", unsafe_allow_html=True)
            hc1, hc2, hc3, hc4 = st.columns(4)
            yikama_haslik = hc1.select_slider("Yikama Hasligi:", options=[1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5], value=4, key="h_yik")
            isik_haslik = hc2.select_slider("Isik Hasligi:", options=[1, 2, 3, 4, 5, 6, 7, 8], value=5, key="h_isik")
            ter_haslik = hc3.select_slider("Ter Hasligi:", options=[1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5], value=4, key="h_ter")
            surtunme_haslik = hc4.select_slider("Surtunme Hasligi:", options=[1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5], value=3.5, key="h_surt")

            # Haslik radarı
            fig_haslik = go.Figure(data=go.Scatterpolar(
                r=[yikama_haslik, isik_haslik/8*5, ter_haslik, surtunme_haslik, delta_E/5*5 if delta_E < 5 else 0],
                theta=['Yikama', 'Isik', 'Ter', 'Surtunme', 'Renk Tutarliligi'],
                fill='toself', line_color='#58a6ff', fillcolor='rgba(88,166,255,0.15)'
            ))
            fig_haslik.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 5], gridcolor='#21262d'), angularaxis=dict(gridcolor='#21262d'), bgcolor='#0d1117'),
                paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'), height=350, margin=dict(t=30, b=30)
            )
            st.plotly_chart(fig_haslik, use_container_width=True)

        with sub_lab3:
            st.markdown("<p class='section-header'>Lab Dip Talep Takibi</p>", unsafe_allow_html=True)

            if st.session_state.lab_dip_requests:
                talep_df = pd.DataFrame(st.session_state.lab_dip_requests)
                st.dataframe(talep_df, use_container_width=True, hide_index=True)

                # Durum guncelleme
                if len(talep_df) > 0:
                    st.markdown("---")
                    guncelle_col1, guncelle_col2 = st.columns(2)
                    with guncelle_col1:
                        secili_talep = st.selectbox("Talep Sec:", [t['id'] for t in st.session_state.lab_dip_requests])
                    with guncelle_col2:
                        yeni_durum = st.selectbox("Yeni Durum:", [
                            "Recete Hazirlandi", "Lab Boyama Yapiliyor", "Olcum Bekleniyor",
                            "Musteriye Gonderildi", "Musteri Onayladi", "Musteri Reddetti",
                            "Uretime Aktarildi", "Uretim Tamamlandi"
                        ])
                    if st.button("Durumu Guncelle", key="btn_durum"):
                        for t in st.session_state.lab_dip_requests:
                            if t['id'] == secili_talep:
                                t['durum'] = yeni_durum
                        st.success(f"{secili_talep} durumu '{yeni_durum}' olarak guncellendi.")
                        st.rerun()
            else:
                st.info("Henuz lab dip talebi olusturulmamistir. 'Yeni Lab Dip Talebi' sekmesinden baslayabilirsiniz.")

            # Pipeline gorsellesirmesi
            if st.session_state.lab_dip_requests:
                st.markdown("<p class='section-header'>Pipeline Durumu</p>", unsafe_allow_html=True)
                asamalar = ["Recete Hazirlandi", "Lab Boyama Yapiliyor", "Olcum Bekleniyor", "Musteriye Gonderildi", "Musteri Onayladi", "Uretime Aktarildi"]
                asama_sayilari = [len([t for t in st.session_state.lab_dip_requests if t['durum'] == a]) for a in asamalar]

                fig_pipeline = go.Figure(go.Funnel(
                    y=asamalar, x=[max(1, s) for s in asama_sayilari],
                    textinfo="value+text", marker=dict(color=['#58a6ff', '#00e676', '#d29922', '#f85149', '#00e676', '#58a6ff']),
                    textfont=dict(family='Outfit')
                ))
                fig_pipeline.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                           font=dict(color='#8b949e', family='Outfit'), height=350)
                st.plotly_chart(fig_pipeline, use_container_width=True)


    # ================================================================
    # TAB 2: DYE RIGHT
    # ================================================================
    with tab_dye:
        st.markdown("<p class='section-header'>Dye Right - Recete Optimizasyon Motoru</p>", unsafe_allow_html=True)

        sub_dye1, sub_dye2, sub_dye3 = st.tabs(["Recete Maliyet Hesaplama", "Proses Optimizasyon", "Recete Arsivi & Basari"])

        with sub_dye1:
            st.markdown("""<div class="eng-card">
                <h3>💰 Detayli Recete Maliyet Analizi</h3>
                <p>Recetenizdeki her bir kimyasalin maliyetini hesaplayarak toplam boyama maliyetini optimize edin.</p>
            </div>""", unsafe_allow_html=True)

            dr_c1, dr_c2 = st.columns([1, 1])
            with dr_c1:
                parti_kg = st.number_input("Parti Agirligi (kg):", value=200, step=50, key="dr_parti")
                banyo_orani_sec = st.selectbox("Banyo Orani:", ["1:5", "1:6", "1:8", "1:10", "1:12", "1:15"], index=2, key="dr_banyo")
                banyo_carpan = int(banyo_orani_sec.split(':')[1])
                banyo_litre = parti_kg * banyo_carpan

                st.info(f"Toplam Banyo Hacmi: **{banyo_litre:,} Litre**")

                secili_boyalar = st.multiselect("Boyar Madde Secimi:", list(BOYA_KIMYASALLARI.keys()), default=[list(BOYA_KIMYASALLARI.keys())[0]], key="dr_boya")
                boya_dozaj = st.slider("Boya Dozaji (% owf):", 0.1, 10.0, 2.0, 0.1, key="dr_dozaj")

                secili_yardimci = st.multiselect("Yardimci Kimyasallar:", list(YARDIMCI_KIMYASALLAR.keys()),
                                                  default=["Tuz (NaCl)", "Soda Kulu (Na2CO3)", "Egalize Maddesi"], key="dr_yard")

            with dr_c2:
                # Maliyet hesaplama
                maliyet_detay = []
                toplam_m = 0

                for boya in secili_boyalar:
                    b_info = BOYA_KIMYASALLARI[boya]
                    miktar_kg = (boya_dozaj / 100) * parti_kg
                    tutar = miktar_kg * b_info['fiyat_kg']
                    toplam_m += tutar
                    maliyet_detay.append({"Kimyasal": boya, "Miktar": f"{miktar_kg:.2f} kg", "Birim Fiyat": f"₺{b_info['fiyat_kg']}", "Tutar": f"₺{tutar:,.0f}", "Tip": "Boyar Madde"})

                for yard in secili_yardimci:
                    y_info = YARDIMCI_KIMYASALLAR[yard]
                    miktar_kg = (y_info['dozaj_gl'] * banyo_litre) / 1000
                    tutar = miktar_kg * y_info['fiyat_kg']
                    toplam_m += tutar
                    maliyet_detay.append({"Kimyasal": yard, "Miktar": f"{miktar_kg:.2f} kg", "Birim Fiyat": f"₺{y_info['fiyat_kg']}", "Tutar": f"₺{tutar:,.0f}", "Tip": "Yardimci"})

                # Enerji ve su maliyeti
                enerji_m = banyo_litre * 0.08 * ENERJI_FIYAT['elektrik_tl_kwh']
                su_m = (banyo_litre * 3 / 1000) * ENERJI_FIYAT['su_tl_m3']
                toplam_m += enerji_m + su_m

                maliyet_detay.append({"Kimyasal": "Enerji (isitma + motor)", "Miktar": "-", "Birim Fiyat": "-", "Tutar": f"₺{enerji_m:,.0f}", "Tip": "Enerji"})
                maliyet_detay.append({"Kimyasal": "Su (boyama + yikama)", "Miktar": f"{banyo_litre*3/1000:.1f} m3", "Birim Fiyat": f"₺{ENERJI_FIYAT['su_tl_m3']}", "Tutar": f"₺{su_m:,.0f}", "Tip": "Su"})

                st.dataframe(pd.DataFrame(maliyet_detay), use_container_width=True, hide_index=True)

                mt1, mt2, mt3 = st.columns(3)
                mt1.metric("Toplam Parti Maliyeti", f"₺{toplam_m:,.0f}")
                mt2.metric("Maliyet / kg", f"₺{toplam_m/parti_kg:.2f}")
                mt3.metric("Maliyet / metre", f"₺{toplam_m/parti_kg * 0.18:.2f}", help="180 g/m2 kumas bazinda")

                # Maliyet dagilimi pasta grafik
                boyar_toplam = sum([float(m['Tutar'].replace('₺','').replace(',','')) for m in maliyet_detay if m['Tip'] == 'Boyar Madde'])
                yard_toplam = sum([float(m['Tutar'].replace('₺','').replace(',','')) for m in maliyet_detay if m['Tip'] == 'Yardimci'])

                fig_maliyet = go.Figure(go.Pie(
                    values=[boyar_toplam, yard_toplam, enerji_m, su_m],
                    labels=['Boyar Madde', 'Yardimci Kimyasal', 'Enerji', 'Su'],
                    hole=0.55, marker=dict(colors=['#f85149', '#d29922', '#58a6ff', '#00e676']),
                    textinfo='label+percent'
                ))
                fig_maliyet.update_layout(
                    paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'), height=300,
                    annotations=[dict(text=f'₺{toplam_m:,.0f}', x=0.5, y=0.5, font=dict(size=18, color='#00e676', family='JetBrains Mono'), showarrow=False)]
                )
                st.plotly_chart(fig_maliyet, use_container_width=True)

        with sub_dye2:
            st.markdown("""<div class="eng-card">
                <h3>⚙️ Banyo Orani / Sicaklik / Sure Optimizasyonu</h3>
                <p>Mevcut proses parametrelerinizi girin, AI motor optimum kosullari hesaplasin.</p>
            </div>""", unsafe_allow_html=True)

            op_c1, op_c2 = st.columns(2)
            with op_c1:
                opt_lif = st.selectbox("Lif Tipi:", list(LIF_BOYA_UYUM.keys()), key="opt_lif")
                mevcut_banyo = st.selectbox("Mevcut Banyo Orani:", ["1:6", "1:8", "1:10", "1:12", "1:15"], index=2, key="opt_mevcut")
                mevcut_sicaklik = st.number_input("Mevcut Sicaklik (°C):", value=80, key="opt_sic")
                mevcut_sure = st.number_input("Mevcut Sure (dk):", value=75, key="opt_sure")
                mevcut_rft = st.slider("Mevcut RFT (Right First Time) %:", 0, 100, 65, key="opt_rft")

            with op_c2:
                ideal = LIF_BOYA_UYUM[opt_lif]
                ideal_banyo = int(ideal['banyo_orani'].split(':')[1])
                mevcut_banyo_int = int(mevcut_banyo.split(':')[1])

                # Optimizasyon hesaplamalari
                su_tasarruf_pct = max(0, (mevcut_banyo_int - ideal_banyo) / mevcut_banyo_int * 100)
                sicaklik_fark = mevcut_sicaklik - ideal['sicaklik']
                sure_fark = mevcut_sure - ideal['sure_dk']
                rft_potansiyel = min(95, mevcut_rft + su_tasarruf_pct * 0.3 + max(0, -sicaklik_fark) * 0.2)

                st.markdown(f"""<div class="eng-card">
                    <h3>✅ Optimum Parametreler</h3>
                    <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                        <tr style='border-bottom: 1px solid #21262d;'>
                            <td style='color:#8b949e; padding:8px 0;'>Parametre</td>
                            <td style='text-align:center; color:#f85149; font-weight:600;'>Mevcut</td>
                            <td style='text-align:center; font-weight:600;'>→</td>
                            <td style='text-align:center; color:#00e676; font-weight:600;'>Optimum</td>
                        </tr>
                        <tr><td style='color:#8b949e; padding:6px 0;'>Banyo Orani</td>
                            <td style='text-align:center;'>{mevcut_banyo}</td><td style='text-align:center;'>→</td>
                            <td style='text-align:center; color:#00e676;'>{ideal['banyo_orani']}</td></tr>
                        <tr><td style='color:#8b949e; padding:6px 0;'>Sicaklik</td>
                            <td style='text-align:center;'>{mevcut_sicaklik}°C</td><td style='text-align:center;'>→</td>
                            <td style='text-align:center; color:#00e676;'>{ideal['sicaklik']}°C</td></tr>
                        <tr><td style='color:#8b949e; padding:6px 0;'>Sure</td>
                            <td style='text-align:center;'>{mevcut_sure} dk</td><td style='text-align:center;'>→</td>
                            <td style='text-align:center; color:#00e676;'>{ideal['sure_dk']} dk</td></tr>
                        <tr><td style='color:#8b949e; padding:6px 0;'>RFT Tahmini</td>
                            <td style='text-align:center;'>{mevcut_rft}%</td><td style='text-align:center;'>→</td>
                            <td style='text-align:center; color:#00e676;'>{rft_potansiyel:.0f}%</td></tr>
                    </table>
                </div>""", unsafe_allow_html=True)

                # Tasarruf hesapla
                su_litre_mevcut = 200 * mevcut_banyo_int * 3  # 200kg parti, 3 banyo
                su_litre_optimal = 200 * ideal_banyo * 3
                su_tasarruf_ay = (su_litre_mevcut - su_litre_optimal) * 20 / 1000  # 20 parti/ay, m3
                su_tasarruf_tl = su_tasarruf_ay * ENERJI_FIYAT['su_tl_m3']

                enerji_tasarruf_tl = max(0, sicaklik_fark) * 200 * 20 * 0.001 * ENERJI_FIYAT['elektrik_tl_kwh']
                sure_tasarruf_tl = max(0, sure_fark) * 20 * 2.5  # dk * parti * iscilik TL/dk

                ot1, ot2, ot3 = st.columns(3)
                ot1.metric("Su Tasarrufu (Ay)", f"{su_tasarruf_ay:,.0f} m³", f"₺{su_tasarruf_tl:,.0f}")
                ot2.metric("Enerji Tasarrufu (Ay)", f"₺{enerji_tasarruf_tl:,.0f}")
                ot3.metric("Sure Tasarrufu (Ay)", f"{max(0,sure_fark)*20:.0f} dk", f"₺{sure_tasarruf_tl:,.0f}")

        with sub_dye3:
            st.markdown("<p class='section-header'>Recete Arsivi & Basari Orani</p>", unsafe_allow_html=True)

            if st.session_state.recete_arsiv:
                arsiv_df = pd.DataFrame(st.session_state.recete_arsiv)
                st.dataframe(arsiv_df, use_container_width=True, hide_index=True)

                # Basari istatistikleri
                st.markdown("<p class='section-header'>Basari Istatistikleri</p>", unsafe_allow_html=True)
                toplam_recete = len(arsiv_df)
                basarili = len(arsiv_df[arsiv_df['sonuc'] == 'Basarili']) if 'sonuc' in arsiv_df.columns else 0
                rft_oran = (basarili / toplam_recete * 100) if toplam_recete > 0 else 0

                bc1, bc2, bc3 = st.columns(3)
                bc1.metric("Toplam Recete", toplam_recete)
                bc2.metric("Basarili (RFT)", basarili)
                bc3.metric("RFT Orani", f"%{rft_oran:.0f}")
            else:
                st.info("Henuz recete arsivi bos. Lab Dip sekmesinden recete olusturarak arsivi doldurun.")

            # Ornek gecmis veri gorsellestirme
            st.markdown("<p class='section-header'>Lif Bazli Maliyet Karsilastirma</p>", unsafe_allow_html=True)
            lif_isimleri = list(LIF_BOYA_UYUM.keys())
            tahmini_maliyetler = []
            for lif_adi, lif_info in LIF_BOYA_UYUM.items():
                banyo = int(lif_info['banyo_orani'].split(':')[1])
                # Basit maliyet tahmini
                m_est = lif_info['sicaklik'] * 0.15 + banyo * 8 + lif_info['sure_dk'] * 0.5
                tahmini_maliyetler.append(m_est)

            fig_lif_m = go.Figure(go.Bar(
                x=lif_isimleri, y=tahmini_maliyetler,
                marker_color=['#00e676', '#58a6ff', '#d29922', '#00e676', '#f85149', '#58a6ff', '#00e676', '#00e676'],
                text=[f"₺{m:.0f}" for m in tahmini_maliyetler], textposition='auto'
            ))
            fig_lif_m.update_layout(
                paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                font=dict(color='#8b949e', family='Outfit'), height=350,
                xaxis=dict(gridcolor='#21262d', tickangle=45), yaxis=dict(gridcolor='#21262d', title='₺/100kg tahmini'),
                showlegend=False
            )
            st.plotly_chart(fig_lif_m, use_container_width=True)


    # ================================================================
    # TAB 3: AI LABEL
    # ================================================================
    with tab_label:
        st.markdown("<p class='section-header'>AI Label - Akilli Etiket Uretici</p>", unsafe_allow_html=True)

        sub_lbl1, sub_lbl2 = st.tabs(["Etiket Olustur", "Etiket Onizleme & PDF"])

        with sub_lbl1:
            st.markdown("""<div class="eng-card">
                <h3>🏷️ EU 1007/2011 Uyumlu Etiket Sistemi</h3>
                <p>Urun bilgilerini girin, sistem otomatik olarak yikama talimati, bilesen etiketi ve sertifika bilgilerini olusturacaktir.</p>
            </div>""", unsafe_allow_html=True)

            lb_c1, lb_c2 = st.columns(2)
            with lb_c1:
                st.markdown("**Urun Bilgileri**")
                lbl_urun = st.text_input("Urun Adi:", "Basic Crew Neck T-Shirt", key="lbl_urun")
                lbl_lot = st.text_input("Lot/Parti:", f"LOT-{datetime.now().strftime('%y%m%d')}", key="lbl_lot")
                lbl_marka = st.text_input("Marka:", secilen_firma, key="lbl_marka")
                lbl_ulke = st.selectbox("Uretim Ulkesi:", ["Turkiye", "Bangladesh", "Vietnam", "Cin", "Hindistan", "Portekiz", "Italya"], key="lbl_ulke")

                st.markdown("**Bilesen Oranlari (EU 1007/2011)**")
                bls1_ad = st.selectbox("Bilesen 1:", ["Pamuk", "Polyester", "Viskon", "Elastan", "Naylon", "Yun", "Ipek", "Liyosel", "Modal", "Keten", "Kenevir"], key="bls1_ad")
                bls1_oran = st.slider(f"{bls1_ad} %:", 0, 100, 95, key="bls1_o")
                bls2_ad = st.selectbox("Bilesen 2:", ["Elastan", "Polyester", "Pamuk", "Viskon", "Naylon", "Yun", "-"], key="bls2_ad")
                bls2_oran = 100 - bls1_oran if bls2_ad != "-" else 0

                if bls2_ad != "-":
                    st.caption(f"Bilesen: {bls1_oran}% {bls1_ad}, {bls2_oran}% {bls2_ad}")
                else:
                    st.caption(f"Bilesen: 100% {bls1_ad}")

            with lb_c2:
                st.markdown("**Bakim Talimatlari**")
                sec_yikama = st.selectbox("Yikama:", list(YIKAMA_TALIMATLARI.keys()), index=0, key="lbl_yik")
                sec_agartma = st.selectbox("Agartma:", [k for k in YIKAMA_TALIMATLARI.keys() if 'Agartma' in k or 'Klorlu' in k], key="lbl_agar")
                sec_kurutma = st.selectbox("Kurutma:", [k for k in YIKAMA_TALIMATLARI.keys() if 'Kurutma' in k or 'kurutma' in k.lower()], key="lbl_kur")
                sec_utu = st.selectbox("Utuleme:", [k for k in YIKAMA_TALIMATLARI.keys() if 'Utu' in k], key="lbl_utu")
                sec_kuru_tem = st.selectbox("Kuru Temizleme:", [k for k in YIKAMA_TALIMATLARI.keys() if 'Kuru' in k], key="lbl_kt")

                st.markdown("**Sertifikalar**")
                sertifikalar = st.multiselect("Gecerli Sertifikalar:", [
                    "OEKO-TEX Standard 100", "GOTS (Organik)", "GRS (Geri Donusum)",
                    "BCI (Better Cotton)", "ZDHC Level 3", "EU Ecolabel",
                    "Bluesign", "Fair Trade", "ISO 14001"
                ], default=["OEKO-TEX Standard 100"], key="lbl_sert")

        with sub_lbl2:
            st.markdown("<p class='section-header'>Etiket Onizleme</p>", unsafe_allow_html=True)

            # Bilesen metni
            if bls2_ad != "-" and bls2_oran > 0:
                bilesen_text = f"{bls1_oran}% {bls1_ad} / {bls2_oran}% {bls2_ad}"
            else:
                bilesen_text = f"100% {bls1_ad}"

            # Care semboller
            yikama_info = YIKAMA_TALIMATLARI[sec_yikama]
            agartma_info = YIKAMA_TALIMATLARI[sec_agartma]
            kurutma_info = YIKAMA_TALIMATLARI[sec_kurutma]
            utu_info = YIKAMA_TALIMATLARI[sec_utu]
            kt_info = YIKAMA_TALIMATLARI[sec_kuru_tem]

            sert_badges = " ".join([f"<span class='badge-ok'>{s}</span>" for s in sertifikalar])

            # Gorsel etiket
            st.markdown(f"""
            <div style="background: white; color: #111; border-radius: 12px; padding: 32px; max-width: 500px; margin: 0 auto; font-family: 'Outfit', sans-serif;">
                <div style="text-align: center; border-bottom: 2px solid #111; padding-bottom: 12px; margin-bottom: 16px;">
                    <h2 style="margin:0; color: #111; font-size: 1.3rem;">{lbl_marka}</h2>
                    <p style="margin:4px 0 0 0; color: #666; font-size: 0.85rem;">{lbl_urun}</p>
                </div>

                <div style="margin-bottom: 16px;">
                    <p style="font-weight: 700; margin: 0 0 4px 0; font-size: 0.9rem;">BILESEN / COMPOSITION</p>
                    <p style="margin: 0; font-size: 1.1rem; font-weight: 600;">{bilesen_text}</p>
                </div>

                <div style="margin-bottom: 16px;">
                    <p style="font-weight: 700; margin: 0 0 8px 0; font-size: 0.9rem;">BAKIM TALIMATLARI / CARE</p>
                    <div style="display: flex; gap: 16px; font-size: 1.4rem; justify-content: center; background: #f5f5f5; padding: 12px; border-radius: 8px;">
                        <span title="{yikama_info['aciklama']}">{yikama_info['sembol']}</span>
                        <span title="{agartma_info['aciklama']}">{agartma_info['sembol']}</span>
                        <span title="{kurutma_info['aciklama']}">{kurutma_info['sembol']}</span>
                        <span title="{utu_info['aciklama']}">{utu_info['sembol']}</span>
                        <span title="{kt_info['aciklama']}">{kt_info['sembol']}</span>
                    </div>
                    <div style="display: flex; gap: 8px; margin-top: 6px; font-size: 0.7rem; color: #888; justify-content: center;">
                        <span>{sec_yikama.split('(')[0].strip()}</span> |
                        <span>{sec_agartma.split('(')[0].strip()}</span> |
                        <span>{sec_kurutma.split('(')[0].strip()}</span> |
                        <span>{sec_utu.split('(')[0].strip()}</span> |
                        <span>{sec_kuru_tem.split('(')[0].strip()}</span>
                    </div>
                </div>

                <div style="margin-bottom: 16px;">
                    <p style="font-weight: 700; margin: 0 0 4px 0; font-size: 0.9rem;">URETIM / MADE IN</p>
                    <p style="margin: 0;">{lbl_ulke.upper()}</p>
                </div>

                <div style="margin-bottom: 12px;">
                    <p style="font-weight: 700; margin: 0 0 6px 0; font-size: 0.9rem;">SERTIFIKALAR</p>
                    <div style="display: flex; flex-wrap: wrap; gap: 6px;">
                        {"".join([f'<span style="background:#e8f5e9; color:#2e7d32; padding:3px 8px; border-radius:12px; font-size:0.75rem; font-weight:600;">{s}</span>' for s in sertifikalar])}
                    </div>
                </div>

                <div style="border-top: 1px solid #ddd; padding-top: 8px; display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-family: monospace; font-size: 0.75rem; color: #999;">LOT: {lbl_lot}</span>
                    <img src="https://api.qrserver.com/v1/create-qr-code/?size=60x60&data=https://dosab-textile-os.vercel.app/label/{lbl_lot}" style="border-radius: 4px;">
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("---")

            # Detay tablosu
            st.markdown("<p class='section-header'>Bakim Talimat Detaylari</p>", unsafe_allow_html=True)
            care_data = [
                {"Islem": "Yikama", "Talimat": sec_yikama, "Kod": yikama_info['kod'], "Aciklama": yikama_info['aciklama']},
                {"Islem": "Agartma", "Talimat": sec_agartma, "Kod": agartma_info['kod'], "Aciklama": agartma_info['aciklama']},
                {"Islem": "Kurutma", "Talimat": sec_kurutma, "Kod": kurutma_info['kod'], "Aciklama": kurutma_info['aciklama']},
                {"Islem": "Utuleme", "Talimat": sec_utu, "Kod": utu_info['kod'], "Aciklama": utu_info['aciklama']},
                {"Islem": "Kuru Temizleme", "Talimat": sec_kuru_tem, "Kod": kt_info['kod'], "Aciklama": kt_info['aciklama']},
            ]
            st.dataframe(pd.DataFrame(care_data), use_container_width=True, hide_index=True)


# ==============================================================================
# --- MODUL 6: WASTE ID & ATIK YONETIMI ---
# ==============================================================================
elif menu == "Waste ID":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🗑️ Waste ID & Atik Yonetimi</h1>", unsafe_allow_html=True)

    # Turkiye Atik Yonetimi Yonetmeligi - Atik Kodlari (EWC bazli)
    ATIK_KODLARI = {
        "04 02 10": {"tanim": "Dogal elyaf organik atiklari", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Geri Kazanim (R3)", "fiyat_ton": -200, "gk_potansiyel": True},
        "04 02 09": {"tanim": "Kompozit malzeme atiklari (emprenye tekstil, plastisol)", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Enerji Geri Kazanim (R1)", "fiyat_ton": 850, "gk_potansiyel": True},
        "04 02 15": {"tanim": "Bitim islemleri disindaki proseslerden kaynaklanan atiklar", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Geri Kazanim (R3)", "fiyat_ton": 450, "gk_potansiyel": True},
        "04 02 16*": {"tanim": "Tehlikeli madde iceren boyar maddeler ve pigmentler", "tehlike": "TEHLIKELI", "sinif": "A-I", "bertaraf": "Bertaraf (D10 - Yakmali)", "fiyat_ton": 3800, "gk_potansiyel": False},
        "04 02 19*": {"tanim": "Yerinde aritma camurlari (tehlikeli madde iceren)", "tehlike": "TEHLIKELI", "sinif": "A-I", "bertaraf": "Bertaraf (D9 - Fizikokimyasal)", "fiyat_ton": 4200, "gk_potansiyel": False},
        "04 02 20": {"tanim": "Yerinde aritma camurlari (tehlikesiz)", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Bertaraf (D1 - Depolama)", "fiyat_ton": 1200, "gk_potansiyel": False},
        "04 02 21": {"tanim": "Islenmemis tekstil elyafi atiklari", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Geri Kazanim (R3)", "fiyat_ton": -350, "gk_potansiyel": True},
        "04 02 22": {"tanim": "Islenmis tekstil elyafi atiklari", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Geri Kazanim (R3)", "fiyat_ton": -150, "gk_potansiyel": True},
        "06 01 01*": {"tanim": "Sulfurik asit ve sulfuroz asit", "tehlike": "TEHLIKELI", "sinif": "A-I", "bertaraf": "Bertaraf (D9)", "fiyat_ton": 5500, "gk_potansiyel": False},
        "06 02 01*": {"tanim": "Kalsiyum hidroksit", "tehlike": "TEHLIKELI", "sinif": "A-I", "bertaraf": "Bertaraf (D9)", "fiyat_ton": 4800, "gk_potansiyel": False},
        "07 07 01*": {"tanim": "Su bazli yikama sivilari ve ana cozeltiler", "tehlike": "TEHLIKELI", "sinif": "A-I", "bertaraf": "Bertaraf (D9)", "fiyat_ton": 3500, "gk_potansiyel": False},
        "15 01 01": {"tanim": "Kagit ve karton ambalaj", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Geri Kazanim (R3)", "fiyat_ton": -450, "gk_potansiyel": True},
        "15 01 02": {"tanim": "Plastik ambalaj", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Geri Kazanim (R3)", "fiyat_ton": -600, "gk_potansiyel": True},
        "19 08 05": {"tanim": "Kentsel atik su aritma camurlari", "tehlike": "Tehlikesiz", "sinif": "A-II", "bertaraf": "Bertaraf (D8)", "fiyat_ton": 950, "gk_potansiyel": False},
    }

    tab_w1, tab_w2, tab_w3 = st.tabs(["Atik Kayit & Siniflandirma", "Tasima & Bertaraf Takip", "Maliyet Analizi"])

    with tab_w1:
        st.markdown("""<div class="eng-card">
            <h3>📋 Atik Kimlik Kayit Sistemi</h3>
            <p>Atik Yonetimi Yonetmeligi'ne (R.G. 02.04.2015/29314) uygun atik siniflandirma ve kayit sistemi.
            Atik kodlari Avrupa Atik Katalogu (EWC) bazlidir.</p>
        </div>""", unsafe_allow_html=True)

        wc1, wc2 = st.columns([1, 1])
        with wc1:
            atik_kodu = st.selectbox("Atik Kodu (EWC):",
                [f"{kod} - {info['tanim']}" for kod, info in ATIK_KODLARI.items()], key="w_kod")
            secili_kod = atik_kodu.split(" - ")[0]
            atik_info = ATIK_KODLARI[secili_kod]

            atik_miktar = st.number_input("Miktar (kg):", value=500, step=50, key="w_miktar")
            atik_kaynak = st.selectbox("Kaynak Proses:", ["Boya Hazirlama", "Boyama", "Yikama", "Bitim/Apre", "Baski", "Konfeksiyon Kesim", "Ambalaj", "Aritma Tesisi", "Genel Uretim"], key="w_kaynak")
            atik_tarih = st.date_input("Tarih:", datetime.now(), key="w_tarih")
            depo_alani = st.selectbox("Gecici Depolama Alani:", ["Depo A - Tehlikesiz", "Depo B - Tehlikeli", "Acik Alan - Hurda", "Tank - Sivi Atik"], key="w_depo")

        with wc2:
            # Otomatik siniflandirma gosterimi
            tehlike_renk = "#f85149" if atik_info['tehlike'] == "TEHLIKELI" else "#00e676"
            st.markdown(f"""<div class="eng-card">
                <h3>Atik Kimlik Karti</h3>
                <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Atik Kodu</td><td style='text-align:right; font-family: JetBrains Mono; font-weight:700;'>{secili_kod}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Tanim</td><td style='text-align:right;'>{atik_info['tanim']}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Tehlike Sinifi</td><td style='text-align:right; color:{tehlike_renk}; font-weight:700;'>{atik_info['tehlike']}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Atik Sinifi</td><td style='text-align:right;'>{atik_info['sinif']}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Bertaraf Yontemi</td><td style='text-align:right;'>{atik_info['bertaraf']}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Geri Kazanim</td><td style='text-align:right;'>{'✅ Mumkun' if atik_info['gk_potansiyel'] else '❌ Uygun Degil'}</td></tr>
                </table>
            </div>""", unsafe_allow_html=True)

            if atik_info['tehlike'] == "TEHLIKELI":
                st.markdown("""<div class="alert-box">
                    <strong style="color: #f85149;">🚨 TEHLIKELI ATIK UYARISI</strong><br>
                    <span style="color: #e6edf3;">Bu atik tehlikeli sinifta yer almaktadir. Lisansli tasima araci ve lisansli bertaraf tesisi zorunludur.
                    MOTAT (Mobil Atik Takip Sistemi) kaydi mecburidir.</span>
                </div>""", unsafe_allow_html=True)

        if st.button("💾 Atik Kaydini Olustur", key="btn_atik_kayit", use_container_width=True):
            kayit = {
                "id": f"WID-{datetime.now().strftime('%y%m%d%H%M')}",
                "kod": secili_kod,
                "tanim": atik_info['tanim'],
                "tehlike": atik_info['tehlike'],
                "miktar_kg": atik_miktar,
                "kaynak": atik_kaynak,
                "tarih": str(atik_tarih),
                "depo": depo_alani,
                "durum": "Depoda Bekliyor",
                "bertaraf": atik_info['bertaraf']
            }
            st.session_state.atik_kayitlari.append(kayit)
            st.success(f"Atik kaydi olusturuldu: {kayit['id']}")

        # Kayitli atiklar
        if st.session_state.atik_kayitlari:
            st.markdown("<p class='section-header'>Kayitli Atiklar</p>", unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(st.session_state.atik_kayitlari), use_container_width=True, hide_index=True)

    with tab_w2:
        st.markdown("<p class='section-header'>Tasima & Bertaraf Surec Takibi</p>", unsafe_allow_html=True)

        if st.session_state.atik_kayitlari:
            secili_atik = st.selectbox("Atik Kaydi:", [f"{a['id']} - {a['tanim']} ({a['miktar_kg']}kg)" for a in st.session_state.atik_kayitlari], key="w_sec_atik")
            secili_atik_id = secili_atik.split(" - ")[0]

            tc1, tc2 = st.columns(2)
            with tc1:
                tasiyici = st.text_input("Lisansli Tasiyici Firma:", "Cevre Lojistik A.S.", key="w_tasiyici")
                plaka = st.text_input("Arac Plakasi:", "16 ABC 123", key="w_plaka")
                tasima_tarihi = st.date_input("Tasima Tarihi:", datetime.now(), key="w_tasima_tarih")
            with tc2:
                bertaraf_tesis = st.text_input("Bertaraf/GK Tesisi:", "DOSAB Geri Kazanim Merkezi", key="w_bertaraf")
                motat_no = st.text_input("MOTAT Kayit No:", f"MOT-{datetime.now().strftime('%Y%m%d')}-001", key="w_motat")
                bertaraf_yontem = st.selectbox("Bertaraf Yontemi:", ["R1 - Enerji Geri Kazanim", "R3 - Malzeme Geri Kazanim", "R4 - Metal Geri Kazanim",
                    "D1 - Depolama", "D9 - Fizikokimyasal Islem", "D10 - Yakma"], key="w_yontem")

            if st.button("📦 Sevkiyat Olustur", key="btn_sevk"):
                for a in st.session_state.atik_kayitlari:
                    if a['id'] == secili_atik_id:
                        a['durum'] = "Sevk Edildi"
                        a['tasiyici'] = tasiyici
                        a['plaka'] = plaka
                        a['motat'] = motat_no
                st.success(f"Sevkiyat olusturuldu. MOTAT No: {motat_no}")

            # Surec akisi
            st.markdown("<p class='section-header'>Atik Yonetim Surec Akisi</p>", unsafe_allow_html=True)
            durum_sayac = {}
            for a in st.session_state.atik_kayitlari:
                d = a.get('durum', 'Depoda Bekliyor')
                durum_sayac[d] = durum_sayac.get(d, 0) + 1

            asamalar = ["Depoda Bekliyor", "Sevk Edildi", "Bertaraf Edildi", "Belgelendi"]
            degerler = [durum_sayac.get(a, 0) for a in asamalar]

            fig_atik_funnel = go.Figure(go.Funnel(
                y=asamalar, x=[max(1, d) for d in degerler],
                marker=dict(color=['#d29922', '#58a6ff', '#00e676', '#00e676']),
                textinfo="value+text"
            ))
            fig_atik_funnel.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                          font=dict(color='#8b949e', family='Outfit'), height=300)
            st.plotly_chart(fig_atik_funnel, use_container_width=True)
        else:
            st.info("Henuz atik kaydi bulunmamaktadir. 'Atik Kayit' sekmesinden baslayabilirsiniz.")

    with tab_w3:
        st.markdown("<p class='section-header'>Atik Maliyet Analizi: Bertaraf vs Geri Kazanim</p>", unsafe_allow_html=True)

        # Tum atik kodlari icin maliyet karsilastirma
        maliyet_data = []
        for kod, info in ATIK_KODLARI.items():
            fiyat = info['fiyat_ton']
            tip = "Gelir (GK)" if fiyat < 0 else "Maliyet (Bertaraf)"
            maliyet_data.append({
                "Kod": kod,
                "Tanim": info['tanim'][:40] + "...",
                "Tehlike": info['tehlike'],
                "Yontem": info['bertaraf'],
                "TL/Ton": fiyat,
                "Tip": tip
            })

        maliyet_df = pd.DataFrame(maliyet_data)
        st.dataframe(maliyet_df, use_container_width=True, hide_index=True)

        # Gorsel karsilastirma
        fig_wm = go.Figure()
        gelir_kodlar = maliyet_df[maliyet_df['TL/Ton'] < 0]
        maliyet_kodlar = maliyet_df[maliyet_df['TL/Ton'] >= 0]

        fig_wm.add_trace(go.Bar(x=gelir_kodlar['Kod'], y=gelir_kodlar['TL/Ton'].abs(), name='Geri Kazanim Geliri', marker_color='#00e676'))
        fig_wm.add_trace(go.Bar(x=maliyet_kodlar['Kod'], y=maliyet_kodlar['TL/Ton'], name='Bertaraf Maliyeti', marker_color='#f85149'))
        fig_wm.update_layout(barmode='group', paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                             font=dict(color='#8b949e', family='Outfit'), height=400,
                             xaxis=dict(gridcolor='#21262d', tickangle=45), yaxis=dict(gridcolor='#21262d', title='TL/Ton'),
                             legend=dict(orientation='h', y=-0.25))
        st.plotly_chart(fig_wm, use_container_width=True)

        # Aylik ozet hesaplama
        if st.session_state.atik_kayitlari:
            st.markdown("<p class='section-header'>Aylik Atik Maliyet Ozeti</p>", unsafe_allow_html=True)
            toplam_gelir = 0
            toplam_maliyet = 0
            for a in st.session_state.atik_kayitlari:
                kod = a['kod']
                if kod in ATIK_KODLARI:
                    fiyat_ton = ATIK_KODLARI[kod]['fiyat_ton']
                    tutar = (a['miktar_kg'] / 1000) * fiyat_ton
                    if tutar < 0:
                        toplam_gelir += abs(tutar)
                    else:
                        toplam_maliyet += tutar

            wm1, wm2, wm3 = st.columns(3)
            wm1.metric("Geri Kazanim Geliri", f"₺{toplam_gelir:,.0f}")
            wm2.metric("Bertaraf Maliyeti", f"₺{toplam_maliyet:,.0f}")
            net = toplam_gelir - toplam_maliyet
            wm3.metric("Net", f"₺{net:,.0f}", delta="Kar" if net > 0 else "Zarar")


# ==============================================================================
# --- MODUL 7: HEAT RECOVERY & ISI GERI KAZANIM ---
# ==============================================================================
elif menu == "Heat Recovery":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🔥 Heat Recovery & Isi Geri Kazanim</h1>", unsafe_allow_html=True)

    # Isil akim veritabani
    ISIL_AKIMLAR = {
        "Boya Kazani Atik Suyu": {"sicaklik_in": 95, "sicaklik_out": 40, "debi_m3h": 8, "cp": 4.18, "tip": "Sicak"},
        "Ramoz Baca Gazi": {"sicaklik_in": 180, "sicaklik_out": 120, "debi_m3h": 15000, "cp": 1.005, "tip": "Sicak"},
        "Yikama Hatti Atik Suyu": {"sicaklik_in": 70, "sicaklik_out": 35, "debi_m3h": 12, "cp": 4.18, "tip": "Sicak"},
        "Buharlama Kondens": {"sicaklik_in": 105, "sicaklik_out": 80, "debi_m3h": 3, "cp": 4.18, "tip": "Sicak"},
        "Kompressor Sogutma Suyu": {"sicaklik_in": 55, "sicaklik_out": 35, "debi_m3h": 5, "cp": 4.18, "tip": "Sicak"},
        "Taze Su (Boyama icin)": {"sicaklik_in": 15, "sicaklik_out": 60, "debi_m3h": 8, "cp": 4.18, "tip": "Soguk"},
        "Taze Su (Yikama icin)": {"sicaklik_in": 15, "sicaklik_out": 45, "debi_m3h": 12, "cp": 4.18, "tip": "Soguk"},
        "Taze Hava (Ramoz)": {"sicaklik_in": 20, "sicaklik_out": 80, "debi_m3h": 12000, "cp": 1.005, "tip": "Soguk"},
        "Kazan Besleme Suyu": {"sicaklik_in": 20, "sicaklik_out": 90, "debi_m3h": 4, "cp": 4.18, "tip": "Soguk"},
    }

    ESANJOR_TIPLERI = {
        "Plakali Esanjor (Alfa Laval M-serisi)": {"verim": 0.85, "fiyat_kw": 45, "bakim_yil": 2500, "omur_yil": 15, "uygun": "Sivi-Sivi",
            "malzeme": "AISI 316L", "max_sicaklik": 180, "max_basinc": 16, "min_yaklasma": 3, "marka": "Alfa Laval / GEA / APV"},
        "Borulu Esanjor (Shell & Tube)": {"verim": 0.70, "fiyat_kw": 35, "bakim_yil": 1800, "omur_yil": 20, "uygun": "Sivi-Sivi / Buhar",
            "malzeme": "Karbon Celik / SS304", "max_sicaklik": 350, "max_basinc": 40, "min_yaklasma": 8, "marka": "Koch Heat Transfer / Hisaka"},
        "Hava-Hava Ekonomizer": {"verim": 0.60, "fiyat_kw": 55, "bakim_yil": 3500, "omur_yil": 12, "uygun": "Gaz-Gaz",
            "malzeme": "Aluminyum / Galvaniz", "max_sicaklik": 250, "max_basinc": 0.5, "min_yaklasma": 15, "marka": "Hamon / Kelvion"},
        "Isil Tekerlek (Rotary Wheel)": {"verim": 0.75, "fiyat_kw": 65, "bakim_yil": 4000, "omur_yil": 10, "uygun": "Gaz-Gaz",
            "malzeme": "Aluminyum Honeycomb", "max_sicaklik": 200, "max_basinc": 0.3, "min_yaklasma": 5, "marka": "Munters / Heatex / Klingenburg"},
        "Kondens Geri Kazanim": {"verim": 0.90, "fiyat_kw": 30, "bakim_yil": 1500, "omur_yil": 20, "uygun": "Buhar/Kondens",
            "malzeme": "SS316L", "max_sicaklik": 200, "max_basinc": 16, "min_yaklasma": 2, "marka": "Spirax Sarco / TLV / Armstrong"},
        "Isil Boru (Heat Pipe)": {"verim": 0.78, "fiyat_kw": 70, "bakim_yil": 1200, "omur_yil": 25, "uygun": "Gaz-Gaz / Sivi-Gaz",
            "malzeme": "Bakir / SS304", "max_sicaklik": 300, "max_basinc": 2, "min_yaklasma": 10, "marka": "Aavid / Fujikura"},
    }

    tab_h1, tab_h2, tab_h3 = st.tabs(["Geri Kazanim Potansiyeli", "Esanjor Boyutlandirma & ROI", "Pinch Analizi"])

    with tab_h1:
        st.markdown("""<div class="eng-card">
            <h3>🌡️ Isil Akim Envanterin ve Geri Kazanim Potansiyeli</h3>
            <p>Fabrikanizda mevcut sicak ve soguk akimlari tanimlayarak, geri kazanilabilir isi enerjisini hesaplayin.</p>
        </div>""", unsafe_allow_html=True)

        secili_sicak = st.multiselect("Sicak Akimlar (Kaynak):", [k for k, v in ISIL_AKIMLAR.items() if v['tip'] == 'Sicak'],
                                       default=["Boya Kazani Atik Suyu", "Ramoz Baca Gazi"], key="hr_sicak")
        secili_soguk = st.multiselect("Soguk Akimlar (Hedef):", [k for k, v in ISIL_AKIMLAR.items() if v['tip'] == 'Soguk'],
                                       default=["Taze Su (Boyama icin)", "Taze Hava (Ramoz)"], key="hr_soguk")

        # Potansiyel hesaplama
        st.markdown("<p class='section-header'>Isil Geri Kazanim Potansiyeli</p>", unsafe_allow_html=True)

        toplam_sicak_kw = 0
        toplam_soguk_kw = 0
        akimlar_data = []

        for akim_adi in secili_sicak:
            a = ISIL_AKIMLAR[akim_adi]
            delta_t = a['sicaklik_in'] - a['sicaklik_out']
            if a['cp'] > 2:  # sivi (su)
                q_kw = a['debi_m3h'] * 1000 * a['cp'] * delta_t / 3600
            else:  # gaz (hava)
                q_kw = a['debi_m3h'] * 1.2 * a['cp'] * delta_t / 3600
            toplam_sicak_kw += q_kw
            akimlar_data.append({"Akim": akim_adi, "Tip": "Sicak", "T_in": f"{a['sicaklik_in']}°C", "T_out": f"{a['sicaklik_out']}°C",
                                 "Debi": f"{a['debi_m3h']} {'m3/h' if a['cp'] > 2 else 'Nm3/h'}", "Q (kW)": f"{q_kw:,.1f}"})

        for akim_adi in secili_soguk:
            a = ISIL_AKIMLAR[akim_adi]
            delta_t = a['sicaklik_out'] - a['sicaklik_in']
            if a['cp'] > 2:
                q_kw = a['debi_m3h'] * 1000 * a['cp'] * delta_t / 3600
            else:
                q_kw = a['debi_m3h'] * 1.2 * a['cp'] * delta_t / 3600
            toplam_soguk_kw += q_kw
            akimlar_data.append({"Akim": akim_adi, "Tip": "Soguk", "T_in": f"{a['sicaklik_in']}°C", "T_out": f"{a['sicaklik_out']}°C",
                                 "Debi": f"{a['debi_m3h']} {'m3/h' if a['cp'] > 2 else 'Nm3/h'}", "Q (kW)": f"{q_kw:,.1f}"})

        st.dataframe(pd.DataFrame(akimlar_data), use_container_width=True, hide_index=True)

        geri_kazanim_kw = min(toplam_sicak_kw, toplam_soguk_kw) * 0.75  # %75 pratik verim
        gaz_tasarruf_m3h = geri_kazanim_kw * 3600 / (8250 * 1000)  # m3 dogalgaz/saat
        gaz_tasarruf_ay = gaz_tasarruf_m3h * 16 * 26  # 16 saat/gun, 26 gun/ay
        para_tasarruf = gaz_tasarruf_ay * ENERJI_FIYAT['dogalgaz_tl_m3']

        hk1, hk2, hk3, hk4 = st.columns(4)
        hk1.metric("Toplam Sicak Kaynak", f"{toplam_sicak_kw:,.0f} kW")
        hk2.metric("Toplam Soguk Talep", f"{toplam_soguk_kw:,.0f} kW")
        hk3.metric("Geri Kazanilabilir", f"{geri_kazanim_kw:,.0f} kW")
        hk4.metric("Aylik Tasarruf", f"₺{para_tasarruf:,.0f}", delta=f"{gaz_tasarruf_ay:,.0f} m3 dogalgaz")

    with tab_h2:
        st.markdown("<p class='section-header'>Esanjor Boyutlandirma & Yatirim Analizi</p>", unsafe_allow_html=True)

        ec1, ec2 = st.columns(2)
        with ec1:
            esanjor_tipi = st.selectbox("Esanjor Tipi:", list(ESANJOR_TIPLERI.keys()), key="hr_esanjor")
            hedef_kapasite = st.number_input("Hedef Kapasite (kW):", value=int(geri_kazanim_kw) if geri_kazanim_kw > 0 else 200, step=50, key="hr_kap")
            calisma_saat = st.slider("Yillik Calisma (saat):", 2000, 8000, 5000, key="hr_saat")

        with ec2:
            e_info = ESANJOR_TIPLERI[esanjor_tipi]
            yatirim = hedef_kapasite * e_info['fiyat_kw']
            yillik_tasarruf_kwh = hedef_kapasite * calisma_saat * e_info['verim']
            yillik_gaz_m3 = yillik_tasarruf_kwh * 3600 / (8250 * 1000)
            yillik_para = yillik_gaz_m3 * ENERJI_FIYAT['dogalgaz_tl_m3']
            yillik_net = yillik_para - e_info['bakim_yil']
            roi_yil = (yatirim * ENERJI_FIYAT['eur_tl']) / yillik_net if yillik_net > 0 else 99

            st.markdown(f"""<div class="eng-card">
                <h3>🔧 {esanjor_tipi} Teknik Ozet</h3>
                <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Isil Verim</td><td style='text-align:right; font-weight:600;'>%{e_info['verim']*100:.0f}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Uygun Ortam</td><td style='text-align:right;'>{e_info['uygun']}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Malzeme</td><td style='text-align:right;'>{e_info.get('malzeme', '-')}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Maks. Sicaklik</td><td style='text-align:right;'>{e_info.get('max_sicaklik', '-')}°C</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Maks. Basinc</td><td style='text-align:right;'>{e_info.get('max_basinc', '-')} bar</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Min. Yaklasma (ΔT)</td><td style='text-align:right;'>{e_info.get('min_yaklasma', '-')}°C</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Marka/Ureticiler</td><td style='text-align:right; font-size:0.85rem;'>{e_info.get('marka', '-')}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Tahmini Omur</td><td style='text-align:right;'>{e_info['omur_yil']} yil</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Yillik Bakim</td><td style='text-align:right;'>€{e_info['bakim_yil']:,}</td></tr>
                    <tr><td colspan='2'><hr style='border-color:#21262d;'></td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Yatirim Bedeli</td><td style='text-align:right; color:#d29922; font-weight:700;'>€{yatirim:,.0f}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Yillik Gaz Tasarrufu</td><td style='text-align:right;'>{yillik_gaz_m3:,.0f} m3</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Yillik Net Tasarruf</td><td style='text-align:right; color:#00e676; font-weight:700;'>₺{yillik_net:,.0f}</td></tr>
                    <tr><td style='color:#8b949e; padding:5px 0;'>Amortisman</td><td style='text-align:right; font-weight:700;'>{roi_yil:.1f} yil</td></tr>
                </table>
            </div>""", unsafe_allow_html=True)

        # ROI zaman cizgisi
        yillar_roi = list(range(0, e_info['omur_yil'] + 1))
        kumulatif_tasarruf = [yillik_net * y for y in yillar_roi]
        yatirim_tl = yatirim * ENERJI_FIYAT['eur_tl']

        fig_roi = go.Figure()
        fig_roi.add_trace(go.Scatter(x=yillar_roi, y=kumulatif_tasarruf, mode='lines+markers',
                                     line=dict(color='#00e676', width=3), fill='tozeroy',
                                     fillcolor='rgba(0,230,118,0.1)', name='Kumulatif Tasarruf'))
        fig_roi.add_hline(y=yatirim_tl, line_dash="dash", line_color="#f85149",
                          annotation_text=f"Yatirim: ₺{yatirim_tl:,.0f}")
        fig_roi.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                              font=dict(color='#8b949e', family='Outfit'), height=350,
                              xaxis=dict(title='Yil', gridcolor='#21262d'),
                              yaxis=dict(title='Kumulatif Tasarruf (TL)', gridcolor='#21262d'))
        st.plotly_chart(fig_roi, use_container_width=True)

    with tab_h3:
        st.markdown("<p class='section-header'>Pinch Analizi (Sicak/Soguk Akim Eslesmesi)</p>", unsafe_allow_html=True)
        st.markdown("""<div class="eng-card">
            <h3>📊 Kompozit Egri Analizi</h3>
            <p>Pinch analizi, fabrikanizin minimum enerji gereksinimini (MER) belirleyerek
            isil entegrasyon potansiyelini maksimize eder. Delta T_min = 10°C varsayilmistir.</p>
        </div>""", unsafe_allow_html=True)

        delta_t_min = st.slider("Delta T_min (°C):", 5, 30, 10, key="hr_dtmin")

        # Sicak ve soguk kompozit egrileri olustur
        sicak_noktalar = []
        soguk_noktalar = []

        for akim_adi in secili_sicak:
            a = ISIL_AKIMLAR[akim_adi]
            sicak_noktalar.append((a['sicaklik_in'], a['sicaklik_out']))

        for akim_adi in secili_soguk:
            a = ISIL_AKIMLAR[akim_adi]
            soguk_noktalar.append((a['sicaklik_in'], a['sicaklik_out']))

        if sicak_noktalar and soguk_noktalar:
            # Basitlestirilmis kompozit egri
            sicak_temps = sorted(set([t for pair in sicak_noktalar for t in pair]), reverse=True)
            soguk_temps = sorted(set([t for pair in soguk_noktalar for t in pair]))

            sicak_q = list(np.linspace(0, toplam_sicak_kw, len(sicak_temps)))
            soguk_q = list(np.linspace(0, toplam_soguk_kw, len(soguk_temps)))

            fig_pinch = go.Figure()
            fig_pinch.add_trace(go.Scatter(x=sicak_q, y=sicak_temps, mode='lines+markers',
                                           line=dict(color='#f85149', width=3), name='Sicak Kompozit'))
            fig_pinch.add_trace(go.Scatter(x=soguk_q, y=soguk_temps, mode='lines+markers',
                                           line=dict(color='#58a6ff', width=3), name='Soguk Kompozit'))

            # Pinch noktasi isareti
            pinch_temp = min([t[1] for t in sicak_noktalar]) + delta_t_min
            fig_pinch.add_hline(y=pinch_temp, line_dash="dot", line_color="#d29922",
                               annotation_text=f"Pinch Noktasi: ~{pinch_temp}°C")

            fig_pinch.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                    font=dict(color='#8b949e', family='Outfit'), height=450,
                                    xaxis=dict(title='Isil Yuk (kW)', gridcolor='#21262d'),
                                    yaxis=dict(title='Sicaklik (°C)', gridcolor='#21262d'),
                                    legend=dict(orientation='h', y=-0.15))
            st.plotly_chart(fig_pinch, use_container_width=True)

            # Sonuc ozeti
            pinch_c1, pinch_c2, pinch_c3 = st.columns(3)
            min_isitma = max(0, toplam_soguk_kw - toplam_sicak_kw)
            min_sogutma = max(0, toplam_sicak_kw - toplam_soguk_kw)
            pinch_c1.metric("Min. Isitma Gereksinimi", f"{min_isitma:,.0f} kW")
            pinch_c2.metric("Min. Sogutma Gereksinimi", f"{min_sogutma:,.0f} kW")
            pinch_c3.metric("Pinch Noktasi", f"~{pinch_temp:.0f} °C")
        else:
            st.warning("Pinch analizi icin en az 1 sicak ve 1 soguk akim secmelisiniz (ilk sekmede).")


# ==============================================================================
# --- MODUL 8: ENERGY VARDIYA TAKIP ---
# ==============================================================================
elif menu == "Energy Vardiya":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>⚡ Energy Vardiya Takip Sistemi</h1>", unsafe_allow_html=True)

    tab_ev1, tab_ev2, tab_ev3 = st.tabs(["Vardiya Veri Girisi", "Performans Analizi", "Trend & Alarm"])

    with tab_ev1:
        st.markdown("""<div class="eng-card">
            <h3>📊 Vardiya Bazli Enerji Tuketim Kaydi</h3>
            <p>Her vardiya sonunda sayac degerlerini girerek tuketimi kaydedin.
            Sistem otomatik olarak makine bazli dagilim ve performans skoru hesaplar.</p>
        </div>""", unsafe_allow_html=True)

        vc1, vc2 = st.columns(2)
        with vc1:
            vardiya_tarih = st.date_input("Tarih:", datetime.now(), key="ev_tarih")
            vardiya_no = st.selectbox("Vardiya:", ["A Vardiyasi (06:00-14:00)", "B Vardiyasi (14:00-22:00)", "C Vardiyasi (22:00-06:00)"], key="ev_vrd")
            vardiya_sef = st.text_input("Vardiya Sefi:", "Mehmet Usta", key="ev_sef")

        with vc2:
            el_sayac_bas = st.number_input("Elektrik Sayac Baslangic (kWh):", value=145200, step=100, key="ev_el_bas")
            el_sayac_son = st.number_input("Elektrik Sayac Bitis (kWh):", value=148750, step=100, key="ev_el_son")
            gaz_sayac_bas = st.number_input("Dogalgaz Sayac Baslangic (m3):", value=52300, step=50, key="ev_gaz_bas")
            gaz_sayac_son = st.number_input("Dogalgaz Sayac Bitis (m3):", value=52890, step=50, key="ev_gaz_son")
            su_sayac_bas = st.number_input("Su Sayac Baslangic (m3):", value=8400, step=10, key="ev_su_bas")
            su_sayac_son = st.number_input("Su Sayac Bitis (m3):", value=8520, step=10, key="ev_su_son")

        # Makine bazli calisma durumu
        st.markdown("<p class='section-header'>Makine Calisma Durumu</p>", unsafe_allow_html=True)
        makine_cols = st.columns(4)
        makine_saatler = {}
        for i, (makine, specs) in enumerate(MAKINE_PARKURU.items()):
            col_idx = i % 4
            with makine_cols[col_idx]:
                saat = st.number_input(f"{makine[:20]}...", min_value=0.0, max_value=8.0, value=6.0, step=0.5, key=f"ev_m_{i}")
                makine_saatler[makine] = saat

        # Hesaplama
        el_tuketim = el_sayac_son - el_sayac_bas
        gaz_tuketim = gaz_sayac_son - gaz_sayac_bas
        su_tuketim = su_sayac_son - su_sayac_bas

        # TOU (Zamana Bagli Tarife) hesabi
        vardiya_kisa = vardiya_no.split(" ")[0]
        if vardiya_kisa == "A":  # 06:00-14:00 -> tamami gunduz
            tou_dagilim = {"gun": 1.0, "puant": 0.0, "gece": 0.0}
        elif vardiya_kisa == "B":  # 14:00-22:00 -> 3h gunduz + 5h puant
            tou_dagilim = {"gun": 0.375, "puant": 0.625, "gece": 0.0}
        else:  # C 22:00-06:00 -> tamami gece
            tou_dagilim = {"gun": 0.0, "puant": 0.0, "gece": 1.0}

        el_maliyet_tou = 0
        tou_detay = []
        for donem, oran in tou_dagilim.items():
            kwh_donem = el_tuketim * oran
            birim_fiyat = ENERJI_FIYAT['elektrik_tl_kwh'] * TOU_TARIFE[donem]['carpan']
            maliyet_donem = kwh_donem * birim_fiyat
            el_maliyet_tou += maliyet_donem
            if oran > 0:
                tou_detay.append({"Donem": TOU_TARIFE[donem]['aciklama'], "Saat": TOU_TARIFE[donem]['saat'],
                                  "Carpan": f"x{TOU_TARIFE[donem]['carpan']}", "kWh": f"{kwh_donem:,.0f}",
                                  "Birim Fiyat": f"₺{birim_fiyat:.2f}", "Maliyet": f"₺{maliyet_donem:,.0f}"})

        el_maliyet = el_maliyet_tou  # TOU bazli
        gaz_maliyet = gaz_tuketim * ENERJI_FIYAT['dogalgaz_tl_m3']
        su_maliyet = su_tuketim * ENERJI_FIYAT['su_tl_m3']
        toplam_maliyet_v = el_maliyet + gaz_maliyet + su_maliyet

        # Reaktif Guc Analizi
        cos_phi = st.slider("Guc Faktoru (cos φ):", 0.70, 1.00, 0.92, 0.01, key="ev_cos_phi")
        aktif_guc_kw = el_tuketim / 8  # 8 saatlik vardiya
        reaktif_guc_kvar = aktif_guc_kw * np.tan(np.arccos(cos_phi))
        gorunen_guc_kva = aktif_guc_kw / cos_phi

        # Ceza hesabi
        reaktif_ceza = 0
        if cos_phi < REAKTIF_GUC['ceza_esik_cos_phi']:
            reaktif_ceza = el_maliyet * REAKTIF_GUC['enduktif_ceza_oran']
        toplam_maliyet_v += reaktif_ceza

        # Kompanzasyon onerisi
        hedef_kvar = aktif_guc_kw * (np.tan(np.arccos(cos_phi)) - np.tan(np.arccos(REAKTIF_GUC['hedef_cos_phi'])))
        kompanzasyon_yatirim = max(0, hedef_kvar) * REAKTIF_GUC['kompanzasyon_pano_fiyat_kvar'] * ENERJI_FIYAT['eur_tl']

        # Teorik tuketim hesapla
        teorik_el = sum([MAKINE_PARKURU[m]['el_kw'] * s for m, s in makine_saatler.items()])
        verimlilik_skoru = min(100, (teorik_el / el_tuketim * 100)) if el_tuketim > 0 else 0

        st.markdown("---")
        vm1, vm2, vm3, vm4, vm5 = st.columns(5)
        vm1.metric("Elektrik (TOU)", f"{el_tuketim:,.0f} kWh", f"₺{el_maliyet:,.0f}")
        vm2.metric("Dogalgaz", f"{gaz_tuketim:,.0f} m3", f"₺{gaz_maliyet:,.0f}")
        vm3.metric("Su", f"{su_tuketim:,.0f} m3", f"₺{su_maliyet:,.0f}")
        vm4.metric("Toplam Maliyet", f"₺{toplam_maliyet_v:,.0f}", delta=f"Ceza: ₺{reaktif_ceza:,.0f}" if reaktif_ceza > 0 else None)
        vm5.metric("Verimlilik Skoru", f"%{verimlilik_skoru:.0f}")

        # TOU detay tablosu
        if tou_detay:
            st.markdown("<p class='section-header'>TOU Tarife Detayi</p>", unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(tou_detay), use_container_width=True, hide_index=True)

        # Reaktif guc karti
        st.markdown(f"""<div class="eng-card">
            <h3>⚡ Reaktif Guc Analizi</h3>
            <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                <tr><td style='color:#8b949e; padding:4px 0;'>Guc Faktoru (cos φ)</td><td style='text-align:right; color:{"#00e676" if cos_phi >= 0.98 else "#d29922" if cos_phi >= 0.90 else "#f85149"};'>{cos_phi:.2f}</td></tr>
                <tr><td style='color:#8b949e; padding:4px 0;'>Aktif Guc</td><td style='text-align:right;'>{aktif_guc_kw:,.0f} kW</td></tr>
                <tr><td style='color:#8b949e; padding:4px 0;'>Reaktif Guc</td><td style='text-align:right;'>{reaktif_guc_kvar:,.0f} kVAr</td></tr>
                <tr><td style='color:#8b949e; padding:4px 0;'>Gorunen Guc</td><td style='text-align:right;'>{gorunen_guc_kva:,.0f} kVA</td></tr>
                <tr><td style='color:#8b949e; padding:4px 0;'>Reaktif Ceza</td><td style='text-align:right; color:#f85149;'>₺{reaktif_ceza:,.0f}/vardiya</td></tr>
                <tr><td style='color:#8b949e; padding:4px 0;'>Kompanzasyon Gerekli</td><td style='text-align:right;'>{max(0, hedef_kvar):,.0f} kVAr</td></tr>
                <tr><td style='color:#8b949e; padding:4px 0;'>Pano Yatirim Tahmini</td><td style='text-align:right;'>₺{kompanzasyon_yatirim:,.0f}</td></tr>
            </table>
        </div>""", unsafe_allow_html=True)

        if st.button("💾 Vardiya Kaydini Olustur", key="btn_vardiya", use_container_width=True):
            kayit = {
                "tarih": str(vardiya_tarih),
                "vardiya": vardiya_no.split(" ")[0],
                "sef": vardiya_sef,
                "elektrik_kwh": el_tuketim,
                "dogalgaz_m3": gaz_tuketim,
                "su_m3": su_tuketim,
                "maliyet_tl": round(toplam_maliyet_v),
                "verimlilik": round(verimlilik_skoru, 1),
                "el_maliyet": round(el_maliyet),
                "gaz_maliyet": round(gaz_maliyet),
                "su_maliyet": round(su_maliyet)
            }
            st.session_state.vardiya_kayitlari.append(kayit)
            st.success(f"Vardiya kaydi olusturuldu: {vardiya_tarih} - {vardiya_no.split(' ')[0]}")

    with tab_ev2:
        st.markdown("<p class='section-header'>Vardiya Performans Karsilastirmasi</p>", unsafe_allow_html=True)

        if st.session_state.vardiya_kayitlari:
            vdf = pd.DataFrame(st.session_state.vardiya_kayitlari)
            st.dataframe(vdf, use_container_width=True, hide_index=True)

            # Vardiya bazli karsilastirma
            if len(vdf) >= 2:
                fig_vk = make_subplots(rows=1, cols=3, subplot_titles=("Elektrik (kWh)", "Dogalgaz (m3)", "Verimlilik (%)"))

                vardiya_renkler = {'A': '#00e676', 'B': '#58a6ff', 'C': '#d29922'}

                for vrd in vdf['vardiya'].unique():
                    v_data = vdf[vdf['vardiya'] == vrd]
                    renk = vardiya_renkler.get(vrd, '#8b949e')
                    fig_vk.add_trace(go.Bar(x=v_data['tarih'], y=v_data['elektrik_kwh'], name=f'{vrd} Vardiya', marker_color=renk), row=1, col=1)
                    fig_vk.add_trace(go.Bar(x=v_data['tarih'], y=v_data['dogalgaz_m3'], name=f'{vrd} Vardiya', marker_color=renk, showlegend=False), row=1, col=2)
                    fig_vk.add_trace(go.Bar(x=v_data['tarih'], y=v_data['verimlilik'], name=f'{vrd} Vardiya', marker_color=renk, showlegend=False), row=1, col=3)

                fig_vk.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                     font=dict(color='#8b949e', family='Outfit'), height=400,
                                     legend=dict(orientation='h', y=-0.15))
                fig_vk.update_xaxes(gridcolor='#21262d')
                fig_vk.update_yaxes(gridcolor='#21262d')
                st.plotly_chart(fig_vk, use_container_width=True)

            # Makine bazli dagilim
            st.markdown("<p class='section-header'>Makine Bazli Enerji Dagilimi (Son Vardiya)</p>", unsafe_allow_html=True)
            makine_isimleri_k = [m[:25] for m in MAKINE_PARKURU.keys()]
            makine_tuketim = [MAKINE_PARKURU[m]['el_kw'] * makine_saatler.get(m, 0) for m in MAKINE_PARKURU.keys()]

            fig_md = go.Figure(go.Bar(x=makine_isimleri_k, y=makine_tuketim, marker_color='#58a6ff',
                                       text=[f"{v:,.0f}" for v in makine_tuketim], textposition='auto'))
            fig_md.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                 font=dict(color='#8b949e', family='Outfit'), height=350,
                                 xaxis=dict(gridcolor='#21262d', tickangle=45), yaxis=dict(gridcolor='#21262d', title='kWh'))
            st.plotly_chart(fig_md, use_container_width=True)

        else:
            st.info("Henuz vardiya kaydi bulunmuyor. 'Vardiya Veri Girisi' sekmesinden baslayabilirsiniz.")

    with tab_ev3:
        st.markdown("<p class='section-header'>Hedef vs Gerceklesen & Sapma Alarmi</p>", unsafe_allow_html=True)

        # Hedef belirleme
        hc1, hc2, hc3 = st.columns(3)
        hedef_el = hc1.number_input("Hedef Elektrik (kWh/vardiya):", value=3500, step=100, key="ev_h_el")
        hedef_gaz = hc2.number_input("Hedef Dogalgaz (m3/vardiya):", value=600, step=50, key="ev_h_gaz")
        sapma_esik = hc3.slider("Sapma Alarm Esigi (%):", 5, 30, 15, key="ev_sapma")

        if st.session_state.vardiya_kayitlari:
            vdf = pd.DataFrame(st.session_state.vardiya_kayitlari)

            # Son 10 kayit icin trend
            son_kayitlar = vdf.tail(10)

            fig_trend = make_subplots(rows=2, cols=1, subplot_titles=("Elektrik Trendi", "Dogalgaz Trendi"),
                                      vertical_spacing=0.12)

            fig_trend.add_trace(go.Scatter(x=list(range(len(son_kayitlar))), y=son_kayitlar['elektrik_kwh'],
                                           mode='lines+markers', line=dict(color='#58a6ff', width=2), name='Gerceklesen'), row=1, col=1)
            fig_trend.add_hline(y=hedef_el, line_dash="dash", line_color="#00e676", row=1, col=1,
                               annotation_text=f"Hedef: {hedef_el:,}")
            fig_trend.add_hline(y=hedef_el * (1 + sapma_esik/100), line_dash="dot", line_color="#f85149", row=1, col=1,
                               annotation_text=f"Alarm: +{sapma_esik}%")

            fig_trend.add_trace(go.Scatter(x=list(range(len(son_kayitlar))), y=son_kayitlar['dogalgaz_m3'],
                                           mode='lines+markers', line=dict(color='#d29922', width=2), name='Gerceklesen', showlegend=False), row=2, col=1)
            fig_trend.add_hline(y=hedef_gaz, line_dash="dash", line_color="#00e676", row=2, col=1,
                               annotation_text=f"Hedef: {hedef_gaz:,}")
            fig_trend.add_hline(y=hedef_gaz * (1 + sapma_esik/100), line_dash="dot", line_color="#f85149", row=2, col=1,
                               annotation_text=f"Alarm: +{sapma_esik}%")

            fig_trend.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                    font=dict(color='#8b949e', family='Outfit'), height=500)
            fig_trend.update_xaxes(gridcolor='#21262d', title='Vardiya #')
            fig_trend.update_yaxes(gridcolor='#21262d')
            st.plotly_chart(fig_trend, use_container_width=True)

            # Sapma alarmlari
            st.markdown("<p class='section-header'>Sapma Alarmlari</p>", unsafe_allow_html=True)
            alarm_var = False
            for _, row in son_kayitlar.iterrows():
                el_sapma = ((row['elektrik_kwh'] - hedef_el) / hedef_el * 100)
                gaz_sapma = ((row['dogalgaz_m3'] - hedef_gaz) / hedef_gaz * 100)

                if el_sapma > sapma_esik:
                    alarm_var = True
                    st.markdown(f"""<div class="alert-box">
                        <strong style="color: #f85149;">⚡ ELEKTRIK SAPMA: {row['tarih']} - {row['vardiya']}</strong><br>
                        <span style="color: #e6edf3;">Tuketim: {row['elektrik_kwh']:,.0f} kWh | Hedef: {hedef_el:,.0f} kWh | Sapma: +{el_sapma:.1f}%</span>
                    </div>""", unsafe_allow_html=True)

                if gaz_sapma > sapma_esik:
                    alarm_var = True
                    st.markdown(f"""<div class="alert-box-warn">
                        <strong style="color: #d29922;">🔥 DOGALGAZ SAPMA: {row['tarih']} - {row['vardiya']}</strong><br>
                        <span style="color: #e6edf3;">Tuketim: {row['dogalgaz_m3']:,.0f} m3 | Hedef: {hedef_gaz:,.0f} m3 | Sapma: +{gaz_sapma:.1f}%</span>
                    </div>""", unsafe_allow_html=True)

            if not alarm_var:
                st.success("Aktif sapma alarmi bulunmamaktadir. Tum vardiyalar hedef limitler icerisinde.")

            # Aylik ozet
            st.markdown("<p class='section-header'>Aylik Toplam Ozet</p>", unsafe_allow_html=True)
            ay_el = vdf['elektrik_kwh'].sum()
            ay_gaz = vdf['dogalgaz_m3'].sum()
            ay_su = vdf['su_m3'].sum()
            ay_maliyet = vdf['maliyet_tl'].sum()
            ay_ort_verim = vdf['verimlilik'].mean()

            ao1, ao2, ao3, ao4, ao5 = st.columns(5)
            ao1.metric("Toplam Elektrik", f"{ay_el:,.0f} kWh")
            ao2.metric("Toplam Dogalgaz", f"{ay_gaz:,.0f} m3")
            ao3.metric("Toplam Su", f"{ay_su:,.0f} m3")
            ao4.metric("Toplam Maliyet", f"₺{ay_maliyet:,.0f}")
            ao5.metric("Ort. Verimlilik", f"%{ay_ort_verim:.1f}")

            # Maliyet dagilimi
            fig_maliyet_d = go.Figure(go.Pie(
                values=[vdf['el_maliyet'].sum(), vdf['gaz_maliyet'].sum(), vdf['su_maliyet'].sum()],
                labels=['Elektrik', 'Dogalgaz', 'Su'], hole=0.6,
                marker=dict(colors=['#58a6ff', '#d29922', '#00e676']),
                textinfo='label+percent'
            ))
            fig_maliyet_d.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'),
                                         height=300,
                                         annotations=[dict(text=f'₺{ay_maliyet:,.0f}', x=0.5, y=0.5,
                                                          font=dict(size=16, color='#e6edf3', family='JetBrains Mono'), showarrow=False)])
            st.plotly_chart(fig_maliyet_d, use_container_width=True)

        else:
            st.info("Trend analizi icin en az 1 vardiya kaydi gereklidir.")


# ==============================================================================
# --- MODUL 9: SU AYAK IZI (WATER FOOTPRINT - ISO 14046) ---
# ==============================================================================
elif menu == "Su Ayak Izi":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>💧 Su Ayak Izi (ISO 14046)</h1>", unsafe_allow_html=True)

    tab_su1, tab_su2, tab_su3 = st.tabs(["Su Ayak Izi Hesaplama", "Proses Bazli Analiz", "Azaltim Senaryolari"])

    with tab_su1:
        st.markdown("""<div class="eng-card">
            <h3>💧 ISO 14046 Uyumlu Su Ayak Izi Hesaplayici</h3>
            <p>Urun bazli su ayak izini 3 kategoride hesaplayin: Mavi Su (cekilmis taze su),
            Gri Su (kirletilmis su asimilasyonu), Yesil Su (yagmur suyu/toprak nemi).</p>
        </div>""", unsafe_allow_html=True)

        sw1, sw2 = st.columns(2)
        with sw1:
            su_uretim = st.number_input("Aylik Uretim (ton kumas):", value=300, step=50, key="su_uretim")
            su_lif = st.selectbox("Ana Hammadde:", ["Pamuk", "Polyester", "Viskon", "Pamuk/PES Karisim (60/40)", "Organik Pamuk"], key="su_lif")
            su_prosesler = st.multiselect("Uygulanan Prosesler:", ["Boyama", "Yikama", "Agartma", "Bitim/Apre"],
                                           default=["Boyama", "Yikama", "Agartma", "Bitim/Apre"], key="su_proses")

        # Hammadde su ayak izi
        lif_su_map = {
            "Pamuk": SU_AYAK_IZI['hammadde_pamuk_lt_kg'],
            "Polyester": SU_AYAK_IZI['hammadde_pes_lt_kg'],
            "Viskon": SU_AYAK_IZI['hammadde_viskon_lt_kg'],
            "Pamuk/PES Karisim (60/40)": {"mavi": 900, "gri": 380, "yesil": 2520},
            "Organik Pamuk": {"mavi": 950, "gri": 300, "yesil": 3800},
        }
        hammadde_su = lif_su_map.get(su_lif, SU_AYAK_IZI['hammadde_pamuk_lt_kg'])

        proses_map = {"Boyama": SU_AYAK_IZI['boyama_lt_kg'], "Yikama": SU_AYAK_IZI['yikama_lt_kg'],
                       "Agartma": SU_AYAK_IZI['agartma_lt_kg'], "Bitim/Apre": SU_AYAK_IZI['bitim_lt_kg']}

        # Toplam hesaplama
        mavi_toplam = hammadde_su['mavi']
        gri_toplam = hammadde_su['gri']
        yesil_toplam = hammadde_su['yesil']

        for p in su_prosesler:
            if p in proses_map:
                mavi_toplam += proses_map[p]['mavi']
                gri_toplam += proses_map[p]['gri']
                yesil_toplam += proses_map[p]['yesil']

        toplam_su = mavi_toplam + gri_toplam + yesil_toplam
        aylik_su_m3 = (toplam_su * su_uretim * 1000) / 1000  # litre -> m3

        with sw2:
            st.markdown(f"""<div class="eng-card">
                <h3>Su Ayak Izi Sonucu (1 kg kumas)</h3>
                <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                    <tr><td style='color:#58a6ff; padding:6px 0; font-weight:600;'>💧 Mavi Su (Cekilmis)</td><td style='text-align:right; font-weight:700;'>{mavi_toplam:,.0f} L/kg</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0; font-weight:600;'>🌫️ Gri Su (Kirlilik)</td><td style='text-align:right; font-weight:700;'>{gri_toplam:,.0f} L/kg</td></tr>
                    <tr><td style='color:#00e676; padding:6px 0; font-weight:600;'>🌿 Yesil Su (Yagmur)</td><td style='text-align:right; font-weight:700;'>{yesil_toplam:,.0f} L/kg</td></tr>
                    <tr><td colspan='2'><hr style='border-color:#21262d;'></td></tr>
                    <tr><td style='color:#e6edf3; padding:6px 0; font-weight:700;'>TOPLAM</td><td style='text-align:right; color:#58a6ff; font-weight:700; font-size:1.2rem;'>{toplam_su:,.0f} L/kg</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Aylik Toplam</td><td style='text-align:right;'>{aylik_su_m3:,.0f} m3/ay</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Aylik Su Maliyeti</td><td style='text-align:right;'>₺{aylik_su_m3 * ENERJI_FIYAT["su_tl_m3"]:,.0f}</td></tr>
                </table>
            </div>""", unsafe_allow_html=True)

        # Pasta grafik
        fig_su = go.Figure(go.Pie(
            values=[mavi_toplam, gri_toplam, yesil_toplam],
            labels=['Mavi Su', 'Gri Su', 'Yesil Su'], hole=0.55,
            marker=dict(colors=['#58a6ff', '#8b949e', '#00e676']),
            textinfo='label+percent'
        ))
        fig_su.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'), height=320,
                             annotations=[dict(text=f'{toplam_su:,.0f}<br>L/kg', x=0.5, y=0.5,
                                              font=dict(size=14, color='#58a6ff', family='JetBrains Mono'), showarrow=False)])
        st.plotly_chart(fig_su, use_container_width=True)

    with tab_su2:
        st.markdown("<p class='section-header'>Proses Bazli Su Tuketim Dagilimi</p>", unsafe_allow_html=True)

        proses_detay = [{"Proses": "Hammadde (" + su_lif + ")", "Mavi (L/kg)": hammadde_su['mavi'],
                         "Gri (L/kg)": hammadde_su['gri'], "Yesil (L/kg)": hammadde_su['yesil'],
                         "Toplam (L/kg)": sum(hammadde_su.values())}]
        for p in su_prosesler:
            if p in proses_map:
                d = proses_map[p]
                proses_detay.append({"Proses": p, "Mavi (L/kg)": d['mavi'], "Gri (L/kg)": d['gri'],
                                     "Yesil (L/kg)": d['yesil'], "Toplam (L/kg)": sum(d.values())})

        st.dataframe(pd.DataFrame(proses_detay), use_container_width=True, hide_index=True)

        # Stacked bar
        fig_proses = go.Figure()
        proses_isimleri = [d['Proses'] for d in proses_detay]
        fig_proses.add_trace(go.Bar(x=proses_isimleri, y=[d['Mavi (L/kg)'] for d in proses_detay], name='Mavi Su', marker_color='#58a6ff'))
        fig_proses.add_trace(go.Bar(x=proses_isimleri, y=[d['Gri (L/kg)'] for d in proses_detay], name='Gri Su', marker_color='#8b949e'))
        fig_proses.add_trace(go.Bar(x=proses_isimleri, y=[d['Yesil (L/kg)'] for d in proses_detay], name='Yesil Su', marker_color='#00e676'))
        fig_proses.update_layout(barmode='stack', paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                  font=dict(color='#8b949e', family='Outfit'), height=400,
                                  xaxis=dict(gridcolor='#21262d'), yaxis=dict(gridcolor='#21262d', title='L/kg'),
                                  legend=dict(orientation='h', y=-0.15))
        st.plotly_chart(fig_proses, use_container_width=True)

        # Hammadde karsilastirma
        st.markdown("<p class='section-header'>Hammadde Bazli Su Ayak Izi Karsilastirma</p>", unsafe_allow_html=True)
        karsilastirma = []
        for lif_adi, lif_map_key in [("Pamuk", 'hammadde_pamuk_lt_kg'), ("Polyester", 'hammadde_pes_lt_kg'), ("Viskon", 'hammadde_viskon_lt_kg')]:
            d = SU_AYAK_IZI[lif_map_key]
            karsilastirma.append({"Hammadde": lif_adi, "Mavi": d['mavi'], "Gri": d['gri'], "Yesil": d['yesil'], "Toplam": sum(d.values())})
        karsilastirma.append({"Hammadde": "Organik Pamuk", "Mavi": 950, "Gri": 300, "Yesil": 3800, "Toplam": 5050})
        karsilastirma.append({"Hammadde": "Geri Don. PES", "Mavi": 5, "Gri": 25, "Yesil": 0, "Toplam": 30})

        fig_hm = go.Figure()
        for k_item in karsilastirma:
            fig_hm.add_trace(go.Bar(name=k_item['Hammadde'], x=['Mavi', 'Gri', 'Yesil', 'Toplam'],
                                    y=[k_item['Mavi'], k_item['Gri'], k_item['Yesil'], k_item['Toplam']]))
        fig_hm.update_layout(barmode='group', paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                              font=dict(color='#8b949e', family='Outfit'), height=400,
                              xaxis=dict(gridcolor='#21262d'), yaxis=dict(gridcolor='#21262d', title='L/kg'),
                              legend=dict(orientation='h', y=-0.15))
        st.plotly_chart(fig_hm, use_container_width=True)

    with tab_su3:
        st.markdown("<p class='section-header'>Su Azaltim Senaryolari</p>", unsafe_allow_html=True)

        AZALTIM_YONTEMLERI = [
            {"yontem": "Kontra-akim Yikama", "mavi_azalma_pct": 30, "gri_azalma_pct": 15, "yatirim_eur": 25000, "aciklama": "Yikama hattinda su yeniden kullanimi"},
            {"yontem": "Membran Biyoreaktor (MBR)", "mavi_azalma_pct": 50, "gri_azalma_pct": 60, "yatirim_eur": 150000, "aciklama": "Atik suyun geri kazanimi ve yeniden kullanimi"},
            {"yontem": "Dusuk Banyo Oranli Boyama", "mavi_azalma_pct": 40, "gri_azalma_pct": 20, "yatirim_eur": 80000, "aciklama": "Air-dyeing veya foam boyama teknolojisi"},
            {"yontem": "Ozon ile On Islem", "mavi_azalma_pct": 20, "gri_azalma_pct": 35, "yatirim_eur": 60000, "aciklama": "Klasik agartma yerine ozon kullanimi"},
            {"yontem": "Yagmur Suyu Hasadi", "mavi_azalma_pct": 15, "gri_azalma_pct": 0, "yatirim_eur": 20000, "aciklama": "Fabrika catisinda toplanan yagmur suyunun kullanimi"},
        ]

        secili_azaltim = st.multiselect("Azaltim Yontemlerini Secin:", [a['yontem'] for a in AZALTIM_YONTEMLERI],
                                         default=[AZALTIM_YONTEMLERI[0]['yontem']], key="su_azaltim")

        if secili_azaltim:
            toplam_mavi_azalma = 0
            toplam_gri_azalma = 0
            toplam_yatirim = 0
            for a in AZALTIM_YONTEMLERI:
                if a['yontem'] in secili_azaltim:
                    toplam_mavi_azalma += a['mavi_azalma_pct']
                    toplam_gri_azalma += a['gri_azalma_pct']
                    toplam_yatirim += a['yatirim_eur']

            toplam_mavi_azalma = min(80, toplam_mavi_azalma)
            toplam_gri_azalma = min(80, toplam_gri_azalma)

            yeni_mavi = mavi_toplam * (1 - toplam_mavi_azalma / 100)
            yeni_gri = gri_toplam * (1 - toplam_gri_azalma / 100)
            yeni_toplam = yeni_mavi + yeni_gri + yesil_toplam

            su_tasarruf_m3_ay = (toplam_su - yeni_toplam) * su_uretim * 1000 / 1000
            su_tasarruf_tl_ay = su_tasarruf_m3_ay * ENERJI_FIYAT['su_tl_m3']
            roi_ay = (toplam_yatirim * ENERJI_FIYAT['eur_tl']) / max(1, su_tasarruf_tl_ay)

            sa1, sa2, sa3, sa4 = st.columns(4)
            sa1.metric("Mavi Su Azalma", f"%{toplam_mavi_azalma}", delta=f"-{mavi_toplam - yeni_mavi:.0f} L/kg")
            sa2.metric("Gri Su Azalma", f"%{toplam_gri_azalma}", delta=f"-{gri_toplam - yeni_gri:.0f} L/kg")
            sa3.metric("Aylik Tasarruf", f"₺{su_tasarruf_tl_ay:,.0f}", delta=f"{su_tasarruf_m3_ay:,.0f} m3")
            sa4.metric("Yatirim / ROI", f"€{toplam_yatirim:,}", delta=f"{roi_ay:.0f} ay")

            # Once-sonra karsilastirma
            fig_once_sonra = go.Figure()
            fig_once_sonra.add_trace(go.Bar(name='Mevcut', x=['Mavi Su', 'Gri Su', 'Toplam'],
                                             y=[mavi_toplam, gri_toplam, toplam_su], marker_color='#f85149'))
            fig_once_sonra.add_trace(go.Bar(name='Hedef', x=['Mavi Su', 'Gri Su', 'Toplam'],
                                             y=[yeni_mavi, yeni_gri, yeni_toplam], marker_color='#00e676'))
            fig_once_sonra.update_layout(barmode='group', paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                          font=dict(color='#8b949e', family='Outfit'), height=350,
                                          xaxis=dict(gridcolor='#21262d'), yaxis=dict(gridcolor='#21262d', title='L/kg'))
            st.plotly_chart(fig_once_sonra, use_container_width=True)


# ==============================================================================
# --- MODUL 10: KARBON AYAK IZI (SCOPE 1+2+3) ---
# ==============================================================================
elif menu == "Karbon Ayak Izi (Scope)":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🌍 Karbon Ayak Izi (Scope 1+2+3)</h1>", unsafe_allow_html=True)

    tab_ka1, tab_ka2, tab_ka3 = st.tabs(["Scope Hesaplama", "Hotspot Analizi", "Azaltim Yol Haritasi"])

    with tab_ka1:
        st.markdown("""<div class="eng-card">
            <h3>🌍 GHG Protocol Uyumlu Karbon Ayak Izi</h3>
            <p>Scope 1 (dogrudan emisyonlar), Scope 2 (satin alinan enerji) ve Scope 3 (deger zinciri)
            bazinda toplam karbon ayak izinizi hesaplayin.</p>
        </div>""", unsafe_allow_html=True)

        ka_uretim = st.number_input("Aylik Uretim (ton):", value=300, step=50, key="ka_uretim")

        st.markdown("<p class='section-header'>Scope 1: Dogrudan Emisyonlar</p>", unsafe_allow_html=True)
        s1c1, s1c2, s1c3, s1c4 = st.columns(4)
        s1_gaz = s1c1.number_input("Dogalgaz (m3/ay):", value=42000, step=1000, key="ka_gaz")
        s1_dizel = s1c2.number_input("Dizel (Lt/ay):", value=2500, step=100, key="ka_dizel")
        s1_lpg = s1c3.number_input("LPG (kg/ay):", value=800, step=100, key="ka_lpg")
        s1_fuel = s1c4.number_input("Fuel Oil (Lt/ay):", value=0, step=100, key="ka_fuel")

        scope1_gaz = s1_gaz * EMISYON_FAKTORLERI['scope1']['dogalgaz_kgco2_m3'] / 1000
        scope1_dizel = s1_dizel * EMISYON_FAKTORLERI['scope1']['dizel_kgco2_lt'] / 1000
        scope1_lpg = s1_lpg * EMISYON_FAKTORLERI['scope1']['lpg_kgco2_kg'] / 1000
        scope1_fuel = s1_fuel * EMISYON_FAKTORLERI['scope1']['fuel_oil_kgco2_lt'] / 1000
        scope1_toplam = scope1_gaz + scope1_dizel + scope1_lpg + scope1_fuel

        st.markdown("<p class='section-header'>Scope 2: Satin Alinan Enerji</p>", unsafe_allow_html=True)
        s2c1, s2c2 = st.columns(2)
        s2_elektrik = s2c1.number_input("Elektrik (kWh/ay):", value=285000, step=5000, key="ka_el")
        s2_buhar = s2c2.number_input("Satin Alinan Buhar (ton/ay):", value=0, step=10, key="ka_buhar")

        scope2_el = s2_elektrik * EMISYON_FAKTORLERI['scope2']['elektrik_kgco2_kwh'] / 1000
        scope2_buhar = s2_buhar * 0.2  # ton CO2 / ton buhar
        scope2_toplam = scope2_el + scope2_buhar

        st.markdown("<p class='section-header'>Scope 3: Deger Zinciri</p>", unsafe_allow_html=True)
        s3c1, s3c2, s3c3 = st.columns(3)
        s3_hammadde = s3c1.selectbox("Ana Hammadde:", ["Pamuk", "Polyester", "Viskon", "Naylon", "Yun", "Geri Don. PES", "Organik Pamuk", "Tencel"], key="ka_hmadde")
        s3_hm_ton = s3c2.number_input("Hammadde (ton/ay):", value=int(ka_uretim * 1.15), step=10, key="ka_hm_ton")
        s3_kimyasal = s3c3.number_input("Kimyasal (ton/ay):", value=int(ka_uretim * 0.15), step=5, key="ka_kim_ton")

        hm_ef_map = {"Pamuk": 'pamuk_kgco2_kg', "Polyester": 'polyester_kgco2_kg', "Viskon": 'viskon_kgco2_kg',
                     "Naylon": 'naylon_kgco2_kg', "Yun": 'yun_kgco2_kg', "Geri Don. PES": 'geri_donusum_pes_kgco2_kg',
                     "Organik Pamuk": 'organik_pamuk_kgco2_kg', "Tencel": 'tencel_kgco2_kg'}
        hm_ef = EMISYON_FAKTORLERI['scope3'].get(hm_ef_map.get(s3_hammadde, 'pamuk_kgco2_kg'), 5.9)

        scope3_hm = s3_hm_ton * 1000 * hm_ef / 1000  # ton CO2
        scope3_kim = s3_kimyasal * 1000 * EMISYON_FAKTORLERI['scope3']['kimyasal_ort_kgco2_kg'] / 1000
        scope3_nakliye = ka_uretim * 500 * EMISYON_FAKTORLERI['scope3']['nakliye_kgco2_tonkm'] / 1000  # 500 km ortalama
        scope3_su = (s2_elektrik * 0.003) * EMISYON_FAKTORLERI['scope3']['su_km3_kgco2']  # kaba tahmin
        scope3_ambalaj = ka_uretim * 20 * EMISYON_FAKTORLERI['scope3']['ambalaj_kgco2_kg'] / 1000  # 20 kg ambalaj/ton
        scope3_toplam = scope3_hm + scope3_kim + scope3_nakliye + scope3_ambalaj

        # Toplam
        toplam_karbon = scope1_toplam + scope2_toplam + scope3_toplam
        karbon_yogunluk = toplam_karbon / max(1, ka_uretim) * 1000  # kg CO2 / ton urun

        st.markdown("---")
        kt1, kt2, kt3, kt4 = st.columns(4)
        kt1.metric("Scope 1", f"{scope1_toplam:,.1f} tCO2", delta="Dogrudan")
        kt2.metric("Scope 2", f"{scope2_toplam:,.1f} tCO2", delta="Enerji")
        kt3.metric("Scope 3", f"{scope3_toplam:,.1f} tCO2", delta="Deger Zinciri")
        kt4.metric("TOPLAM", f"{toplam_karbon:,.1f} tCO2/ay", delta=f"{karbon_yogunluk:,.1f} kg/ton")

        # Scope dagilim
        fig_scope = go.Figure()
        fig_scope.add_trace(go.Bar(x=['Scope 1', 'Scope 2', 'Scope 3'], y=[scope1_toplam, scope2_toplam, scope3_toplam],
                                    marker_color=['#f85149', '#d29922', '#58a6ff'],
                                    text=[f'{scope1_toplam:,.1f}', f'{scope2_toplam:,.1f}', f'{scope3_toplam:,.1f}'], textposition='auto'))
        fig_scope.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                                font=dict(color='#8b949e', family='Outfit'), height=350,
                                xaxis=dict(gridcolor='#21262d'), yaxis=dict(gridcolor='#21262d', title='ton CO2/ay'))
        st.plotly_chart(fig_scope, use_container_width=True)

    with tab_ka2:
        st.markdown("<p class='section-header'>Emisyon Hotspot Analizi</p>", unsafe_allow_html=True)

        hotspot_data = [
            {"Kaynak": "Dogalgaz Yakma", "Scope": "1", "tCO2/ay": scope1_gaz, "Pay (%)": round(scope1_gaz/max(0.1,toplam_karbon)*100,1)},
            {"Kaynak": "Dizel", "Scope": "1", "tCO2/ay": scope1_dizel, "Pay (%)": round(scope1_dizel/max(0.1,toplam_karbon)*100,1)},
            {"Kaynak": "LPG", "Scope": "1", "tCO2/ay": scope1_lpg, "Pay (%)": round(scope1_lpg/max(0.1,toplam_karbon)*100,1)},
            {"Kaynak": "Elektrik (Sebeke)", "Scope": "2", "tCO2/ay": scope2_el, "Pay (%)": round(scope2_el/max(0.1,toplam_karbon)*100,1)},
            {"Kaynak": f"Hammadde ({s3_hammadde})", "Scope": "3", "tCO2/ay": scope3_hm, "Pay (%)": round(scope3_hm/max(0.1,toplam_karbon)*100,1)},
            {"Kaynak": "Kimyasallar", "Scope": "3", "tCO2/ay": scope3_kim, "Pay (%)": round(scope3_kim/max(0.1,toplam_karbon)*100,1)},
            {"Kaynak": "Nakliye", "Scope": "3", "tCO2/ay": scope3_nakliye, "Pay (%)": round(scope3_nakliye/max(0.1,toplam_karbon)*100,1)},
            {"Kaynak": "Ambalaj", "Scope": "3", "tCO2/ay": scope3_ambalaj, "Pay (%)": round(scope3_ambalaj/max(0.1,toplam_karbon)*100,1)},
        ]
        hotspot_df = pd.DataFrame(hotspot_data).sort_values('tCO2/ay', ascending=False)
        st.dataframe(hotspot_df, use_container_width=True, hide_index=True)

        # Treemap
        fig_tree = go.Figure(go.Treemap(
            labels=[h['Kaynak'] for h in hotspot_data],
            parents=['Toplam'] * len(hotspot_data),
            values=[max(0.01, h['tCO2/ay']) for h in hotspot_data],
            marker=dict(colors=['#f85149', '#f85149', '#f85149', '#d29922', '#58a6ff', '#58a6ff', '#58a6ff', '#58a6ff']),
            textinfo='label+value+percent parent'
        ))
        fig_tree.update_layout(paper_bgcolor='#0d1117', font=dict(color='#e6edf3', family='Outfit'), height=400)
        st.plotly_chart(fig_tree, use_container_width=True)

    with tab_ka3:
        st.markdown("<p class='section-header'>Karbon Azaltim Yol Haritasi</p>", unsafe_allow_html=True)

        AZALTIM_AKSIYONLARI = [
            {"aksiyon": "Gunes Enerjisi (GES) Kurulumu", "scope": "2", "azalma_pct": 40, "yatirim_eur": 200000, "sure_ay": 8},
            {"aksiyon": "Isi Geri Kazanim Sistemi", "scope": "1", "azalma_pct": 20, "yatirim_eur": 80000, "sure_ay": 4},
            {"aksiyon": "Yesil Elektrik Sertifikasi (I-REC)", "scope": "2", "azalma_pct": 100, "yatirim_eur": 15000, "sure_ay": 1},
            {"aksiyon": "Geri Donusturulmus Hammadde", "scope": "3", "azalma_pct": 65, "yatirim_eur": 0, "sure_ay": 2},
            {"aksiyon": "Dogalgaz -> Biyogaz Gecisi", "scope": "1", "azalma_pct": 70, "yatirim_eur": 350000, "sure_ay": 18},
            {"aksiyon": "Lojistik Optimizasyonu", "scope": "3", "azalma_pct": 25, "yatirim_eur": 10000, "sure_ay": 3},
        ]

        secili_aksiyonlar = st.multiselect("Aksiyonlari Secin:", [a['aksiyon'] for a in AZALTIM_AKSIYONLARI],
                                            default=[AZALTIM_AKSIYONLARI[0]['aksiyon'], AZALTIM_AKSIYONLARI[1]['aksiyon']], key="ka_aks")

        if secili_aksiyonlar:
            for aks in AZALTIM_AKSIYONLARI:
                if aks['aksiyon'] in secili_aksiyonlar:
                    scope_val = {'1': scope1_toplam, '2': scope2_toplam, '3': scope3_toplam}[aks['scope']]
                    azalma_ton = scope_val * aks['azalma_pct'] / 100
                    yillik_tasarruf = azalma_ton * 12
                    karbon_deger = yillik_tasarruf * 98  # EUR/ton ETS

                    st.markdown(f"""<div class="eng-card">
                        <h3>{aks['aksiyon']}</h3>
                        <table style='width:100%; color: #e6edf3; font-family: Outfit;'>
                            <tr><td style='color:#8b949e; padding:4px 0;'>Hedef Scope</td><td style='text-align:right;'>Scope {aks['scope']}</td></tr>
                            <tr><td style='color:#8b949e; padding:4px 0;'>Azalma Orani</td><td style='text-align:right;'>%{aks['azalma_pct']}</td></tr>
                            <tr><td style='color:#8b949e; padding:4px 0;'>Azalma Miktari</td><td style='text-align:right;'>{azalma_ton:,.1f} tCO2/ay</td></tr>
                            <tr><td style='color:#8b949e; padding:4px 0;'>Yillik Etki</td><td style='text-align:right; color:#00e676;'>{yillik_tasarruf:,.0f} tCO2/yil</td></tr>
                            <tr><td style='color:#8b949e; padding:4px 0;'>Karbon Degeri</td><td style='text-align:right;'>€{karbon_deger:,.0f}/yil</td></tr>
                            <tr><td style='color:#8b949e; padding:4px 0;'>Yatirim</td><td style='text-align:right;'>€{aks['yatirim_eur']:,}</td></tr>
                            <tr><td style='color:#8b949e; padding:4px 0;'>Uygulama Suresi</td><td style='text-align:right;'>{aks['sure_ay']} ay</td></tr>
                        </table>
                    </div>""", unsafe_allow_html=True)


# ==============================================================================
# --- MODUL 11: BAT BENCHMARK ---
# ==============================================================================
elif menu == "BAT Benchmark":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>📊 BAT Benchmark (En Iyi Teknikler)</h1>", unsafe_allow_html=True)

    st.markdown("""<div class="eng-card">
        <h3>📊 EU BREF Tekstil - BAT Referans Karsilastirma</h3>
        <p>Fabrikanizin performansini Avrupa Birligi En Iyi Kullanilabilir Teknikler (BAT) referans degerleri,
        Turkiye sektir ortalamasi ve dunyada en iyi performans gosteren tesislerle karsilastirin.
        Kaynak: EU BREF Textiles Industry 2023.</p>
    </div>""", unsafe_allow_html=True)

    # Fabrika secimi
    bat_fab = st.selectbox("Fabrika:", list(DOSAB_FABRIKALAR.keys()), key="bat_fab")
    bat_info = DOSAB_FABRIKALAR[bat_fab]

    tab_bat1, tab_bat2 = st.tabs(["Detayli Karsilastirma", "Iyilestirme Onerileri"])

    with tab_bat1:
        if bat_info['uretim_ton_ay'] > 0:
            bat_su = bat_info['enerji_profili']['su_m3_ay'] * 1000 / (bat_info['uretim_ton_ay'] * 1000)
            bat_enerji = bat_info['enerji_profili']['elektrik_kwh_ay'] / (bat_info['uretim_ton_ay'] * 1000)
            bat_atik = sum(bat_info['atik_profili'].values()) * 1000 / bat_info['uretim_ton_ay']
        else:
            bat_su, bat_enerji, bat_atik = 150, 12.5, 85

        # Her metrik icin gauge chart
        for metric_key, metric_val in BAT_REFERANS.items():
            if metric_key == "su_tuketimi":
                fab_deger = bat_su
            elif metric_key == "enerji_yogunluk":
                fab_deger = bat_enerji
            elif metric_key == "atik_yogunluk":
                fab_deger = bat_atik
            elif metric_key in ["boya_fiksaj_orani", "rft_orani"]:
                fab_deger = metric_val['turkiye_ort'] * 0.95
            else:
                fab_deger = metric_val['turkiye_ort'] * 0.85

            bat_ort = (metric_val['bat_alt'] + metric_val['bat_ust']) / 2
            yuksek_iyi = metric_key in ['boya_fiksaj_orani', 'rft_orani']

            if yuksek_iyi:
                durum = "Iyi" if fab_deger >= bat_ort else ("Orta" if fab_deger >= metric_val['turkiye_ort'] * 0.8 else "Zayif")
                renk = '#00e676' if durum == 'Iyi' else ('#d29922' if durum == 'Orta' else '#f85149')
                max_val = 100
            else:
                durum = "Iyi" if fab_deger <= bat_ort else ("Orta" if fab_deger <= metric_val['turkiye_ort'] else "Zayif")
                renk = '#00e676' if durum == 'Iyi' else ('#d29922' if durum == 'Orta' else '#f85149')
                max_val = metric_val['turkiye_ort'] * 1.5

            metrik_adi = metric_key.replace('_', ' ').title()
            st.markdown(f"""<div class="eng-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <h4 style="margin:0; color:#e6edf3;">{metrik_adi}</h4>
                        <span style="color:#8b949e; font-size:0.85rem;">{metric_val['aciklama']}</span>
                    </div>
                    <div style="text-align:right;">
                        <span style="font-size:1.5rem; font-weight:700; color:{renk}; font-family:JetBrains Mono;">{fab_deger:.1f}</span>
                        <span style="color:#8b949e;"> {metric_val['birim']}</span>
                        <br><span class="{'badge-ok' if durum == 'Iyi' else 'badge-warn' if durum == 'Orta' else 'badge-danger'}">{durum}</span>
                    </div>
                </div>
                <div style="margin-top:8px; display:flex; gap:16px; font-size:0.8rem; color:#8b949e;">
                    <span>BAT: {metric_val['bat_alt']}-{metric_val['bat_ust']}</span>
                    <span>TR Ort: {metric_val['turkiye_ort']}</span>
                    <span>En Iyi: {metric_val['en_iyi']}</span>
                    <span style="color:#8b949e; font-style:italic;">Kaynak: {metric_val['kaynak']}</span>
                </div>
            </div>""", unsafe_allow_html=True)

    with tab_bat2:
        st.markdown("<p class='section-header'>Iyilestirme Onerileri</p>", unsafe_allow_html=True)

        iyilestirme_onerileri = [
            {"metrik": "Su Tuketimi", "mevcut": f"{bat_su:.0f} L/kg", "hedef": "80 L/kg (BAT ust)",
             "oneri": "Kontra-akim yikama, membran teknolojisi, banyo orani dusurme",
             "tasarruf": f"₺{max(0, (bat_su - 80) * bat_info['uretim_ton_ay'] * 1000 * ENERJI_FIYAT['su_tl_m3'] / 1000):,.0f}/ay"},
            {"metrik": "Enerji Yogunluk", "mevcut": f"{bat_enerji:.1f} kWh/kg", "hedef": "8.0 kWh/kg (BAT ust)",
             "oneri": "Isil geri kazanim, ramoz optimizasyonu, frekans konvertor",
             "tasarruf": f"₺{max(0, (bat_enerji - 8.0) * bat_info['uretim_ton_ay'] * 1000 * ENERJI_FIYAT['elektrik_tl_kwh']):,.0f}/ay"},
            {"metrik": "Atik Yogunluk", "mevcut": f"{bat_atik:.0f} kg/ton", "hedef": "50 kg/ton (BAT ust)",
             "oneri": "Kaynak ayristirma, geri kazanim artirma, sifir atik hedefi",
             "tasarruf": f"₺{max(0, (bat_atik - 50) * bat_info['uretim_ton_ay'] * 0.5):,.0f}/ay"},
        ]

        for oneri in iyilestirme_onerileri:
            st.markdown(f"""<div class="eng-card">
                <h4 style="color:#e6edf3;">{oneri['metrik']}</h4>
                <table style='width:100%; color:#e6edf3; font-family:Outfit;'>
                    <tr><td style='color:#8b949e; width:30%;'>Mevcut</td><td style='color:#f85149;'>{oneri['mevcut']}</td></tr>
                    <tr><td style='color:#8b949e;'>Hedef</td><td style='color:#00e676;'>{oneri['hedef']}</td></tr>
                    <tr><td style='color:#8b949e;'>Oneri</td><td>{oneri['oneri']}</td></tr>
                    <tr><td style='color:#8b949e;'>Tahmini Tasarruf</td><td style='color:#00e676; font-weight:700;'>{oneri['tasarruf']}</td></tr>
                </table>
            </div>""", unsafe_allow_html=True)


# ==============================================================================
# --- MODUL 12: MALIYET DASHBOARD ---
# ==============================================================================
elif menu == "Maliyet Dashboard":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>💰 Maliyet Dashboard</h1>", unsafe_allow_html=True)

    st.markdown("""<div class="eng-card">
        <h3>💰 Tum Modullerin Finansal Ozeti</h3>
        <p>Tum karar destek modullerinden elde edilen tasarruf potansiyellerini
        ve maliyet kalemlerini tek ekranda gorun.</p>
    </div>""", unsafe_allow_html=True)

    # Fabrika secimi
    md_fab = st.selectbox("Fabrika:", list(DOSAB_FABRIKALAR.keys()), key="md_fab")
    md_info = DOSAB_FABRIKALAR[md_fab]

    # Hesaplamalar
    aylik_uretim = md_info['uretim_ton_ay']
    enerji = md_info['enerji_profili']

    # Mevcut maliyet kalemleri
    m_elektrik = enerji['elektrik_kwh_ay'] * ENERJI_FIYAT['elektrik_tl_kwh']
    m_dogalgaz = enerji['dogalgaz_m3_ay'] * ENERJI_FIYAT['dogalgaz_tl_m3']
    m_su = enerji['su_m3_ay'] * ENERJI_FIYAT['su_tl_m3']
    m_atik = sum(md_info['atik_profili'].values()) * 1200  # ortalama 1200 TL/ton bertaraf
    m_toplam = m_elektrik + m_dogalgaz + m_su + m_atik

    # Tasarruf potansiyelleri
    t_isi_gk = m_dogalgaz * 0.18  # %18 isi geri kazanim potansiyeli
    t_enerji_verim = m_elektrik * 0.12  # %12 enerji verimlilik
    t_su_azaltma = m_su * 0.25  # %25 su azaltma
    t_atik_gk = m_atik * 0.35  # %35 geri kazanimla azaltma
    t_cbam = aylik_uretim * 4.5 * 98 * 0.1 * ENERJI_FIYAT['eur_tl'] / 12  # aylik CBAM tasarrufu
    t_toplam = t_isi_gk + t_enerji_verim + t_su_azaltma + t_atik_gk + t_cbam

    # KPI'lar
    st.markdown("<p class='section-header'>Aylik Maliyet Ozeti</p>", unsafe_allow_html=True)
    md1, md2, md3, md4, md5 = st.columns(5)
    md1.metric("Elektrik", f"₺{m_elektrik:,.0f}")
    md2.metric("Dogalgaz", f"₺{m_dogalgaz:,.0f}")
    md3.metric("Su", f"₺{m_su:,.0f}")
    md4.metric("Atik Bertaraf", f"₺{m_atik:,.0f}")
    md5.metric("TOPLAM", f"₺{m_toplam:,.0f}")

    st.markdown("<p class='section-header'>Tasarruf Potansiyeli</p>", unsafe_allow_html=True)
    td1, td2, td3, td4, td5 = st.columns(5)
    td1.metric("Isi Geri Kazanim", f"₺{t_isi_gk:,.0f}", delta=f"%18")
    td2.metric("Enerji Verimlilik", f"₺{t_enerji_verim:,.0f}", delta=f"%12")
    td3.metric("Su Azaltma", f"₺{t_su_azaltma:,.0f}", delta=f"%25")
    td4.metric("Atik GK", f"₺{t_atik_gk:,.0f}", delta=f"%35")
    td5.metric("CBAM Opt.", f"₺{t_cbam:,.0f}", delta="Emisyon azaltma")

    st.markdown(f"""<div class="alert-box-info">
        <strong style="color: #00e676; font-size:1.3rem;">Toplam Aylik Tasarruf Potansiyeli: ₺{t_toplam:,.0f}</strong><br>
        <span style="color: #e6edf3;">Yillik: ₺{t_toplam * 12:,.0f} | Mevcut Maliyet Orani: %{t_toplam/max(1,m_toplam)*100:.1f} tasarruf</span>
    </div>""", unsafe_allow_html=True)

    # Maliyet dagilimi
    col_m1, col_m2 = st.columns(2)
    with col_m1:
        fig_mal = go.Figure(go.Pie(
            values=[m_elektrik, m_dogalgaz, m_su, m_atik], labels=['Elektrik', 'Dogalgaz', 'Su', 'Atik'],
            hole=0.55, marker=dict(colors=['#58a6ff', '#d29922', '#00e676', '#f85149']),
            textinfo='label+percent'
        ))
        fig_mal.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'), height=350,
                              title=dict(text='Mevcut Maliyet Dagilimi', font=dict(color='#e6edf3')),
                              annotations=[dict(text=f'₺{m_toplam:,.0f}', x=0.5, y=0.5,
                                               font=dict(size=14, color='#e6edf3', family='JetBrains Mono'), showarrow=False)])
        st.plotly_chart(fig_mal, use_container_width=True)

    with col_m2:
        fig_tas = go.Figure(go.Pie(
            values=[t_isi_gk, t_enerji_verim, t_su_azaltma, t_atik_gk, t_cbam],
            labels=['Isi GK', 'Enerji Ver.', 'Su Azaltma', 'Atik GK', 'CBAM Opt.'],
            hole=0.55, marker=dict(colors=['#f85149', '#58a6ff', '#00e676', '#d29922', '#8b5cf6']),
            textinfo='label+percent'
        ))
        fig_tas.update_layout(paper_bgcolor='#0d1117', font=dict(color='#8b949e', family='Outfit'), height=350,
                              title=dict(text='Tasarruf Potansiyeli Dagilimi', font=dict(color='#e6edf3')),
                              annotations=[dict(text=f'₺{t_toplam:,.0f}', x=0.5, y=0.5,
                                               font=dict(size=14, color='#00e676', family='JetBrains Mono'), showarrow=False)])
        st.plotly_chart(fig_tas, use_container_width=True)

    # 12 aylik projeksiyon
    st.markdown("<p class='section-header'>12 Aylik Kumulatif Tasarruf Projeksiyon</p>", unsafe_allow_html=True)
    aylar_p = list(range(1, 13))
    # Ilk aylarda tam tasarruf gerceklesmez, kademeli artis
    uygulama_orani = [0.2, 0.35, 0.5, 0.65, 0.75, 0.82, 0.88, 0.92, 0.95, 0.97, 0.98, 1.0]
    aylik_gerceklesen = [t_toplam * o for o in uygulama_orani]
    kumulatif = np.cumsum(aylik_gerceklesen).tolist()

    fig_proj_m = make_subplots(specs=[[{"secondary_y": True}]])
    fig_proj_m.add_trace(go.Bar(x=aylar_p, y=aylik_gerceklesen, name='Aylik Tasarruf', marker_color='#00e676', opacity=0.7))
    fig_proj_m.add_trace(go.Scatter(x=aylar_p, y=kumulatif, name='Kumulatif', line=dict(color='#58a6ff', width=3)), secondary_y=True)
    fig_proj_m.update_layout(paper_bgcolor='#0d1117', plot_bgcolor='#0d1117',
                              font=dict(color='#8b949e', family='Outfit'), height=400,
                              xaxis=dict(title='Ay', gridcolor='#21262d'),
                              yaxis=dict(title='TL/Ay', gridcolor='#21262d'),
                              yaxis2=dict(title='Kumulatif TL', gridcolor='#21262d'),
                              legend=dict(orientation='h', y=-0.15))
    st.plotly_chart(fig_proj_m, use_container_width=True)

    # Birim maliyet
    st.markdown("<p class='section-header'>Birim Uretim Maliyet Analizi</p>", unsafe_allow_html=True)
    if aylik_uretim > 0:
        birim_el = m_elektrik / (aylik_uretim * 1000)
        birim_gaz = m_dogalgaz / (aylik_uretim * 1000)
        birim_su = m_su / (aylik_uretim * 1000)
        birim_atik = m_atik / (aylik_uretim * 1000)
        birim_toplam = birim_el + birim_gaz + birim_su + birim_atik

        bm1, bm2, bm3, bm4, bm5 = st.columns(5)
        bm1.metric("Elektrik", f"₺{birim_el:.2f}/kg")
        bm2.metric("Dogalgaz", f"₺{birim_gaz:.2f}/kg")
        bm3.metric("Su", f"₺{birim_su:.2f}/kg")
        bm4.metric("Atik", f"₺{birim_atik:.2f}/kg")
        bm5.metric("TOPLAM", f"₺{birim_toplam:.2f}/kg")


# ==============================================================================
# --- MODUL 13: DIJITAL URUN PASAPORTU ---
# ==============================================================================
elif menu == "Dijital Urun Pasaportu":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🆔 Dijital Urun Pasaportu (DPP)</h1>", unsafe_allow_html=True)

    tab_d1, tab_d2 = st.tabs(["Pasaport Olustur", "Gecmis Pasaportlar"])

    with tab_d1:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown("<p class='section-header'>Urun Tanimlama</p>", unsafe_allow_html=True)
            urun_ad = st.text_input("Kumas Kalitesi:", "Suprem Penye - %100 Organik Pamuk")
            lot_no = st.text_input("Parti / Lot No:", f"2026-DOSAB-{datetime.now().strftime('%H%M')}")
            uretim_tarihi = st.date_input("Uretim Tarihi:", datetime.now())
            agirlik = st.number_input("Parti Agirligi (kg):", value=2500)
            
            # Bilesenler
            dpp_bilesenler = st.multiselect("Kullanilan Bilesenler:", master_df['Bilesen'].tolist(),
                                            default=['Pamuk (Organik)', 'Reaktif Mavi', 'Silikon Yumusatici'])
            dpp_df = master_df[master_df['Bilesen'].isin(dpp_bilesenler)]

            # Hesaplamalar
            karbon_skor = dpp_df['Karbon_Ayak_Izi'].mean() if len(dpp_df) > 0 else 0
            su_skor = dpp_df['Su_Tuketimi_L_KG'].mean() if len(dpp_df) > 0 else 0
            risk_skor = dpp_df['Risk_Skoru'].mean() if len(dpp_df) > 0 else 0
            yasakli_var = len(dpp_df[dpp_df['Durum'] == 'Yasakli']) > 0
            zdhc_uyum = "BASARISIZ" if yasakli_var else ("Level 2" if risk_skor > 20 else "Level 3")

            # DPP hash (blockchain simule)
            dpp_hash = hashlib.sha256(f"{lot_no}{urun_ad}{secilen_firma}{uretim_tarihi}".encode()).hexdigest()[:16]
            
            # QR icin URL olustur (gercek ortamda kendi domaininize yonlendirir)
            import urllib.parse
            dpp_qr_params = urllib.parse.urlencode({
                'id': dpp_hash,
                'lot': lot_no,
                'uretici': secilen_firma,
                'kalite': urun_ad,
                'karbon': f'{karbon_skor:.2f}',
                'su': f'{su_skor:.0f}',
                'zdhc': zdhc_uyum,
                'tarih': str(uretim_tarihi)
            })
            # Gercek uretimde: https://sizin-domain.com/dpp?{params}
            # Simdilik ornek bir DPP dogrulama sayfasi URL'si
            dpp_qr_url = f"https://dosab-textile-os.vercel.app/dpp?{dpp_qr_params}"

        with c2:
            uyum_renk = '#f85149' if yasakli_var else '#00e676'
            uyum_text = zdhc_uyum

            st.markdown(f"""
            <div class="dpp-passport">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h2 style='color:#00e676; margin:0; font-family: Outfit; font-weight: 700;'>DPP v2.0</h2>
                        <span style='color: #8b949e; font-family: JetBrains Mono; font-size: 0.8rem;'>DIJITAL URUN PASAPORTU</span>
                    </div>
                    <img src="https://api.qrserver.com/v1/create-qr-code/?size=120x120&data={urllib.parse.quote(dpp_qr_url, safe='')}&bgcolor=0d1117&color=00e676"
                         style="border: 2px solid #00e676; border-radius: 8px;">
                </div>
                <hr style='border-color:#21262d; margin: 16px 0;'>
                <table style='width:100%; font-family: Outfit; color: #e6edf3;'>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Uretici</td><td style='text-align:right; font-weight:600;'>{secilen_firma}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Kalite</td><td style='text-align:right; font-weight:600;'>{urun_ad}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Lot No</td><td style='text-align:right; font-family: JetBrains Mono;'>{lot_no}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Uretim</td><td style='text-align:right;'>{uretim_tarihi}</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Agirlik</td><td style='text-align:right;'>{agirlik:,} kg</td></tr>
                    <tr><td colspan='2'><hr style='border-color:#21262d;'></td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Karbon Skoru</td><td style='text-align:right; font-weight:600;'>{karbon_skor:.2f} kg CO2/kg</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Su Skoru</td><td style='text-align:right; font-weight:600;'>{su_skor:,.0f} L/kg</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Risk Skoru</td><td style='text-align:right; font-weight:600;'>{risk_skor:.0f}/100</td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>ZDHC Uyum</td><td style='text-align:right; color:{uyum_renk}; font-weight:700;'>{uyum_text}</td></tr>
                    <tr><td colspan='2'><hr style='border-color:#21262d;'></td></tr>
                    <tr><td style='color:#8b949e; padding:6px 0;'>Blockchain Hash</td><td style='text-align:right; font-family: JetBrains Mono; font-size:0.75rem; color:#58a6ff;'>0x{dpp_hash}</td></tr>
                </table>
            </div>
            """, unsafe_allow_html=True)

    with tab_d2:
        st.markdown("<p class='section-header'>Kayitli DPP Gecmisi</p>", unsafe_allow_html=True)
        st.info("Bu ozellik veritabani entegrasyonu ile aktif olacaktir. Simdilik son olusturulan pasaport gosterilmektedir.")


# ==============================================================================
# --- MODUL 6: UYARI MERKEZI ---
# ==============================================================================
elif menu == "Uyari Merkezi":
    st.markdown("<h1 style='font-family: Outfit; color: #e6edf3;'>🔔 Uyari Merkezi</h1>", unsafe_allow_html=True)

    # Aktif uyarilar
    st.markdown("<p class='section-header'>Aktif Uyarilar</p>", unsafe_allow_html=True)
    if auto_alerts:
        render_alerts(auto_alerts)
    else:
        st.success("Aktif uyari bulunmamaktadir.")

    # Alert log
    st.markdown("<p class='section-header'>Uyari Gecmisi</p>", unsafe_allow_html=True)
    if st.session_state.alert_log:
        log_df = pd.DataFrame(st.session_state.alert_log)
        st.dataframe(log_df, use_container_width=True, hide_index=True)
    else:
        st.caption("Henuz uyari kaydedilmemistir.")

    # Esik degerleri ayarlama
    st.markdown("<p class='section-header'>Uyari Esik Degerleri</p>", unsafe_allow_html=True)
    with st.expander("Esik Degerlerini Duzenle"):
        st.number_input("Atik Kritik Esik (Ton/Ay):", value=100)
        st.number_input("Atik Uyari Esik (Ton/Ay):", value=60)
        st.number_input("Enerji Uyari Esik (kWh/Ay):", value=150000)
        st.caption("Bu degerler session boyunca gecerlidir.")


# ==============================================================================
# --- SIDEBAR: PDF RAPOR IHRACAT ---
# ==============================================================================
st.sidebar.markdown("---")
st.sidebar.subheader("📄 Rapor Ihracat")

makine_analiz_data = st.session_state.get('makine_analiz', None)
cbam_analiz_data = st.session_state.get('cbam_data', None)

pdf_output = generate_professional_pdf(
    firma=secilen_firma,
    sektor=sektor,
    atik_ton=atik_miktari,
    makine_analiz=makine_analiz_data,
    cbam_data=cbam_analiz_data
)

st.sidebar.download_button(
    label="Profesyonel Rapor Indir (PDF)",
    data=pdf_output,
    file_name=f"{secilen_firma}_Rapor_{datetime.now().strftime('%Y%m%d')}.pdf",
    mime="application/pdf",
    use_container_width=True
)

st.sidebar.caption(f"Rapor: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
st.sidebar.caption("DOSAB Textile OS v2.0")