# utils/database_service.py - VERSIÓN COMPLETA ACTUALIZADA
import streamlit as st
from datetime import datetime
import uuid
import sys
import os

# ===== CONFIGURACIÓN DE IMPORTS SEGURA =====

def safe_import():
    """Importar módulos de forma segura"""
    try:
        # Primero intentar imports absolutos
        from utils.firebase_config import get_db
        from utils.models import Medico, Factura
        return get_db, Medico, Factura, "absolute"
    except ImportError as e1:
        try:
            # Intentar con ruta completa
            current_dir = os.path.dirname(os.path.abspath(__file__))
            sys.path.insert(0, current_dir)
            
            # Intentar importar localmente
            from firebase_config import get_db
            from models import Medico, Factura
            return get_db, Medico, Factura, "local"
        except ImportError as e2:
            try:
                # Último intento: importar directamente
                import importlib.util
                
                # Importar firebase_config
                firebase_path = os.path.join(current_dir, 'firebase_config.py')
                spec_firebase = importlib.util.spec_from_file_location("firebase_config", firebase_path)
                firebase_module = importlib.util.module_from_spec(spec_firebase)
                spec_firebase.loader.exec_module(firebase_module)
                
                # Importar models
                models_path = os.path.join(current_dir, 'models.py')
                spec_models = importlib.util.spec_from_file_location("models", models_path)
                models_module = importlib.util.module_from_spec(spec_models)
                spec_models.loader.exec_module(models_module)
                
                return firebase_module.get_db, models_module.Medico, models_module.Factura, "direct"
            except Exception as e3:
                st.error(f"Error crítico en imports: {e1} | {e2} | {e3}")
                return None, None, None, "failed"

# ===== CLASE PRINCIPAL =====

class DatabaseService:
    
    @staticmethod
    def _get_db_and_models():
        """Obtener la conexión a DB y modelos"""
        return safe_import()
    
    # ===== MÉTODOS PARA MÉDICOS/PROFESIONALES =====
    
    @staticmethod
    def agregar_medico(medico_data):
        """Agrega un nuevo médico/profesional a Firebase"""
        try:
            get_db, Medico, _, import_type = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                st.error("❌ No se pudieron cargar los módulos necesarios")
                return None
            
            db = get_db()
            if not db:
                st.error("❌ No hay conexión a la base de datos")
                return None
            
            medico_id = str(uuid.uuid4())
            
            # Crear objeto Médico con todos los campos actualizados
            medico = Medico(
                id=medico_id,
                fecha_creacion=datetime.now(),
                fecha_modificacion=datetime.now(),
                nombre=medico_data.get("nombre", ""),
                proyecto=medico_data.get("proyecto", ""),
                especialidad=medico_data.get("especialidad", ""),
                tipo_profesional=medico_data.get("tipo_profesional", "Médico Traumatólogo"),
                dni=medico_data.get("dni", ""),
                direccion=medico_data.get("direccion", ""),
                cuenta_bancaria=medico_data.get("cuenta_bancaria", ""),
                telefono=medico_data.get("telefono", ""),
                email=medico_data.get("email", ""),
                tipo_contrato=medico_data.get("tipo_contrato", "Autónomo"),
                numero_carnet_colegiado=medico_data.get("numero_carnet_colegiado", ""),
                contrato_firmado=medico_data.get("contrato_firmado", False),
                anexo_autofactura=medico_data.get("anexo_autofactura", False),
                anexo_correccion_tarifas=medico_data.get("anexo_correccion_tarifas", False),
                entrego_cv=medico_data.get("entrego_cv", False),
                entrego_dni=medico_data.get("entrego_dni", False),
                entrego_certificado_bancario=medico_data.get("entrego_certificado_bancario", False),
                entrego_carnet_colegiado=medico_data.get("entrego_carnet_colegiado", False),
                entrego_certificado_rc=medico_data.get("entrego_certificado_rc", False),
                entrego_alta_autonomo=medico_data.get("entrego_alta_autonomo", False),
                entrego_titulo_homolog=medico_data.get("entrego_titulo_homolog", False),
                entrego_titulo_especialidad=medico_data.get("entrego_titulo_especialidad", False),
                entrego_ausencia_delitos_sex=medico_data.get("entrego_ausencia_delitos_sex", False),
                activo=medico_data.get("activo", True)
            )
            
            # Guardar en Firebase
            db.collection('medicos').document(medico_id).set(medico.to_dict())
            
            tipo_texto = "médico" if medico.tipo_profesional == "Médico Traumatólogo" else "profesional"
            st.success(f"✅ {tipo_texto.capitalize()} '{medico.nombre}' agregado correctamente")
            return medico_id
            
        except Exception as e:
            st.error(f"❌ Error al agregar médico/profesional: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
            return None
    
    @staticmethod
    def obtener_medicos(activos_only=True, tipo_profesional=None):
        """Obtiene todos los médicos/profesionales de Firebase"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return []
            
            db = get_db()
            if not db:
                return []
            
            # Construir consulta base
            query = db.collection('medicos')
            
            # Aplicar filtro de activo
            if activos_only:
                query = query.where('activo', '==', True)
            
            # Aplicar filtro de tipo de profesional si se especifica
            if tipo_profesional:
                query = query.where('tipo_profesional', '==', tipo_profesional)
            
            # Ejecutar consulta
            medicos = []
            for doc in query.stream():
                data = doc.to_dict()
                medicos.append(Medico.from_dict(data))
            
            # Ordenar por nombre
            medicos.sort(key=lambda x: x.nombre.lower())
            
            return medicos
            
        except Exception as e:
            st.error(f"Error al obtener médicos: {e}")
            return []
    
    @staticmethod
    def obtener_medico_por_id(medico_id):
        """Obtiene un médico específico por su ID"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return None
            
            db = get_db()
            if not db:
                return None
            
            doc_ref = db.collection('medicos').document(medico_id)
            doc = doc_ref.get()
            
            if doc.exists:
                data = doc.to_dict()
                return Medico.from_dict(data)
            else:
                return None
                
        except Exception as e:
            st.error(f"Error al obtener médico por ID: {e}")
            return None
    
    @staticmethod
    def obtener_medicos_por_especialidad(especialidad, activos_only=True):
        """Obtiene médicos/profesionales por especialidad/función"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return []
            
            db = get_db()
            if not db:
                return []
            
            # Construir consulta
            query = db.collection('medicos').where('especialidad', '==', especialidad)
            
            if activos_only:
                query = query.where('activo', '==', True)
            
            medicos = []
            for doc in query.stream():
                data = doc.to_dict()
                medicos.append(Medico.from_dict(data))
            
            return medicos
            
        except Exception as e:
            st.error(f"Error al obtener médicos por especialidad: {e}")
            return []
    
    @staticmethod
    def actualizar_medico(medico_id, update_data):
        """Actualiza un médico/profesional existente en Firebase"""
        try:
            get_db, _, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db:
                st.error("❌ No se pudo cargar el módulo de base de datos")
                return False
            
            db = get_db()
            if not db:
                st.error("❌ No hay conexión a la base de datos")
                return False
            
            # Verificar que el médico existe
            medico_ref = db.collection('medicos').document(medico_id)
            medico_doc = medico_ref.get()
            
            if not medico_doc.exists:
                st.error(f"❌ Médico con ID {medico_id} no encontrado")
                return False
            
            # Añadir fecha de modificación si no está presente
            if 'fecha_modificacion' not in update_data:
                update_data['fecha_modificacion'] = datetime.now().isoformat()
            
            # Si 'fecha_modificacion' es un objeto datetime, convertirlo a string
            if hasattr(update_data.get('fecha_modificacion'), 'isoformat'):
                update_data['fecha_modificacion'] = update_data['fecha_modificacion'].isoformat()
            
            # Actualizar en Firebase
            medico_ref.update(update_data)
            
            # Obtener nombre para mensaje
            medico_data = medico_doc.to_dict()
            nombre = medico_data.get('nombre', 'Desconocido')
            tipo_profesional = medico_data.get('tipo_profesional', 'Médico Traumatólogo')
            tipo_texto = "médico" if tipo_profesional == "Médico Traumatólogo" else "profesional"
            
            st.success(f"✅ {tipo_texto.capitalize()} '{nombre}' actualizado correctamente")
            return True
            
        except Exception as e:
            st.error(f"❌ Error al actualizar médico/profesional: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
            return False
    
    @staticmethod
    def desactivar_medico(medico_id):
        """Desactiva un médico/profesional (cambia activo a False)"""
        try:
            get_db, _, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db:
                st.error("❌ No se pudo cargar el módulo de base de datos")
                return False
            
            db = get_db()
            if not db:
                st.error("❌ No hay conexión a la base de datos")
                return False
            
            # Verificar que el médico existe
            medico_ref = db.collection('medicos').document(medico_id)
            medico_doc = medico_ref.get()
            
            if not medico_doc.exists:
                st.error(f"❌ Médico con ID {medico_id} no encontrado")
                return False
            
            # Obtener datos para mensaje
            medico_data = medico_doc.to_dict()
            nombre = medico_data.get('nombre', 'Desconocido')
            tipo_profesional = medico_data.get('tipo_profesional', 'Médico Traumatólogo')
            tipo_texto = "médico" if tipo_profesional == "Médico Traumatólogo" else "profesional"
            
            # Actualizar solo el campo activo
            medico_ref.update({
                'activo': False,
                'fecha_modificacion': datetime.now().isoformat()
            })
            
            st.success(f"✅ {tipo_texto.capitalize()} '{nombre}' desactivado correctamente")
            return True
            
        except Exception as e:
            st.error(f"❌ Error al desactivar médico/profesional: {str(e)}")
            return False
    
    @staticmethod
    def eliminar_medico(medico_id):
        """Elimina permanentemente un médico/profesional de Firebase"""
        try:
            get_db, _, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db:
                st.error("❌ No se pudo cargar el módulo de base de datos")
                return False
            
            db = get_db()
            if not db:
                st.error("❌ No hay conexión a la base de datos")
                return False
            
            # Verificar que el médico existe
            medico_ref = db.collection('medicos').document(medico_id)
            medico_doc = medico_ref.get()
            
            if not medico_doc.exists:
                st.error(f"❌ Médico con ID {medico_id} no encontrado")
                return False
            
            # Obtener datos para mensaje
            medico_data = medico_doc.to_dict()
            nombre = medico_data.get('nombre', 'Desconocido')
            tipo_profesional = medico_data.get('tipo_profesional', 'Médico Traumatólogo')
            tipo_texto = "médico" if tipo_profesional == "Médico Traumatólogo" else "profesional"
            
            # Eliminar permanentemente
            medico_ref.delete()
            
            st.success(f"✅ {tipo_texto.capitalize()} '{nombre}' eliminado permanentemente")
            return True
            
        except Exception as e:
            st.error(f"❌ Error al eliminar médico/profesional: {str(e)}")
            return False
    
    @staticmethod
    def obtener_medicos_por_proyecto(proyecto, activos_only=True):
        """Obtiene médicos/profesionales filtrados por proyecto"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return []
            
            db = get_db()
            if not db:
                return []
            
            query = db.collection('medicos').where('proyecto', '==', proyecto)
            
            if activos_only:
                query = query.where('activo', '==', True)
            
            medicos = []
            for doc in query.stream():
                data = doc.to_dict()
                medicos.append(Medico.from_dict(data))
            
            return medicos
            
        except Exception as e:
            st.error(f"Error al obtener médicos por proyecto: {e}")
            return []
    
    @staticmethod
    def obtener_estadisticas_medicos():
        """Obtiene estadísticas específicas de médicos/profesionales"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return {}
            
            db = get_db()
            if not db:
                return {}
            
            # Obtener todos los médicos activos
            medicos = DatabaseService.obtener_medicos(activos_only=True)
            
            if not medicos:
                return {}
            
            # Calcular estadísticas
            estadisticas = {
                'total': len(medicos),
                'medicos_traumatologos': 0,
                'personal_no_medico': 0,
                'autonomos': 0,
                'empleados': 0,
                'por_especialidad': {},
                'por_proyecto': {}
            }
            
            for medico in medicos:
                # Contar por tipo de profesional
                if medico.tipo_profesional == "Médico Traumatólogo":
                    estadisticas['medicos_traumatologos'] += 1
                else:
                    estadisticas['personal_no_medico'] += 1
                
                # Contar por tipo de contrato
                if medico.tipo_contrato == "Autónomo":
                    estadisticas['autonomos'] += 1
                else:
                    estadisticas['empleados'] += 1
                
                # Contar por especialidad/función
                especialidad = medico.especialidad
                estadisticas['por_especialidad'][especialidad] = estadisticas['por_especialidad'].get(especialidad, 0) + 1
                
                # Contar por proyecto
                proyecto = medico.proyecto
                estadisticas['por_proyecto'][proyecto] = estadisticas['por_proyecto'].get(proyecto, 0) + 1
            
            return estadisticas
            
        except Exception as e:
            st.error(f"Error al obtener estadísticas de médicos: {e}")
            return {}
    
    # ===== MÉTODOS PARA FACTURAS =====
    
    @staticmethod
    def crear_factura(factura_data):
        """Crea una nueva factura"""
        try:
            get_db, _, Factura, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Factura:
                return None
            
            db = get_db()
            if not db:
                return None
            
            factura_id = str(uuid.uuid4())
            factura = Factura(
                id=factura_id,
                medico_id=factura_data.get("medico_id", ""),
                medico_nombre=factura_data.get("medico_nombre", ""),
                fecha_emision=factura_data.get("fecha_emision", datetime.now()),
                fecha_servicio_inicio=factura_data.get("fecha_servicio_inicio", datetime.now()),
                fecha_servicio_fin=factura_data.get("fecha_servicio_fin", datetime.now()),
                descripcion=factura_data.get("descripcion", ""),
                subtotal=factura_data.get("subtotal", 0.0),
                irpf_porcentaje=factura_data.get("irpf_porcentaje", 15.0),
                numero_factura=DatabaseService.generar_numero_factura()
            )
            
            factura.calcular_totales()
            db.collection('facturas').document(factura_id).set(factura.to_dict())
            st.success("✅ Factura creada correctamente")
            return factura_id
            
        except Exception as e:
            st.error(f"Error al crear factura: {e}")
            return None
    
    @staticmethod
    def obtener_todas_facturas():
        """Obtiene todas las facturas"""
        try:
            get_db, _, Factura, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Factura:
                return []
            
            db = get_db()
            if not db:
                return []
            
            facturas = []
            for doc in db.collection('facturas').stream():
                data = doc.to_dict()
                facturas.append(Factura.from_dict(data))
            
            return facturas
            
        except Exception as e:
            st.error(f"Error al obtener facturas: {e}")
            return []
    
    @staticmethod
    def obtener_facturas_por_medico(medico_id):
        """Obtiene facturas filtradas por médico"""
        try:
            get_db, _, Factura, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Factura:
                return []
            
            db = get_db()
            if not db:
                return []
            
            facturas_ref = db.collection('facturas').where('medico_id', '==', medico_id)
            facturas = []
            
            for doc in facturas_ref.stream():
                data = doc.to_dict()
                facturas.append(Factura.from_dict(data))
            
            return facturas
            
        except Exception as e:
            st.error(f"Error al obtener facturas por médico: {e}")
            return []
    
    @staticmethod
    def obtener_facturas_pendientes():
        """Obtiene facturas pendientes de pago"""
        try:
            get_db, _, Factura, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Factura:
                return []
            
            db = get_db()
            if not db:
                return []
            
            facturas_ref = db.collection('facturas').where('pagada', '==', False)
            facturas = []
            
            for doc in facturas_ref.stream():
                data = doc.to_dict()
                facturas.append(Factura.from_dict(data))
            
            return facturas
            
        except Exception as e:
            st.error(f"Error al obtener facturas pendientes: {e}")
            return []
    
    @staticmethod
    def marcar_factura_como_pagada(factura_id):
        """Marca una factura como pagada"""
        try:
            get_db, _, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db:
                return False
            
            db = get_db()
            if not db:
                return False
            
            # Verificar que la factura existe
            factura_ref = db.collection('facturas').document(factura_id)
            factura_doc = factura_ref.get()
            
            if not factura_doc.exists:
                st.error(f"❌ Factura con ID {factura_id} no encontrada")
                return False
            
            # Actualizar campos
            factura_ref.update({
                'pagada': True,
                'fecha_pago': datetime.now().isoformat()
            })
            st.success("✅ Factura marcada como pagada")
            return True
            
        except Exception as e:
            st.error(f"Error al marcar factura como pagada: {e}")
            return False
    
    @staticmethod
    def eliminar_factura(factura_id):
        """Elimina permanentemente una factura"""
        try:
            get_db, _, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db:
                return False
            
            db = get_db()
            if not db:
                return False
            
            # Verificar que la factura existe
            factura_ref = db.collection('facturas').document(factura_id)
            factura_doc = factura_ref.get()
            
            if not factura_doc.exists:
                st.error(f"❌ Factura con ID {factura_id} no encontrada")
                return False
            
            # Eliminar permanentemente
            factura_ref.delete()
            st.success("✅ Factura eliminada permanentemente")
            return True
            
        except Exception as e:
            st.error(f"Error al eliminar factura: {e}")
            return False
    
    # ===== MÉTODOS DE CONTADORES Y NÚMEROS =====
    
    @staticmethod
    def generar_numero_factura():
        """Genera un número de factura secuencial"""
        try:
            get_db, _, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db:
                return f"FAC-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
            
            db = get_db()
            if not db:
                return f"FAC-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
            
            # Obtener el último número de factura
            counter_ref = db.collection('contadores').document('facturas')
            counter_doc = counter_ref.get()
            
            if counter_doc.exists:
                counter_data = counter_doc.to_dict()
                ultimo_numero = counter_data.get('ultimo_numero', 0)
            else:
                ultimo_numero = 0
            
            # Incrementar
            nuevo_numero = ultimo_numero + 1
            
            # Actualizar contador
            counter_ref.set({'ultimo_numero': nuevo_numero})
            
            # Formatear número
            return f"FAC-{datetime.now().strftime('%Y%m')}-{nuevo_numero:04d}"
            
        except Exception as e:
            st.error(f"Error al generar número de factura: {e}")
            # Fallback
            return f"FAC-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    
    @staticmethod
    def obtener_estadisticas():
        """Obtiene estadísticas generales del sistema"""
        try:
            get_db, _, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db:
                return {}
            
            db = get_db()
            if not db:
                return {}
            
            estadisticas = {}
            
            # Contar médicos activos
            medicos_activos = db.collection('medicos').where('activo', '==', True).count().get()
            estadisticas['medicos_activos'] = medicos_activos[0][0].value if medicos_activos else 0
            
            # Contar médicos totales
            medicos_totales = db.collection('medicos').count().get()
            estadisticas['medicos_totales'] = medicos_totales[0][0].value if medicos_totales else 0
            
            # Contar facturas pendientes
            facturas_pendientes = db.collection('facturas').where('pagada', '==', False).count().get()
            estadisticas['facturas_pendientes'] = facturas_pendientes[0][0].value if facturas_pendientes else 0
            
            # Contar facturas totales
            facturas_totales = db.collection('facturas').count().get()
            estadisticas['facturas_totales'] = facturas_totales[0][0].value if facturas_totales else 0
            
            return estadisticas
            
        except Exception as e:
            st.error(f"Error al obtener estadísticas: {e}")
            return {}
    
    # ===== MÉTODOS ADICIONALES PARA ESPECIALIDADES =====
    
    @staticmethod
    def obtener_todas_especialidades():
        """Obtiene lista de todas las especialidades/funciones únicas"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return []
            
            db = get_db()
            if not db:
                return []
            
            # Obtener todos los médicos activos
            medicos = DatabaseService.obtener_medicos(activos_only=True)
            
            # Extraer especialidades únicas
            especialidades = set()
            for medico in medicos:
                if medico.especialidad:
                    especialidades.add(medico.especialidad)
            
            return sorted(list(especialidades))
            
        except Exception as e:
            st.error(f"Error al obtener especialidades: {e}")
            return []
    
    @staticmethod
    def obtener_medicos_por_tipo_profesional(tipo_profesional, activos_only=True):
        """Obtiene médicos/profesionales por tipo de profesional"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return []
            
            db = get_db()
            if not db:
                return []
            
            query = db.collection('medicos').where('tipo_profesional', '==', tipo_profesional)
            
            if activos_only:
                query = query.where('activo', '==', True)
            
            medicos = []
            for doc in query.stream():
                data = doc.to_dict()
                medicos.append(Medico.from_dict(data))
            
            return medicos
            
        except Exception as e:
            st.error(f"Error al obtener médicos por tipo profesional: {e}")
            return []
    
    @staticmethod
    def obtener_conteo_por_especialidad():
        """Obtiene conteo de médicos/profesionales por especialidad"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return {}
            
            # Obtener estadísticas
            estadisticas = DatabaseService.obtener_estadisticas_medicos()
            
            return estadisticas.get('por_especialidad', {})
            
        except Exception as e:
            st.error(f"Error al obtener conteo por especialidad: {e}")
            return {}
    
    @staticmethod
    def buscar_medicos_por_nombre(nombre, activos_only=True):
        """Busca médicos/profesionales por nombre (búsqueda parcial)"""
        try:
            get_db, Medico, _, _ = DatabaseService._get_db_and_models()
            
            if not get_db or not Medico:
                return []
            
            # Obtener todos los médicos
            todos_medicos = DatabaseService.obtener_medicos(activos_only=activos_only)
            
            # Filtrar por nombre (búsqueda insensible a mayúsculas/minúsculas)
            nombre_busqueda = nombre.lower()
            resultados = [
                medico for medico in todos_medicos 
                if nombre_busqueda in medico.nombre.lower()
            ]
            
            return resultados
            
        except Exception as e:
            st.error(f"Error al buscar médicos por nombre: {e}")
            return []
