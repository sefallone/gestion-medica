# 🏥 Sistema de Gestión de Médicos

Sistema integral para la gestión de médicos autónomos y empleados con facturación automática.

## 🚀 Características

- **👥 Gestión de Médicos**: Registro, edición y eliminación
- **🧾 Facturación**: Generación automática con cálculo de IRPF
- **📊 Reportes Gerenciales**: Estadísticas y análisis
- **☁️ Cloud**: Despliegue en Streamlit Cloud
- **🔥 Firebase**: Base de datos en tiempo real

## 🛠️ Configuración

### 1. Configurar Firebase
1. Crear proyecto en [Firebase Console](https://console.firebase.google.com)
2. Habilitar Firestore Database
3. Generar clave de servicio (Service Account)
4. Copiar credenciales a Streamlit Secrets

### 2. Configurar Streamlit Secrets
En Streamlit Cloud, agregar en Secrets:

```toml
[FIREBASE]
type = "service_account"
project_id = "tu-proyecto"
private_key_id = "tu-id"
private_key = "-----BEGIN PRIVATE KEY-----\n..."
client_email = "firebase-adminsdk@..."
client_id = "123..."
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "https://www.googleapis.com/robot/v1/metadata/x509/..."
