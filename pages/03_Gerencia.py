import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date, timedelta
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))
from database_service import DatabaseService

st.set_page_config(page_title="Gerencia", layout="wide")

st.title("📊 Panel Gerencial")

# Obtener datos
with st.spinner("Cargando datos..."):
    medicos = DatabaseService.obtener_medicos(activos_only=False)
    facturas = DatabaseService.obtener_todas_facturas()

# ===== KPI PRINCIPALES =====
st.markdown("### 📈 KPI Principales")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_medicos = len(medicos)
    medicos_activos = len([m for m in medicos if m.activo])
    st.metric("Total Médicos", total_medicos, f"{medicos_activos} activos")

with col2:
    total_facturas = len(facturas)
    facturas_pagadas = len([f for f in facturas if f.pagada])
    st.metric("Total Facturas", total_facturas, f"{facturas_pagadas} pagadas")

with col3:
    total_facturado = sum(f.subtotal for f in facturas)
    st.metric("Total Facturado", f"€{total_facturado:,.2f}")

with col4:
    # CORRECCIÓN: Cambiar retencion_irpf por irpf_monto
    total_irpf = sum(f.irpf_monto for f in facturas)
    st.metric("Total IRPF", f"€{total_irpf:,.2f}")

# ===== GRÁFICOS =====
st.markdown("---")
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader("📊 Distribución por Tipo de Contrato")
    
    autonomos = len([m for m in medicos if m.tipo_contrato == "Autónomo" and m.activo])
    empleados = len([m for m in medicos if m.tipo_contrato == "Empleado" and m.activo])
    
    if autonomos + empleados > 0:
        data = pd.DataFrame({
            'Tipo': ['Autónomos', 'Empleados'],
            'Cantidad': [autonomos, empleados]
        })
        
        fig = px.pie(data, values='Cantidad', names='Tipo', 
                     color_discrete_sequence=px.colors.qualitative.Set3)
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay médicos activos")

with col_graf2:
    st.subheader("💰 Facturación por Estado")
    
    facturas_pagadas_val = sum(f.total for f in facturas if f.pagada)
    facturas_pendientes_val = sum(f.total for f in facturas if not f.pagada)
    
    if facturas_pagadas_val + facturas_pendientes_val > 0:
        data = pd.DataFrame({
            'Estado': ['Pagadas', 'Pendientes'],
            'Monto': [facturas_pagadas_val, facturas_pendientes_val]
        })
        
        fig = px.bar(data, x='Estado', y='Monto', 
                     color='Estado',
                     color_discrete_sequence=['green', 'orange'])
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay facturas")

# ===== TOP MÉDICOS =====
st.markdown("---")
st.subheader("🏆 Top Médicos por Facturación")

if facturas:
    # Calcular facturación por médico
    facturacion_medicos = {}
    for factura in facturas:
        if factura.medico_nombre not in facturacion_medicos:
            facturacion_medicos[factura.medico_nombre] = 0
        facturacion_medicos[factura.medico_nombre] += factura.total
    
    # Crear DataFrame
    top_data = []
    for medico, total in facturacion_medicos.items():
        # Encontrar tipo de contrato
        tipo = "Desconocido"
        for m in medicos:
            if m.nombre == medico:
                tipo = m.tipo_contrato
                break
        
        top_data.append({
            "Médico": medico,
            "Tipo": tipo,
            "Total Facturado": total,
            "Facturas": len([f for f in facturas if f.medico_nombre == medico])
        })
    
    if top_data:
        df_top = pd.DataFrame(top_data)
        df_top = df_top.sort_values("Total Facturado", ascending=False).head(10)
        
        # Mostrar tabla
        st.dataframe(
            df_top.style.format({
                "Total Facturado": "€{:,.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )
        
        # Gráfico
        fig_top = px.bar(
            df_top.head(5),
            x='Médico',
            y='Total Facturado',
            color='Tipo',
            title="Top 5 Médicos por Facturación",
            labels={'Total Facturado': 'Facturación (€)'},
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_top.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_top, use_container_width=True)

# ===== DOCUMENTACIÓN =====
st.markdown("---")
st.subheader("📋 Estado de Documentación")

medicos_activos = [m for m in medicos if m.activo]
if medicos_activos:
    doc_completa = 0
    doc_incompleta = 0
    
    for medico in medicos_activos:
        # Verificar documentos básicos
        documentos_basicos = [
            medico.contrato_firmado,
            medico.entrego_dni,
            medico.entrego_certificado_bancario,
            medico.entrego_certificado_rc
        ]
        
        # Solo verificar carnet colegiado para médicos
        if hasattr(medico, 'tipo_profesional') and "Médico" in medico.tipo_profesional:
            documentos_basicos.append(medico.entrego_carnet_colegiado)
        
        if all(documentos_basicos):
            doc_completa += 1
        else:
            doc_incompleta += 1
    
    col_doc1, col_doc2 = st.columns(2)
    
    with col_doc1:
        st.metric("Documentación Completa", doc_completa)
    
    with col_doc2:
        st.metric("Documentación Incompleta", doc_incompleta)
    
    if doc_incompleta > 0:
        st.warning(f"⚠️ {doc_incompleta} profesionales tienen documentación incompleta")
        
        # Listar profesionales con documentación incompleta
        incompletos = []
        for medico in medicos_activos:
            # Solo mostrar los que faltan documentos críticos
            if not (medico.contrato_firmado and medico.entrego_dni and 
                   medico.entrego_certificado_bancario):
                incompletos.append({
                    "Médico": medico.nombre,
                    "Tipo": getattr(medico, 'tipo_profesional', 'Médico Traumatólogo'),
                    "Contrato": "✅" if medico.contrato_firmado else "❌",
                    "DNI": "✅" if medico.entrego_dni else "❌",
                    "Cert. Bancario": "✅" if medico.entrego_certificado_bancario else "❌"
                })
        
        if incompletos:
            st.dataframe(pd.DataFrame(incompletos), use_container_width=True)

# ===== ESTADÍSTICAS POR TIPO DE PROFESIONAL =====
st.markdown("---")
st.subheader("👥 Distribución por Tipo de Profesional")

if medicos_activos:
    # Contar por tipo de profesional
    tipos_profesionales = {}
    for medico in medicos_activos:
        tipo = getattr(medico, 'tipo_profesional', 'Médico Traumatólogo')
        tipos_profesionales[tipo] = tipos_profesionales.get(tipo, 0) + 1
    
    if tipos_profesionales:
        data_tipos = pd.DataFrame({
            'Tipo': list(tipos_profesionales.keys()),
            'Cantidad': list(tipos_profesionales.values())
        })
        
        fig_tipos = px.pie(data_tipos, values='Cantidad', names='Tipo',
                          color_discrete_sequence=px.colors.qualitative.Set1)
        fig_tipos.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_tipos, use_container_width=True)

# ===== ESTADÍSTICAS POR ESPECIALIDAD =====
st.markdown("---")
st.subheader("🎯 Distribución por Especialidad/Función")

if medicos_activos:
    # Contar por especialidad/función
    especialidades = {}
    for medico in medicos_activos:
        especialidad = medico.especialidad
        if not especialidad:
            especialidad = "Sin especificar"
        especialidades[especialidad] = especialidades.get(especialidad, 0) + 1
    
    if especialidades:
        data_especialidades = pd.DataFrame({
            'Especialidad/Función': list(especialidades.keys()),
            'Cantidad': list(especialidades.values())
        }).sort_values('Cantidad', ascending=False)
        
        # Mostrar tabla
        st.dataframe(data_especialidades, use_container_width=True, hide_index=True)
        
        # Gráfico de barras para las top 10 especialidades
        if len(data_especialidades) > 10:
            data_top10 = data_especialidades.head(10)
        else:
            data_top10 = data_especialidades
        
        if len(data_top10) > 0:
            fig_especialidades = px.bar(data_top10, 
                                       x='Especialidad/Función', 
                                       y='Cantidad',
                                       color='Especialidad/Función',
                                       title="Top Especialidades/Funciones")
            fig_especialidades.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_especialidades, use_container_width=True)

# ===== REPORTE DETALLADO =====
st.markdown("---")
st.subheader("📄 Reporte Detallado")

with st.expander("Ver Detalles Completos"):
    col_rep1, col_rep2 = st.columns(2)
    
    with col_rep1:
        st.write("**📊 Estadísticas de Profesionales**")
        st.write(f"Total profesionales: {len(medicos)}")
        st.write(f"Profesionales activos: {len([m for m in medicos if m.activo])}")
        st.write(f"Profesionales inactivos: {len([m for m in medicos if not m.activo])}")
        
        # Contar por tipo
        medicos_traumatologos = len([m for m in medicos if getattr(m, 'tipo_profesional', 'Médico Traumatólogo') == "Médico Traumatólogo" and m.activo])
        personal_no_medico = len([m for m in medicos if getattr(m, 'tipo_profesional', 'Médico Traumatólogo') != "Médico Traumatólogo" and m.activo])
        st.write(f"Médicos traumatólogos: {medicos_traumatologos}")
        st.write(f"Personal no médico: {personal_no_medico}")
        st.write(f"Médicos autónomos: {len([m for m in medicos if m.tipo_contrato == 'Autónomo'])}")
        st.write(f"Médicos empleados: {len([m for m in medicos if m.tipo_contrato == 'Empleado'])}")
    
    with col_rep2:
        st.write("**💰 Estadísticas Financieras**")
        st.write(f"Total facturado: €{total_facturado:,.2f}")
        st.write(f"Total IRPF: €{total_irpf:,.2f}")
        st.write(f"Total neto: €{sum(f.total for f in facturas):,.2f}")
        st.write(f"Facturas pendientes: {len([f for f in facturas if not f.pagada])}")
        st.write(f"Valor pendiente: €{sum(f.total for f in facturas if not f.pagada):,.2f}")
    
    # Proyectos
    st.write("**📁 Distribución por Proyecto**")
    proyectos = {}
    for medico in medicos_activos:
        if medico.proyecto not in proyectos:
            proyectos[medico.proyecto] = 0
        proyectos[medico.proyecto] += 1
    
    if proyectos:
        df_proyectos = pd.DataFrame({
            'Proyecto': list(proyectos.keys()),
            'Profesionales': list(proyectos.values())
        }).sort_values('Profesionales', ascending=False)
        st.dataframe(df_proyectos, use_container_width=True)
    
    # Facturación por mes
    st.write("**📅 Facturación Mensual**")
    if facturas:
        # Agrupar facturas por mes
        facturas_por_mes = {}
        for factura in facturas:
            mes = factura.fecha_emision.strftime("%Y-%m")
            if mes not in facturas_por_mes:
                facturas_por_mes[mes] = {
                    'facturas': 0,
                    'total': 0,
                    'irpf': 0
                }
            facturas_por_mes[mes]['facturas'] += 1
            facturas_por_mes[mes]['total'] += factura.total
            facturas_por_mes[mes]['irpf'] += factura.irpf_monto
        
        if facturas_por_mes:
            df_meses = pd.DataFrame([
                {
                    'Mes': mes,
                    'Facturas': data['facturas'],
                    'Total Facturado': data['total'],
                    'IRPF': data['irpf']
                }
                for mes, data in facturas_por_mes.items()
            ]).sort_values('Mes')
            
            st.dataframe(
                df_meses.style.format({
                    'Total Facturado': '€{:,.2f}',
                    'IRPF': '€{:,.2f}'
                }),
                use_container_width=True,
                hide_index=True
            )

# Botón para volver
st.markdown("---")
if st.button("🏠 Volver al Inicio"):
    st.switch_page("pages/00_Inicio.py")
