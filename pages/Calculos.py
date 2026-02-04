# pages/04_Calculos.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import tempfile
import os

st.set_page_config(page_title="Cálculos y Análisis", layout="wide")

st.title("📊 Cálculos y Análisis de Prestaciones")

st.markdown("""
Esta herramienta permite analizar datos de prestaciones médicas desde archivos Excel.
Carga un archivo Excel con los datos de prestaciones para realizar cálculos y análisis.
""")

# ===== INICIALIZAR SESSION STATE =====
if 'procesado' not in st.session_state:
    st.session_state.procesado = False
if 'df_procesado' not in st.session_state:
    st.session_state.df_procesado = None
if 'resultados' not in st.session_state:
    st.session_state.resultados = None
if 'mostrar_tipo_prestacion' not in st.session_state:
    st.session_state.mostrar_tipo_prestacion = False
if 'profesional_seleccionado' not in st.session_state:
    st.session_state.profesional_seleccionado = None
if 'descripcion_seleccionada' not in st.session_state:
    st.session_state.descripcion_seleccionada = None
if 'tipos_prestacion_seleccionados' not in st.session_state:
    st.session_state.tipos_prestacion_seleccionados = []

# ===== CONFIGURACIÓN DE COLUMNAS ESPERADAS =====
COLUMNAS_ESPERADAS = [
    'Profesional',
    'Tipo de Prestación 2', 
    'Código de Prestación',
    'Descripción de Prestación',
    'Aseguradora',
    'Importe HHMM',
    '% Liquidación',
    'Categoría Ajuste'
]

# ===== FUNCIONES DE CÁLCULO =====
def procesar_excel(df):
    """Procesa el DataFrame de Excel y realiza todos los cálculos"""
    
    resultados = {}
    
    # 1. Copiar el DataFrame original
    df_procesado = df.copy()
    
    # 2. Limpiar y normalizar nombres de columnas
    columnas_existentes = df_procesado.columns.tolist()
    
    # Buscar columnas por nombres similares
    for col_esperada in COLUMNAS_ESPERADAS:
        if col_esperada not in columnas_existentes:
            # Buscar columnas que contengan el nombre esperado
            posibles = [c for c in columnas_existentes if col_esperada.lower() in c.lower()]
            if posibles:
                # Usar la primera coincidencia
                df_procesado[col_esperada] = df_procesado[posibles[0]]
    
    # 3. Rellenar valores vacíos en Aseguradora con "PRIVADO"
    if 'Aseguradora' in df_procesado.columns:
        df_procesado['Aseguradora'] = df_procesado['Aseguradora'].fillna('PRIVADO')
        df_procesado['Aseguradora'] = df_procesado['Aseguradora'].replace('', 'PRIVADO')
    
    # 4. Crear columna "Descripción Final" que use Categoría Ajuste si Descripción de Prestación está vacía
    if 'Descripción de Prestación' in df_procesado.columns and 'Categoría Ajuste' in df_procesado.columns:
        condiciones = (
            df_procesado['Descripción de Prestación'].isna() | 
            (df_procesado['Descripción de Prestación'] == '') |
            (df_procesado['Descripción de Prestación'].str.strip() == '')
        )
        
        df_procesado['Descripción Final'] = np.where(
            condiciones,
            df_procesado['Categoría Ajuste'],
            df_procesado['Descripción de Prestación']
        )
    else:
        if 'Descripción de Prestación' in df_procesado.columns:
            df_procesado['Descripción Final'] = df_procesado['Descripción de Prestación']
        elif 'Categoría Ajuste' in df_procesado.columns:
            df_procesado['Descripción Final'] = df_procesado['Categoría Ajuste']
        else:
            df_procesado['Descripción Final'] = 'No especificado'
    
    # 5. Calcular columna "100% facturado"
    # Convertir a numérico, manejando posibles errores
    if '% Liquidación' in df_procesado.columns:
        df_procesado['% Liquidación'] = pd.to_numeric(df_procesado['% Liquidación'], errors='coerce')
    else:
        df_procesado['% Liquidación'] = 0
    
    if 'Importe HHMM' in df_procesado.columns:
        df_procesado['Importe HHMM'] = pd.to_numeric(df_procesado['Importe HHMM'], errors='coerce')
    else:
        df_procesado['Importe HHMM'] = 0
    
    # Reemplazar NaN con 0 para cálculos
    df_procesado['% Liquidación'] = df_procesado['% Liquidación'].fillna(0)
    df_procesado['Importe HHMM'] = df_procesado['Importe HHMM'].fillna(0)
    
    # Calcular 100% facturado
    condiciones = df_procesado['% Liquidación'] > 0
    df_procesado['100% facturado'] = np.where(
        condiciones,
        df_procesado['Importe HHMM'] / (df_procesado['% Liquidación'] / 100),
        df_procesado['Importe HHMM']
    )
    
    # 6. Cálculo 1: Monto a pagar por Profesional
    # Filtrar filas con profesionales vacíos
    if 'Profesional' in df_procesado.columns:
        df_profesionales = df_procesado[df_procesado['Profesional'].notna() & (df_procesado['Profesional'] != '')]
    else:
        df_profesionales = pd.DataFrame()
    
    if len(df_profesionales) > 0:
        # Total por profesional
        por_profesional_total = df_profesionales.groupby('Profesional').agg({
            'Importe HHMM': 'sum',
            '100% facturado': 'sum'
        }).reset_index()
        por_profesional_total.columns = ['Profesional', 'Total a Pagar', 'Total 100% Facturado']
        
        # Por profesional y Tipo de Prestación 2
        if 'Tipo de Prestación 2' in df_profesionales.columns:
            por_profesional_tipo = df_profesionales.groupby(['Profesional', 'Tipo de Prestación 2']).agg({
                'Importe HHMM': 'sum',
                '100% facturado': 'sum',
                'Código de Prestación': 'count'
            }).reset_index()
            por_profesional_tipo.columns = ['Profesional', 'Tipo de Prestación 2', 'Total a Pagar', 'Total 100% Facturado', 'Cantidad Prestaciones']
        else:
            por_profesional_tipo = pd.DataFrame(columns=['Profesional', 'Tipo de Prestación 2', 'Total a Pagar', 'Total 100% Facturado', 'Cantidad Prestaciones'])
        
        # Por profesional y Descripción Final
        por_profesional_codigo = df_profesionales.groupby(['Profesional', 'Descripción Final']).agg({
            'Importe HHMM': 'sum',
            '100% facturado': 'sum',
            'Código de Prestación': 'count'
        }).reset_index()
        por_profesional_codigo.columns = ['Profesional', 'Descripción', 'Total a Pagar', 'Total 100% Facturado', 'Cantidad']
        
        resultados['por_profesional_total'] = por_profesional_total
        resultados['por_profesional_tipo'] = por_profesional_tipo
        resultados['por_profesional_codigo'] = por_profesional_codigo
    else:
        # Crear DataFrames vacíos si no hay datos de profesionales
        resultados['por_profesional_total'] = pd.DataFrame(columns=['Profesional', 'Total a Pagar', 'Total 100% Facturado'])
        resultados['por_profesional_tipo'] = pd.DataFrame(columns=['Profesional', 'Tipo de Prestación 2', 'Total a Pagar', 'Total 100% Facturado', 'Cantidad Prestaciones'])
        resultados['por_profesional_codigo'] = pd.DataFrame(columns=['Profesional', 'Descripción', 'Total a Pagar', 'Total 100% Facturado', 'Cantidad'])
    
    # 7. Cálculo 2: Totales por Aseguradora
    # Filtrar filas con aseguradoras válidas (ya están todas con "PRIVADO" si estaban vacías)
    if 'Aseguradora' in df_procesado.columns:
        df_aseguradoras = df_procesado[df_procesado['Aseguradora'].notna() & (df_procesado['Aseguradora'] != '')]
    else:
        df_aseguradoras = pd.DataFrame()
    
    if len(df_aseguradoras) > 0:
        # Agrupar por aseguradora
        por_aseguradora = df_aseguradoras.groupby('Aseguradora').agg({
            'Importe HHMM': ['count', 'sum'],
            '100% facturado': 'sum'
        }).reset_index()
        
        # Aplanar las columnas multi-index
        por_aseguradora.columns = ['Aseguradora', 'Cantidad Prestaciones', 'Total Importe HHMM', 'Total 100% Facturado']
        
        # Ordenar por total
        por_aseguradora = por_aseguradora.sort_values('Total Importe HHMM', ascending=False)
    else:
        por_aseguradora = pd.DataFrame(columns=['Aseguradora', 'Cantidad Prestaciones', 'Total Importe HHMM', 'Total 100% Facturado'])
    
    resultados['por_aseguradora'] = por_aseguradora
    
    # 8. Cálculo 3: Top 5 Aseguradoras más caras por Descripción Final
    # Filtrar datos para este cálculo
    if all(col in df_procesado.columns for col in ['Descripción Final', 'Aseguradora', '100% facturado']):
        df_top = df_procesado[
            df_procesado['Descripción Final'].notna() & 
            df_procesado['Aseguradora'].notna() &
            (df_procesado['Aseguradora'] != '')
        ]
    else:
        df_top = pd.DataFrame()
    
    top_aseguradoras = []
    
    if len(df_top) > 0:
        for (descripcion,), grupo in df_top.groupby(['Descripción Final']):
            # Calcular promedio por aseguradora para esta descripción
            # Promedio = Total facturado / Número de prestaciones
            resumen_aseguradora = grupo.groupby('Aseguradora').agg({
                '100% facturado': ['sum', 'count']
            }).reset_index()
            
            # Aplanar columnas
            resumen_aseguradora.columns = ['Aseguradora', 'Total Facturado', 'Cantidad Prestaciones']
            
            # Calcular promedio
            resumen_aseguradora['Promedio'] = resumen_aseguradora['Total Facturado'] / resumen_aseguradora['Cantidad Prestaciones']
            
            # Ordenar por promedio descendente y tomar top 5
            resumen_aseguradora = resumen_aseguradora.sort_values('Promedio', ascending=False).head(5)
            
            for idx, row in resumen_aseguradora.iterrows():
                top_aseguradoras.append({
                    'Descripción': descripcion,
                    'Aseguradora': row['Aseguradora'],
                    'Total Facturado': row['Total Facturado'],
                    'Cantidad Prestaciones': int(row['Cantidad Prestaciones']),
                    'Promedio 100% Facturado': row['Promedio'],
                    'Posición': idx + 1
                })
    
    top_aseguradoras_df = pd.DataFrame(top_aseguradoras)
    
    if len(top_aseguradoras_df) > 0:
        # Ordenar por descripción y posición
        top_aseguradoras_df = top_aseguradoras_df.sort_values(['Descripción', 'Posición'])
    
    resultados['top_aseguradoras'] = top_aseguradoras_df
    
    # 9. Estadísticas adicionales
    # Calcular totales como enteros
    total_profesionales = df_procesado['Profesional'].nunique() if 'Profesional' in df_procesado.columns else 0
    total_prestaciones = len(df_procesado)
    total_importe_hhmm = df_procesado['Importe HHMM'].sum()
    total_100_facturado = df_procesado['100% facturado'].sum() if '100% facturado' in df_procesado.columns else 0
    promedio_liquidacion = df_procesado['% Liquidación'].mean() if '% Liquidación' in df_procesado.columns else 0
    
    stats = {
        'Total Profesionales': int(total_profesionales),
        'Total Prestaciones': int(total_prestaciones),
        'Total Importe HHMM': total_importe_hhmm,
        'Total 100% Facturado': total_100_facturado,
        'Promedio % Liquidación': promedio_liquidacion,
        'Tipos de Prestación Únicos': df_procesado['Descripción Final'].nunique() if 'Descripción Final' in df_procesado.columns else 0,
        'Aseguradoras Únicas': df_procesado['Aseguradora'].nunique() if 'Aseguradora' in df_procesado.columns else 0
    }
    
    resultados['estadisticas'] = pd.DataFrame(list(stats.items()), columns=['Métrica', 'Valor'])
    
    return df_procesado, resultados

def mostrar_resultados():
    """Muestra todos los resultados en pestañas"""
    
    if st.session_state.df_procesado is None or st.session_state.resultados is None:
        st.warning("No hay datos procesados. Por favor, carga y procesa un archivo primero.")
        return
    
    df_procesado = st.session_state.df_procesado
    resultados = st.session_state.resultados
    
    # Crear tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Resumen General",
        "👨‍⚕️ Por Profesional", 
        "🏥 Por Aseguradora",
        "💰 Top Aseguradoras por Prestación",
        "📋 Datos Procesados"
    ])
    
    with tab1:
        # Resumen general
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            valor_profesionales = resultados['estadisticas'].loc[resultados['estadisticas']['Métrica'] == 'Total Profesionales', 'Valor'].values[0]
            st.metric("Total Profesionales", int(valor_profesionales))
        
        with col2:
            valor_prestaciones = resultados['estadisticas'].loc[resultados['estadisticas']['Métrica'] == 'Total Prestaciones', 'Valor'].values[0]
            st.metric("Total Prestaciones", int(valor_prestaciones))
        
        with col3:
            total_hhmm = resultados['estadisticas'].loc[resultados['estadisticas']['Métrica'] == 'Total Importe HHMM', 'Valor'].values[0]
            st.metric("Total Importe HHMM", f"€{total_hhmm:,.2f}")
        
        with col4:
            total_100 = resultados['estadisticas'].loc[resultados['estadisticas']['Métrica'] == 'Total 100% Facturado', 'Valor'].values[0]
            st.metric("Total 100% Facturado", f"€{total_100:,.2f}")
        
        # Gráfico 1: Distribución por Profesional (top 10)
        st.subheader("Top 10 Profesionales por Importe HHMM")
        
        if len(resultados['por_profesional_total']) > 0:
            top_profesionales = resultados['por_profesional_total'].nlargest(10, 'Total a Pagar')
            
            if len(top_profesionales) > 0:
                fig1 = px.bar(
                    top_profesionales,
                    x='Profesional',
                    y='Total a Pagar',
                    color='Total a Pagar',
                    title="Top 10 Profesionales por Importe a Pagar",
                    labels={'Total a Pagar': 'Importe (€)', 'Profesional': 'Profesional'}
                )
                fig1.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig1, use_container_width=True)
            else:
                st.info("No hay datos de profesionales para mostrar")
        else:
            st.info("No hay datos de profesionales para mostrar")
        
        # Gráfico 2: Distribución por Aseguradora (top 10)
        st.subheader("Top 10 Aseguradoras por Total Facturado")
        
        if len(resultados['por_aseguradora']) > 0:
            top_aseguradoras = resultados['por_aseguradora'].nlargest(10, 'Total Importe HHMM')
            
            if len(top_aseguradoras) > 0:
                fig2 = px.bar(
                    top_aseguradoras,
                    x='Aseguradora',
                    y='Total Importe HHMM',
                    color='Total Importe HHMM',
                    title="Top 10 Aseguradoras por Importe HHMM",
                    labels={'Total Importe HHMM': 'Importe (€)', 'Aseguradora': 'Aseguradora'}
                )
                fig2.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No hay datos de aseguradoras para mostrar")
        else:
            st.info("No hay datos de aseguradoras para mostrar")
    
    with tab2:
        # Resultados por profesional
        st.subheader("Totales por Profesional")
        
        if len(resultados['por_profesional_total']) > 0:
            # Checkbox para mostrar por tipo
            mostrar_tipo = st.checkbox(
                "Mostrar por Tipo de Prestación", 
                value=st.session_state.mostrar_tipo_prestacion,
                key='mostrar_tipo_checkbox',
                on_change=lambda: st.session_state.update({
                    'mostrar_tipo_prestacion': not st.session_state.mostrar_tipo_prestacion
                }) if 'mostrar_tipo_checkbox' in st.session_state else None
            )
            
            if mostrar_tipo:
                tipos_disponibles = resultados['por_profesional_tipo']['Tipo de Prestación 2'].unique()
                if len(tipos_disponibles) > 0:
                    tipos_prestacion = st.multiselect(
                        "Filtrar Tipo de Prestación",
                        options=tipos_disponibles,
                        default=st.session_state.tipos_prestacion_seleccionados,
                        key='tipos_prestacion_select',
                        on_change=lambda: st.session_state.update({
                            'tipos_prestacion_seleccionados': st.session_state.tipos_prestacion_select
                        })
                    )
                    
                    # Actualizar session state
                    st.session_state.tipos_prestacion_seleccionados = tipos_prestacion
                    
                    if tipos_prestacion:
                        datos_filtrados = resultados['por_profesional_tipo'][
                            resultados['por_profesional_tipo']['Tipo de Prestación 2'].isin(tipos_prestacion)
                        ]
                        st.dataframe(
                            datos_filtrados.style.format({
                                'Total a Pagar': '€{:,.2f}',
                                'Total 100% Facturado': '€{:,.2f}'
                            }),
                            use_container_width=True,
                            hide_index=True
                        )
            else:
                st.dataframe(
                    resultados['por_profesional_total'].style.format({
                        'Total a Pagar': '€{:,.2f}',
                        'Total 100% Facturado': '€{:,.2f}'
                    }),
                    use_container_width=True,
                    hide_index=True
                )
            
            # Selector para ver detalles de un profesional específico
            st.subheader("Detalle por Profesional")
            
            # Obtener lista de profesionales
            profesionales_lista = resultados['por_profesional_total']['Profesional'].tolist()
            
            # Determinar índice seleccionado
            if st.session_state.profesional_seleccionado in profesionales_lista:
                indice_seleccionado = profesionales_lista.index(st.session_state.profesional_seleccionado)
            else:
                indice_seleccionado = 0
                if len(profesionales_lista) > 0:
                    st.session_state.profesional_seleccionado = profesionales_lista[0]
            
            profesional_seleccionado = st.selectbox(
                "Seleccionar Profesional para ver detalles",
                options=profesionales_lista,
                index=indice_seleccionado,
                key='profesional_selectbox',
                on_change=lambda: st.session_state.update({
                    'profesional_seleccionado': st.session_state.profesional_selectbox
                })
            )
            
            if profesional_seleccionado:
                # Filtrar datos del profesional seleccionado
                detalle_profesional = resultados['por_profesional_codigo'][
                    resultados['por_profesional_codigo']['Profesional'] == profesional_seleccionado
                ]
                
                if len(detalle_profesional) > 0:
                    st.write(f"**Detalle de prestaciones para: {profesional_seleccionado}**")
                    
                    # Gráfico de prestaciones por descripción
                    fig_detalle = px.bar(
                        detalle_profesional,
                        x='Descripción',
                        y='Total a Pagar',
                        color='Descripción',
                        title=f"Distribución por Tipo de Prestación - {profesional_seleccionado}"
                    )
                    fig_detalle.update_layout(
                        xaxis_tickangle=-45,
                        showlegend=False
                    )
                    st.plotly_chart(fig_detalle, use_container_width=True)
                    
                    # Tabla de detalles
                    st.dataframe(
                        detalle_profesional.style.format({
                            'Total a Pagar': '€{:,.2f}',
                            'Total 100% Facturado': '€{:,.2f}'
                        }),
                        use_container_width=True,
                        hide_index=True
                    )
        else:
            st.info("No hay datos de profesionales para mostrar")
    
    with tab3:
        # Resultados por aseguradora
        st.subheader("Totales por Aseguradora")
        
        if len(resultados['por_aseguradora']) > 0:
            col_stats1, col_stats2, col_stats3 = st.columns(3)
            
            with col_stats1:
                st.metric(
                    "Aseguradoras Totales",
                    int(len(resultados['por_aseguradora']))
                )
            
            with col_stats2:
                total_prestaciones = int(resultados['por_aseguradora']['Cantidad Prestaciones'].sum())
                st.metric("Total Prestaciones", total_prestaciones)
            
            with col_stats3:
                total_importe = resultados['por_aseguradora']['Total Importe HHMM'].sum()
                st.metric("Total Importe", f"€{total_importe:,.2f}")
            
            # Tabla de aseguradoras
            st.dataframe(
                resultados['por_aseguradora'].style.format({
                    'Cantidad Prestaciones': '{:,.0f}',
                    'Total Importe HHMM': '€{:,.2f}',
                    'Total 100% Facturado': '€{:,.2f}'
                }),
                use_container_width=True,
                hide_index=True
            )
            
            # Gráfico: Aseguradoras con más prestaciones
            st.subheader("Aseguradoras con Más Prestaciones")
            
            top_cantidad = resultados['por_aseguradora'].nlargest(10, 'Cantidad Prestaciones')
            
            if len(top_cantidad) > 0:
                fig_aseg_cant = px.bar(
                    top_cantidad,
                    x='Aseguradora',
                    y='Cantidad Prestaciones',
                    color='Cantidad Prestaciones',
                    title="Top 10 Aseguradoras por Cantidad de Prestaciones"
                )
                fig_aseg_cant.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig_aseg_cant, use_container_width=True)
        else:
            st.info("No hay datos de aseguradoras para mostrar")
    
    with tab4:
        # Top aseguradoras por prestación
        st.subheader("Top 5 Aseguradoras más Caras por Prestación")
        
        if len(resultados['top_aseguradoras']) > 0:
            # Selector para filtrar por descripción de prestación
            descripciones_disponibles = resultados['top_aseguradoras']['Descripción'].unique()
            
            # Determinar índice seleccionado
            if st.session_state.descripcion_seleccionada in descripciones_disponibles:
                indice_seleccionado = list(descripciones_disponibles).index(st.session_state.descripcion_seleccionada)
            else:
                indice_seleccionado = 0
                if len(descripciones_disponibles) > 0:
                    st.session_state.descripcion_seleccionada = descripciones_disponibles[0]
            
            descripcion_seleccionada = st.selectbox(
                "Seleccionar Tipo de Prestación",
                options=descripciones_disponibles,
                index=indice_seleccionado,
                key='descripcion_selectbox',
                on_change=lambda: st.session_state.update({
                    'descripcion_seleccionada': st.session_state.descripcion_selectbox
                })
            )
            
            if descripcion_seleccionada:
                # Filtrar para la descripción seleccionada
                top_para_descripcion = resultados['top_aseguradoras'][
                    resultados['top_aseguradoras']['Descripción'] == descripcion_seleccionada
                ]
                
                st.write(f"**Prestación: {descripcion_seleccionada}**")
                
                if len(top_para_descripcion) > 0:
                    # Gráfico
                    fig_top = px.bar(
                        top_para_descripcion,
                        x='Aseguradora',
                        y='Promedio 100% Facturado',
                        color='Aseguradora',
                        title=f"Top Aseguradoras para: {descripcion_seleccionada}",
                        labels={'Promedio 100% Facturado': 'Promedio 100% Facturado (€)'},
                        hover_data=['Cantidad Prestaciones', 'Total Facturado']
                    )
                    fig_top.update_layout(
                        xaxis_tickangle=-45,
                        showlegend=False
                    )
                    st.plotly_chart(fig_top, use_container_width=True)
                    
                    # Tabla
                    st.dataframe(
                        top_para_descripcion[['Aseguradora', 'Total Facturado', 'Cantidad Prestaciones', 'Promedio 100% Facturado', 'Posición']].style.format({
                            'Total Facturado': '€{:,.2f}',
                            'Promedio 100% Facturado': '€{:,.2f}',
                            'Cantidad Prestaciones': '{:,.0f}'
                        }),
                        use_container_width=True,
                        hide_index=True
                    )
            
            # Tabla completa de tops
            st.subheader("Tabla Completa de Top Aseguradoras por Prestación")
            
            # Mostrar tabla normal
            st.dataframe(
                resultados['top_aseguradoras'].style.format({
                    'Total Facturado': '€{:,.2f}',
                    'Promedio 100% Facturado': '€{:,.2f}',
                    'Cantidad Prestaciones': '{:,.0f}'
                }),
                use_container_width=True,
                height=400
            )
        else:
            st.info("No hay datos de top aseguradoras para mostrar")
    
    with tab5:
        # Datos procesados completos
        st.subheader("Datos Procesados Completos")
        
        # Mostrar primeras filas
        st.write(f"**Total de registros:** {len(df_procesado)}")
        st.write(f"**Columnas disponibles:** {', '.join(df_procesado.columns)}")
        
        # Filtrar columnas a mostrar
        columnas_disponibles = df_procesado.columns.tolist()
        columnas_por_defecto = [col for col in ['Profesional', 'Descripción Final', 'Aseguradora', 'Importe HHMM', '% Liquidación', '100% facturado'] 
                               if col in columnas_disponibles]
        
        columnas_a_mostrar = st.multiselect(
            "Seleccionar columnas a mostrar",
            options=columnas_disponibles,
            default=columnas_por_defecto,
            key='columnas_mostrar_select'
        )
        
        if columnas_a_mostrar:
            st.dataframe(
                df_procesado[columnas_a_mostrar].head(100).style.format({
                    'Importe HHMM': '€{:,.2f}',
                    '100% facturado': '€{:,.2f}',
                    '% Liquidación': '{:.1f}%'
                }),
                use_container_width=True,
                height=500
            )
        
        # Botón para descargar datos procesados
        st.subheader("Exportar Datos Procesados")
        
        col_exp1, col_exp2 = st.columns(2)
        
        with col_exp1:
            formato_export = st.selectbox("Formato de exportación", ["Excel", "CSV"], key='formato_export_select')
        
        with col_exp2:
            if st.button("📥 Generar Archivo para Descargar", key='export_button'):
                # Crear archivo temporal
                with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx' if formato_export == "Excel" else '.csv') as tmp:
                    if formato_export == "Excel":
                        with pd.ExcelWriter(tmp.name, engine='openpyxl') as writer:
                            # Hoja 1: Datos procesados
                            df_procesado.to_excel(writer, sheet_name='Datos Procesados', index=False)
                            
                            # Hoja 2: Resumen por profesional
                            if len(resultados['por_profesional_total']) > 0:
                                resultados['por_profesional_total'].to_excel(writer, sheet_name='Por Profesional', index=False)
                            
                            # Hoja 3: Por aseguradora
                            if len(resultados['por_aseguradora']) > 0:
                                resultados['por_aseguradora'].to_excel(writer, sheet_name='Por Aseguradora', index=False)
                            
                            # Hoja 4: Top aseguradoras
                            if len(resultados['top_aseguradoras']) > 0:
                                resultados['top_aseguradoras'].to_excel(writer, sheet_name='Top Aseguradoras', index=False)
                        
                        mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        file_ext = "xlsx"
                    else:
                        df_procesado.to_csv(tmp.name, index=False)
                        mime_type = "text/csv"
                        file_ext = "csv"
                    
                    # Leer archivo
                    with open(tmp.name, "rb") as f:
                        file_bytes = f.read()
                    
                    # Botón de descarga
                    st.download_button(
                        label=f"⬇️ Descargar {formato_export}",
                        data=file_bytes,
                        file_name=f"calculos_prestaciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_ext}",
                        mime=mime_type,
                        key='download_button'
                    )
                
                # Limpiar archivo temporal
                os.unlink(tmp.name)

# ===== INTERFAZ PRINCIPAL =====
st.markdown("---")

# Upload de archivo Excel
uploaded_file = st.file_uploader(
    "📤 Cargar archivo Excel con datos de prestaciones", 
    type=['xlsx', 'xls', 'csv'],
    key='file_uploader'
)

if uploaded_file is not None:
    try:
        # Mostrar información del archivo
        file_details = {
            "Nombre": uploaded_file.name,
            "Tipo": uploaded_file.type,
            "Tamaño": f"{uploaded_file.size / 1024:.2f} KB"
        }
        
        col_info1, col_info2 = st.columns(2)
        with col_info1:
            st.write("**Detalles del archivo:**")
            for key, value in file_details.items():
                st.write(f"{key}: {value}")
        
        # Leer archivo
        with st.spinner("Leyendo archivo..."):
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file, encoding='utf-8')
            else:
                # Intentar leer todas las hojas
                excel_file = pd.ExcelFile(uploaded_file)
                sheet_names = excel_file.sheet_names
                
                # Mostrar todas las hojas disponibles
                st.write(f"**Hojas disponibles:** {', '.join(sheet_names)}")
                
                # Si hay múltiples hojas, preguntar cuál usar
                if len(sheet_names) > 1:
                    sheet_selected = st.selectbox(
                        "Seleccionar hoja a procesar",
                        sheet_names,
                        key='sheet_select'
                    )
                    df = pd.read_excel(uploaded_file, sheet_name=sheet_selected, dtype=str)
                else:
                    df = pd.read_excel(uploaded_file, dtype=str)
        
        # Mostrar columnas encontradas
        st.write(f"**Columnas encontradas en el archivo ({len(df.columns)}):**")
        st.write(", ".join(df.columns.tolist()))
        
        # Verificar columnas necesarias
        columnas_encontradas = []
        columnas_faltantes = []
        
        for col_esperada in COLUMNAS_ESPERADAS:
            # Buscar coincidencias parciales (case-insensitive)
            coincidencias = [c for c in df.columns if col_esperada.lower() in c.lower()]
            if coincidencias:
                columnas_encontradas.append((col_esperada, coincidencias[0]))
            else:
                columnas_faltantes.append(col_esperada)
        
        if columnas_faltantes:
            st.warning(f"⚠️ Algunas columnas no se encontraron exactamente: {', '.join(columnas_faltantes)}")
            st.info("El sistema intentará usar columnas con nombres similares.")
        
        # Mostrar vista previa
        with st.expander("👁️ Vista previa de datos (primeras 10 filas)"):
            st.dataframe(df.head(10), use_container_width=True)
        
        # Botón para procesar
        if st.button("🚀 Procesar Datos", type="primary", key='process_button'):
            with st.spinner("Procesando datos..."):
                try:
                    # Procesar datos
                    df_procesado, resultados = procesar_excel(df)
                    
                    # Guardar en session state
                    st.session_state.df_procesado = df_procesado
                    st.session_state.resultados = resultados
                    st.session_state.procesado = True
                    
                    # Resetear selecciones
                    st.session_state.mostrar_tipo_prestacion = False
                    st.session_state.profesional_seleccionado = None
                    st.session_state.descripcion_seleccionada = None
                    st.session_state.tipos_prestacion_seleccionados = []
                    
                    st.success("✅ Datos procesados correctamente!")
                    
                except Exception as e:
                    st.error(f"❌ Error al procesar datos: {str(e)}")
                    st.exception(e)
    
    except Exception as e:
        st.error(f"❌ Error al leer el archivo: {str(e)}")
        st.exception(e)

# Mostrar resultados si ya se procesaron datos
if st.session_state.procesado and st.session_state.df_procesado is not None:
    mostrar_resultados()
else:
    # Mostrar ejemplo de formato esperado
    st.info("💡 **Formato esperado del archivo Excel:**")
    
    # Crear ejemplo basado en tu archivo real
    ejemplo_data = {
        'Profesional': ['FALLONE, JAN', 'ORTEGA RODRIGUEZ, JUAN PABLO', '', ''],
        'Tipo de Prestación 2': ['CEX', 'CEX', '', ''],
        'Código de Prestación': ['1', '2', '', ''],
        'Descripción de Prestación': ['CONSULTA', 'REVISION', '', ''],
        'Aseguradora': ['AXA SALUD, AXA SEGUROS GENERALES SOCIEDAD', 'CIGNA SALUD, CIGNA LIFE INSURANCE COMPANY O', '', ''],
        'Importe HHMM': [19.6, 17.5, 4000, 20000],
        '% Liquidación': [70.0, 70.0, 0, 0],
        'Categoría Ajuste': ['', '', 'Guardias', 'ANTICIPO']
    }
    
    df_ejemplo = pd.DataFrame(ejemplo_data)
    st.dataframe(df_ejemplo, use_container_width=True)
    
    st.markdown("""
    **Columnas requeridas en tu archivo:**
    1. **Profesional**: Nombre del profesional (ej: FALLONE, JAN)
    2. **Tipo de Prestación 2**: Categoría de la prestación (ej: CEX, ECO)
    3. **Código de Prestación**: Código único de la prestación (ej: 1, 2, 1434)
    4. **Descripción de Prestación**: Descripción detallada (ej: CONSULTA, REVISION)
    5. **Aseguradora**: Compañía aseguradora (las vacías se marcan como PRIVADO)
    6. **Importe HHMM**: Importe a pagar al profesional (ej: 19.6)
    7. **% Liquidación**: Porcentaje de liquidación aplicado (ej: 70.0)
    8. **Categoría Ajuste**: Si Descripción está vacía, se usa esta columna
    """)

# Botón para volver al inicio
st.markdown("---")
if st.button("🏠 Volver al Inicio", key='home_button'):
    st.switch_page("pages/00_Inicio.py")
