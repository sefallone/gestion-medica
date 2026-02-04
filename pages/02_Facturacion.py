import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import sys
import os
from fpdf import FPDF
import tempfile

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))
from database_service import DatabaseService

st.set_page_config(page_title="Facturación", layout="wide")

st.title("🧾 Sistema de Facturación")

def generar_auto_factura_pdf(medico, empresa_data, factura_data):
    """Genera un archivo PDF de la autofactura con la estructura exacta del modelo Excel"""
    try:
        pdf = FPDF()
        pdf.add_page()
        
        # ===== CONFIGURACIONES GENERALES =====
        margen_izquierdo = 10
        margen_derecho = 10
        ancho_util = 190  # 210 - 10 - 10
        y_pos = 15  # Posición Y inicial
        
        # ===== AGREGAR LOGO =====
        try:
            logo_path = "Logo.png"  # Ajusta esta ruta según tu configuración
            if os.path.exists(logo_path):
                pdf.image(logo_path, x=12, y=25, w=50)
                y_pos = 40  # Ajustar posición después del logo
            else:
                y_pos = 15
        except:
            y_pos = 15
        
        # ===== ENCABEZADO CON NÚMERO DE FACTURA Y FECHA =====
        pdf.set_font("Arial", "B", 12)
        
        # Número de factura (derecha)
        pdf.set_xy(150, y_pos)
        pdf.cell(40, 6, "N.º DE FACTURA", 0, 0, "R")
        
        pdf.set_font("Arial", "", 12)
        pdf.set_xy(150, y_pos + 6)
        pdf.cell(40, 6, factura_data.get('numero_factura', ''), 0, 0, "R")
        
        # Fecha (derecha)
        pdf.set_font("Arial", "B", 12)
        pdf.set_xy(150, y_pos + 15)
        pdf.cell(40, 6, "FECHA", 0, 0, "R")
        
        pdf.set_font("Arial", "", 12)
        pdf.set_xy(150, y_pos + 21)
        fecha_emision = factura_data.get('fecha_emision', datetime.now())
        pdf.cell(40, 6, fecha_emision.strftime("%Y-%m-%d"), 0, 0, "R")
        
        # ===== DATOS CLIENTE vs DATOS REMITENTE =====
        y_pos += 40  # Espacio después del encabezado
        
        # Título Datos Cliente (izquierda)
        pdf.set_font("Arial", "B", 12)
        pdf.set_x(margen_izquierdo)
        pdf.cell(90, 8, "Datos Cliente", 0, 1, "L")
        
        # Contenido Datos Cliente
        pdf.set_font("Arial", "", 10)
        pdf.set_x(margen_izquierdo)
        pdf.cell(90, 5, f"Empresa: {empresa_data.get('nombre', '')}", 0, 1, "L")
        pdf.set_x(margen_izquierdo)
        pdf.cell(90, 5, f"NIF: {empresa_data.get('nif', '')}", 0, 1, "L")
        pdf.set_x(margen_izquierdo)
        direccion_empresa = empresa_data.get('direccion', '')
        # Dividir dirección larga
        if len(direccion_empresa) > 40:
            direccion1 = direccion_empresa[:40]
            direccion2 = direccion_empresa[40:80] if len(direccion_empresa) > 80 else direccion_empresa[40:]
            pdf.set_x(margen_izquierdo)
            pdf.cell(90, 5, f"Dirección: {direccion1}", 0, 1, "L")
            pdf.set_x(margen_izquierdo)
            pdf.cell(90, 5, f"{direccion2}", 0, 1, "L")
        else:
            pdf.set_x(margen_izquierdo)
            pdf.cell(90, 5, f"Dirección: {direccion_empresa}", 0, 1, "L")
        
        pdf.set_x(margen_izquierdo)
        pdf.cell(90, 5, f"Teléfono: {empresa_data.get('telefono', 'N/A')}", 0, 1, "L")
        pdf.set_x(margen_izquierdo)
        pdf.cell(90, 5, f"email: {empresa_data.get('email', 'N/A')}", 0, 1, "L")
        
        # Título Datos del Remitente (derecha)
        pdf.set_font("Arial", "B", 12)
        pdf.set_xy(100, y_pos)
        pdf.cell(90, 8, "Datos del Remitente", 0, 1, "L")
        
        # Contenido Datos del Remitente
        pdf.set_font("Arial", "", 10)
        pdf.set_xy(100, y_pos + 8)
        pdf.cell(90, 5, f"{medico.nombre}", 0, 1, "L")
        pdf.set_xy(100, y_pos + 13)
        pdf.cell(90, 5, f"NIF {medico.dni}", 0, 1, "L")
        
        # Dirección del médico
        direccion_medico = getattr(medico, 'direccion', '')
        if direccion_medico and len(direccion_medico) > 40:
            direccion1 = direccion_medico[:40]
            direccion2 = direccion_medico[40:80] if len(direccion_medico) > 80 else direccion_medico[40:]
            pdf.set_xy(100, y_pos + 18)
            pdf.cell(90, 5, f"{direccion1}", 0, 1, "L")
            pdf.set_xy(100, y_pos + 23)
            pdf.cell(90, 5, f"{direccion2}", 0, 1, "L")
            y_offset = 28
        elif direccion_medico:
            pdf.set_xy(100, y_pos + 18)
            pdf.cell(90, 5, f"{direccion_medico}", 0, 1, "L")
            y_offset = 23
        else:
            y_offset = 18
        
        # Ciudad (ajustada según si hay dirección)
        ciudad_medico = "Esplugues de Llobregat 08950"
        pdf.set_xy(100, y_pos + y_offset)
        pdf.cell(90, 5, f"{ciudad_medico}", 0, 1, "L")
        
        # Teléfono
        telefono_medico = getattr(medico, 'telefono', '+34 677940473')
        pdf.set_xy(110, y_pos + y_offset + 5)
        pdf.cell(90, 5, f"Teléfono: {telefono_medico}", 0, 1, "L")
        
        # Forma de pago
        pdf.set_xy(100, y_pos + y_offset + 10)
        pdf.cell(90, 5, "Forma de Pago/Transferencia Bancaria", 0, 1, "L")
        
        # IBAN
        pdf.set_xy(100, y_pos + y_offset + 15)
        iban = getattr(medico, 'cuenta_bancaria', '')
        if iban and len(iban) > 40:
            iban1 = iban[:40]
            iban2 = iban[40:80] if len(iban) > 80 else iban[40:]
            pdf.set_xy(100, y_pos + y_offset + 15)
            pdf.cell(90, 5, f"IBAN : {iban1}", 0, 1, "L")
            pdf.set_xy(100, y_pos + y_offset + 20)
            pdf.cell(90, 5, f"{iban2}", 0, 1, "L")
            iban_offset = 25
        elif iban:
            pdf.set_xy(100, y_pos + y_offset + 15)
            pdf.cell(90, 5, f"IBAN : {iban}", 0, 1, "L")
            iban_offset = 20
        else:
            iban_offset = 15
        
        # Email del médico
        email_medico = getattr(medico, 'email', 'sebastianofallone@gmail.com')
        pdf.set_xy(100, y_pos + y_offset + iban_offset)
        pdf.cell(90, 5, f"email: {email_medico}", 0, 1, "L")
        
        # ===== TABLA DE CONCEPTOS =====
        # Posición para la tabla después de la sección de datos
        tabla_y = y_pos + y_offset + iban_offset + 20
        
        # Verificar si hay espacio suficiente en la página
        if tabla_y > 240:  # Si estamos cerca del final de la página
            pdf.add_page()  # Nueva página
            tabla_y = 20
        
        # Encabezados de tabla
        pdf.set_font("Arial", "B", 10)
        pdf.set_xy(margen_izquierdo, tabla_y)
        pdf.cell(110, 8, "CONCEPTO", 1, 0, "L")
        pdf.cell(20, 8, "CANT.", 1, 0, "C")
        pdf.cell(30, 8, "IMPORTE", 1, 0, "C")
        pdf.cell(30, 8, "IMPORTE TOTAL", 1, 1, "C")
        
        # Fila de concepto
        tabla_y += 8
        pdf.set_font("Arial", "", 10)
        pdf.set_xy(margen_izquierdo, tabla_y)
        descripcion = factura_data.get('descripcion', 'Honorarios Médicos por servicios prestados')
        if len(descripcion) > 60:
            descripcion = descripcion[:57] + "..."
        pdf.cell(110, 8, descripcion, 1, 0, "L")
        pdf.cell(20, 8, "1", 1, 0, "C")
        
        subtotal = factura_data.get('subtotal', 0)
        pdf.cell(30, 8, f"{subtotal:,.2f}", 1, 0, "C")
        pdf.cell(30, 8, f"{subtotal:,.2f}", 1, 1, "C")
        
        # Filas vacías (9 filas como en el Excel)
        for i in range(5):
            tabla_y += 8
            pdf.set_xy(margen_izquierdo, tabla_y)
            pdf.cell(110, 8, "", 1, 0, "L")
            pdf.cell(20, 8, "", 1, 0, "C")
            pdf.cell(30, 8, "", 1, 0, "C")
            pdf.cell(30, 8, "", 1, 1, "C")
        
        # ===== TOTALES =====
        tabla_y += 8  # Espacio después de las filas vacías
        
        subtotal = factura_data.get('subtotal', 0)
        irpf_porcentaje = factura_data.get('irpf_porcentaje', 15)
        retencion = subtotal * (irpf_porcentaje / 100)
        total = subtotal - retencion
        
        # SUBTOTAL
        pdf.set_xy(margen_izquierdo, tabla_y)
        pdf.cell(130, 8, "", 0, 0, "L")  # Celda vacía para alinear
        pdf.cell(30, 8, "SUBTOTAL", 1, 0, "R")
        pdf.cell(30, 8, f"{subtotal:,.2f}", 1, 1, "C")
        
        # TIPO IMPOSITIVO
        tabla_y += 8
        pdf.set_xy(margen_izquierdo, tabla_y)
        pdf.cell(130, 8, "", 0, 0, "L")
        pdf.cell(30, 8, "TIPO IMPOSITIVO", 1, 0, "R")
        pdf.cell(30, 8, "0", 1, 1, "C")
        
        # IMPUESTOS SOBRE VENTA (0 porque es exento)
        tabla_y += 8
        pdf.set_xy(margen_izquierdo, tabla_y)
        pdf.cell(100, 8, "IMPUESTOS SOBRE SERVICIO", 1, 0, "L")
        pdf.cell(30, 8, "", 1, 0, "C")
        pdf.cell(30, 8, "0", 1, 0, "C")
        pdf.cell(30, 8, "0", 1, 1, "C")
        
        # RETENCIÓN IRPF - IMPORTANTE: Mostrar claramente
        tabla_y += 8
        pdf.set_xy(margen_izquierdo, tabla_y)
        pdf.cell(100, 8, f"Retención IRPF ({irpf_porcentaje:.1f}%)", 1, 0, "L")
        pdf.cell(30, 8, "", 1, 0, "C")
        pdf.cell(30, 8, f"{-retencion:,.2f}", 1, 0, "C")
        pdf.cell(30, 8, f"{-retencion:,.2f}", 1, 1, "C")
        
        # TOTAL (en negrita)
        tabla_y += 8
        pdf.set_font("Arial", "B", 10)
        pdf.set_xy(margen_izquierdo, tabla_y)
        pdf.cell(130, 8, "", 0, 0, "L")
        pdf.cell(30, 8, "TOTAL", 1, 0, "R")
        pdf.cell(30, 8, f"{total:,.2f}", 1, 1, "C")
        
        # ===== NOTAS AL PIE =====
        tabla_y += 15  # Espacio después de los totales
        
        # Verificar si hay espacio para las notas
        if tabla_y > 250:  # Si estamos cerca del final
            pdf.add_page()
            tabla_y = 20
        
        pdf.set_font("Arial", "I", 7)
        pdf.set_xy(margen_izquierdo, tabla_y)
        
        # Nota 1
        nota1 = "Operación exenta de IVA conforme al artículo 20.Uno.3 de la Ley 37/1992 del Impuesto sobre el Valor Añadido."
        pdf.multi_cell(ancho_util, 4, nota1)
        tabla_y += 12
        
        # Nota 2
        pdf.set_xy(margen_izquierdo, tabla_y)
        nota2 = "Factura emitida por el destinatario conforme al artículo 5 del Real Decreto 1619/2012."
        pdf.multi_cell(ancho_util, 4, nota2)
        tabla_y += 12
        
        # Nota 3
        pdf.set_xy(margen_izquierdo, tabla_y)
        empresa_nombre = empresa_data.get('nombre', '')
        nota3 = f"Factura emitida por {empresa_nombre} en nombre del profesional, conforme al acuerdo de autofacturación."
        pdf.multi_cell(ancho_util, 4, nota3)
        
        # ===== GUARDAR PDF =====
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        pdf.output(temp_file.name)
        
        # Asegurarnos de que se cerró correctamente
        import time
        time.sleep(0.1)
        
        return temp_file.name
        
    except Exception as e:
        st.error(f"❌ Error generando PDF: {str(e)}")
        import traceback
        st.error(f"Detalle del error: {traceback.format_exc()}")
        
        # Fallback simple pero funcional
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", "B", 16)
            pdf.cell(200, 10, txt="AUTOFACTURA", ln=1, align="C")
            
            pdf.set_font("Arial", "", 12)
            pdf.cell(200, 10, txt=f"N° Factura: {factura_data.get('numero_factura', '')}", ln=1)
            pdf.cell(200, 10, txt=f"Médico: {medico.nombre}", ln=1)
            pdf.cell(200, 10, txt=f"Fecha: {fecha_emision.strftime('%d/%m/%Y') if 'fecha_emision' in factura_data else datetime.now().strftime('%d/%m/%Y')}", ln=1)
            
            subtotal = factura_data.get('subtotal', 0)
            irpf_porcentaje = factura_data.get('irpf_porcentaje', 15)
            retencion = subtotal * (irpf_porcentaje / 100)
            total = subtotal - retencion
            
            pdf.cell(200, 10, txt=f"Subtotal: {subtotal:,.2f} €", ln=1)
            pdf.cell(200, 10, txt=f"IRPF ({irpf_porcentaje}%): -{retencion:,.2f} €", ln=1)
            pdf.set_font("Arial", "B", 12)
            pdf.cell(200, 10, txt=f"TOTAL: {total:,.2f} €", ln=1)
            
            pdf.set_font("Arial", "I", 10)
            pdf.cell(200, 10, txt="IVA: Exento", ln=1)
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
            pdf.output(temp_file.name)
            
            return temp_file.name
        except Exception as e2:
            # Último recurso: archivo de texto
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.txt')
            with open(temp_file.name, 'w', encoding='utf-8') as f:
                f.write(f"AUTOFACTURA\n")
                f.write(f"N° Factura: {factura_data.get('numero_factura', '')}\n")
                f.write(f"Médico: {medico.nombre}\n")
                f.write(f"Subtotal: {subtotal:,.2f} €\n")
                f.write(f"IRPF ({irpf_porcentaje}%): -{retencion:,.2f} €\n")
                f.write(f"TOTAL: {total:,.2f} €\n")
            return temp_file.name

# ===== MODIFICACIÓN DEL CÓDIGO EXISTENTE =====

# Tabs
tab1, tab2, tab3 = st.tabs([
    "➕ Generar AutoFactura",
    "📋 Historial", 
    "💰 Gestión de Pagos"
])

# ===== TAB 1: GENERAR AUTOFACTURA =====
with tab1:
    st.header("➕ Generar Nueva AutoFactura")
    
    # Inicializar variables de estado para el PDF
    if 'pdf_generated' not in st.session_state:
        st.session_state.pdf_generated = False
    if 'pdf_bytes' not in st.session_state:
        st.session_state.pdf_bytes = None
    if 'pdf_filename' not in st.session_state:
        st.session_state.pdf_filename = None
    if 'factura_info' not in st.session_state:
        st.session_state.factura_info = None
    
    medicos = DatabaseService.obtener_medicos(activos_only=True)
    
    if not medicos:
        st.warning("No hay medicos activos para facturar")
    else:
        # FORMULARIO para ingresar datos
        with st.form("form_nueva_factura"):
            col1, col2 = st.columns(2)
            
            with col1:
                # Seleccionar médico
                medicos_opciones = [f"{m.nombre} ({m.tipo_contrato})" for m in medicos]
                medico_nombre = st.selectbox("Seleccionar Medico*", medicos_opciones)
                
                # Encontrar el médico seleccionado
                medico = None
                for m in medicos:
                    if f"{m.nombre} ({m.tipo_contrato})" == medico_nombre:
                        medico = m
                        break
                
                if medico:
                    # Mostrar info del médico
                    with st.expander("👤 Informacion del Medico"):
                        st.write(f"**Nombre:** {medico.nombre}")
                        st.write(f"**DNI:** {medico.dni}")
                        st.write(f"**Tipo:** {medico.tipo_contrato}")
                        st.write(f"**Cuenta Bancaria:** {medico.cuenta_bancaria}")
                        if hasattr(medico, 'direccion'):
                            st.write(f"**Direccion:** {medico.direccion}")
                        if hasattr(medico, 'telefono'):
                            st.write(f"**Telefono:** {medico.telefono}")
                        if hasattr(medico, 'email'):
                            st.write(f"**Email:** {medico.email}")
                
                # Fechas
                hoy = date.today()
                fecha_emision = st.date_input("Fecha de Emision*", value=hoy)
                
                # Calcular periodo del mes anterior
                if hoy.month > 1:
                    primer_dia_mes_anterior = date(hoy.year, hoy.month - 1, 1)
                else:
                    primer_dia_mes_anterior = date(hoy.year - 1, 12, 1)
                
                ultimo_dia_mes_anterior = date(hoy.year, hoy.month, 1) - timedelta(days=1)
                
                fecha_inicio = st.date_input("Fecha Inicio Servicio*", value=primer_dia_mes_anterior)
                fecha_fin = st.date_input("Fecha Fin Servicio*", value=ultimo_dia_mes_anterior)
            
            with col2:
                # DATOS DE LA EMPRESA QUE PAGA
                st.subheader("🏢 Datos de la Empresa")
                empresa_nombre = st.text_input("Nombre de la Empresa*")
                empresa_nif = st.text_input("NIF de la Empresa*")
                empresa_direccion = st.text_input("Direccion de la Empresa*")
                empresa_telefono = st.text_input("Telefono de la Empresa")
                empresa_email = st.text_input("Email de la Empresa")
                
                # Datos de la factura
                subtotal = st.number_input(
                    "Subtotal (EUR)*", 
                    min_value=0.0, 
                    step=100.0,
                    value=0.0,
                    format="%.2f"
                )
                
                # IRPF según tipo de médico
                if medico and medico.tipo_contrato == "Autonomo":
                    irpf_default = 15.0
                    irpf_info = "IRPF para autonomos en Barcelona/Cataluna: 15%"
                else:
                    irpf_default = 0.0
                    irpf_info = "Empleados no aplican IRPF en facturacion"
                
                irpf_porcentaje = st.number_input(
                    f"IRPF %*",
                    min_value=0.0,
                    max_value=100.0,
                    value=irpf_default,
                    step=0.5,
                    format="%.1f"
                )
                st.caption(irpf_info)
                
                descripcion = st.text_area(
                    "Descripcion del Servicio*",
                    value=f"Servicios medicos prestados por {medico.nombre if medico else ''}",
                    height=100
                )
                
                # Cálculo en tiempo real
                if subtotal > 0:
                    retencion = subtotal * (irpf_porcentaje / 100)
                    total = subtotal - retencion
                    
                    st.markdown("### 🧮 Calculo Automatico")
                    col_calc1, col_calc2, col_calc3 = st.columns(3)
                    with col_calc1:
                        st.metric("Subtotal", f"{subtotal:,.2f}")
                    with col_calc2:
                        st.metric(f"IRPF ({irpf_porcentaje}%)", f"-{retencion:,.2f}")
                    with col_calc3:
                        st.metric("Total a Pagar", f"{total:,.2f}")
            
            submitted = st.form_submit_button("✅ Generar AutoFactura", type="primary")
            
            if submitted:
                if not medico or subtotal <= 0 or not empresa_nombre or not empresa_nif or not empresa_direccion:
                    st.error("❌ Complete todos los campos obligatorios (*)")
                else:
                    # Calcular valores
                    retencion = subtotal * (irpf_porcentaje / 100)
                    total = subtotal - retencion
                    
                    # Preparar datos para la factura
                    factura_data = {
                        "medico_id": medico.id,
                        "medico_nombre": medico.nombre,
                        "fecha_emision": datetime.combine(fecha_emision, datetime.min.time()),
                        "fecha_servicio_inicio": datetime.combine(fecha_inicio, datetime.min.time()),
                        "fecha_servicio_fin": datetime.combine(fecha_fin, datetime.min.time()),
                        "descripcion": descripcion,
                        "subtotal": float(subtotal),
                        "irpf_porcentaje": float(irpf_porcentaje),
                        "retencion": float(retencion),
                        "total": float(total)
                    }
                    
                    # Preparar datos de la empresa
                    empresa_data = {
                        "nombre": empresa_nombre,
                        "nif": empresa_nif,
                        "direccion": empresa_direccion,
                        "telefono": empresa_telefono,
                        "email": empresa_email,
                        "cuenta_bancaria": medico.cuenta_bancaria
                    }
                    
                    # Generar número de factura
                    numero_factura = DatabaseService.generar_numero_factura()
                    factura_data["numero_factura"] = numero_factura
                    
                    # Crear factura en la base de datos
                    factura_id = DatabaseService.crear_factura(factura_data)
                    
                    if factura_id:
                        st.session_state.pdf_generated = True
                        st.session_state.factura_info = {
                            'numero_factura': numero_factura,
                            'medico': medico,
                            'empresa_data': empresa_data,
                            'factura_data': factura_data,
                            'factura_id': factura_id
                        }
                        
                        # Generar PDF y guardar en session_state
                        with st.spinner("Generando PDF..."):
                            try:
                                pdf_path = generar_auto_factura_pdf(medico, empresa_data, factura_data)
                                
                                # Leer PDF
                                with open(pdf_path, "rb") as pdf_file:
                                    st.session_state.pdf_bytes = pdf_file.read()
                                
                                st.session_state.pdf_filename = f"AutoFactura_{numero_factura}_{medico.nombre.replace(' ', '_')}.pdf"
                                
                            except Exception as e:
                                st.error(f"❌ Error generando PDF: {str(e)}")
                                # Crear PDF de emergencia
                                pdf = FPDF()
                                pdf.add_page()
                                pdf.set_font("Arial", size=12)
                                pdf.cell(200, 10, txt=f"AutoFactura {numero_factura}", ln=1, align="C")
                                pdf.cell(200, 10, txt=f"Medico: {medico.nombre}", ln=1)
                                pdf.cell(200, 10, txt=f"Total: EUR{total:,.2f}", ln=1)
                                
                                temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
                                pdf.output(temp_pdf.name)
                                
                                with open(temp_pdf.name, "rb") as pdf_file:
                                    st.session_state.pdf_bytes = pdf_file.read()
                                
                                st.session_state.pdf_filename = f"AutoFactura_{numero_factura}_simple.pdf"
                        
                        # Forzar rerun para mostrar el botón de descarga fuera del form
                        st.rerun()
    
    # ===== MOSTRAR RESULTADOS FUERA DEL FORMULARIO =====
    if st.session_state.pdf_generated and st.session_state.pdf_bytes:
        info = st.session_state.factura_info
        
        st.success(f"✅ AutoFactura {info['numero_factura']} generada exitosamente!")
        
        # Botón de descarga FUERA del formulario
        st.download_button(
            label="📥 Descargar AutoFactura PDF",
            data=st.session_state.pdf_bytes,
            file_name=st.session_state.pdf_filename,
            mime="application/pdf",
            key="download_pdf_button"
        )
        
        # Mostrar resumen
        st.markdown("---")
        st.subheader("📄 Resumen de la AutoFactura")
        
        col_res1, col_res2 = st.columns(2)
        
        with col_res1:
            st.write(f"**N° Factura:** {info['numero_factura']}")
            st.write(f"**Medico:** {info['medico'].nombre}")
            st.write(f"**Fecha Emision:** {info['factura_data']['fecha_emision'].strftime('%d/%m/%Y')}")
            st.write(f"**Periodo Servicio:** {info['factura_data']['fecha_servicio_inicio'].strftime('%d/%m/%Y')} - {info['factura_data']['fecha_servicio_fin'].strftime('%d/%m/%Y')}")
            st.write(f"**Empresa:** {info['empresa_data']['nombre']}")
            st.write(f"**NIF Empresa:** {info['empresa_data']['nif']}")
        
        with col_res2:
            subtotal = info['factura_data']['subtotal']
            irpf = info['factura_data']['irpf_porcentaje']
            retencion = info['factura_data']['retencion']
            total = info['factura_data']['total']
            
            st.write(f"**Subtotal:** {subtotal:,.2f}")
            st.write(f"**IRPF ({irpf}%):** -{retencion:,.2f}")
            st.write(f"**Total a Pagar:** {total:,.2f}")
            st.write(f"**Cuenta Bancaria:** {info['medico'].cuenta_bancaria}")
            st.write(f"**IVA:** Exento")
        
        # Botón para generar otra factura
        if st.button("🔄 Generar Otra AutoFactura"):
            st.session_state.pdf_generated = False
            st.session_state.pdf_bytes = None
            st.session_state.pdf_filename = None
            st.session_state.factura_info = None
            st.rerun()

# ===== TAB 2: HISTORIAL =====
with tab2:
    st.header("📋 Historial de AutoFacturas")
    
    # Filtros
    with st.expander("🔍 Filtros", expanded=True):
        col_filt1, col_filt2 = st.columns(2)
        
        with col_filt1:
            estado_pago = st.selectbox("Estado de Pago", ["Todas", "Pagadas", "Pendientes"])
        
        with col_filt2:
            # Filtrar por médico
            medicos_nombres = list(set([m.nombre for m in medicos])) if medicos else []
            filtro_medico = st.selectbox("Filtrar por Medico", ["Todos"] + medicos_nombres)
    
    # Obtener facturas
    facturas = DatabaseService.obtener_todas_facturas()
    
    # Aplicar filtros
    if estado_pago == "Pagadas":
        facturas = [f for f in facturas if f.pagada]
    elif estado_pago == "Pendientes":
        facturas = [f for f in facturas if not f.pagada]
    
    if filtro_medico != "Todos":
        facturas = [f for f in facturas if f.medico_nombre == filtro_medico]
    
    if facturas:
        # Preparar datos para tabla
        datos = []
        for factura in facturas:
            datos.append({
                "N° Factura": factura.numero_factura or factura.id[:8],
                "Medico": factura.medico_nombre,
                "Emision": factura.fecha_emision.strftime("%d/%m/%Y"),
                "Periodo": f"{factura.fecha_servicio_inicio.strftime('%d/%m')} - {factura.fecha_servicio_fin.strftime('%d/%m/%Y')}",
                "Subtotal": f"{factura.subtotal:,.2f}",
                "IRPF": f"{factura.irpf_monto:,.2f}",
                "Total": f"{factura.total:,.2f}",
                "Estado": "✅ Pagada" if factura.pagada else "⏳ Pendiente",
                "Fecha Pago": factura.fecha_pago.strftime("%d/%m/%Y") if factura.fecha_pago else ""
            })
        
        df = pd.DataFrame(datos)
        
        # Mostrar tabla
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        
        # Estadísticas
        st.markdown("---")
        col_stats1, col_stats2, col_stats3 = st.columns(3)
        
        with col_stats1:
            total_subtotal = sum(f.subtotal for f in facturas)
            st.metric("Total Subtotal", f"{total_subtotal:,.2f}")
        
        with col_stats2:
            total_irpf = sum(f.irpf_monto for f in facturas)
            st.metric("Total IRPF", f"{total_irpf:,.2f}")
        
        with col_stats3:
            total_neto = sum(f.total for f in facturas)
            st.metric("Total Neto", f"{total_neto:,.2f}")
    
    else:
        st.info("📭 No hay autofacturas registradas")

# ===== TAB 3: GESTIÓN DE PAGOS =====
with tab3:
    st.header("💰 Gestion de Pagos")
    
    # Facturas pendientes
    facturas_pendientes = DatabaseService.obtener_todas_facturas()
    facturas_pendientes = [f for f in facturas_pendientes if not f.pagada]
    
    if facturas_pendientes:
        st.subheader("⏳ AutoFacturas Pendientes de Pago")
        
        # Agrupar por médico
        medicos_pendientes = {}
        for factura in facturas_pendientes:
            if factura.medico_nombre not in medicos_pendientes:
                medicos_pendientes[factura.medico_nombre] = []
            medicos_pendientes[factura.medico_nombre].append(factura)
        
        for medico_nombre, facturas_medico in medicos_pendientes.items():
            with st.expander(f"👤 {medico_nombre} - {len(facturas_medico)} autofacturas pendientes"):
                total_pendiente = sum(f.total for f in facturas_medico)
                st.write(f"**Total pendiente:** EUR{total_pendiente:,.2f}")
                
                for factura in facturas_medico:
                    col_fact1, col_fact2, col_fact3 = st.columns([3, 2, 1])
                    
                    with col_fact1:
                        st.write(f"AutoFactura {factura.numero_factura or factura.id[:8]}")
                        st.caption(f"Periodo: {factura.fecha_servicio_inicio.strftime('%d/%m')} - {factura.fecha_servicio_fin.strftime('%d/%m/%Y')}")
                    
                    with col_fact2:
                        st.write(f"Total: EUR{factura.total:,.2f}")
                    
                    with col_fact3:
                        if st.button(f"✅ Pagar", key=f"pay_{factura.id}"):
                            DatabaseService.marcar_factura_como_pagada(factura.id)
                            st.success(f"AutoFactura marcada como pagada")
                            st.rerun()
    else:
        st.success("🎉 ¡No hay autofacturas pendientes de pago!")

# Botón para volver
st.markdown("---")
if st.button("🏠 Volver al Inicio"):
    st.switch_page("pages/00_Inicio.py")
