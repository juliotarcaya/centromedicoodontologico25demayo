"""
Rutas de Notificaciones WhatsApp
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from config.database import get_db
from app.models import Usuario, NotificacionWhatsApp
from app.schemas import (
    NotificacionWhatsAppResponse,
    EnvioManualRequest
)
from app.auth import get_current_user
from app.services.whatsapp_service import WhatsAppService
import os
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/notificaciones", tags=["Notificaciones WhatsApp"])


@router.post("/enviar", response_model=NotificacionWhatsAppResponse)
async def enviar_notificacion(
    data: EnvioManualRequest,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Envía una notificación de WhatsApp para una cita específica

    - **cita_id**: ID de la cita para la cual enviar notificación

    **Requiere autenticación**
    """

    # Obtener configuración desde variables de entorno
    api_url = os.getenv("WHATSAPP_API_URL", "https://graph.facebook.com/v18.0")
    phone_id = os.getenv("WHATSAPP_PHONE_ID", "")
    token = os.getenv("WHATSAPP_TOKEN", "")

    # Validar que WhatsApp esté configurado
    if not phone_id or not token:
        logger.error("WhatsApp no está configurado correctamente")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="WhatsApp no está configurado. Configure WHATSAPP_PHONE_ID y WHATSAPP_TOKEN en .env"
        )

    try:
        # Crear instancia del servicio
        service = WhatsAppService(db, api_url, phone_id, token)

        # Enviar notificación
        notificacion = await service.enviar_notificacion_cita(data.cita_id)

        logger.info(f"Notificación creada: ID {notificacion.id}, Estado: {notificacion.estado}")

        return notificacion

    except ValueError as e:
        # Errores de validación (cita no encontrada, paciente sin WhatsApp, etc.)
        logger.warning(f"Error de validación: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        # Errores inesperados
        logger.error(f"Error inesperado al enviar notificación: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al enviar notificación: {str(e)}"
        )


@router.get("/cita/{cita_id}", response_model=List[NotificacionWhatsAppResponse])
async def get_notificaciones_cita(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene todas las notificaciones enviadas para una cita específica

    - **cita_id**: ID de la cita

    **Requiere autenticación**
    """
    notificaciones = db.query(NotificacionWhatsApp).filter(
        NotificacionWhatsApp.cita_id == cita_id
    ).order_by(NotificacionWhatsApp.created_at.desc()).all()

    return notificaciones


@router.get("/{notificacion_id}", response_model=NotificacionWhatsAppResponse)
async def get_notificacion(
    notificacion_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene el detalle de una notificación específica

    - **notificacion_id**: ID de la notificación

    **Requiere autenticación**
    """
    notificacion = db.query(NotificacionWhatsApp).filter(
        NotificacionWhatsApp.id == notificacion_id
    ).first()

    if not notificacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notificación no encontrada"
        )

    return notificacion
