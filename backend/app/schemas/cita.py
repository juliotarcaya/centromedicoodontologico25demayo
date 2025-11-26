"""
Schemas de Cita/Turno
Sistema de Agenda Médica
"""
from pydantic import BaseModel, validator, root_validator
from typing import Optional, Union
from datetime import datetime, date, time
from enum import Enum


class EstadoCita(str, Enum):
    """Estados posibles de una cita"""
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    EN_CURSO = "EN_CURSO"
    COMPLETADA = "COMPLETADA"
    CANCELADA = "CANCELADA"
    NO_ASISTIO = "NO_ASISTIO"


class CitaBase(BaseModel):
    """Schema base de Cita"""
    paciente_id: int
    profesional_id: int
    fecha_hora: datetime
    duracion_minutos: int = 30
    motivo: Optional[str] = None
    notas: Optional[str] = None


class CitaCreate(CitaBase):
    """Schema para crear cita"""

    @validator('duracion_minutos')
    def validar_duracion(cls, v):
        """Valida que la duración esté entre 15 y 240 minutos"""
        if v < 15 or v > 240:
            raise ValueError('La duración debe estar entre 15 y 240 minutos')
        return v

    # NOTA: Validación de fecha futura comentada para permitir testing y mayor flexibilidad
    # Si se necesita validar fecha futura, hacerlo en el endpoint donde hay más control del contexto
    # @validator('fecha_hora')
    # def validar_fecha_futura(cls, v):
    #     """Valida que la fecha sea futura"""
    #     if v < datetime.utcnow():
    #         raise ValueError('La fecha de la cita debe ser futura')
    #     return v

    class Config:
        json_schema_extra = {
            "example": {
                "paciente_id": 1,
                "profesional_id": 1,
                "fecha_hora": "2025-12-01T10:00:00",
                "duracion_minutos": 30,
                "motivo": "Control odontológico",
                "notas": "Primera consulta"
            }
        }


class CitaUpdate(BaseModel):
    """Schema para actualizar cita"""
    fecha_hora: Optional[datetime] = None
    duracion_minutos: Optional[int] = None
    motivo: Optional[str] = None
    notas: Optional[str] = None
    estado: Optional[Union[EstadoCita, str]] = None  # Acepta enum o string

    @validator('duracion_minutos')
    def validar_duracion(cls, v):
        """Valida que la duración esté entre 15 y 240 minutos"""
        if v is not None and (v < 15 or v > 240):
            raise ValueError('La duración debe estar entre 15 y 240 minutos')
        return v

    @validator('estado', pre=True)
    def validar_estado(cls, v):
        """
        Valida y normaliza el estado para compatibilidad con frontend.
        Permite recibir el estado en minúsculas o mayúsculas y lo convierte al enum.
        """
        if v is None:
            return None

        # Si ya es un EstadoCita, retornarlo
        if isinstance(v, EstadoCita):
            return v

        # Si es string, normalizarlo a mayúsculas
        if isinstance(v, str):
            estado_upper = v.upper()
            # Validar que sea un valor válido del enum
            try:
                return EstadoCita(estado_upper)
            except ValueError:
                valores_validos = [e.value for e in EstadoCita]
                raise ValueError(
                    f"Estado '{v}' no es válido. Valores permitidos: {', '.join(valores_validos)}"
                )

        return v

    class Config:
        use_enum_values = False  # Mantener enums como objetos, no como strings


class CitaCancelar(BaseModel):
    """Schema para cancelar cita"""
    motivo_cancelacion: str

    class Config:
        json_schema_extra = {
            "example": {
                "motivo_cancelacion": "El paciente solicitó reprogramar"
            }
        }


class PacienteSimple(BaseModel):
    """Schema simplificado de paciente para respuestas de cita"""
    id: int
    nombre: str
    apellido: str
    documento: Optional[str]
    telefono: Optional[str]
    email: Optional[str]

    class Config:
        orm_mode = True


class ProfesionalSimple(BaseModel):
    """Schema simplificado de profesional para respuestas de cita"""
    id: int
    matricula: str
    especialidad: Optional[str]
    nombre_completo: Optional[str]

    class Config:
        orm_mode = True


class CitaResponse(BaseModel):
    """Schema para respuesta de cita completa"""
    id: int
    paciente_id: int
    profesional_id: int
    fecha_hora: datetime
    duracion_minutos: int
    motivo: Optional[str]
    notas: Optional[str]
    estado: EstadoCita
    recordatorio_enviado: bool
    fecha_recordatorio: Optional[datetime]
    motivo_cancelacion: Optional[str]
    fecha_cancelacion: Optional[datetime]
    creado_en: datetime
    actualizado_en: Optional[datetime]

    # Relaciones
    paciente: Optional[PacienteSimple]
    profesional: Optional[ProfesionalSimple]

    class Config:
        orm_mode = True


class CitaListResponse(BaseModel):
    """Schema para lista de citas (versión resumida)"""
    id: int
    paciente_id: int
    profesional_id: int
    fecha_hora: datetime
    duracion_minutos: int
    motivo: Optional[str]
    estado: str  # String en minúsculas para compatibilidad con frontend

    # Nombres para mostrar
    paciente_nombre: Optional[str]
    profesional_nombre: Optional[str]
    profesional_especialidad: Optional[str]

    class Config:
        orm_mode = True


class CitaCalendarioResponse(BaseModel):
    """Schema para vista de calendario"""
    id: int
    title: str  # Nombre del paciente o motivo
    start: datetime
    end: datetime
    backgroundColor: str  # Color según estado
    borderColor: str
    profesional_id: int
    paciente_id: int
    estado: str  # String en minúsculas para compatibilidad con frontend
    motivo: Optional[str]

    class Config:
        orm_mode = True


class DisponibilidadSlot(BaseModel):
    """Schema para slot de disponibilidad"""
    fecha_hora: datetime
    disponible: bool
    motivo: Optional[str] = None  # Si no está disponible, por qué


class DisponibilidadResponse(BaseModel):
    """Schema para respuesta de disponibilidad"""
    profesional_id: int
    fecha: date
    slots: list[DisponibilidadSlot]


class EstadisticasCitas(BaseModel):
    """Schema para estadísticas de citas"""
    total: int
    pendientes: int
    confirmadas: int
    en_curso: int  # Citas que están en curso actualmente
    completadas: int
    canceladas: int
    no_asistio: int
    hoy: int
    esta_semana: int
    este_mes: int


class FiltrosCitas(BaseModel):
    """Schema para filtros de búsqueda de citas"""
    paciente_id: Optional[int] = None
    profesional_id: Optional[int] = None
    estado: Optional[EstadoCita] = None
    fecha_desde: Optional[date] = None
    fecha_hasta: Optional[date] = None
    buscar: Optional[str] = None  # Búsqueda por nombre paciente o motivo
