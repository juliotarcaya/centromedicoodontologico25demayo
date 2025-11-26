"""
Schemas para Historia Clínica
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, ConfigDict

from .enums import (
    TipoAnexo,
    EstadoProcedimiento,
    Severidad,
    EstadoPieza,
    EsquemaOdontograma
)


# ============ EVALUACIÓN ============

class AnamnesiSchema(BaseModel):
    """Schema para anamnesis"""
    motivo_consulta: Optional[str] = None
    antecedentes_medicos: Optional[List[str]] = []
    alergias: Optional[List[str]] = []
    medicacion_actual: Optional[List[str]] = []
    habitos: Optional[Dict[str, Any]] = {}


class ExamenClinicoSchema(BaseModel):
    """Schema para examen clínico"""
    extraoral: Optional[Dict[str, Any]] = {}
    intraoral: Optional[Dict[str, Any]] = {}
    tejidos_blandos: Optional[Dict[str, Any]] = {}
    oclusion: Optional[Dict[str, Any]] = {}


class SignosVitalesSchema(BaseModel):
    """Schema para signos vitales"""
    presion_arterial: Optional[str] = None
    frecuencia_cardiaca: Optional[int] = None
    temperatura: Optional[float] = None


class EvaluacionCreate(BaseModel):
    """Schema para crear evaluación"""
    episodio_id: int
    anamnesis: Optional[Dict[str, Any]] = None
    examen_clinico: Optional[Dict[str, Any]] = None
    signos_vitales: Optional[Dict[str, Any]] = None
    notas: Optional[str] = None


class EvaluacionUpdate(BaseModel):
    """Schema para actualizar evaluación"""
    anamnesis: Optional[Dict[str, Any]] = None
    examen_clinico: Optional[Dict[str, Any]] = None
    signos_vitales: Optional[Dict[str, Any]] = None
    notas: Optional[str] = None


class EvaluacionResponse(BaseModel):
    """Schema de respuesta para evaluación"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    episodio_id: int
    anamnesis: Optional[Dict[str, Any]] = None
    examen_clinico: Optional[Dict[str, Any]] = None
    signos_vitales: Optional[Dict[str, Any]] = None
    notas: Optional[str] = None
    creado_en: datetime
    actualizado_en: Optional[datetime] = None


# ============ ANEXOS ============

class AnexoCreate(BaseModel):
    """Schema para crear anexo"""
    episodio_id: int
    tipo: TipoAnexo
    archivo_url: str
    meta_data: Optional[Dict[str, Any]] = None


class AnexoResponse(BaseModel):
    """Schema de respuesta para anexo"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    episodio_id: int
    tipo: str
    archivo_url: str
    meta_data: Optional[Dict[str, Any]] = None
    creado_en: datetime


# ============ ODONTOGRAMA ============

class OdontogramaPiezaCreate(BaseModel):
    """Schema para crear pieza dental en odontograma"""
    pieza_codigo: str
    estado: EstadoPieza
    caras: Optional[str] = None  # JSON string con estado de cada cara
    observaciones: Optional[str] = None


class OdontogramaPiezaResponse(BaseModel):
    """Schema de respuesta para pieza dental"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    pieza_codigo: str
    estado: str
    caras: Optional[str] = None
    observaciones: Optional[str] = None


class OdontogramaCreate(BaseModel):
    """Schema para crear odontograma"""
    evaluacion_id: int
    esquema: EsquemaOdontograma = EsquemaOdontograma.FDI
    notas: Optional[str] = None
    piezas: Optional[List[OdontogramaPiezaCreate]] = []


class OdontogramaUpdate(BaseModel):
    """Schema para actualizar odontograma"""
    esquema: Optional[str] = None
    notas: Optional[str] = None


class OdontogramaResponse(BaseModel):
    """Schema de respuesta para odontograma"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    evaluacion_id: int
    esquema: str
    notas: Optional[str] = None
    piezas: List[OdontogramaPiezaResponse] = []
    creado_en: datetime


# ============ DIAGNÓSTICOS ============

class EpisodioDiagnosticoCreate(BaseModel):
    """Schema para crear diagnóstico"""
    episodio_id: int
    diagnostico_codigo: str
    pieza_codigo: Optional[str] = None
    severidad: Optional[Severidad] = None
    notas: Optional[str] = None


class EpisodioDiagnosticoResponse(BaseModel):
    """Schema de respuesta para diagnóstico"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    episodio_id: int
    diagnostico_codigo: str
    pieza_codigo: Optional[str] = None
    severidad: Optional[str] = None
    notas: Optional[str] = None
    creado_en: datetime


# ============ PROCEDIMIENTOS ============

class EpisodioProcedimientoCreate(BaseModel):
    """Schema para crear procedimiento"""
    episodio_id: int
    procedimiento_codigo: str
    pieza_codigo: Optional[str] = None
    cantidad: int = 1
    estado: EstadoProcedimiento = EstadoProcedimiento.PENDIENTE
    precio: Optional[float] = None
    notas: Optional[str] = None


class EpisodioProcedimientoUpdate(BaseModel):
    """Schema para actualizar procedimiento"""
    estado: Optional[EstadoProcedimiento] = None
    cantidad: Optional[int] = None
    precio: Optional[float] = None
    notas: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class EpisodioProcedimientoResponse(BaseModel):
    """Schema de respuesta para procedimiento"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    episodio_id: int
    procedimiento_codigo: str
    pieza_codigo: Optional[str] = None
    cantidad: int
    estado: str
    precio: Optional[float] = None
    notas: Optional[str] = None
    creado_en: datetime


# ============ EPISODIO COMPLETO ============

class EpisodioClinicoResponse(BaseModel):
    """Schema de respuesta completo para episodio con datos clínicos"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    historia_id: int
    profesional_id: Optional[int] = None
    consultorio_id: Optional[int] = None
    fecha: datetime
    motivo: Optional[str] = None
    estado: str
    evaluacion: Optional[EvaluacionResponse] = None
    anexos: List[AnexoResponse] = []
    diagnosticos: List[EpisodioDiagnosticoResponse] = []
    procedimientos: List[EpisodioProcedimientoResponse] = []


# ============ EPISODIO ============

class EpisodioCreate(BaseModel):
    """Schema para crear episodio"""
    historia_id: int
    consultorio_id: Optional[int] = None
    profesional_id: Optional[int] = None
    motivo: Optional[str] = None

class EpisodioResponse(BaseModel):
    """Schema de respuesta para episodio"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    historia_id: int
    consultorio_id: Optional[int] = None
    profesional_id: Optional[int] = None
    fecha: datetime
    motivo: Optional[str] = None
    estado: str
    creado_en: datetime


# ============ HISTORIA CLÍNICA ============

class HistoriaClinicaCreate(BaseModel):
    """Schema para crear historia clínica"""
    paciente_id: int
    notas: Optional[str] = None


class HistoriaClinicaUpdate(BaseModel):
    """Schema para actualizar historia clínica"""
    notas: Optional[str] = None


class HistoriaClinicaResponse(BaseModel):
    """Schema de respuesta para historia clínica"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    paciente_id: int
    notas: Optional[str] = None
    creado_en: datetime


class HistoriaClinicaDetalleResponse(HistoriaClinicaResponse):
    """Schema de respuesta detallado con episodios"""
    episodios: List[EpisodioClinicoResponse] = []
