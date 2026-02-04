import firebase_admin
from firebase_admin import credentials, firestore
import streamlit as st

def initialize_firebase():
    """Inicializa Firebase usando Streamlit Secrets"""
    try:
        # Verificar si ya está inicializado
        firebase_admin.get_app()
        return firestore.client()
    except ValueError:
        try:
            # 🔐 OBTENER CREDENCIALES DE STREAMLIT SECRETS
            if 'FIREBASE' in st.secrets:
                # Formatear la clave privada correctamente
                private_key = st.secrets["FIREBASE"]["private_key"]
                # Reemplazar \\n por saltos de línea reales
                private_key = private_key.replace('\\n', '\n')
                
                # Crear diccionario de configuración
                firebase_config = {
                    "type": st.secrets["FIREBASE"]["type"],
                    "project_id": st.secrets["FIREBASE"]["project_id"],
                    "private_key_id": st.secrets["FIREBASE"]["private_key_id"],
                    "private_key": private_key,
                    "client_email": st.secrets["FIREBASE"]["client_email"],
                    "client_id": st.secrets["FIREBASE"]["client_id"],
                    "auth_uri": st.secrets["FIREBASE"]["auth_uri"],
                    "token_uri": st.secrets["FIREBASE"]["token_uri"],
                    "auth_provider_x509_cert_url": st.secrets["FIREBASE"]["auth_provider_x509_cert_url"],
                    "client_x509_cert_url": st.secrets["FIREBASE"]["client_x509_cert_url"]
                }
                
                # Inicializar Firebase
                cred = credentials.Certificate(firebase_config)
                firebase_admin.initialize_app(cred)
                
                # Probar conexión
                db = firestore.client()
                return db
                
            else:
                # Modo demo (sin Firebase)
                st.warning("⚠️ Configura Firebase en Streamlit Secrets")
                return None
                
        except Exception as e:
            st.error(f"❌ Error al conectar con Firebase: {str(e)}")
            return None

# Variable global para la conexión
_db = None

def get_db():
    """Obtener instancia de Firestore (Singleton)"""
    global _db
    if _db is None:
        _db = initialize_firebase()
    return _db

def check_connection():
    """Verifica la conexión a Firebase"""
    try:
        db = get_db()
        if db:
            return True
    except:
        return False
    return False
