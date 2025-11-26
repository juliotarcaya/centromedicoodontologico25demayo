# PASOS PARA ENVIAR MENSAJES WHATSAPP
**Solo envío de mensajes - Sin respuestas - Sin botones**

---

## 📋 REQUISITOS PREVIOS

1. Cuenta de WhatsApp Business API (o Twilio Sandbox)
2. Token de acceso
3. Phone ID

---

## 🔧 PASO 1: MODIFICAR BASE DE DATOS

### SQL a ejecutar:

```sql
-- 1. Agregar campo whatsapp a pacientes
ALTER TABLE pacientes
ADD COLUMN whatsapp VARCHAR(30) NULL;

-- 2. Crear tabla de notificaciones
CREATE TABLE notificaciones_whatsapp (
    id SERIAL PRIMARY KEY,
    cita_id INTEGER NOT NULL REFERENCES citas(id) ON DELETE CASCADE,
    paciente_id INTEGER NOT NULL REFERENCES pacientes(id) ON DELETE CASCADE,
    numero_destino VARCHAR(30) NOT NULL,
    mensaje_enviado TEXT NOT NULL,
    estado VARCHAR(50) NOT NULL DEFAULT 'PENDIENTE',
    fecha_envio TIMESTAMP NULL,
    whatsapp_message_id VARCHAR(255) NULL,
    error_mensaje TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_notif_cita ON notificaciones_whatsapp(cita_id);
```

---

## 📁 PASO 2: CREAR MODELO `notificacion_whatsapp.py`

**Ubicación**: `app/models/notificacion_whatsapp.py`

```python
from sqlalchemy import Column, String, Integer, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from .base import BaseModel

class NotificacionWhatsApp(BaseModel):
    __tablename__ = "notificaciones_whatsapp"

    cita_id = Column(Integer, ForeignKey("citas.id", ondelete="CASCADE"), nullable=False)
    paciente_id = Column(Integer, ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False)
    numero_destino = Column(String(30), nullable=False)
    mensaje_enviado = Column(Text, nullable=False)
    estado = Column(String(50), default="PENDIENTE", nullable=False)
    fecha_envio = Column(DateTime, nullable=True)
    whatsapp_message_id = Column(String(255), nullable=True)
    error_mensaje = Column(Text, nullable=True)

    cita = relationship("Cita", foreign_keys=[cita_id])
    paciente = relationship("Paciente", foreign_keys=[paciente_id])
```

---

## 📝 PASO 3: ACTUALIZAR MODELO PACIENTE

**Ubicación**: `app/models/paciente.py`

Agregar esta línea dentro de la clase `Paciente`:

```python
# Campo WhatsApp (agregar después de telefono)
whatsapp = Column(String(30), nullable=True)
```

---

## 📦 PASO 4: ACTUALIZAR `__init__.py`

**Ubicación**: `app/models/__init__.py`

Agregar:

```python
from .notificacion_whatsapp import NotificacionWhatsApp
```

---

## 📄 PASO 5: CREAR SCHEMA PYDANTIC

**Ubicación**: `app/schemas/notificacion_whatsapp.py`

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class NotificacionWhatsAppResponse(BaseModel):
    id: int
    cita_id: int
    paciente_id: int
    numero_destino: str
    mensaje_enviado: str
    estado: str
    fecha_envio: Optional[datetime] = None
    whatsapp_message_id: Optional[str] = None
    error_mensaje: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class EnvioManualRequest(BaseModel):
    cita_id: int
```

Actualizar `app/schemas/__init__.py`:

```python
from .notificacion_whatsapp import NotificacionWhatsAppResponse, EnvioManualRequest
```

---

## 🚀 PASO 6: CREAR SERVICIO WHATSAPP

**Ubicación**: `app/services/whatsapp_service.py`

```python
import httpx
from sqlalchemy.orm import Session
from app.models import NotificacionWhatsApp, Cita
from app.utils import utcnow
import logging

logger = logging.getLogger(__name__)

class WhatsAppService:
    def __init__(self, db: Session, api_url: str, phone_id: str, token: str):
        self.db = db
        self.api_url = api_url
        self.phone_id = phone_id
        self.token = token

    def _formatear_mensaje(self, cita: Cita) -> str:
        """Genera el mensaje según el formato de la imagen"""
        paciente = cita.paciente
        profesional = cita.profesional

        fecha_str = cita.fecha_hora.strftime("%d/%m")
        hora_str = cita.fecha_hora.strftime("%H:%M")

        profesional_nombre = profesional.nombre_completo if profesional else "No especificado"
        especialidad = profesional.especialidad if profesional and profesional.especialidad else "General"

        # Valores fijos por ahora - luego puedes obtenerlos de la BD
        hospital_nombre = "Hospital General"
        sede_nombre = "Sede Central"
        sede_direccion = "Dirección de la sede"

        mensaje = f"""Hospital {hospital_nombre}

Hola {paciente.apellido.upper()}, {paciente.nombre.upper()}

Te recordamos que tenés un Turno en {hospital_nombre}

👥 Profesional: {profesional_nombre.upper()}
📋 Especialidad: {especialidad.upper()}
🏥 Sede: {sede_nombre}, Dirección: {sede_direccion}
📅 Fecha: {fecha_str}
🕐 Hora: {hora_str}"""

        return mensaje

    async def enviar_mensaje(self, numero: str, mensaje: str):
        """Envía mensaje por WhatsApp Business API"""
        numero_limpio = numero.replace("+", "").replace(" ", "").replace("-", "")

        url = f"{self.api_url}/{self.phone_id}/messages"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": numero_limpio,
            "type": "text",
            "text": {"body": mensaje}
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
        except Exception as e:
            logger.error(f"Error al enviar WhatsApp: {str(e)}")
            return {"success": False, "error": str(e)}

    async def enviar_notificacion_cita(self, cita_id: int):
        """Envía notificación de WhatsApp para una cita"""
        cita = self.db.query(Cita).filter(Cita.id == cita_id).first()

        if not cita:
            raise ValueError(f"Cita {cita_id} no encontrada")

        if not cita.paciente.whatsapp:
            raise ValueError(f"Paciente no tiene WhatsApp configurado")

        mensaje = self._formatear_mensaje(cita)

        # Crear notificación
        notificacion = NotificacionWhatsApp(
            cita_id=cita.id,
            paciente_id=cita.paciente.id,
            numero_destino=cita.paciente.whatsapp,
            mensaje_enviado=mensaje,
            estado="PENDIENTE"
        )
        self.db.add(notificacion)
        self.db.commit()
        self.db.refresh(notificacion)

        # Enviar
        resultado = await self.enviar_mensaje(cita.paciente.whatsapp, mensaje)

        # Actualizar estado
        if resultado["success"]:
            notificacion.estado = "ENVIADO"
            notificacion.fecha_envio = utcnow()
            notificacion.whatsapp_message_id = resultado.get("message_id")
        else:
            notificacion.estado = "ERROR"
            notificacion.error_mensaje = resultado.get("error", "Error desconocido")

        self.db.commit()
        self.db.refresh(notificacion)

        return notificacion
```

---

## 🌐 PASO 7: CREAR ENDPOINT

**Ubicación**: `app/routes/notificaciones.py`

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from config.database import get_db
from app.models import Usuario
from app.schemas import NotificacionWhatsAppResponse, EnvioManualRequest
from app.auth import get_current_user
from app.services.whatsapp_service import WhatsAppService
import os

router = APIRouter(prefix="/notificaciones", tags=["Notificaciones"])

@router.post("/enviar", response_model=NotificacionWhatsAppResponse)
async def enviar_notificacion(
    data: EnvioManualRequest,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Envía notificación de WhatsApp para una cita"""

    # Configuración desde variables de entorno
    api_url = os.getenv("WHATSAPP_API_URL", "https://graph.facebook.com/v18.0")
    phone_id = os.getenv("WHATSAPP_PHONE_ID", "")
    token = os.getenv("WHATSAPP_TOKEN", "")

    if not phone_id or not token:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="WhatsApp no configurado"
        )

    try:
        service = WhatsAppService(db, api_url, phone_id, token)
        notificacion = await service.enviar_notificacion_cita(data.cita_id)
        return notificacion
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )
```

---

## ⚙️ PASO 8: REGISTRAR RUTA EN `main.py`

Agregar:

```python
from app.routes import notificaciones

app.include_router(notificaciones.router, prefix="/api")
```

---

## 🔑 PASO 9: CONFIGURAR `.env`

Agregar al archivo `.env`:

```bash
WHATSAPP_API_URL=https://graph.facebook.com/v18.0
WHATSAPP_PHONE_ID=tu_phone_id_aqui
WHATSAPP_TOKEN=tu_token_aqui
```

---

## 📦 PASO 10: INSTALAR DEPENDENCIA

```bash
pip install httpx
```

---

## 🧪 PASO 11: PROBAR

### 1. Agregar WhatsApp a un paciente:

```sql
UPDATE pacientes
SET whatsapp = '+5493512345678'
WHERE id = 1;
```

### 2. Hacer login:

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@clinica.com", "password": "tu_password"}'
```

### 3. Enviar mensaje:

```bash
curl -X POST "http://localhost:8000/api/notificaciones/enviar" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TU_TOKEN" \
  -d '{"cita_id": 1}'
```

---

## ✅ CHECKLIST FINAL

```
[ ] 1. Ejecutar SQL para modificar BD
[ ] 2. Crear notificacion_whatsapp.py en models
[ ] 3. Actualizar paciente.py (agregar campo whatsapp)
[ ] 4. Actualizar models/__init__.py
[ ] 5. Crear notificacion_whatsapp.py en schemas
[ ] 6. Actualizar schemas/__init__.py
[ ] 7. Crear whatsapp_service.py
[ ] 8. Crear notificaciones.py en routes
[ ] 9. Registrar ruta en main.py
[ ] 10. Configurar .env
[ ] 11. Instalar httpx
[ ] 12. Agregar whatsapp a un paciente
[ ] 13. Probar envío
```

---

## 🎯 RESULTADO

Tendrás un endpoint:

```
POST /api/notificaciones/enviar
Body: {"cita_id": 1}
```

Que enviará un mensaje de WhatsApp con el formato:

```
Hospital General

Hola APELLIDO, NOMBRE

Te recordamos que tenés un Turno en Hospital General

👥 Profesional: NOMBRE PROFESIONAL
📋 Especialidad: ESPECIALIDAD
🏥 Sede: Sede Central, Dirección: Dirección de la sede
📅 Fecha: 15/05
🕐 Hora: 08:11
```

---

**TIEMPO ESTIMADO: 2-3 HORAS**

**¿Empezamos?** 🚀
