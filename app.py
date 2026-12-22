from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="RMS Titanic - 3D Simulation",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Remove default Streamlit padding so the 3D scene fills the screen
st.markdown("""
    <style>
        .block-container { padding: 0rem; max-width: 100%; }
        header[data-testid="stHeader"] { display: none; }
        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }
    </style>
""", unsafe_allow_html=True)

html_path = Path(__file__).parent / "titanicsimulator.py"
html_content = html_path.read_text(encoding="utf-8")

components.html(html_content, height=850, scrolling=False)
