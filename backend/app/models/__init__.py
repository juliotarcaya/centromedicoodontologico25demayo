"""
Modelos de la aplicacion
Importa todos los modelos para que SQLAlchemy los registre
"""
from .base import BaseModel, TimestampMixin
from .usuario import Usuario
from .rol import Rol, Permiso, usuario_rol, rol_permiso
from .paciente import Paciente
from .profesional import Profesional
from .historia_clinica import HistoriaClinica
from .episodio import Episodio
from .consultorio import Consultorio
from .sesion import Sesion
from .audit_log import AuditLog
from .especialidad import Especialidad
from .cita import Cita, EstadoCita
from .notificacion_whatsapp import NotificacionWhatsApp
from .evaluacion import Evaluacion
from .anexo import Anexo
from .odontograma import Odontograma, OdontogramaPieza
from .catalogo import PiezaCatalogo, DiagnosticoCatalogo, ProcedimientoCatalogo
from .episodio_clinico import EpisodioDiagnostico, EpisodioProcedimiento

# Nota: Los modelos restantes (facturas, obras sociales, etc.)
# se crearan en fases posteriores. Por ahora tenemos lo esencial para:
# - Autenticacion de usuarios
# - Gestion de pacientes
# - Historias clinicas y episodios basicos
# - Agenda de citas medicas
# - Modulo de historias clinicas odontologicas completo

__all__ = [
    "BaseModel",
    "TimestampMixin",
    "Usuario",
    "Rol",
    "Permiso",
    "usuario_rol",
    "rol_permiso",
    "Paciente",
    "Profesional",
    "HistoriaClinica",
    "Episodio",
    "Consultorio",
    "Sesion",
    "AuditLog",
    "Especialidad",
    "Cita",
    "EstadoCita",
    "NotificacionWhatsApp",
    "Evaluacion",
    "Anexo",
    "Odontograma",
    "OdontogramaPieza",
    "PiezaCatalogo",
    "DiagnosticoCatalogo",
    "ProcedimientoCatalogo",
    "EpisodioDiagnostico",
    "EpisodioProcedimiento",
]
