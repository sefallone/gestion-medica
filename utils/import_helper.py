# utils/import_helper.py
import sys
import os
import streamlit as st

def setup_imports():
    """Configurar todos los imports para Streamlit Cloud"""
    # Obtener la ruta del directorio actual
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    
    # Añadir rutas al sys.path
    if current_dir not in sys.path:
        sys.path.append(current_dir)
    if parent_dir not in sys.path:
        sys.path.append(parent_dir)
    
    # Debug (solo en desarrollo)
    # st.write(f"sys.path: {sys.path}")
    
    return current_dir, parent_dir

# Configurar imports automáticamente al importar este módulo
setup_imports()
