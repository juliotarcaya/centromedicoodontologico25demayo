"""
Modelo de Cita/Turno
Sistema de Agenda Médica
"""
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Boolean, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
import enum
from .base import BaseModel
from app.utils import utcnow, is_past, hours_until


class EstadoCita(str, enum.Enum):
    """Estados posibles de una cita"""
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    EN_CURSO = "EN_CURSO"
    COMPLETADA = "COMPLETADA"
    CANCELADA = "CANCELADA"
    NO_ASISTIO = "NO_ASISTIO"


class Cita(BaseModel):
    """
    Modelo de Cita/Turno Médico

    Gestiona las citas de los pacientes con los profesionales
    incluyendo validación de conflictos, estados y recordatorios.
    """

    __tablename__ = "citas"

    # Relaciones principales
    paciente_id = Column(
        Integer,
        ForeignKey("pacientes.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    profesional_id = Column(
        Integer,
        ForeignKey("profesionales.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    # Información de la cita
    fecha_hora = Column(DateTime, nullable=False, index=True)
    duracion_minutos = Column(Integer, default=30, nullable=False)
    motivo = Column(String(255), nullable=True)
    notas = Column(Text, nullable=True)

    # Estado y seguimiento
    estado = Column(
        SQLEnum(EstadoCita),
        default=EstadoCita.PENDIENTE,
        nullable=False,
        index=True
    )

    # Sistema de recordatorios
    recordatorio_enviado = Column(Boolean, default=False, nullable=False)
    fecha_recordatorio = Column(DateTime, nullable=True)

    # Cancelación y motivos
    motivo_cancelacion = Column(String(255), nullable=True)
    cancelado_por_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    fecha_cancelacion = Column(DateTime, nullable=True)

    # Relaciones
    paciente = relationship("Paciente", backref="citas", foreign_keys=[paciente_id])
    profesional = relationship("Profesional", backref="citas", foreign_keys=[profesional_id])
    cancelado_por = relationship("Usuario", foreign_keys=[cancelado_por_id])

    @property
    def fecha_hora_fin(self) -> datetime:
        """Calcula la fecha y hora de finalización de la cita"""
        if self.fecha_hora and self.duracion_minutos:
            return self.fecha_hora + timedelta(minutes=self.duracion_minutos)
        return None

    @property
    def esta_en_pasado(self) -> bool:
        """Verifica si la cita ya pasó"""
        if self.fecha_hora:
            return is_past(self.fecha_hora)
        return False

    @property
    def puede_cancelarse(self) -> bool:
        """Determina si la cita puede ser cancelada"""
        return self.estado in [EstadoCita.PENDIENTE, EstadoCita.CONFIRMADA] and not self.esta_en_pasado

    @property
    def requiere_recordatorio(self) -> bool:
        """Determina si la cita necesita enviar recordatorio"""
        if not self.recordatorio_enviado and self.estado in [EstadoCita.PENDIENTE, EstadoCita.CONFIRMADA]:
            # Enviar recordatorio si falta menos de 48 horas y más de 1 hora
            diferencia = hours_until(self.fecha_hora)
            if diferencia is None:
                return False
            return 1 <= diferencia <= 48
        return False

    def __repr__(self):
        return f"<Cita {self.id} - Paciente: {self.paciente_id} - Profesional: {self.profesional_id} - {self.fecha_hora}>"
