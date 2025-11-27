import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Gestión de Equipos TI - Universidad",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuración API
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

def init_session_state():
    """Inicializar configuración básica"""
    if 'api_base_url' not in st.session_state:
        st.session_state.api_base_url = API_BASE_URL
    if 'page' not in st.session_state:
        st.session_state.page = 'Dashboard'

def sidebar_navigation():
    """Navegación lateral"""
    st.sidebar.title("🏢 Universidad Pública")
    st.sidebar.markdown("### Sistema de Gestión de TI")
    st.sidebar.markdown("---")
    
    # Navegación principal
    page = st.sidebar.radio(
        "Navegación",
        ["📊 Dashboard", "🏢 Proveedores", "💻 Equipos", "🔧 Mantenimiento", "📈 Reportes"],
        index=0
    )
    
    # Actualizar página seleccionada
    st.session_state.page = page.replace("📊 ", "").replace("🏢 ", "").replace("💻 ", "").replace("🔧 ", "").replace("📈 ", "")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Desarrollado por:**")
    st.sidebar.markdown("Departamento de TI - Universidad")

def main():
    init_session_state()
    sidebar_navigation()
    
    # Navegación entre páginas
    if st.session_state.page == "Dashboard":
        from pages.dashboard import mostrar_dashboard
        mostrar_dashboard()
        
    elif st.session_state.page == "Proveedores":
        from pages.proveedores import mostrar_proveedores
        mostrar_proveedores()
        
    elif st.session_state.page == "Equipos":
        from pages.equipos import mostrar_equipos
        mostrar_equipos()
        
    elif st.session_state.page == "Mantenimiento":
        from pages.mantenimiento import mostrar_mantenimiento
        mostrar_mantenimiento()
        
    elif st.session_state.page == "Reportes":
        from pages.reportes import mostrar_reportes
        mostrar_reportes()

if __name__ == "__main__":
    main()
