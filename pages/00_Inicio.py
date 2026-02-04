import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

#sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))
from utils.database_service import DatabaseService
st.set_page_config(page_title="Inicio", layout="wide")

#st.title("🏠 Dashboard Principal")

# Mostrar algo inmediatamente
#st.success("✅ Sistema cargado correctamente")
#########
try:
    # Importar aquí para evitar problemas
    from database_service import DatabaseService
  
    # Estadísticas básicas
    col1, col2, col3 = st.columns(3)
    
    with st.spinner("Cargando datos..."):
        medicos = DatabaseService.obtener_medicos(activos_only=True)
        facturas = DatabaseService.obtener_todas_facturas()
    
    with col1:
        st.metric("👨‍⚕️ Médicos Activos", len(medicos))
    
    with col2:
        facturas_pendientes = len([f for f in facturas if not f.pagada])
        st.metric("⏳ Facturas Pendientes", facturas_pendientes)
    
    with col3:
        total_pendiente = sum(f.total for f in facturas if not f.pagada)
        st.metric("💰 Total Pendiente", f"€{total_pendiente:,.2f}")


except Exception as e:
    st.warning(f"⚠️ Datos limitados: {str(e)[:100]}")
    
    # Mostrar estadísticas de ejemplo
    col1, col2, col3 = st.columns(3)
    with col1: st.metric("👨‍⚕️ Médicos Activos", "Cargando...")
    with col2: st.metric("⏳ Facturas Pendientes", "Cargando...")
    with col3: st.metric("💰 Total Pendiente", "€0,00")
######
# Bienvenida
st.markdown("---")
st.markdown("""
### 👋 Bienvenido al Sistema de Gestión Médica

**Funcionalidades disponibles:**
- 📋 **Registro de médicos** (autónomos y empleados)
- 📄 **Gestión documental** (contratos, certificados, etc.)
- 🧾 **Facturación automática** con IRPF (Barcelona/Cataluña)
- 📊 **Reportes gerenciales** y estadísticas

**Estado del sistema:** ✅ **Operativo**
""")

# Accesos rápidos
#st.markdown("### ⚡ Accesos Rápidos")
col_acc1, col_acc2, col_acc3, col_acc4, col_acc5 = st.columns(5)

with col_acc1:
    if st.button("👥 **Gestionar Médicos**", use_container_width=True, type="primary"):
        st.switch_page("pages/01_Recursos_Humanos.py")

with col_acc2:
    if st.button("🧾 **Generar Factura**", use_container_width=True):
        st.switch_page("pages/02_Facturacion.py")

with col_acc3:  # ← Nueva columna
    if st.button("📅 **Ver Calendarios**", use_container_width=True):
        st.switch_page("pages/04_Calendarios.py")

with col_acc4:
    if st.button("📊 **Ver Reportes**", use_container_width=True):
        st.switch_page("pages/03_Gerencia.py")

with col_acc5:
    if st.button("📊 **Ver Reportes**", use_container_width=True):
        st.switch_page("pages/Calculos.py")


# Información del sistema
with st.expander("ℹ️ Información del Sistema"):
    st.write("**Versión:** 1.0.0")
    st.write(f"**Fecha:** {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    st.write("**Desarrollado por:** Sebastiano Fallone Lapi")
