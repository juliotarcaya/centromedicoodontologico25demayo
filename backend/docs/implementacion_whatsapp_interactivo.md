# IMPLEMENTACIÓN WHATSAPP INTERACTIVO
**Sistema de Notificaciones de Citas Médicas por WhatsApp**

---

## 📋 ANÁLISIS DEL SISTEMA ACTUAL

**Estado encontrado:**
- ✅ Modelo `Cita` con campos básicos de recordatorio (`recordatorio_enviado`, `fecha_recordatorio`)
- ✅ Estados de cita: PENDIENTE, CONFIRMADA, EN_CURSO, COMPLETADA, CANCELADA, NO_ASISTIO
- ✅ Modelo `Paciente` con campo `telefono` genérico
- ✅ Modelo `Consultorio` con información de sede
- ❌ **NO existe** campo específico para WhatsApp en Paciente
- ❌ **NO existe** sistema de tracking de notificaciones enviadas
- ❌ **NO existe** sistema de plantillas de mensajes
- ❌ **NO existe** gestión de respuestas interactivas

---

## 🗄️ DISEÑO DE BASE DE DATOS

### 1. **Modificaciones en tabla `pacientes`**

```sql
-- Agregar columna para WhatsApp
ALTER TABLE pacientes
ADD COLUMN whatsapp VARCHAR(30) NULL,
ADD COLUMN acepta_notificaciones_whatsapp BOOLEAN DEFAULT TRUE;

-- Índice para búsquedas rápidas
CREATE INDEX idx_pacientes_whatsapp ON pacientes(whatsapp);
```

### 2. **Nueva tabla: `notificaciones_whatsapp`**

```sql
CREATE TABLE notificaciones_whatsapp (
    id SERIAL PRIMARY KEY,

    -- Relaciones
    cita_id INTEGER NOT NULL REFERENCES citas(id) ON DELETE CASCADE,
    paciente_id INTEGER NOT NULL REFERENCES pacientes(id) ON DELETE CASCADE,

    -- Información del mensaje
    tipo_notificacion VARCHAR(50) NOT NULL, -- 'RECORDATORIO', 'CONFIRMACION', 'CANCELACION', 'REPROGRAMACION'
    numero_destino VARCHAR(30) NOT NULL,
    mensaje_enviado TEXT NOT NULL,
    plantilla_usada VARCHAR(100) NULL,

    -- Estado del envío
    estado VARCHAR(50) NOT NULL DEFAULT 'PENDIENTE', -- 'PENDIENTE', 'ENVIADO', 'ENTREGADO', 'LEIDO', 'ERROR', 'RESPONDIDO'
    fecha_programada TIMESTAMP NOT NULL,
    fecha_enviado TIMESTAMP NULL,
    fecha_entregado TIMESTAMP NULL,
    fecha_leido TIMESTAMP NULL,
    fecha_respondido TIMESTAMP NULL,

    -- Información de WhatsApp API
    whatsapp_message_id VARCHAR(255) NULL, -- ID del mensaje en WhatsApp
    whatsapp_status VARCHAR(50) NULL,      -- Status de WhatsApp API
    error_mensaje TEXT NULL,
    error_codigo VARCHAR(50) NULL,

    -- Respuesta del usuario
    respuesta_usuario VARCHAR(50) NULL,    -- 'CONFIRMADO', 'CANCELADO', 'OTRO'
    respuesta_texto TEXT NULL,             -- Texto de la respuesta si hay

    -- Intentos de envío
    intentos_envio INTEGER DEFAULT 0,
    ultimo_intento TIMESTAMP NULL,

    -- Auditoría
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_notificacion_cita FOREIGN KEY (cita_id) REFERENCES citas(id),
    CONSTRAINT fk_notificacion_paciente FOREIGN KEY (paciente_id) REFERENCES pacientes(id)
);

-- Índices
CREATE INDEX idx_notif_whatsapp_cita ON notificaciones_whatsapp(cita_id);
CREATE INDEX idx_notif_whatsapp_estado ON notificaciones_whatsapp(estado);
CREATE INDEX idx_notif_whatsapp_fecha_prog ON notificaciones_whatsapp(fecha_programada);
CREATE INDEX idx_notif_whatsapp_msg_id ON notificaciones_whatsapp(whatsapp_message_id);
```

### 3. **Nueva tabla: `plantillas_whatsapp`**

```sql
CREATE TABLE plantillas_whatsapp (
    id SERIAL PRIMARY KEY,

    nombre VARCHAR(100) NOT NULL UNIQUE,
    codigo VARCHAR(100) NOT NULL UNIQUE,  -- Código en WhatsApp Business API
    tipo VARCHAR(50) NOT NULL,             -- 'RECORDATORIO', 'CONFIRMACION', etc.

    -- Contenido
    mensaje_template TEXT NOT NULL,        -- Template con variables {nombre}, {fecha}, etc.
    idioma VARCHAR(10) DEFAULT 'es',

    -- Configuración
    requiere_aprobacion BOOLEAN DEFAULT FALSE,
    estado_aprobacion VARCHAR(50) DEFAULT 'APROBADO',

    -- Botones interactivos
    tiene_botones BOOLEAN DEFAULT FALSE,
    botones_config JSON NULL,  -- Configuración de botones en formato JSON

    -- Control
    activo BOOLEAN DEFAULT TRUE,

    -- Auditoría
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Datos iniciales
INSERT INTO plantillas_whatsapp (nombre, codigo, tipo, mensaje_template, tiene_botones, botones_config) VALUES
('Recordatorio Turno', 'recordatorio_turno_v1', 'RECORDATORIO',
'Hola {paciente_nombre}

Te recordamos que tenés un Turno en {hospital_nombre}

👥 Profesional: {profesional_nombre}
📋 Especialidad: {especialidad}
🏥 Sede: {sede_nombre}, Dirección: {sede_direccion}
📅 Fecha: {fecha}
🕐 Hora: {hora}',
TRUE,
'{"buttons": [{"type": "reply", "text": "Confirmo Asistencia"}, {"type": "reply", "text": "Cancelar Turno"}]}'
);
```

### 4. **Nueva tabla: `respuestas_whatsapp`**

```sql
CREATE TABLE respuestas_whatsapp (
    id SERIAL PRIMARY KEY,

    notificacion_id INTEGER NOT NULL REFERENCES notificaciones_whatsapp(id) ON DELETE CASCADE,
    cita_id INTEGER NOT NULL REFERENCES citas(id) ON DELETE CASCADE,

    -- Información de respuesta
    numero_origen VARCHAR(30) NOT NULL,
    whatsapp_message_id VARCHAR(255) NOT NULL,
    tipo_respuesta VARCHAR(50),  -- 'BUTTON', 'TEXT', 'MEDIA'
    contenido TEXT NOT NULL,

    -- Procesamiento
    procesado BOOLEAN DEFAULT FALSE,
    accion_tomada VARCHAR(100) NULL,  -- 'CITA_CONFIRMADA', 'CITA_CANCELADA', 'IGNORADO'

    -- Auditoría
    fecha_recibido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_procesado TIMESTAMP NULL,

    CONSTRAINT fk_respuesta_notificacion FOREIGN KEY (notificacion_id) REFERENCES notificaciones_whatsapp(id)
);

-- Índices
CREATE INDEX idx_respuestas_notif ON respuestas_whatsapp(notificacion_id);
CREATE INDEX idx_respuestas_procesado ON respuestas_whatsapp(procesado);
```

### 5. **Nueva tabla: `configuracion_whatsapp`**

```sql
CREATE TABLE configuracion_whatsapp (
    id SERIAL PRIMARY KEY,

    clave VARCHAR(100) NOT NULL UNIQUE,
    valor TEXT NOT NULL,
    descripcion TEXT NULL,
    tipo VARCHAR(50) DEFAULT 'STRING',  -- 'STRING', 'INTEGER', 'BOOLEAN', 'JSON'

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Configuraciones iniciales
INSERT INTO configuracion_whatsapp (clave, valor, descripcion, tipo) VALUES
('WHATSAPP_API_URL', 'https://graph.facebook.com/v18.0', 'URL base de WhatsApp Business API', 'STRING'),
('WHATSAPP_PHONE_ID', '', 'ID del teléfono de WhatsApp Business', 'STRING'),
('WHATSAPP_TOKEN', '', 'Token de acceso de WhatsApp Business API', 'STRING'),
('WHATSAPP_WEBHOOK_VERIFY_TOKEN', '', 'Token de verificación del webhook', 'STRING'),
('HORAS_ANTICIPACION_RECORDATORIO', '24', 'Horas de anticipación para enviar recordatorio', 'INTEGER'),
('HORAS_MINIMAS_RECORDATORIO', '2', 'Horas mínimas antes de la cita para enviar', 'INTEGER'),
('REINTENTOS_MAXIMOS', '3', 'Máximo número de reintentos de envío', 'INTEGER'),
('ACTIVO', 'false', 'Sistema de WhatsApp activado', 'BOOLEAN');
```

---

## 🏗️ ARQUITECTURA DE INTEGRACIÓN CON WHATSAPP

### **Opciones de integración:**

#### **Opción 1: WhatsApp Business API (Meta) - RECOMENDADA**
- ✅ Oficial de Meta
- ✅ Botones interactivos nativos
- ✅ Plantillas aprobadas
- ✅ Webhooks para respuestas
- ✅ Estado de entrega y lectura
- ❌ Requiere aprobación de cuenta Business
- ❌ Costo por conversación

#### **Opción 2: Twilio WhatsApp API**
- ✅ Fácil implementación
- ✅ Sandbox para pruebas
- ✅ Documentación excelente
- ✅ Soporte de plantillas
- ❌ Costo adicional
- ❌ Depende de tercero

#### **Opción 3: Baileys (biblioteca Node.js)**
- ✅ Gratuito
- ✅ No requiere API oficial
- ❌ Contra términos de WhatsApp
- ❌ Riesgo de bloqueo
- ❌ No recomendado para producción

---

### **Arquitectura propuesta (WhatsApp Business API):**

```
┌─────────────────────────────────────────────────────────────────┐
│                         SISTEMA BACKEND                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐      ┌─────────────────┐     ┌─────────────┐ │
│  │   FastAPI    │─────▶│  Scheduler Job  │────▶│  WhatsApp   │ │
│  │   Routes     │      │  (APScheduler)  │     │  Service    │ │
│  │              │      │                 │     │             │ │
│  │ - Citas      │      │ - Cada 5 min    │     │ - Envío     │ │
│  │ - Notif.     │      │ - Detecta       │     │ - Tracking  │ │
│  │ - Config     │      │   pendientes    │     │ - Plantillas│ │
│  └──────┬───────┘      └────────┬────────┘     └──────┬──────┘ │
│         │                       │                     │        │
│         │                       ▼                     │        │
│         │              ┌─────────────────┐            │        │
│         │              │   Base Datos    │            │        │
│         │              │                 │            │        │
│         └─────────────▶│ - citas         │◀───────────┘        │
│                        │ - notificaciones│                     │
│                        │ - plantillas    │                     │
│                        │ - respuestas    │                     │
│                        └────────┬────────┘                     │
│                                 │                              │
└─────────────────────────────────┼──────────────────────────────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │  WhatsApp Business API    │
                    │  (Meta / Twilio)          │
                    │                           │
                    │  - Envío mensajes         │
                    │  - Plantillas aprobadas   │
                    │  - Webhooks respuestas    │
                    │  - Estado entrega         │
                    └─────────────┬─────────────┘
                                  │
                                  ▼
                         ┌────────────────┐
                         │   WhatsApp     │
                         │   Paciente     │
                         │                │
                         │  [Confirmo]    │
                         │  [Cancelar]    │
                         └────────────────┘
```

---

### **Componentes de la arquitectura:**

#### 1. **WhatsApp Service** (`app/services/whatsapp_service.py`)
```python
class WhatsAppService:
    - enviar_notificacion(cita_id, tipo)
    - enviar_mensaje_plantilla(template, variables, numero)
    - procesar_webhook_respuesta(payload)
    - actualizar_estado_mensaje(whatsapp_message_id, estado)
    - obtener_plantilla(tipo)
    - validar_numero_whatsapp(numero)
```

#### 2. **Notification Scheduler** (`app/services/notification_scheduler.py`)
```python
class NotificationScheduler:
    - detectar_citas_para_notificar()
    - programar_notificacion(cita_id)
    - enviar_notificaciones_pendientes()
    - reintentar_notificaciones_fallidas()
```

#### 3. **Response Processor** (`app/services/response_processor.py`)
```python
class ResponseProcessor:
    - procesar_confirmacion(respuesta_id)
    - procesar_cancelacion(respuesta_id)
    - actualizar_estado_cita(cita_id, nuevo_estado)
```

#### 4. **Nuevos endpoints API:**
```
POST   /api/whatsapp/webhook          - Recibir respuestas de WhatsApp
GET    /api/whatsapp/webhook          - Verificación de webhook
POST   /api/notificaciones/enviar     - Enviar notificación manual
GET    /api/notificaciones/{cita_id}  - Ver notificaciones de una cita
POST   /api/plantillas                - Crear plantilla
GET    /api/plantillas                - Listar plantillas
```

---

## 📝 PLAN DE IMPLEMENTACIÓN COMPLETO

### **FASE 1: Preparación de Base de Datos** (1-2 días)

#### Paso 1.1: Crear migration de base de datos
```bash
# Crear archivo de migración
alembic revision -m "add_whatsapp_notification_system"
```

#### Paso 1.2: Aplicar cambios en BD
- ✅ Ejecutar ALTER TABLE en `pacientes`
- ✅ Crear tabla `notificaciones_whatsapp`
- ✅ Crear tabla `plantillas_whatsapp`
- ✅ Crear tabla `respuestas_whatsapp`
- ✅ Crear tabla `configuracion_whatsapp`
- ✅ Insertar datos iniciales en plantillas y configuración

```bash
# Aplicar migración
alembic upgrade head
```

---

### **FASE 2: Modelos SQLAlchemy** (1 día)

#### Paso 2.1: Crear modelos Python
```
app/models/notificacion_whatsapp.py
app/models/plantilla_whatsapp.py
app/models/respuesta_whatsapp.py
app/models/configuracion_whatsapp.py
```

#### Paso 2.2: Actualizar modelo Paciente
```python
# Agregar campos:
whatsapp = Column(String(30), nullable=True)
acepta_notificaciones_whatsapp = Column(Boolean, default=True)

# Agregar relationship:
notificaciones = relationship("NotificacionWhatsApp", back_populates="paciente")
```

#### Paso 2.3: Actualizar modelo Cita
```python
# Agregar relationship:
notificaciones = relationship("NotificacionWhatsApp", back_populates="cita")
```

---

### **FASE 3: Schemas Pydantic** (1 día)

#### Paso 3.1: Crear schemas de notificaciones
```
app/schemas/notificacion_whatsapp.py:
  - NotificacionWhatsAppCreate
  - NotificacionWhatsAppResponse
  - NotificacionWhatsAppList
  - EstadoNotificacion (Enum)
```

#### Paso 3.2: Crear schemas de plantillas
```
app/schemas/plantilla_whatsapp.py:
  - PlantillaWhatsAppCreate
  - PlantillaWhatsAppUpdate
  - PlantillaWhatsAppResponse
```

#### Paso 3.3: Crear schemas de respuestas
```
app/schemas/respuesta_whatsapp.py:
  - RespuestaWhatsAppCreate
  - RespuestaWhatsAppResponse
  - WebhookWhatsApp (para recibir de Meta)
```

---

### **FASE 4: Servicio WhatsApp** (2-3 días)

#### Paso 4.1: Crear `WhatsAppService`
```python
# app/services/whatsapp_service.py

Funcionalidades:
1. Conectar con WhatsApp Business API
2. Enviar mensajes con plantillas
3. Enviar botones interactivos
4. Gestionar tokens de acceso
5. Manejar errores de API
6. Tracking de estado de mensajes
```

#### Paso 4.2: Crear cliente HTTP para WhatsApp API
```python
# Usar httpx o requests
# Implementar:
- Autenticación con token
- Retry logic
- Timeout handling
- Error parsing
```

#### Paso 4.3: Implementar sistema de plantillas
```python
def renderizar_plantilla(template: str, variables: dict) -> str:
    """
    Reemplaza variables en template:
    {paciente_nombre} → "JULIO CESAR TARCAYA"
    {fecha} → "15/05"
    {hora} → "08:11"
    """
```

---

### **FASE 5: Scheduler de Notificaciones** (2 días)

#### Paso 5.1: Instalar APScheduler
```bash
pip install apscheduler
```

#### Paso 5.2: Crear `NotificationScheduler`
```python
# app/services/notification_scheduler.py

from apscheduler.schedulers.asyncio import AsyncIOScheduler

class NotificationScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    async def detectar_citas_pendientes(self):
        """
        Ejecutar cada 5 minutos:
        1. Buscar citas en las próximas 24-48h
        2. Verificar que no se haya enviado notificación
        3. Crear registro en notificaciones_whatsapp
        """

    async def enviar_notificaciones_programadas(self):
        """
        Ejecutar cada 1 minuto:
        1. Buscar notificaciones con estado PENDIENTE
        2. Verificar que fecha_programada <= ahora
        3. Llamar a WhatsAppService.enviar_notificacion()
        4. Actualizar estado a ENVIADO o ERROR
        """

    async def reintentar_fallidas(self):
        """
        Ejecutar cada 10 minutos:
        1. Buscar notificaciones con estado ERROR
        2. Verificar intentos_envio < max_reintentos
        3. Reintentar envío
        """
```

#### Paso 5.3: Integrar scheduler en FastAPI
```python
# main.py

from app.services.notification_scheduler import NotificationScheduler

@app.on_event("startup")
async def startup_event():
    scheduler = NotificationScheduler()
    scheduler.start()
```

---

### **FASE 6: Endpoints API** (2 días)

#### Paso 6.1: Crear rutas de WhatsApp
```python
# app/routes/whatsapp.py

@router.post("/webhook")
async def whatsapp_webhook(payload: dict):
    """Recibir webhooks de WhatsApp Business API"""

@router.get("/webhook")
async def verify_webhook(token: str, challenge: str):
    """Verificación inicial del webhook"""

@router.post("/test-envio")
async def test_envio_manual(cita_id: int):
    """Enviar notificación de prueba"""
```

#### Paso 6.2: Crear rutas de notificaciones
```python
# app/routes/notificaciones.py

@router.get("/cita/{cita_id}")
async def get_notificaciones_cita(cita_id: int):
    """Ver todas las notificaciones de una cita"""

@router.get("/{notificacion_id}")
async def get_notificacion(notificacion_id: int):
    """Ver detalle de una notificación"""

@router.post("/enviar-manual")
async def enviar_notificacion_manual(data: EnvioManual):
    """Enviar notificación manual a un paciente"""
```

#### Paso 6.3: Crear rutas de plantillas
```python
# app/routes/plantillas.py

@router.get("")
async def get_plantillas():
    """Listar plantillas disponibles"""

@router.post("")
async def crear_plantilla(data: PlantillaCreate):
    """Crear nueva plantilla"""

@router.put("/{plantilla_id}")
async def actualizar_plantilla(plantilla_id: int, data: PlantillaUpdate):
    """Actualizar plantilla existente"""
```

---

### **FASE 7: Procesamiento de Respuestas** (2 días)

#### Paso 7.1: Crear `ResponseProcessor`
```python
# app/services/response_processor.py

class ResponseProcessor:
    async def procesar_respuesta(self, respuesta_data: dict):
        """
        1. Guardar respuesta en respuestas_whatsapp
        2. Identificar tipo de respuesta (botón o texto)
        3. Ejecutar acción correspondiente
        """

    async def confirmar_cita(self, cita_id: int):
        """
        1. Cambiar estado de cita a CONFIRMADA
        2. Actualizar notificacion a RESPONDIDO
        3. Registrar acción en audit_log
        """

    async def cancelar_cita(self, cita_id: int, motivo: str):
        """
        1. Cambiar estado de cita a CANCELADA
        2. Registrar motivo_cancelacion
        3. Liberar horario del profesional
        """
```

#### Paso 7.2: Integrar con webhook
```python
# En whatsapp.py

@router.post("/webhook")
async def whatsapp_webhook(payload: dict, db: Session = Depends(get_db)):
    # Validar firma de Meta (seguridad)
    # Extraer tipo de evento
    if payload["entry"][0]["changes"][0]["value"]["messages"]:
        # Es una respuesta de usuario
        await response_processor.procesar_respuesta(payload)

    if payload["entry"][0]["changes"][0]["value"]["statuses"]:
        # Es actualización de estado (enviado, entregado, leído)
        await whatsapp_service.actualizar_estado_mensaje(payload)
```

---

### **FASE 8: Configuración y Seguridad** (1 día)

#### Paso 8.1: Variables de entorno
```bash
# .env

# WhatsApp Business API
WHATSAPP_API_URL=https://graph.facebook.com/v18.0
WHATSAPP_PHONE_ID=tu_phone_id
WHATSAPP_TOKEN=tu_token_de_acceso
WHATSAPP_WEBHOOK_VERIFY_TOKEN=tu_token_secreto

# Configuración notificaciones
HORAS_ANTICIPACION_RECORDATORIO=24
HORAS_MINIMAS_RECORDATORIO=2
REINTENTOS_MAXIMOS=3
```

#### Paso 8.2: Validación de webhooks
```python
import hmac
import hashlib

def validar_firma_webhook(payload: str, signature: str) -> bool:
    """
    Validar que el webhook viene de Meta
    usando el app secret
    """
    expected = hmac.new(
        APP_SECRET.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected, signature)
```

---

### **FASE 9: Testing** (2 días)

#### Paso 9.1: Tests unitarios
```python
# tests/test_whatsapp_service.py
# tests/test_notification_scheduler.py
# tests/test_response_processor.py
```

#### Paso 9.2: Tests de integración
```python
# tests/test_whatsapp_flow.py

async def test_flujo_completo_notificacion():
    # 1. Crear cita
    # 2. Esperar que se programe notificación
    # 3. Simular envío
    # 4. Simular respuesta del paciente
    # 5. Verificar cambio de estado
```

#### Paso 9.3: Testing con Sandbox
- Usar WhatsApp Business API Sandbox
- Probar envío de mensajes
- Probar botones interactivos
- Probar webhooks

---

### **FASE 10: Deployment y Monitoreo** (1 día)

#### Paso 10.1: Configurar webhook público
```bash
# Usar ngrok para desarrollo
ngrok http 8000

# En producción, configurar dominio con HTTPS
https://tu-dominio.com/api/whatsapp/webhook
```

#### Paso 10.2: Registrar webhook en Meta
```bash
# En Facebook Developer Dashboard:
1. Configurar webhook URL
2. Agregar verify token
3. Suscribir a eventos: messages, message_status
```

#### Paso 10.3: Monitoreo
```python
# Implementar logging
import logging

logger = logging.getLogger("whatsapp_notifications")

# Métricas a monitorear:
- Notificaciones enviadas por día
- Tasa de entrega
- Tasa de lectura
- Tasa de respuesta
- Errores de envío
```

---

## 💰 COSTOS ESTIMADOS

### **WhatsApp Business API (Meta)**
- **Conversaciones iniciadas por la empresa**: ~$0.005 - $0.01 USD por mensaje
- **Conversaciones iniciadas por el usuario**: Gratis (primeras 24h)
- **Estimado mensual** (500 notificaciones): $2.50 - $5.00 USD

### **Alternativa: Twilio WhatsApp**
- **Costo por mensaje**: ~$0.005 USD
- **Estimado mensual** (500 notificaciones): $2.50 USD + costos base

---

## 📦 DEPENDENCIAS NECESARIAS

```bash
pip install apscheduler==3.10.4     # Scheduler de tareas
pip install httpx==0.25.0           # Cliente HTTP async
pip install python-dotenv==1.0.0    # Variables de entorno
pip install pydantic-settings        # Configuración
```

---

## ⚠️ CONSIDERACIONES IMPORTANTES

### **1. Aprobación de plantillas**
- Las plantillas de WhatsApp Business API deben ser **aprobadas por Meta**
- Proceso de aprobación: 1-3 días hábiles
- Usar el formato exacto mostrado en la imagen

### **2. Número de teléfono WhatsApp Business**
- Requiere verificación de cuenta empresarial
- El número NO puede ser personal
- Proceso de verificación: 1-2 semanas

### **3. Webhook público con HTTPS**
- Requiere dominio con certificado SSL
- Para desarrollo: usar ngrok o similar
- Para producción: dominio real con HTTPS

### **4. Límites de envío**
- **Cuenta nueva**: 250 conversaciones/24h
- **Cuenta verificada**: 1,000 conversaciones/24h
- **Cuenta con historial**: 10,000+ conversaciones/24h

### **5. Privacidad y consentimiento**
- Agregar campo `acepta_notificaciones_whatsapp` en Paciente
- Solicitar consentimiento explícito
- Permitir opt-out en cualquier momento

---

## 🎯 RECOMENDACIONES

### **Para empezar rápido:**
1. ✅ Usar **Twilio WhatsApp Sandbox** para desarrollo/testing
2. ✅ Migrar a WhatsApp Business API para producción
3. ✅ Implementar primero envío básico, luego botones interactivos

### **Para producción:**
1. ✅ Implementar sistema de cola (Redis/RabbitMQ) para envíos masivos
2. ✅ Agregar rate limiting para no exceder límites de WhatsApp
3. ✅ Implementar monitoring con Prometheus/Grafana
4. ✅ Agregar dashboard de métricas de notificaciones
5. ✅ Backup de mensajes críticos

### **Mejoras futuras:**
- 📌 Notificaciones de resultados de estudios
- 📌 Recordatorios de medicación
- 📌 Encuestas de satisfacción post-consulta
- 📌 Chatbot para consultas frecuentes
- 📌 Integración con asistente virtual

---

## 📊 RESUMEN EJECUTIVO

### **Modificaciones en Base de Datos:**
- ✅ **Modificar** tabla `pacientes`: agregar `whatsapp` y `acepta_notificaciones_whatsapp`
- ✅ **Crear** 4 tablas nuevas: `notificaciones_whatsapp`, `plantillas_whatsapp`, `respuestas_whatsapp`, `configuracion_whatsapp`

### **Archivos nuevos a crear:**
```
app/models/
  ├── notificacion_whatsapp.py
  ├── plantilla_whatsapp.py
  ├── respuesta_whatsapp.py
  └── configuracion_whatsapp.py

app/schemas/
  ├── notificacion_whatsapp.py
  ├── plantilla_whatsapp.py
  └── respuesta_whatsapp.py

app/services/
  ├── whatsapp_service.py
  ├── notification_scheduler.py
  └── response_processor.py

app/routes/
  ├── whatsapp.py
  ├── notificaciones.py
  └── plantillas.py

migrations/
  └── 2025_add_whatsapp_notification_system.py
```

### **Tiempo estimado de desarrollo:**
- **Desarrollo completo**: 12-15 días
- **Testing y ajustes**: 3-5 días
- **Total**: **3-4 semanas**

---

## 📄 FORMATO DE MENSAJE (Según imagen de referencia)

```
Hospital Raúl Ángel Ferreyra

Hola TARCAYA, JULIO CESAR

Te recordamos que tenés un Turno en Hospital Raúl Ángel Ferreyra

👥 Profesional: PALMERO, LUCIA
📋 Especialidad: DERMATOLOGIA
🏥 Sede: Hospital Raúl Ángel Ferreyra, Dirección: Av. Pablo Ricchieri 2200, Córdoba
📅 Fecha: 15/05
🕐 Hora: 08:11

[Confirmo Asistencia]
[Cancelar Turno]
```

### **Variables del template:**
- `{paciente_nombre}`: Nombre completo del paciente
- `{hospital_nombre}`: Nombre del hospital/clínica
- `{profesional_nombre}`: Nombre del profesional
- `{especialidad}`: Especialidad médica
- `{sede_nombre}`: Nombre de la sede
- `{sede_direccion}`: Dirección completa de la sede
- `{fecha}`: Fecha de la cita (formato: DD/MM)
- `{hora}`: Hora de la cita (formato: HH:MM)

---

**Documento generado**: 2025-11-24
**Versión**: 1.0
**Estado**: Pendiente de implementación
