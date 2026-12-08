import os
import sys
import streamlit as st

def get_resource_path(relative_path: str) -> str:
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

logo_file = get_resource_path("logo.png")
icono_paxina = logo_file if os.path.exists(logo_file) else "⚡"

st.set_page_config(
    page_title="Suite de Transformadores",
    page_icon=icono_paxina,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Tipografía Arial global manteniendo intactas as iconas de Material Symbols
st.markdown("""
<style>
    html, body, .stApp, .stMarkdown, .stTextInput, .stNumberInput,
    .stSelectbox, .stRadio, .stSlider, .stButton, .stDownloadButton, [data-testid="stMetric"],
    [data-testid="stSidebar"], h1, h2, h3, h4, p, label, table {
        font-family: Arial, Helvetica, sans-serif !important;
    }
    span:not([data-testid="stIconMaterial"]):not([class*="material"]) {
        font-family: Arial, Helvetica, sans-serif !important;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    if os.path.exists(logo_file):
        st.image(logo_file, width=165)
    st.markdown("### 🧭 Menú Principal")
    ferramenta = st.radio(
        "Selecciona a aplicación:",
        options=[
            "📐 Cálculo e Simulación previa",
            "🔬 Cálculos Elementais e Ensaios"
        ],
        index=0
    )
    st.markdown("---")

archivo_objetivo = (
    "app_transformadores.py"
    if ferramenta.startswith("📐")
    else "ensaios_transformadores.py"
)
ruta_script = get_resource_path(archivo_objetivo)

# Evita o erro de dobre st.set_page_config() ao executar os scripts secundarios
_original_set_page_config = st.set_page_config
st.set_page_config = lambda *args, **kwargs: None

try:
    with open(ruta_script, "r", encoding="utf-8") as f:
        codigo_modulo = f.read()
    contexto_exec = {
        "__name__": "__main__",
        "__file__": ruta_script,
    }
    exec(compile(codigo_modulo, ruta_script, "exec"), contexto_exec)
finally:
    st.set_page_config = _original_set_page_config
