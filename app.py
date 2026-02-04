import streamlit as st
import sys
import os

# ⚡ CONFIGURACIÓN MÍNIMA PRIMERO
st.set_page_config(
    page_title="Gestión de Médicos",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Mostrar mensaje de carga inmediato
st.title("🏥 Sistema de Gestión de Médicos")
with st.spinner("Inicializando sistema..."):
    # Configurar path para módulos
    sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

# Navegación SIMPLE en sidebar
with st.sidebar:
    st.markdown("## 📋 Navegación")
    
    page = st.radio(
        "Selecciona una sección:",
        ["🏠 Inicio", "👥 Recursos Humanos", "🧾 Facturación", "📅 Calendarios", "📊 Gerencia", "Cálculos"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Estado del sistema
    try:
        from utils.firebase_config import check_connection
        if check_connection():
            st.success("✅ BD Conectada")
        else:
            st.warning("⚠️ Configurar Firebase")
    except:
        st.info("🔧 Sistema inicializando...")
    
    st.caption("Versión 1.0")

# Redirección con manejo de errores
try:
    if page == "🏠 Inicio":
        st.switch_page("pages/00_Inicio.py")
    elif page == "👥 Recursos Humanos":
        st.switch_page("pages/01_Recursos_Humanos.py")
    elif page == "🧾 Facturación":
        st.switch_page("pages/02_Facturacion.py")
    elif page == "📅 Calendarios":  # ← Nueva opción
        st.switch_page("pages/04_Calendarios.py")
    elif page == "📊 Gerencia":
        st.switch_page("pages/03_Gerencia.py")
    elif page == "Calculos":
        st.switch_page("pages/Calculos.py")
        
except Exception as e:
    # Fallback si hay error al cambiar página
    st.error(f"⚠️ Error al cargar la página: {str(e)}")
    st.info("Cargando contenido básico...")
    
    # Contenido de respaldo
    st.markdown("---")
    st.subheader("Sistema de Gestión Médica")
    st.write("""
    **Funcionalidades disponibles:**
    1. 👥 Gestión de médicos (autónomos y empleados)
    2. 🧾 Facturación con cálculo automático de IRPF
    3. 📊 Reportes gerenciales y estadísticas
    4. 🔐 Base de datos segura en Firebase
    """)
    
    if st.button("🔁 Reintentar carga completa"):
        st.rerun()
