# 01_Recursos_Humanos.py - VERSIÓN CORREGIDA
import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Añadir el directorio padre al path para importaciones
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.database_service import DatabaseService

st.set_page_config(page_title="Recursos Humanos", layout="wide")

st.title("👥 Recursos Humanos - Gestión de Médicos y Personal")

# Definir lista de especialidades/unidades específicas para Traumatología
UNIDADES_TRAUMATOLOGIA = [
    "Traumatología General",
    "Unidad de Hombro y Codo",
    "Unidad de Pie y Tobillo", 
    "Unidad de Cadera",
    "Unidad de Rodilla",
    "Unidad de Mano",
    "Unidad de Ortopedia Infantil",
    "Urgencias Traumatológicas"
]

# Definir tipos de personal no médico
TIPOS_PERSONAL_NO_MEDICO = [
    "Administrativa",
    "Controller Financiero",
    "Mantenimiento"
]

# Opciones para tipo de profesional
TIPOS_PROFESIONAL = [
    "Médico Traumatólogo",
    "Personal No Médico"
]

# Opciones para tipo de médico (Consultor o Especialista)
TIPOS_MEDICO = [
    "Consultor",
    "Especialista"
]

# Inicializar session_state para el tipo de profesional
if 'tipo_profesional_actual' not in st.session_state:
    st.session_state.tipo_profesional_actual = "Médico Traumatólogo"

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📝 Registrar Nuevo", 
    "✏️ Editar", 
    "👥 Lista Completa", 
    "🗑️ Eliminar/Desactivar"
])

# ===== TAB 1: REGISTRAR NUEVO =====
with tab1:
    st.header("📝 Registrar Nuevo Profesional")
    
    # Widget de selección de tipo de profesional FUERA del formulario
    st.markdown("**💼 Seleccione el tipo de profesional:**")
    col_tipo1, col_tipo2 = st.columns(2)
    with col_tipo1:
        tipo_profesional = st.selectbox(
            "Tipo de Profesional*",
            TIPOS_PROFESIONAL,
            key="tipo_profesional_selector",
            index=0 if st.session_state.tipo_profesional_actual == "Médico Traumatólogo" else 1
        )
    
    # Actualizar el estado cuando cambia la selección
    if tipo_profesional != st.session_state.tipo_profesional_actual:
        st.session_state.tipo_profesional_actual = tipo_profesional
        st.rerun()
    
    with st.form("form_nuevo_profesional", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Datos Personales")
            nombre = st.text_input("Nombre Completo*", placeholder="Nombre Apellidos", key="nombre_nuevo")
            dni = st.text_input("DNI/NIE*", placeholder="12345678A", key="dni_nuevo")
            telefono = st.text_input("Teléfono*", placeholder="+34 600 000 000", key="telefono_nuevo")
            email = st.text_input("Email*", placeholder="profesional@email.com", key="email_nuevo")
            direccion = st.text_area("Dirección", placeholder="Calle, Número, Ciudad, CP", key="direccion_nuevo")
        
        with col2:
            st.subheader("💼 Datos Profesionales")
            
            # Mostrar información del tipo seleccionado
            st.info(f"**Tipo seleccionado:** {st.session_state.tipo_profesional_actual}")
            
            proyecto = st.text_input("Proyecto/Clínica*", placeholder="Nombre del proyecto/clínica", key="proyecto_nuevo")
            
            # MOSTRAR CAMPOS ESPECÍFICOS SEGÚN TIPO DE PROFESIONAL
            if st.session_state.tipo_profesional_actual == "Médico Traumatólogo":
                # Campos específicos para médicos
                st.markdown("**Especialidad Médica**")
                tipo_medico = st.selectbox(
                    "Tipo de Médico*",
                    TIPOS_MEDICO,
                    key="tipo_medico_nuevo"
                )
                
                especialidad = st.selectbox(
                    "Unidad/Especialización*",
                    UNIDADES_TRAUMATOLOGIA,
                    key="especialidad_nuevo"
                )
                
                # Para compatibilidad con base de datos
                tipo_personal = ""  # No aplica para médicos
                
            else:  # Personal No Médico
                # Campos específicos para personal no médico
                st.markdown("**Función del Personal**")
                tipo_personal = st.selectbox(
                    "Tipo de Personal No Médico*",
                    TIPOS_PERSONAL_NO_MEDICO,
                    key="tipo_personal_nuevo"
                )
                
                # NO mostrar campos de médico para personal no médico
                tipo_medico = ""  # No aplica para personal no médico
                especialidad = tipo_personal  # Para compatibilidad con base de datos
            
            tipo_contrato = st.selectbox("Tipo de Contrato*", ["Autónomo", "Empleado"], key="tipo_contrato_nuevo")
            cuenta_bancaria = st.text_input("Cuenta Bancaria*", placeholder="ESXX XXXX XXXX XXXX XXXX", key="cuenta_nuevo")
            
            # Solo mostrar para médicos
            if st.session_state.tipo_profesional_actual == "Médico Traumatólogo":
                numero_carnet_colegiado = st.text_input(
                    "Número Carnet Colegiado*", 
                    placeholder="Número de colegiado", 
                    key="colegiado_nuevo"
                )
            else:
                numero_carnet_colegiado = ""
        
        st.markdown("---")
        st.subheader("📄 Documentación Obligatoria")
        
        # CREAR TRES COLUMNAS DIFERENTES PARA MÉDICOS Y PERSONAL NO MÉDICO
        if st.session_state.tipo_profesional_actual == "Médico Traumatólogo":
            # DOCUMENTACIÓN PARA MÉDICOS
            col_doc1, col_doc2, col_doc3 = st.columns(3)
            
            with col_doc1:
                st.markdown("**📝 Contrato**")
                contrato_firmado = st.checkbox("Contrato Firmado", key="contrato_firmado_nuevo")
                anexo_autofactura = st.checkbox("Anexo Autofactura", key="anexo_autofactura_nuevo")
                anexo_correccion_tarifas = st.checkbox("Anexo Corrección Tarifas", key="anexo_correccion_nuevo")
            
            with col_doc2:
                st.markdown("**📋 Documentos Personales**")
                entrego_cv = st.checkbox("CV Entregado", key="cv_nuevo")
                entrego_dni = st.checkbox("DNI Entregado", key="dni_entregado_nuevo")
                entrego_certificado_bancario = st.checkbox("Cert. Bancario Entregado", key="cert_bancario_nuevo")
                entrego_carnet_colegiado = st.checkbox("Carnet Colegiado Entregado", key="carnet_colegiado_nuevo")
            
            with col_doc3:
                st.markdown("**🏛️ Documentos Legales**")
                entrego_certificado_rc = st.checkbox("Cert. RC Entregado", key="cert_rc_nuevo")
                entrego_alta_autonomo = st.checkbox("Alta Autónomo Entregado", key="alta_autonomo_nuevo") if tipo_contrato == "Autónomo" else False
                entrego_titulo_homolog = st.checkbox("Título/Homologación Entregado", key="titulo_homolog_nuevo")
                entrego_titulo_especialidad = st.checkbox("Título Especialidad Entregado", key="titulo_especialidad_nuevo")
                entrego_ausencia_delitos_sex = st.checkbox("Cert. Ausencia Delitos Sexuales", key="cert_delitos_nuevo")
                
        else:
            # DOCUMENTACIÓN PARA PERSONAL NO MÉDICO (SOLO LO SOLICITADO)
            col_doc1, col_doc2, col_doc3 = st.columns(3)
            
            with col_doc1:
                st.markdown("**📋 Documentos Obligatorios**")
                contrato_firmado = st.checkbox("Contrato Firmado", key="contrato_firmado_nuevo_personal")
                entrego_cv = st.checkbox("CV Entregado", key="cv_nuevo_personal")
            
            with col_doc2:
                st.markdown("**📄 Documentos Personales**")
                entrego_dni = st.checkbox("DNI/NIE Entregado", key="dni_entregado_nuevo_personal")
                entrego_certificado_bancario = st.checkbox("Cert. Bancario Entregado", key="cert_bancario_nuevo_personal")
            
            with col_doc3:
                st.markdown("**⚖️ Documentos Legales**")
                entrego_alta_autonomo = st.checkbox("Alta Autónomo Entregado", key="alta_autonomo_nuevo_personal") if tipo_contrato == "Autónomo" else False
                entrego_ausencia_delitos_sex = st.checkbox("Cert. Ausencia Delitos Sexuales", key="cert_delitos_nuevo_personal")
                
                # NO APLICAN PARA PERSONAL NO MÉDICO
                anexo_autofactura = False
                anexo_correccion_tarifas = False
                entrego_carnet_colegiado = False
                entrego_certificado_rc = False
                entrego_titulo_homolog = False
                entrego_titulo_especialidad = False
        
        submitted = st.form_submit_button("💾 Guardar Profesional", type="primary", key="btn_guardar_nuevo")
        
        if submitted:
            # Usar el tipo_profesional del session_state para validaciones
            tipo_profesional_actual = st.session_state.tipo_profesional_actual
            
            # Validaciones específicas por tipo de profesional
            if tipo_profesional_actual == "Médico Traumatólogo":
                campos_obligatorios = [nombre, dni, telefono, email, proyecto, tipo_medico, especialidad, tipo_contrato, cuenta_bancaria, numero_carnet_colegiado]
            else:
                campos_obligatorios = [nombre, dni, telefono, email, proyecto, tipo_personal, tipo_contrato, cuenta_bancaria]
            
            if not all(campos_obligatorios):
                st.error("❌ Completa todos los campos obligatorios (*)")
            else:
                # Preparar datos del profesional
                profesional_data = {
                    "nombre": nombre,
                    "proyecto": proyecto,
                    "especialidad": especialidad,
                    "tipo_profesional": tipo_profesional_actual,
                    "tipo_medico": tipo_medico if tipo_profesional_actual == "Médico Traumatólogo" else "",
                    "tipo_personal": tipo_personal if tipo_profesional_actual == "Personal No Médico" else "",
                    "dni": dni,
                    "direccion": direccion,
                    "cuenta_bancaria": cuenta_bancaria,
                    "telefono": telefono,
                    "email": email,
                    "tipo_contrato": tipo_contrato,
                    "numero_carnet_colegiado": numero_carnet_colegiado,
                    "contrato_firmado": contrato_firmado,
                    "anexo_autofactura": anexo_autofactura if tipo_profesional_actual == "Médico Traumatólogo" and tipo_contrato == "Autónomo" else False,
                    "anexo_correccion_tarifas": anexo_correccion_tarifas if tipo_profesional_actual == "Médico Traumatólogo" and tipo_contrato == "Autónomo" else False,
                    "entrego_cv": entrego_cv,
                    "entrego_dni": entrego_dni,
                    "entrego_certificado_bancario": entrego_certificado_bancario,
                    "entrego_carnet_colegiado": entrego_carnet_colegiado if tipo_profesional_actual == "Médico Traumatólogo" else False,
                    "entrego_certificado_rc": entrego_certificado_rc if tipo_profesional_actual == "Médico Traumatólogo" else False,
                    "entrego_alta_autonomo": entrego_alta_autonomo if tipo_contrato == "Autónomo" else False,
                    "entrego_titulo_homolog": entrego_titulo_homolog if tipo_profesional_actual == "Médico Traumatólogo" else False,
                    "entrego_titulo_especialidad": entrego_titulo_especialidad if tipo_profesional_actual == "Médico Traumatólogo" else False,
                    "entrego_ausencia_delitos_sex": entrego_ausencia_delitos_sex,
                    "activo": True
                }
                
                try:
                    profesional_id = DatabaseService.agregar_medico(profesional_data)
                    if profesional_id:
                        tipo_texto = "médico" if tipo_profesional_actual == "Médico Traumatólogo" else "profesional no médico"
                        st.success(f"✅ {tipo_texto.capitalize()} **{nombre}** registrado exitosamente!")
                        
                except Exception as e:
                    st.error(f"❌ Error al registrar profesional: {str(e)}")

# ===== TAB 2: EDITAR =====
with tab2:
    st.header("✏️ Editar Profesional Existente")
    
    # Inicializar estado para el profesional seleccionado
    if 'profesional_editar_id' not in st.session_state:
        st.session_state.profesional_editar_id = None
    
    medicos = DatabaseService.obtener_medicos(activos_only=False)  # Traer todos, incluso inactivos
    
    if medicos:
        # Crear opciones para el selectbox
        medicos_opciones = []
        medico_dict = {}
        for m in medicos:
            # Obtener tipo de profesional
            tipo_profesional = getattr(m, 'tipo_profesional', 'Médico Traumatólogo')
            tipo = "👨‍⚕️" if "Médico" in tipo_profesional else "👨‍💼"
            estado = " (Inactivo)" if not m.activo else ""
            
            # Formato según tipo
            if "Médico" in tipo_profesional:
                tipo_medico = getattr(m, 'tipo_medico', 'Consultor')
                opcion_texto = f"{tipo} {tipo_medico} | {m.nombre} | {m.dni} | {m.proyecto}{estado}"
            else:
                tipo_personal = getattr(m, 'tipo_personal', '')
                tipo_personal_texto = f"{tipo_personal} | " if tipo_personal else ""
                opcion_texto = f"{tipo} {tipo_personal_texto}{m.nombre} | {m.dni} | {m.proyecto}{estado}"
            
            medicos_opciones.append(opcion_texto)
            medico_dict[opcion_texto] = m
        
        medico_seleccionado = st.selectbox(
            "Seleccionar profesional", 
            medicos_opciones, 
            key="select_editar_medico",
            index=None if not medicos_opciones else 0
        )
        
        if medico_seleccionado:
            medico_obj = medico_dict.get(medico_seleccionado)
            
            if medico_obj:
                # Determinar tipo de profesional
                tipo_profesional_obj = getattr(medico_obj, 'tipo_profesional', 'Médico Traumatólogo')
                tipo_medico_obj = getattr(medico_obj, 'tipo_medico', 'Consultor') if "Médico" in tipo_profesional_obj else ""
                tipo_personal_obj = getattr(medico_obj, 'tipo_personal', '') if "Médico" not in tipo_profesional_obj else ""
                
                # Mostrar info del profesional seleccionado
                st.info(f"**Editando:** {medico_obj.nombre} | {tipo_profesional_obj}")
                
                with st.form("form_editar_medico"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("📋 Datos Personales")
                        nombre = st.text_input("Nombre Completo", value=medico_obj.nombre, key="nombre_editar")
                        dni = st.text_input("DNI/NIE", value=medico_obj.dni, key="dni_editar")
                        telefono = st.text_input("Teléfono", value=medico_obj.telefono, key="telefono_editar")
                        email = st.text_input("Email", value=medico_obj.email, key="email_editar")
                        direccion = st.text_area("Dirección", value=medico_obj.direccion if hasattr(medico_obj, 'direccion') else "", key="direccion_editar")
                    
                    with col2:
                        st.subheader("💼 Datos Profesionales")
                        proyecto = st.text_input("Proyecto/Clínica", value=medico_obj.proyecto, key="proyecto_editar")
                        
                        # Mostrar campos según tipo de profesional
                        if "Médico" in tipo_profesional_obj:
                            # Campos específicos para médicos
                            tipo_medico = st.selectbox(
                                "Tipo de Médico",
                                TIPOS_MEDICO,
                                index=TIPOS_MEDICO.index(tipo_medico_obj) if tipo_medico_obj in TIPOS_MEDICO else 0,
                                key="tipo_medico_editar"
                            )
                            
                            # Lista de opciones para especialidades médicas
                            opciones_especialidad = UNIDADES_TRAUMATOLOGIA
                            if medico_obj.especialidad in opciones_especialidad:
                                indice_actual = opciones_especialidad.index(medico_obj.especialidad)
                            else:
                                indice_actual = 0
                            
                            especialidad = st.selectbox(
                                "Unidad/Especialización",
                                opciones_especialidad,
                                index=indice_actual,
                                key="especialidad_editar"
                            )
                            
                            # Para personal no médico (no mostrar)
                            tipo_personal = ""  # No aplicar para médicos
                            
                        else:
                            # Campos específicos para personal no médico
                            if tipo_personal_obj in TIPOS_PERSONAL_NO_MEDICO:
                                indice_actual = TIPOS_PERSONAL_NO_MEDICO.index(tipo_personal_obj)
                            else:
                                indice_actual = 0
                            
                            tipo_personal = st.selectbox(
                                "Tipo de Personal No Médico",
                                TIPOS_PERSONAL_NO_MEDICO,
                                index=indice_actual,
                                key="tipo_personal_editar"
                            )
                            
                            tipo_medico = ""  # No aplicar para personal no médico
                            especialidad = tipo_personal  # Para compatibilidad con base de datos
                        
                        tipo_contrato = st.selectbox(
                            "Tipo de Contrato", 
                            ["Autónomo", "Empleado"],
                            index=0 if getattr(medico_obj, 'tipo_contrato', '') == "Autónomo" else 1,
                            key="tipo_contrato_editar"
                        )
                        
                        cuenta_bancaria = st.text_input("Cuenta Bancaria", 
                                                       value=getattr(medico_obj, 'cuenta_bancaria', ''), 
                                                       key="cuenta_editar")
                        
                        # Mostrar solo para médicos
                        if "Médico" in tipo_profesional_obj:
                            numero_carnet_colegiado = st.text_input(
                                "Número Carnet Colegiado", 
                                value=getattr(medico_obj, 'numero_carnet_colegiado', ''),
                                key="colegiado_editar"
                            )
                        else:
                            numero_carnet_colegiado = ""
                        
                        activo = st.checkbox("Activo en el sistema", 
                                            value=getattr(medico_obj, 'activo', True), 
                                            key="activo_editar")
                    
                    st.markdown("---")
                    st.subheader("📄 Documentación")
                    
                    # DOCUMENTACIÓN ESPECÍFICA SEGÚN TIPO
                    if "Médico" in tipo_profesional_obj:
                        # DOCUMENTACIÓN PARA MÉDICOS
                        col_doc1, col_doc2, col_doc3 = st.columns(3)
                        
                        with col_doc1:
                            st.markdown("**📝 Contrato**")
                            contrato_firmado = st.checkbox("Contrato Firmado", 
                                                          value=getattr(medico_obj, 'contrato_firmado', False), 
                                                          key="contrato_firmado_editar_medico")
                            anexo_autofactura = st.checkbox("Anexo Autofactura", 
                                                           value=getattr(medico_obj, 'anexo_autofactura', False), 
                                                           key="anexo_autofactura_editar_medico")
                            anexo_correccion_tarifas = st.checkbox(
                                "Anexo Corrección Tarifas", 
                                value=getattr(medico_obj, 'anexo_correccion_tarifas', False),
                                key="anexo_correccion_editar_medico"
                            )
                        
                        with col_doc2:
                            st.markdown("**📋 Documentos Personales**")
                            entrego_cv = st.checkbox("CV Entregado", 
                                                    value=getattr(medico_obj, 'entrego_cv', False), 
                                                    key="cv_editar_medico")
                            entrego_dni = st.checkbox("DNI Entregado", 
                                                     value=getattr(medico_obj, 'entrego_dni', False), 
                                                     key="dni_entregado_editar_medico")
                            entrego_certificado_bancario = st.checkbox(
                                "Cert. Bancario Entregado", 
                                value=getattr(medico_obj, 'entrego_certificado_bancario', False),
                                key="cert_bancario_editar_medico"
                            )
                            entrego_carnet_colegiado = st.checkbox(
                                "Carnet Colegiado Entregado", 
                                value=getattr(medico_obj, 'entrego_carnet_colegiado', False),
                                key="carnet_colegiado_editar_medico"
                            )
                        
                        with col_doc3:
                            st.markdown("**🏛️ Documentos Legales**")
                            entrego_certificado_rc = st.checkbox(
                                "Cert. RC Entregado", 
                                value=getattr(medico_obj, 'entrego_certificado_rc', False),
                                key="cert_rc_editar_medico"
                            )
                            entrego_alta_autonomo = st.checkbox(
                                "Alta Autónomo Entregado", 
                                value=getattr(medico_obj, 'entrego_alta_autonomo', False),
                                key="alta_autonomo_editar_medico"
                            )
                            entrego_titulo_homolog = st.checkbox(
                                "Título/Homologación Entregado", 
                                value=getattr(medico_obj, 'entrego_titulo_homolog', False),
                                key="titulo_homolog_editar_medico"
                            )
                            entrego_titulo_especialidad = st.checkbox(
                                "Título Especialidad Entregado", 
                                value=getattr(medico_obj, 'entrego_titulo_especialidad', False),
                                key="titulo_especialidad_editar_medico"
                            )
                            entrego_ausencia_delitos_sex = st.checkbox(
                                "Cert. Ausencia Delitos Sexuales", 
                                value=getattr(medico_obj, 'entrego_ausencia_delitos_sex', False),
                                key="cert_delitos_editar_medico"
                            )
                    else:
                        # DOCUMENTACIÓN PARA PERSONAL NO MÉDICO
                        col_doc1, col_doc2, col_doc3 = st.columns(3)
                        
                        with col_doc1:
                            st.markdown("**📋 Documentos Obligatorios**")
                            contrato_firmado = st.checkbox("Contrato Firmado", 
                                                          value=getattr(medico_obj, 'contrato_firmado', False), 
                                                          key="contrato_firmado_editar_personal")
                            entrego_cv = st.checkbox("CV Entregado", 
                                                    value=getattr(medico_obj, 'entrego_cv', False), 
                                                    key="cv_editar_personal")
                        
                        with col_doc2:
                            st.markdown("**📄 Documentos Personales**")
                            entrego_dni = st.checkbox("DNI/NIE Entregado", 
                                                     value=getattr(medico_obj, 'entrego_dni', False), 
                                                     key="dni_entregado_editar_personal")
                            entrego_certificado_bancario = st.checkbox(
                                "Cert. Bancario Entregado", 
                                value=getattr(medico_obj, 'entrego_certificado_bancario', False),
                                key="cert_bancario_editar_personal"
                            )
                        
                        with col_doc3:
                            st.markdown("**⚖️ Documentos Legales**")
                            entrego_alta_autonomo = st.checkbox(
                                "Alta Autónomo Entregado", 
                                value=getattr(medico_obj, 'entrego_alta_autonomo', False),
                                key="alta_autonomo_editar_personal"
                            )
                            entrego_ausencia_delitos_sex = st.checkbox(
                                "Cert. Ausencia Delitos Sexuales", 
                                value=getattr(medico_obj, 'entrego_ausencia_delitos_sex', False),
                                key="cert_delitos_editar_personal"
                            )
                            
                            # NO APLICAN PARA PERSONAL NO MÉDICO
                            anexo_autofactura = False
                            anexo_correccion_tarifas = False
                            entrego_carnet_colegiado = False
                            entrego_certificado_rc = False
                            entrego_titulo_homolog = False
                            entrego_titulo_especialidad = False
                    
                    submitted_edit = st.form_submit_button("💾 Guardar Cambios", key="btn_guardar_editar")
                    
                    if submitted_edit:
                        update_data = {
                            "nombre": nombre,
                            "proyecto": proyecto,
                            "especialidad": especialidad,
                            "tipo_profesional": tipo_profesional_obj,
                            "tipo_medico": tipo_medico if "Médico" in tipo_profesional_obj else "",
                            "tipo_personal": tipo_personal if "Médico" not in tipo_profesional_obj else "",
                            "dni": dni,
                            "direccion": direccion,
                            "cuenta_bancaria": cuenta_bancaria,
                            "telefono": telefono,
                            "email": email,
                            "tipo_contrato": tipo_contrato,
                            "activo": activo,
                            "contrato_firmado": contrato_firmado,
                            "anexo_autofactura": anexo_autofactura if "Médico" in tipo_profesional_obj and tipo_contrato == "Autónomo" else False,
                            "anexo_correccion_tarifas": anexo_correccion_tarifas if "Médico" in tipo_profesional_obj and tipo_contrato == "Autónomo" else False,
                            "entrego_cv": entrego_cv,
                            "entrego_dni": entrego_dni,
                            "entrego_certificado_bancario": entrego_certificado_bancario,
                            "entrego_carnet_colegiado": entrego_carnet_colegiado if "Médico" in tipo_profesional_obj else False,
                            "entrego_certificado_rc": entrego_certificado_rc if "Médico" in tipo_profesional_obj else False,
                            "entrego_alta_autonomo": entrego_alta_autonomo if tipo_contrato == "Autónomo" else False,
                            "entrego_titulo_homolog": entrego_titulo_homolog if "Médico" in tipo_profesional_obj else False,
                            "entrego_titulo_especialidad": entrego_titulo_especialidad if "Médico" in tipo_profesional_obj else False,
                            "entrego_ausencia_delitos_sex": entrego_ausencia_delitos_sex,
                            "fecha_modificacion": datetime.now()
                        }
                        
                        # Solo incluir para médicos
                        if "Médico" in tipo_profesional_obj:
                            update_data["numero_carnet_colegiado"] = numero_carnet_colegiado
                        
                        try:
                            success = DatabaseService.actualizar_medico(medico_obj.id, update_data)
                            
                            if success:
                                st.success("✅ Profesional actualizado correctamente!")
                                st.rerun()
                            else:
                                st.error("❌ Error al actualizar profesional")
                                
                        except Exception as e:
                            st.error(f"❌ Error al actualizar profesional: {str(e)}")
    else:
        st.info("📭 No hay profesionales registrados")

# ===== TAB 3: LISTA DE PROFESIONALES =====
with tab3:
    st.header("👥 Lista Completa de Profesionales")
    
    # Filtros
    col_filtro1, col_filtro2, col_filtro3, col_filtro4 = st.columns(4)
    
    with col_filtro1:
        filtro_tipo = st.selectbox("Tipo de contrato", ["Todos", "Autónomo", "Empleado"], key="filtro_tipo_lista")
    
    with col_filtro2:
        filtro_profesional = st.selectbox(
            "Tipo de profesional", 
            ["Todos", "Médico Traumatólogo", "Personal No Médico"], 
            key="filtro_profesional_lista"
        )
    
    with col_filtro3:
        # Mostrar filtro de tipo de médico solo si se selecciona "Médico Traumatólogo"
        if filtro_profesional == "Médico Traumatólogo":
            filtro_tipo_medico = st.selectbox(
                "Tipo de médico", 
                ["Todos", "Consultor", "Especialista"], 
                key="filtro_tipo_medico_lista"
            )
        else:
            filtro_tipo_medico = "Todos"
            st.selectbox("Tipo de médico", ["No aplica"], disabled=True, key="filtro_tipo_medico_disabled")
    
    with col_filtro4:
        filtro_activo = st.selectbox("Estado", ["Activos", "Todos"], key="filtro_activo_lista")
    
    # Obtener médicos
    activos_only = filtro_activo == "Activos"
    medicos = DatabaseService.obtener_medicos(activos_only=activos_only)
    
    if medicos:
        # Aplicar filtros
        medicos_filtrados = medicos.copy()
        
        if filtro_tipo != "Todos":
            medicos_filtrados = [m for m in medicos_filtrados if getattr(m, 'tipo_contrato', '') == filtro_tipo]
        
        if filtro_profesional != "Todos":
            medicos_filtrados = [m for m in medicos_filtrados if getattr(m, 'tipo_profesional', 'Médico Traumatólogo') == filtro_profesional]
        
        # Aplicar filtro de tipo de médico solo para médicos
        if filtro_profesional == "Médico Traumatólogo" and filtro_tipo_medico != "Todos":
            medicos_filtrados = [m for m in medicos_filtrados if getattr(m, 'tipo_medico', '') == filtro_tipo_medico]
        
        if medicos_filtrados:
            # Preparar datos para tabla
            datos = []
            for medico in medicos_filtrados:
                # Determinar tipo de profesional
                tipo_profesional = getattr(medico, 'tipo_profesional', 'Médico Traumatólogo')
                tipo_medico = getattr(medico, 'tipo_medico', '') if "Médico" in tipo_profesional else ""
                tipo_personal = getattr(medico, 'tipo_personal', '') if "Médico" not in tipo_profesional else ""
                
                # Determinar función/especialidad para mostrar
                if "Médico" in tipo_profesional:
                    funcion_mostrar = getattr(medico, 'especialidad', '')
                else:
                    funcion_mostrar = tipo_personal if tipo_personal else getattr(medico, 'especialidad', '')
                
                # Calcular porcentaje de documentación según tipo de profesional
                if "Médico" in tipo_profesional:
                    # Documentación para médicos
                    doc_requeridas = [
                        getattr(medico, 'contrato_firmado', False),
                        getattr(medico, 'entrego_dni', False),
                        getattr(medico, 'entrego_certificado_bancario', False),
                        getattr(medico, 'entrego_carnet_colegiado', False),
                        getattr(medico, 'entrego_certificado_rc', False)
                    ]
                    
                    if getattr(medico, 'tipo_contrato', '') == "Autónomo":
                        doc_requeridas.append(getattr(medico, 'entrego_alta_autonomo', False))
                    
                    if len(doc_requeridas) > 0:
                        doc_completadas = sum([1 for d in doc_requeridas if d])
                        porcentaje_doc = (doc_completadas / len(doc_requeridas)) * 100
                    else:
                        porcentaje_doc = 0
                else:
                    # Documentación para personal no médico (solo los documentos solicitados)
                    doc_requeridas = [
                        getattr(medico, 'contrato_firmado', False),
                        getattr(medico, 'entrego_dni', False),
                        getattr(medico, 'entrego_certificado_bancario', False),
                        getattr(medico, 'entrego_ausencia_delitos_sex', False)
                    ]
                    
                    if getattr(medico, 'tipo_contrato', '') == "Autónomo":
                        doc_requeridas.append(getattr(medico, 'entrego_alta_autonomo', False))
                    
                    if len(doc_requeridas) > 0:
                        doc_completadas = sum([1 for d in doc_requeridas if d])
                        porcentaje_doc = (doc_completadas / len(doc_requeridas)) * 100
                    else:
                        porcentaje_doc = 0
                
                # Formatear fecha de modificación
                fecha_mod = getattr(medico, 'fecha_modificacion', None)
                if fecha_mod and hasattr(fecha_mod, 'strftime'):
                    fecha_str = fecha_mod.strftime("%d/%m/%Y")
                else:
                    fecha_str = "N/A"
                
                # Crear columna para mostrar tipo
                if "Médico" in tipo_profesional:
                    tipo_detallado = f"👨‍⚕️ {tipo_medico}" if tipo_medico else "👨‍⚕️ Médico"
                else:
                    tipo_detallado = f"👨‍💼 {tipo_personal}" if tipo_personal else "👨‍💼 Personal"
                
                datos.append({
                    "Tipo": tipo_detallado,
                    "Nombre": medico.nombre,
                    "DNI": getattr(medico, 'dni', ''),
                    "Especialidad/Función": funcion_mostrar,
                    "Proyecto": getattr(medico, 'proyecto', ''),
                    "Contrato": getattr(medico, 'tipo_contrato', ''),
                    "Estado": "✅ Activo" if getattr(medico, 'activo', True) else "❌ Inactivo",
                    "Documentación": int(porcentaje_doc),
                    "Contrato Firmado": "✅" if getattr(medico, 'contrato_firmado', False) else "❌",
                    "Últ. Actualización": fecha_str
                })
            
            df = pd.DataFrame(datos)
            
            # Mostrar tabla
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Documentación": st.column_config.ProgressColumn(
                        "Documentación",
                        help="Porcentaje de documentación completada",
                        format="%d%%",
                        min_value=0,
                        max_value=100
                    )
                }
            )
            
            # Estadísticas CORREGIDAS
            st.markdown("---")
            col_stats1, col_stats2, col_stats3, col_stats4 = st.columns(4)
            
            with col_stats1:
                total_medicos = len([m for m in medicos_filtrados if "Médico" in getattr(m, 'tipo_profesional', 'Médico Traumatólogo')])
                st.metric("Médicos Traumatólogos", total_medicos)
            
            with col_stats2:
                total_personal = len([m for m in medicos_filtrados if "Médico" not in getattr(m, 'tipo_profesional', 'Médico Traumatólogo')])
                st.metric("Personal No Médico", total_personal)
            
            with col_stats3:
                total_autonomos = len([m for m in medicos_filtrados if getattr(m, 'tipo_contrato', '') == "Autónomo"])
                st.metric("Profesionales Autónomos", total_autonomos)
            
            with col_stats4:
                total_activos = len([m for m in medicos_filtrados if getattr(m, 'activo', True)])
                st.metric("Profesionales Activos", total_activos)
            
            # Estadísticas por tipo de médico (solo si hay médicos)
            medicos_traumatologos = [m for m in medicos_filtrados if "Médico" in getattr(m, 'tipo_profesional', 'Médico Traumatólogo')]
            if medicos_traumatologos:
                st.markdown("### 📊 Distribución por Tipo de Médico")
                tipos_medico_counts = {}
                for m in medicos_traumatologos:
                    tipo = getattr(m, 'tipo_medico', 'Consultor')
                    tipos_medico_counts[tipo] = tipos_medico_counts.get(tipo, 0) + 1
                
                if tipos_medico_counts:
                    tipos_medico_df = pd.DataFrame({
                        'Tipo de Médico': list(tipos_medico_counts.keys()),
                        'Cantidad': list(tipos_medico_counts.values())
                    })
                    tipos_medico_df = tipos_medico_df.sort_values('Cantidad', ascending=False)
                    
                    st.dataframe(
                        tipos_medico_df,
                        use_container_width=True,
                        hide_index=True
                    )
            
            # Estadísticas por tipo de personal no médico (solo si hay personal no médico)
            personal_no_medico = [m for m in medicos_filtrados if "Médico" not in getattr(m, 'tipo_profesional', 'Médico Traumatólogo')]
            if personal_no_medico:
                st.markdown("### 📊 Distribución por Tipo de Personal No Médico")
                tipos_personal_counts = {}
                for m in personal_no_medico:
                    tipo = getattr(m, 'tipo_personal', '')
                    if tipo:
                        tipos_personal_counts[tipo] = tipos_personal_counts.get(tipo, 0) + 1
                
                if tipos_personal_counts:
                    tipos_personal_df = pd.DataFrame({
                        'Tipo de Personal': list(tipos_personal_counts.keys()),
                        'Cantidad': list(tipos_personal_counts.values())
                    })
                    tipos_personal_df = tipos_personal_df.sort_values('Cantidad', ascending=False)
                    
                    st.dataframe(
                        tipos_personal_df,
                        use_container_width=True,
                        hide_index=True
                    )
        else:
            st.info("📭 No hay profesionales que coincidan con los filtros seleccionados")
    else:
        st.info("📭 No hay profesionales registrados")

# ===== TAB 4: ELIMINAR/DESACTIVAR =====
with tab4:
    st.header("🗑️ Eliminar o Desactivar Profesional")
    
    medicos = DatabaseService.obtener_medicos(activos_only=True)
    
    if medicos:
        # Crear opciones para el selectbox
        medicos_opciones = []
        medico_dict = {}
        for m in medicos:
            # Obtener tipo de profesional
            tipo_profesional = getattr(m, 'tipo_profesional', 'Médico Traumatólogo')
            tipo = "👨‍⚕️" if "Médico" in tipo_profesional else "👨‍💼"
            
            # Formato según tipo
            if "Médico" in tipo_profesional:
                tipo_medico = getattr(m, 'tipo_medico', 'Consultor')
                opcion_texto = f"{tipo} {tipo_medico} | {m.nombre} | {m.dni} | {m.proyecto}"
            else:
                tipo_personal = getattr(m, 'tipo_personal', '')
                tipo_personal_texto = f"{tipo_personal} | " if tipo_personal else ""
                opcion_texto = f"{tipo} {tipo_personal_texto}{m.nombre} | {m.dni} | {m.proyecto}"
            
            medicos_opciones.append(opcion_texto)
            medico_dict[opcion_texto] = m
        
        medico_seleccionado = st.selectbox("Seleccionar profesional", medicos_opciones, key="select_eliminar_medico")
        
        if medico_seleccionado:
            medico_obj = medico_dict.get(medico_seleccionado)
            
            if medico_obj:
                tipo_profesional = getattr(medico_obj, 'tipo_profesional', 'Médico Traumatólogo')
                tipo_texto = "médico" if "Médico" in tipo_profesional else "profesional no médico"
                
                # Añadir tipo específico
                if "Médico" in tipo_profesional:
                    tipo_medico = getattr(medico_obj, 'tipo_medico', 'Consultor')
                    especialidad = getattr(medico_obj, 'especialidad', '')
                    st.warning(f"⚠️ **{tipo_medico} seleccionado:** {medico_obj.nombre} ({especialidad})")
                else:
                    tipo_personal = getattr(medico_obj, 'tipo_personal', '')
                    tipo_personal_texto = f" ({tipo_personal})" if tipo_personal else ""
                    st.warning(f"⚠️ **Profesional no médico{tipo_personal_texto} seleccionado:** {medico_obj.nombre}")
                
                col_action1, col_action2 = st.columns(2)
                
                with col_action1:
                    if st.button("🚫 Desactivar Profesional", type="secondary", use_container_width=True, key="btn_desactivar"):
                        try:
                            success = DatabaseService.desactivar_medico(medico_obj.id)
                            
                            if success:
                                st.success(f"✅ {tipo_texto.capitalize()} desactivado correctamente")
                                st.rerun()
                            else:
                                st.error(f"❌ Error al desactivar {tipo_texto}")
                                
                        except Exception as e:
                            st.error(f"❌ Error al desactivar {tipo_texto}: {str(e)}")
                
                with col_action2:
                    st.markdown("---")
                    confirmar = st.checkbox("Confirmar eliminación permanente", key="confirmar_eliminar")
                    
                    if confirmar:
                        if st.button("🗑️ ELIMINAR PERMANENTEMENTE", 
                                   type="primary", 
                                   use_container_width=True,
                                   disabled=not confirmar,
                                   key="btn_eliminar"):
                            try:
                                success = DatabaseService.eliminar_medico(medico_obj.id)
                                
                                if success:
                                    st.success(f"✅ {tipo_texto.capitalize()} eliminado permanentemente")
                                    st.rerun()
                                else:
                                    st.error(f"❌ Error al eliminar {tipo_texto}")
                                    
                            except Exception as e:
                                st.error(f"❌ Error al eliminar {tipo_texto}: {str(e)}")
    else:
        st.info("📭 No hay profesionales activos")

# Botón para volver
st.markdown("---")
if st.button("🏠 Volver al Inicio", key="btn_volver_inicio"):
    st.switch_page("pages/00_Inicio.py")
