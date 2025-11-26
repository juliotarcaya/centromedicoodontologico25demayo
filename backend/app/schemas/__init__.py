"""
Schemas de Pydantic para validacion
"""
from .enums import (
    TipoAnexo,
    EstadoProcedimiento,
    Severidad,
    EstadoPieza,
    EsquemaOdontograma,
)
from .auth import (
    Token,
    TokenData,
    LoginRequest,
    UsuarioBase,
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioResponse,
    UsuarioDetailResponse,
)
from .paciente import (
    PacienteBase,
    PacienteCreate,
    PacienteUpdate,
    PacienteResponse,
    PacienteListResponse,
    EstadisticasPacientes,
)
from .rol import (
    RolBase,
    RolResponse,
)
from .profesional import (
    ProfesionalBase,
    ProfesionalCreate,
    ProfesionalUpdate,
    ProfesionalResponse,
    ProfesionalListResponse,
)
from .especialidad import (
    EspecialidadBase,
    EspecialidadResponse,
)
from .cita import (
    CitaBase,
    CitaCreate,
    CitaUpdate,
    CitaResponse,
    CitaListResponse,
    CitaCancelar,
    CitaCalendarioResponse,
    DisponibilidadResponse,
    DisponibilidadSlot,
    EstadisticasCitas,
    # EstadoCita,  # Comentado para evitar conflictos con FastAPI query params
    PacienteSimple,
    ProfesionalSimple,
)
from .notificacion_whatsapp import (
    NotificacionWhatsAppBase,
    NotificacionWhatsAppCreate,
    NotificacionWhatsAppResponse,
    EnvioManualRequest,
)
from .historia_clinica import (
    AnamnesiSchema,
    ExamenClinicoSchema,
    SignosVitalesSchema,
    EvaluacionCreate,
    EvaluacionUpdate,
    EvaluacionResponse,
    AnexoCreate,
    AnexoResponse,
    OdontogramaPiezaCreate,
    OdontogramaPiezaResponse,
    OdontogramaCreate,
    OdontogramaUpdate,
    OdontogramaResponse,
    EpisodioDiagnosticoCreate,
    EpisodioDiagnosticoResponse,
    EpisodioProcedimientoCreate,
    EpisodioProcedimientoUpdate,
    EpisodioProcedimientoResponse,
    EpisodioClinicoResponse,
    EpisodioCreate,
    EpisodioResponse,
    HistoriaClinicaCreate,
    HistoriaClinicaUpdate,
    HistoriaClinicaResponse,
    HistoriaClinicaDetalleResponse,
)
from .catalogo import (
    PiezaCatalogoCreate,
    PiezaCatalogoResponse,
    DiagnosticoCatalogoCreate,
    DiagnosticoCatalogoResponse,
    ProcedimientoCatalogoCreate,
    ProcedimientoCatalogoUpdate,
    ProcedimientoCatalogoResponse,
)

__all__ = [
    # Enums
    "TipoAnexo",
    "EstadoProcedimiento",
    "Severidad",
    "EstadoPieza",
    "EsquemaOdontograma",
    # Auth
    "Token",
    "TokenData",
    "LoginRequest",
    "UsuarioBase",
    "UsuarioCreate",
    "UsuarioUpdate",
    "UsuarioResponse",
    "UsuarioDetailResponse",
    # Paciente
    "PacienteBase",
    "PacienteCreate",
    "PacienteUpdate",
    "PacienteResponse",
    "PacienteListResponse",
    "EstadisticasPacientes",
    # Rol
    "RolBase",
    "RolResponse",
    # Profesional
    "ProfesionalBase",
    "ProfesionalCreate",
    "ProfesionalUpdate",
    "ProfesionalResponse",
    "ProfesionalListResponse",
    # Especialidad
    "EspecialidadBase",
    "EspecialidadResponse",
    # Citas
    "CitaBase",
    "CitaCreate",
    "CitaUpdate",
    "CitaResponse",
    "CitaListResponse",
    "CitaCancelar",
    "CitaCalendarioResponse",
    "DisponibilidadResponse",
    "DisponibilidadSlot",
    "EstadisticasCitas",
    # "EstadoCita",  # Comentado para evitar conflictos con FastAPI query params
    "PacienteSimple",
    "ProfesionalSimple",
    # Notificaciones WhatsApp
    "NotificacionWhatsAppBase",
    "NotificacionWhatsAppCreate",
    "NotificacionWhatsAppResponse",
    "EnvioManualRequest",
    # Historia Clínica
    "AnamnesiSchema",
    "ExamenClinicoSchema",
    "SignosVitalesSchema",
    "EvaluacionCreate",
    "EvaluacionUpdate",
    "EvaluacionResponse",
    "AnexoCreate",
    "AnexoResponse",
    "OdontogramaPiezaCreate",
    "OdontogramaPiezaResponse",
    "OdontogramaCreate",
    "OdontogramaUpdate",
    "OdontogramaResponse",
    "EpisodioDiagnosticoCreate",
    "EpisodioDiagnosticoResponse",
    "EpisodioProcedimientoCreate",
    "EpisodioProcedimientoUpdate",
    "EpisodioProcedimientoResponse",
    "EpisodioClinicoResponse",
    "EpisodioCreate",
    "EpisodioResponse",
    "HistoriaClinicaCreate",
    "HistoriaClinicaUpdate",
    "HistoriaClinicaResponse",
    "HistoriaClinicaDetalleResponse",
    # Catálogos
    "PiezaCatalogoCreate",
    "PiezaCatalogoResponse",
    "DiagnosticoCatalogoCreate",
    "DiagnosticoCatalogoResponse",
    "ProcedimientoCatalogoCreate",
    "ProcedimientoCatalogoUpdate",
    "ProcedimientoCatalogoResponse",
]
