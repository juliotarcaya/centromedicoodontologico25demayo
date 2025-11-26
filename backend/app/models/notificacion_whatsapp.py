"""
Modelo de Notificación WhatsApp
Sistema de envío de mensajes de WhatsApp para notificaciones de citas
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from .base import BaseModel


class NotificacionWhatsApp(BaseModel):
    """
    Modelo de notificación de WhatsApp

    Registra todos los mensajes enviados a pacientes por WhatsApp
    incluyendo el estado del envío y posibles errores.
    """

    __tablename__ = "notificaciones_whatsapp"

    # Relaciones principales
    cita_id = Column(
        Integer,
        ForeignKey("citas.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    paciente_id = Column(
        Integer,
        ForeignKey("pacientes.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Información del mensaje
    numero_destino = Column(String(30), nullable=False)
    mensaje_enviado = Column(Text, nullable=False)

    # Estado del envío
    estado = Column(
        String(50),
        default="PENDIENTE",
        nullable=False,
        index=True
    )  # PENDIENTE, ENVIADO, ERROR
    fecha_envio = Column(DateTime, nullable=True)

    # Información de WhatsApp API
    whatsapp_message_id = Column(String(255), nullable=True)
    error_mensaje = Column(Text, nullable=True)

    # Relaciones
    cita = relationship("Cita", foreign_keys=[cita_id])
    paciente = relationship("Paciente", foreign_keys=[paciente_id])

    def __repr__(self):
        return f"<NotificacionWhatsApp {self.id} - Cita: {self.cita_id} - Estado: {self.estado}>"
