"""
Servicio de WhatsApp
Maneja el envío de mensajes a través de WhatsApp Business API
"""
import httpx
from sqlalchemy.orm import Session
from app.models import NotificacionWhatsApp, Cita
from app.utils import utcnow
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class WhatsAppService:
    """Servicio para enviar mensajes de WhatsApp"""

    def __init__(self, db: Session, api_url: str, phone_id: str, token: str):
        """
        Inicializa el servicio de WhatsApp

        Args:
            db: Sesión de base de datos
            api_url: URL de la API de WhatsApp Business
            phone_id: ID del teléfono de WhatsApp Business
            token: Token de acceso de WhatsApp Business API
        """
        self.db = db
        self.api_url = api_url
        self.phone_id = phone_id
        self.token = token

    def _formatear_mensaje(self, cita: Cita) -> str:
        """
        Genera el mensaje según el formato de la imagen

        Args:
            cita: Objeto Cita con todas las relaciones cargadas

        Returns:
            String con el mensaje formateado
        """
        paciente = cita.paciente
        profesional = cita.profesional

        # Formatear fecha y hora
        fecha_str = cita.fecha_hora.strftime("%d/%m")
        hora_str = cita.fecha_hora.strftime("%H:%M")

        # Obtener datos del profesional y especialidad
        profesional_nombre = profesional.nombre_completo if profesional else "No especificado"
        especialidad = profesional.especialidad if profesional and profesional.especialidad else "General"

        # Valores por defecto para hospital y sede
        # TODO: Obtener estos valores de la BD cuando se implemente la relación
        hospital_nombre = "CENTRO MEDICO 25 DE MAYO"
        sede_nombre = "CENTRO MEDICO 25 DE MAYO"
        sede_direccion = "Dirección de la sede"

        # Construir mensaje según formato de la imagen
        mensaje = f"""{hospital_nombre}

Hola {paciente.apellido.upper()}, {paciente.nombre.upper()}

Te recordamos que tenés un Turno en {hospital_nombre}

👥 Profesional: {profesional_nombre.upper()}
📋 Especialidad: {especialidad.upper()}
🏥 Sede: {sede_nombre}, Dirección: {sede_direccion}
📅 Fecha: {fecha_str}
🕐 Hora: {hora_str}"""

        return mensaje

    async def enviar_mensaje(
        self,
        numero: str,
        mensaje: str
    ) -> Dict[str, Any]:
        """
        Envía un mensaje de texto a través de WhatsApp Business API

        Args:
            numero: Número de WhatsApp (con código de país, ej: +5493512345678)
            mensaje: Texto del mensaje a enviar

        Returns:
            Dict con la respuesta:
            - success: bool indicando si fue exitoso
            - message_id: ID del mensaje en WhatsApp (si fue exitoso)
            - error: mensaje de error (si falló)
        """
        # Limpiar número (quitar espacios, guiones, paréntesis, etc.)
        numero_limpio = numero.replace("+", "").replace(" ", "").replace("-", "").replace("(", "").replace(")", "")

        # URL del endpoint de WhatsApp
        url = f"{self.api_url}/{self.phone_id}/messages"

        # Headers
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

        # Payload para enviar mensaje de texto
        payload = {
            "messaging_product": "whatsapp",
            "to": numero_limpio,
            "type": "text",
            "text": {
                "body": mensaje
            }
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()

                data = response.json()

                return {
                    "success": True,
                    "message_id": data.get("messages", [{}])[0].get("id"),
                    "data": data
                }

        except httpx.HTTPStatusError as e:
            error_detail = e.response.text
            logger.error(f"Error HTTP al enviar WhatsApp: {e.response.status_code} - {error_detail}")
            return {
                "success": False,
                "error": f"Error HTTP {e.response.status_code}",
                "details": error_detail
            }
        except httpx.TimeoutException:
            logger.error("Timeout al enviar mensaje WhatsApp")
            return {
                "success": False,
                "error": "Timeout al conectar con WhatsApp API"
            }
        except Exception as e:
            logger.error(f"Error inesperado al enviar mensaje WhatsApp: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def enviar_notificacion_cita(self, cita_id: int) -> NotificacionWhatsApp:
        """
        Envía una notificación de WhatsApp para una cita específica

        Args:
            cita_id: ID de la cita

        Returns:
            NotificacionWhatsApp creada con el estado actualizado

        Raises:
            ValueError: Si la cita no existe o el paciente no tiene WhatsApp
        """
        # Obtener cita con todas las relaciones
        cita = self.db.query(Cita).filter(Cita.id == cita_id).first()

        if not cita:
            raise ValueError(f"Cita {cita_id} no encontrada")

        paciente = cita.paciente

        if not paciente.whatsapp:
            raise ValueError(f"Paciente {paciente.id} no tiene número de WhatsApp configurado")

        # Generar mensaje
        mensaje = self._formatear_mensaje(cita)

        # Crear notificación en BD (estado PENDIENTE)
        notificacion = NotificacionWhatsApp(
            cita_id=cita.id,
            paciente_id=paciente.id,
            numero_destino=paciente.whatsapp,
            mensaje_enviado=mensaje,
            estado="PENDIENTE"
        )
        self.db.add(notificacion)
        self.db.commit()
        self.db.refresh(notificacion)

        logger.info(f"Enviando notificación WhatsApp para cita {cita_id} a {paciente.whatsapp}")

        # Enviar mensaje
        resultado = await self.enviar_mensaje(paciente.whatsapp, mensaje)

        # Actualizar notificación según resultado
        if resultado["success"]:
            notificacion.estado = "ENVIADO"
            notificacion.fecha_envio = utcnow()
            notificacion.whatsapp_message_id = resultado.get("message_id")
            logger.info(f"Mensaje enviado exitosamente. ID: {notificacion.whatsapp_message_id}")
        else:
            notificacion.estado = "ERROR"
            notificacion.error_mensaje = resultado.get("error", "Error desconocido")
            logger.error(f"Error al enviar mensaje: {notificacion.error_mensaje}")

        self.db.commit()
        self.db.refresh(notificacion)

        return notificacion
