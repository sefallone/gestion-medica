import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import calendar
from dateutil.relativedelta import relativedelta
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))
from database_service import DatabaseService

st.set_page_config(page_title="Calendarios Médicos", layout="wide")

st.title("📅 Calendario de Guardias y Citas")

# ===== CONFIGURACIÓN INICIAL =====

# Inicializar session state
if 'view_mode' not in st.session_state:
    st.session_state.view_mode = "semanal"
if 'current_date' not in st.session_state:
    st.session_state.current_date = date.today()
if 'selected_medico' not in st.session_state:
    st.session_state.selected_medico = "Todos"
if 'event_type_filter' not in st.session_state:
    st.session_state.event_type_filter = "Todos"
if 'events' not in st.session_state:
    st.session_state.events = []  # Almacenar eventos en session state
if 'editing_event_id' not in st.session_state:
    st.session_state.editing_event_id = None

# ===== ESTILOS CSS PERSONALIZADOS =====
st.markdown("""
<style>
    .military-day {
        background-color: #2a623d !important;
        color: white !important;
        padding: 10px;
        border-radius: 8px;
        text-align: center;
        border: 1px solid #1e462c;
        font-weight: bold;
    }
    .military-today {
        background-color: #1e462c !important;
        color: white !important;
        padding: 10px;
        border-radius: 8px;
        text-align: center;
        border: 2px solid #ffd700;
        font-weight: bold;
    }
    .small-button {
        font-size: 0.8em !important;
        padding: 0.2em 0.5em !important;
        height: auto !important;
    }
    .event-card {
        background-color: #f8f9fa;
        border-left: 4px solid #2a623d;
        padding: 8px;
        margin: 4px 0;
        border-radius: 4px;
        font-size: 0.9em;
    }
    .event-guardia { border-left-color: #dc3545 !important; }
    .event-cita { border-left-color: #0d6efd !important; }
    .event-cirugia { border-left-color: #6f42c1 !important; }
    .event-reunion { border-left-color: #fd7e14 !important; }
    .event-consulta { border-left-color: #20c997 !important; }
</style>
""", unsafe_allow_html=True)

# ===== BARRA LATERAL DE FILTROS =====

with st.sidebar:
    st.markdown("## 📋 Filtros del Calendario")
    
    # Modo de vista
    view_mode = st.radio(
        "Vista del calendario:",
        ["📅 Semanal", "📆 Mensual"],
        index=0 if st.session_state.view_mode == "semanal" else 1
    )
    st.session_state.view_mode = "semanal" if view_mode == "📅 Semanal" else "mensual"
    
    # Seleccionar médico
    medicos = DatabaseService.obtener_medicos(activos_only=True)
    medicos_options = ["Todos"] + [m.nombre for m in medicos]
    
    selected_medico = st.selectbox(
        "Filtrar por médico:",
        medicos_options,
        index=medicos_options.index(st.session_state.selected_medico) if st.session_state.selected_medico in medicos_options else 0
    )
    st.session_state.selected_medico = selected_medico
    
    # Filtrar por tipo de evento
    event_type = st.selectbox(
        "Tipo de evento:",
        ["Todos", "🩺 Guardia", "👨‍⚕️ Cita", "🔪 Cirugía", "📋 Reunión", "🏥 Consulta"],
        index=["Todos", "🩺 Guardia", "👨‍⚕️ Cita", "🔪 Cirugía", "📋 Reunión", "🏥 Consulta"].index(
            st.session_state.event_type_filter) if st.session_state.event_type_filter in ["Todos", "🩺 Guardia", "👨‍⚕️ Cita", "🔪 Cirugía", "📋 Reunión", "🏥 Consulta"] else 0
    )
    st.session_state.event_type_filter = event_type
    
    # Navegación de fechas - ESTILO MÁS PEQUEÑO
    st.markdown("---")
    st.markdown("## 🗓️ Navegación")
    
    col_nav1, col_nav2, col_nav3 = st.columns(3)
    
    with col_nav1:
        if st.button("◀️", help="Semana/Mes anterior", use_container_width=True):
            if st.session_state.view_mode == "semanal":
                st.session_state.current_date -= timedelta(days=7)
            else:
                st.session_state.current_date = st.session_state.current_date - relativedelta(months=1)
            st.rerun()
    
    with col_nav2:
        if st.button("🏠", help="Ir a hoy", use_container_width=True):
            st.session_state.current_date = date.today()
            st.rerun()
    
    with col_nav3:
        if st.button("▶️", help="Semana/Mes siguiente", use_container_width=True):
            if st.session_state.view_mode == "semanal":
                st.session_state.current_date += timedelta(days=7)
            else:
                st.session_state.current_date = st.session_state.current_date + relativedelta(months=1)
            st.rerun()
    
    # Selección de fecha específica
    selected_date = st.date_input(
        "Ir a fecha específica:",
        value=st.session_state.current_date,
        help="Selecciona una fecha para navegar directamente"
    )
    if selected_date != st.session_state.current_date:
        st.session_state.current_date = selected_date
        st.rerun()
    
    # Botones de acción rápida
    st.markdown("---")
    st.markdown("## ⚡ Acciones Rápidas")
    
    if st.button("📥 Exportar Calendario", use_container_width=True):
        st.info("Función de exportación en desarrollo")
    
    if st.button("🔄 Reiniciar Filtros", use_container_width=True):
        st.session_state.selected_medico = "Todos"
        st.session_state.event_type_filter = "Todos"
        st.rerun()

# ===== SECCIÓN PRINCIPAL =====

# Tabs para diferentes funcionalidades
tab1, tab2, tab3 = st.tabs(["📅 Calendario", "➕ Agregar/Editar Evento", "📋 Lista de Eventos"])

# ===== TAB 1: CALENDARIO =====
with tab1:
    if st.session_state.view_mode == "semanal":
        # CALENDARIO SEMANAL (Lunes a Domingo)
        st.subheader(f"📅 Semana del {st.session_state.current_date.strftime('%d/%m/%Y')}")
        
        # Calcular inicio de semana (Lunes)
        start_of_week = st.session_state.current_date - timedelta(days=st.session_state.current_date.weekday())
        
        # Crear grid semanal
        days = []
        for i in range(7):
            day_date = start_of_week + timedelta(days=i)
            days.append({
                "date": day_date,
                "day_name": calendar.day_name[day_date.weekday()],
                "day_short": calendar.day_abbr[day_date.weekday()],
                "day_number": day_date.day,
                "month": day_date.month,
                "is_today": day_date == date.today()
            })
        
        # Mostrar días de la semana con estilo militar
        cols = st.columns(7)
        for idx, day in enumerate(days):
            with cols[idx]:
                if day["is_today"]:
                    st.markdown(f"""
                    <div class="military-today">
                        <strong>{day['day_short']}</strong><br>
                        <h3 style="margin: 0;">{day['day_number']}</h3>
                        <small>{day['date'].strftime('%b')}</small>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="military-day">
                        <strong>{day['day_short']}</strong><br>
                        <h3 style="margin: 0;">{day['day_number']}</h3>
                        <small>{day['date'].strftime('%b')}</small>
                    </div>
                    """, unsafe_allow_html=True)
        
        # Mostrar eventos para cada día
        st.markdown("---")
        st.subheader("📋 Eventos de la semana")
        """
        # Eventos de ejemplo (en un sistema real vendrían de la base de datos)
        if not st.session_state.events:
            # Inicializar con eventos de ejemplo
            st.session_state.events = [
                {
                    "id": 1,
                    "medico": "Dr. Juan Pérez",
                    "tipo": "🩺 Guardia",
                    "fecha": days[0]["date"],
                    "hora_inicio": "08:00",
                    "hora_fin": "14:00",
                    "titulo": "Guardia mañana",
                    "descripcion": "Guardia en urgencias",
                    "ubicacion": "Urgencias",
                    "color": "#dc3545"
                },
                {
                    "id": 2,
                    "medico": "Dra. María García",
                    "tipo": "👨‍⚕️ Cita",
                    "fecha": days[1]["date"],
                    "hora_inicio": "10:00",
                    "hora_fin": "10:30",
                    "titulo": "Consulta paciente",
                    "descripcion": "Seguimiento postoperatorio",
                    "ubicacion": "Consultorio 2",
                    "color": "#0d6efd"
                },
                {
                    "id": 3,
                    "medico": "Dr. Carlos López",
                    "tipo": "🔪 Cirugía",
                    "fecha": days[2]["date"],
                    "hora_inicio": "09:00",
                    "hora_fin": "12:00",
                    "titulo": "Cirugía de rodilla",
                    "descripcion": "Artroscopia de rodilla derecha",
                    "ubicacion": "Quirófano 1",
                    "color": "#6f42c1"
                },
                {
                    "id": 4,
                    "medico": "Todos",
                    "tipo": "📋 Reunión",
                    "fecha": days[3]["date"],
                    "hora_inicio": "16:00",
                    "hora_fin": "17:30",
                    "titulo": "Reunión mensual",
                    "descripcion": "Revisión de casos clínicos",
                    "ubicacion": "Sala de conferencias",
                    "color": "#fd7e14"
                }
            ]
        """
        # Mostrar eventos por día
        for day in days:
            st.markdown(f"### {day['day_name']} {day['day_number']}/{day['month']}")
            
            # Filtrar eventos para este día
            day_events = [
                e for e in st.session_state.events 
                if e["fecha"] == day["date"]
                and (st.session_state.selected_medico == "Todos" or e["medico"] == st.session_state.selected_medico)
                and (st.session_state.event_type_filter == "Todos" or e["tipo"] == st.session_state.event_type_filter)
            ]
            
            if day_events:
                for event in day_events:
                    # Determinar clase CSS según tipo de evento
                    event_class = ""
                    if "Guardia" in event["tipo"]:
                        event_class = "event-guardia"
                    elif "Cita" in event["tipo"]:
                        event_class = "event-cita"
                    elif "Cirugía" in event["tipo"]:
                        event_class = "event-cirugia"
                    elif "Reunión" in event["tipo"]:
                        event_class = "event-reunion"
                    elif "Consulta" in event["tipo"]:
                        event_class = "event-consulta"
                    
                    col_event1, col_event2, col_event3 = st.columns([2, 3, 1])
                    with col_event1:
                        st.markdown(f"**{event['hora_inicio']} - {event['hora_fin']}**")
                    with col_event2:
                        st.markdown(f"**{event['tipo']}**: {event['titulo']}")
                        st.caption(f"{event['medico']} | {event['ubicacion']}")
                    with col_event3:
                        if st.button("✏️", key=f"edit_{event['id']}", help="Editar evento"):
                            st.session_state.editing_event_id = event["id"]
                            st.rerun()
                    
                    st.markdown(f"<div class='event-card {event_class}'>{event['descripcion']}</div>", unsafe_allow_html=True)
                    st.markdown("---")
            else:
                st.info("No hay eventos programados")
                st.markdown("---")
    
    else:
        # CALENDARIO MENSUAL
        st.subheader(f"📆 {calendar.month_name[st.session_state.current_date.month]} {st.session_state.current_date.year}")
        
        # Crear calendario mensual
        cal = calendar.monthcalendar(st.session_state.current_date.year, st.session_state.current_date.month)
        
        # Encabezados de días con estilo militar
        days_header = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
        cols = st.columns(7)
        for idx, day in enumerate(days_header):
            with cols[idx]:
                st.markdown(f"<div class='military-day' style='padding: 5px;'><strong>{day}</strong></div>", unsafe_allow_html=True)
        
        # Días del mes
        for week in cal:
            cols = st.columns(7)
            for idx, day in enumerate(week):
                with cols[idx]:
                    if day != 0:
                        day_date = date(st.session_state.current_date.year, st.session_state.current_date.month, day)
                        is_today = day_date == date.today()
                        
                        # Contar eventos para este día
                        day_events = len([
                            e for e in st.session_state.events 
                            if e["fecha"] == day_date
                            and (st.session_state.selected_medico == "Todos" or e["medico"] == st.session_state.selected_medico)
                            and (st.session_state.event_type_filter == "Todos" or e["tipo"] == st.session_state.event_type_filter)
                        ])
                        
                        if is_today:
                            st.markdown(f"""
                            <div class="military-today" style="padding: 8px;">
                                <strong>{day}</strong>
                                {f'<br><small>📅 {day_events} evento(s)</small>' if day_events > 0 else ''}
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div class="military-day" style="padding: 8px;">
                                <strong>{day}</strong>
                                {f'<br><small>📅 {day_events} evento(s)</small>' if day_events > 0 else ''}
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.write("")

# ===== TAB 2: AGREGAR/EDITAR EVENTO =====
with tab2:
    # Determinar si estamos editando o creando nuevo
    is_editing = st.session_state.editing_event_id is not None
    
    if is_editing:
        st.subheader("✏️ Editar Evento")
        # Buscar el evento a editar
        event_to_edit = next((e for e in st.session_state.events if e["id"] == st.session_state.editing_event_id), None)
    else:
        st.subheader("➕ Agregar Nuevo Evento")
        event_to_edit = None
    
    with st.form("form_evento", clear_on_submit=not is_editing):
        col1, col2 = st.columns(2)
        
        with col1:
            # Seleccionar médico
            medicos_options = [m.nombre for m in medicos]
            medico_evento = st.selectbox(
                "Médico*", 
                medicos_options,
                index=medicos_options.index(event_to_edit["medico"]) if event_to_edit and event_to_edit["medico"] in medicos_options else 0
            )
            
            # Tipo de evento
            tipo_options = ["🩺 Guardia", "👨‍⚕️ Cita", "🔪 Cirugía", "📋 Reunión", "🏥 Consulta", "📚 Formación", "✈️ Congreso"]
            tipo_evento = st.selectbox(
                "Tipo de evento*",
                tipo_options,
                index=tipo_options.index(event_to_edit["tipo"]) if event_to_edit and event_to_edit["tipo"] in tipo_options else 0
            )
            
            # Fecha
            fecha_evento = st.date_input(
                "Fecha*", 
                value=event_to_edit["fecha"] if event_to_edit else date.today()
            )
            
            # Hora
            col_hora1, col_hora2 = st.columns(2)
            with col_hora1:
                if event_to_edit:
                    hora_inicio = st.time_input(
                        "Hora inicio*", 
                        value=datetime.strptime(event_to_edit["hora_inicio"], "%H:%M").time()
                    )
                else:
                    hora_inicio = st.time_input("Hora inicio*", value=datetime.now().time())
            
            with col_hora2:
                if event_to_edit:
                    hora_fin = st.time_input(
                        "Hora fin*", 
                        value=datetime.strptime(event_to_edit["hora_fin"], "%H:%M").time()
                    )
                else:
                    hora_fin = st.time_input("Hora fin*", value=(datetime.now() + timedelta(hours=1)).time())
        
        with col2:
            # Título y descripción
            titulo = st.text_input(
                "Título del evento*", 
                value=event_to_edit["titulo"] if event_to_edit else "",
                placeholder="Ej: Guardia mañana, Cirugía rodilla, etc."
            )
            
            descripcion = st.text_area(
                "Descripción",
                value=event_to_edit["descripcion"] if event_to_edit else "",
                placeholder="Detalles del evento...",
                height=100
            )
            
            # Ubicación
            ubicacion = st.text_input(
                "Ubicación", 
                value=event_to_edit["ubicacion"] if event_to_edit else "",
                placeholder="Consultorio 3, Quirófano 1, Sala de reuniones, etc."
            )
            
            # Color para el calendario
            color_map = {
                "🩺 Guardia": "#dc3545",
                "👨‍⚕️ Cita": "#0d6efd",
                "🔪 Cirugía": "#6f42c1",
                "📋 Reunión": "#fd7e14",
                "🏥 Consulta": "#20c997",
                "📚 Formación": "#17a2b8",
                "✈️ Congreso": "#e83e8c"
            }
            
            color = st.color_picker(
                "Color en calendario", 
                value=event_to_edit["color"] if event_to_edit else color_map.get(tipo_evento, "#2a623d")
            )
        
        # Botones de acción
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        
        with col_btn1:
            submitted = st.form_submit_button(
                "💾 Guardar Cambios" if is_editing else "💾 Guardar Evento", 
                type="primary"
            )
        
        with col_btn2:
            if st.form_submit_button("❌ Cancelar"):
                if is_editing:
                    st.session_state.editing_event_id = None
                st.rerun()
        
        with col_btn3:
            if is_editing and st.form_submit_button("🗑️ Eliminar Evento", type="secondary"):
                # Eliminar el evento
                st.session_state.events = [e for e in st.session_state.events if e["id"] != st.session_state.editing_event_id]
                st.session_state.editing_event_id = None
                st.success("✅ Evento eliminado correctamente")
                st.rerun()
        
        if submitted:
            if not all([medico_evento, tipo_evento, titulo, hora_inicio, hora_fin]):
                st.error("❌ Complete los campos obligatorios (*)")
            elif hora_fin <= hora_inicio:
                st.error("❌ La hora de fin debe ser posterior a la hora de inicio")
            else:
                event_data = {
                    "medico": medico_evento,
                    "tipo": tipo_evento,
                    "fecha": fecha_evento,
                    "hora_inicio": hora_inicio.strftime("%H:%M"),
                    "hora_fin": hora_fin.strftime("%H:%M"),
                    "titulo": titulo,
                    "descripcion": descripcion,
                    "ubicacion": ubicacion,
                    "color": color
                }
                
                if is_editing:
                    # Actualizar evento existente
                    for idx, event in enumerate(st.session_state.events):
                        if event["id"] == st.session_state.editing_event_id:
                            st.session_state.events[idx].update(event_data)
                            break
                    st.success("✅ Evento actualizado correctamente")
                else:
                    # Crear nuevo evento
                    new_id = max([e["id"] for e in st.session_state.events], default=0) + 1
                    event_data["id"] = new_id
                    st.session_state.events.append(event_data)
                    st.success(f"✅ Evento '{titulo}' programado para {medico_evento}")
                
                st.session_state.editing_event_id = None
                st.balloons()
                st.rerun()

# ===== TAB 3: LISTA DE EVENTOS =====
with tab3:
    st.subheader("📋 Lista de Eventos Programados")
    
    # Filtros para la lista
    col_filtro1, col_filtro2, col_filtro3 = st.columns(3)
    
    with col_filtro1:
        rango_fecha = st.selectbox("Rango de fechas", ["Todos", "Hoy", "Esta semana", "Este mes", "Próximos 30 días"])
    
    with col_filtro2:
        tipo_lista = st.selectbox("Tipo", ["Todos", "🩺 Guardia", "👨‍⚕️ Cita", "🔪 Cirugía", "📋 Reunión", "🏥 Consulta"])
    
    with col_filtro3:
        medico_lista = st.selectbox("Médico", ["Todos"] + [m.nombre for m in medicos])
    
    # Aplicar filtros a los eventos
    eventos_filtrados = st.session_state.events.copy()
    
    # Filtrar por fecha
    if rango_fecha != "Todos":
        hoy = date.today()
        if rango_fecha == "Hoy":
            eventos_filtrados = [e for e in eventos_filtrados if e["fecha"] == hoy]
        elif rango_fecha == "Esta semana":
            start_week = hoy - timedelta(days=hoy.weekday())
            end_week = start_week + timedelta(days=6)
            eventos_filtrados = [e for e in eventos_filtrados if start_week <= e["fecha"] <= end_week]
        elif rango_fecha == "Este mes":
            start_month = hoy.replace(day=1)
            end_month = hoy.replace(day=calendar.monthrange(hoy.year, hoy.month)[1])
            eventos_filtrados = [e for e in eventos_filtrados if start_month <= e["fecha"] <= end_month]
        elif rango_fecha == "Próximos 30 días":
            end_date = hoy + timedelta(days=30)
            eventos_filtrados = [e for e in eventos_filtrados if hoy <= e["fecha"] <= end_date]
    
    # Filtrar por tipo
    if tipo_lista != "Todos":
        eventos_filtrados = [e for e in eventos_filtrados if e["tipo"] == tipo_lista]
    
    # Filtrar por médico
    if medico_lista != "Todos":
        eventos_filtrados = [e for e in eventos_filtrados if e["medico"] == medico_lista]
    
    # Ordenar por fecha y hora
    eventos_filtrados.sort(key=lambda x: (x["fecha"], x["hora_inicio"]))
    
    # Mostrar eventos en tabla
    if eventos_filtrados:
        # Crear DataFrame para mejor visualización
        df_eventos = pd.DataFrame(eventos_filtrados)
        df_eventos["fecha_str"] = df_eventos["fecha"].apply(lambda x: x.strftime("%d/%m/%Y"))
        df_eventos["horario"] = df_eventos["hora_inicio"] + " - " + df_eventos["hora_fin"]
        
        # Mostrar tabla con opciones de edición
        for idx, evento in df_eventos.iterrows():
            col_list1, col_list2, col_list3, col_list4 = st.columns([2, 3, 2, 1])
            
            with col_list1:
                st.write(f"**{evento['fecha_str']}**")
                st.write(f"{evento['horario']}")
            
            with col_list2:
                st.write(f"**{evento['tipo']}**: {evento['titulo']}")
                st.write(f"👨‍⚕️ {evento['medico']} | 📍 {evento['ubicacion']}")
                if evento['descripcion']:
                    st.caption(evento['descripcion'])
            
            with col_list3:
                # Mostrar color
                st.markdown(f"""
                <div style="display: inline-block; width: 20px; height: 20px; 
                            background-color: {evento['color']}; border-radius: 3px; 
                            margin-right: 10px;"></div>
                <span style="vertical-align: super;">Color evento</span>
                """, unsafe_allow_html=True)
            
            with col_list4:
                if st.button("✏️", key=f"edit_list_{evento['id']}", help="Editar evento"):
                    st.session_state.editing_event_id = evento["id"]
                    st.rerun()
            
            st.markdown("---")
        
        # Estadísticas
        st.markdown("### 📊 Estadísticas de Eventos")
        
        col_stats1, col_stats2, col_stats3, col_stats4 = st.columns(4)
        with col_stats1:
            total_eventos = len(eventos_filtrados)
            st.metric("Total Eventos", total_eventos)
        with col_stats2:
            eventos_hoy = len([e for e in eventos_filtrados if e["fecha"] == date.today()])
            st.metric("Eventos Hoy", eventos_hoy)
        with col_stats3:
            medicos_con_eventos = len(set([e["medico"] for e in eventos_filtrados]))
            st.metric("Médicos Activos", medicos_con_eventos)
        with col_stats4:
            tipos_eventos = len(set([e["tipo"] for e in eventos_filtrados]))
            st.metric("Tipos de Evento", tipos_eventos)
        
        # Exportar datos
        st.markdown("---")
        if st.button("📊 Exportar a Excel"):
            # Crear Excel
            excel_data = df_eventos[["fecha_str", "horario", "medico", "tipo", "titulo", "ubicacion", "descripcion"]].to_csv(index=False)
            st.download_button(
                label="📥 Descargar CSV",
                data=excel_data,
                file_name=f"eventos_{date.today().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    else:
        st.info("📭 No hay eventos que coincidan con los filtros seleccionados")
        
        # Sugerir crear nuevo evento
        if st.button("➕ Crear Primer Evento"):
            st.session_state.editing_event_id = None
            st.switch_page("?")  # Esto mantendría en la misma página pero cambiaría al tab 2

# Botón para volver al inicio
st.markdown("---")
col_home1, col_home2 = st.columns([4, 1])
with col_home2:
    if st.button("🏠 Volver al Inicio", use_container_width=True):
        st.switch_page("pages/00_Inicio.py")
