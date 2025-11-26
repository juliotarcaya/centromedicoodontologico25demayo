"""
Schemas de Notificación WhatsApp
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class NotificacionWhatsAppBase(BaseModel):
    """Schema base de notificación WhatsApp"""
    numero_destino: str = Field(..., min_length=10, max_length=30, description="Número de WhatsApp destino")
    mensaje_enviado: str = Field(..., description="Contenido del mensaje enviado")


class NotificacionWhatsAppCreate(NotificacionWhatsAppBase):
    """Schema para crear notificación"""
    cita_id: int = Field(..., description="ID de la cita")
    paciente_id: int = Field(..., description="ID del paciente")


class NotificacionWhatsAppResponse(NotificacionWhatsAppBase):
    """Schema de respuesta de notificación"""
    id: int
    cita_id: int
    paciente_id: int
    estado: str = Field(..., description="Estado del envío: PENDIENTE, ENVIADO, ERROR")
    fecha_envio: Optional[datetime] = Field(None, description="Fecha y hora del envío")
    whatsapp_message_id: Optional[str] = Field(None, description="ID del mensaje en WhatsApp")
    error_mensaje: Optional[str] = Field(None, description="Mensaje de error si falló")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EnvioManualRequest(BaseModel):
    """Request para envío manual de notificación"""
    cita_id: int = Field(..., description="ID de la cita para enviar notificación")
