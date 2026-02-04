# utils/models.py - ARCHIVO COMPLETO
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List

@dataclass
class Medico:
    # Campos principales
    id: str = ""
    fecha_creacion: datetime = field(default_factory=datetime.now)
    fecha_modificacion: datetime = field(default_factory=datetime.now)
    
    # Datos personales
    nombre: str = ""
    dni: str = ""
    telefono: str = ""
    email: str = ""
    direccion: str = ""
    
    # Datos profesionales
    proyecto: str = ""
    especialidad: str = ""  # Unidad/Función
    tipo_profesional: str = "Médico Traumatólogo"  # Médico Traumatólogo o Personal No Médico
    tipo_contrato: str = "Autónomo"
    cuenta_bancaria: str = ""
    numero_carnet_colegiado: str = ""
    
    # Documentación - Contrato
    contrato_firmado: bool = False
    anexo_autofactura: bool = False
    anexo_correccion_tarifas: bool = False
    
    # Documentación personal
    entrego_cv: bool = False
    entrego_dni: bool = False
    entrego_certificado_bancario: bool = False
    entrego_carnet_colegiado: bool = False
    
    # Documentación legal
    entrego_certificado_rc: bool = False
    entrego_alta_autonomo: bool = False
    entrego_titulo_homolog: bool = False
    entrego_titulo_especialidad: bool = False
    entrego_ausencia_delitos_sex: bool = False
    
    # Estado
    activo: bool = True
    
    def __init__(self, **kwargs):
        # Identificación
        self.id = kwargs.get('id', str(kwargs.get('id', '')))
        self.fecha_creacion = self._parse_datetime(kwargs.get('fecha_creacion', datetime.now()))
        self.fecha_modificacion = self._parse_datetime(kwargs.get('fecha_modificacion', datetime.now()))
        
        # Datos personales
        self.nombre = kwargs.get('nombre', '')
        self.dni = kwargs.get('dni', '')
        self.telefono = kwargs.get('telefono', '')
        self.email = kwargs.get('email', '')
        self.direccion = kwargs.get('direccion', '')
        
        # Datos profesionales
        self.proyecto = kwargs.get('proyecto', '')
        self.especialidad = kwargs.get('especialidad', '')
        self.tipo_profesional = kwargs.get('tipo_profesional', 'Médico Traumatólogo')
        self.tipo_contrato = kwargs.get('tipo_contrato', 'Autónomo')
        self.cuenta_bancaria = kwargs.get('cuenta_bancaria', '')
        self.numero_carnet_colegiado = kwargs.get('numero_carnet_colegiado', '')
        
        # Documentación - Contrato
        self.contrato_firmado = kwargs.get('contrato_firmado', False)
        self.anexo_autofactura = kwargs.get('anexo_autofactura', False)
        self.anexo_correccion_tarifas = kwargs.get('anexo_correccion_tarifas', False)
        
        # Documentación personal
        self.entrego_cv = kwargs.get('entrego_cv', False)
        self.entrego_dni = kwargs.get('entrego_dni', False)
        self.entrego_certificado_bancario = kwargs.get('entrego_certificado_bancario', False)
        self.entrego_carnet_colegiado = kwargs.get('entrego_carnet_colegiado', False)
        
        # Documentación legal
        self.entrego_certificado_rc = kwargs.get('entrego_certificado_rc', False)
        self.entrego_alta_autonomo = kwargs.get('entrego_alta_autonomo', False)
        self.entrego_titulo_homolog = kwargs.get('entrego_titulo_homolog', False)
        self.entrego_titulo_especialidad = kwargs.get('entrego_titulo_especialidad', False)
        self.entrego_ausencia_delitos_sex = kwargs.get('entrego_ausencia_delitos_sex', False)
        
        # Estado
        self.activo = kwargs.get('activo', True)
    
    def _parse_datetime(self, dt_value):
        """Convierte strings a objetos datetime si es necesario"""
        if isinstance(dt_value, str):
            try:
                # Intentar diferentes formatos de fecha
                formats = [
                    "%Y-%m-%dT%H:%M:%S.%f",  # Formato ISO con microsegundos
                    "%Y-%m-%dT%H:%M:%S",     # Formato ISO sin microsegundos
                    "%Y-%m-%d %H:%M:%S",     # Formato SQL
                    "%Y-%m-%d",              # Solo fecha
                    "%d/%m/%Y %H:%M:%S",     # Formato europeo
                    "%d/%m/%Y"               # Solo fecha europea
                ]
                
                for fmt in formats:
                    try:
                        return datetime.strptime(dt_value, fmt)
                    except ValueError:
                        continue
                
                # Si no coincide con ningún formato, devolver datetime actual
                return datetime.now()
            except Exception:
                return datetime.now()
        elif isinstance(dt_value, datetime):
            return dt_value
        else:
            return datetime.now()
    
    def to_dict(self):
        """Convierte el objeto a diccionario para Firebase"""
        return {
            # Identificación
            'id': self.id,
            'fecha_creacion': self.fecha_creacion.isoformat(),
            'fecha_modificacion': self.fecha_modificacion.isoformat(),
            
            # Datos personales
            'nombre': self.nombre,
            'dni': self.dni,
            'telefono': self.telefono,
            'email': self.email,
            'direccion': self.direccion,
            
            # Datos profesionales
            'proyecto': self.proyecto,
            'especialidad': self.especialidad,
            'tipo_profesional': self.tipo_profesional,
            'tipo_contrato': self.tipo_contrato,
            'cuenta_bancaria': self.cuenta_bancaria,
            'numero_carnet_colegiado': self.numero_carnet_colegiado,
            
            # Documentación - Contrato
            'contrato_firmado': self.contrato_firmado,
            'anexo_autofactura': self.anexo_autofactura,
            'anexo_correccion_tarifas': self.anexo_correccion_tarifas,
            
            # Documentación personal
            'entrego_cv': self.entrego_cv,
            'entrego_dni': self.entrego_dni,
            'entrego_certificado_bancario': self.entrego_certificado_bancario,
            'entrego_carnet_colegiado': self.entrego_carnet_colegiado,
            
            # Documentación legal
            'entrego_certificado_rc': self.entrego_certificado_rc,
            'entrego_alta_autonomo': self.entrego_alta_autonomo,
            'entrego_titulo_homolog': self.entrego_titulo_homolog,
            'entrego_titulo_especialidad': self.entrego_titulo_especialidad,
            'entrego_ausencia_delitos_sex': self.entrego_ausencia_delitos_sex,
            
            # Estado
            'activo': self.activo
        }
    
    @classmethod
    def from_dict(cls, data):
        """Crea un objeto Medico desde un diccionario de Firebase"""
        return cls(**data)
    
    def __str__(self):
        return f"Medico(id={self.id}, nombre={self.nombre}, especialidad={self.especialidad}, activo={self.activo})"
    
    def __repr__(self):
        return self.__str__()


@dataclass
class Factura:
    id: str = ""
    medico_id: str = ""
    medico_nombre: str = ""
    fecha_creacion: datetime = field(default_factory=datetime.now)
    fecha_emision: datetime = field(default_factory=datetime.now)
    fecha_servicio_inicio: datetime = field(default_factory=datetime.now)
    fecha_servicio_fin: datetime = field(default_factory=datetime.now)
    fecha_pago: Optional[datetime] = None
    
    descripcion: str = ""
    subtotal: float = 0.0
    irpf_porcentaje: float = 15.0
    irpf_monto: float = 0.0
    total: float = 0.0
    
    numero_factura: str = ""
    pagada: bool = False
    notas: str = ""
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id', '')
        self.medico_id = kwargs.get('medico_id', '')
        self.medico_nombre = kwargs.get('medico_nombre', '')
        
        self.fecha_creacion = self._parse_datetime(kwargs.get('fecha_creacion', datetime.now()))
        self.fecha_emision = self._parse_datetime(kwargs.get('fecha_emision', datetime.now()))
        self.fecha_servicio_inicio = self._parse_datetime(kwargs.get('fecha_servicio_inicio', datetime.now()))
        self.fecha_servicio_fin = self._parse_datetime(kwargs.get('fecha_servicio_fin', datetime.now()))
        
        fecha_pago_str = kwargs.get('fecha_pago')
        self.fecha_pago = self._parse_datetime(fecha_pago_str) if fecha_pago_str else None
        
        self.descripcion = kwargs.get('descripcion', '')
        self.subtotal = float(kwargs.get('subtotal', 0.0))
        self.irpf_porcentaje = float(kwargs.get('irpf_porcentaje', 15.0))
        self.irpf_monto = float(kwargs.get('irpf_monto', 0.0))
        self.total = float(kwargs.get('total', 0.0))
        
        self.numero_factura = kwargs.get('numero_factura', '')
        self.pagada = kwargs.get('pagada', False)
        self.notas = kwargs.get('notas', '')
        
        # Si no hay total calculado, calcularlo
        if self.total == 0 and self.subtotal > 0:
            self.calcular_totales()
    
    def _parse_datetime(self, dt_value):
        """Convierte strings a objetos datetime si es necesario"""
        if isinstance(dt_value, str):
            try:
                formats = [
                    "%Y-%m-%dT%H:%M:%S.%f",
                    "%Y-%m-%dT%H:%M:%S",
                    "%Y-%m-%d %H:%M:%S",
                    "%Y-%m-%d",
                    "%d/%m/%Y %H:%M:%S",
                    "%d/%m/%Y"
                ]
                
                for fmt in formats:
                    try:
                        return datetime.strptime(dt_value, fmt)
                    except ValueError:
                        continue
                
                return datetime.now()
            except Exception:
                return datetime.now()
        elif isinstance(dt_value, datetime):
            return dt_value
        else:
            return datetime.now()
    
    def calcular_totales(self):
        """Calcula el IRPF y el total de la factura"""
        self.irpf_monto = self.subtotal * (self.irpf_porcentaje / 100)
        self.total = self.subtotal - self.irpf_monto
    
    def to_dict(self):
        """Convierte el objeto a diccionario para Firebase"""
        data = {
            'id': self.id,
            'medico_id': self.medico_id,
            'medico_nombre': self.medico_nombre,
            'fecha_creacion': self.fecha_creacion.isoformat(),
            'fecha_emision': self.fecha_emision.isoformat(),
            'fecha_servicio_inicio': self.fecha_servicio_inicio.isoformat(),
            'fecha_servicio_fin': self.fecha_servicio_fin.isoformat(),
            'descripcion': self.descripcion,
            'subtotal': self.subtotal,
            'irpf_porcentaje': self.irpf_porcentaje,
            'irpf_monto': self.irpf_monto,
            'total': self.total,
            'numero_factura': self.numero_factura,
            'pagada': self.pagada,
            'notas': self.notas
        }
        
        if self.fecha_pago:
            data['fecha_pago'] = self.fecha_pago.isoformat()
        
        return data
    
    @classmethod
    def from_dict(cls, data):
        """Crea un objeto Factura desde un diccionario de Firebase"""
        return cls(**data)
    
    def __str__(self):
        return f"Factura(id={self.id}, num={self.numero_factura}, medico={self.medico_nombre}, total={self.total:.2f}€, pagada={self.pagada})"
    
    def __repr__(self):
        return self.__str__()


# Clase para contadores (opcional)
@dataclass
class Contador:
    id: str = ""
    tipo: str = ""  # 'facturas', 'medicos', etc.
    ultimo_numero: int = 0
    fecha_actualizacion: datetime = field(default_factory=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'tipo': self.tipo,
            'ultimo_numero': self.ultimo_numero,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(**data)
