# Módulo de Agenda Médica / Citas

## Descripción General

Sistema completo de gestión de citas médicas odontológicas integrado al sistema de historias clínicas. Permite agendar, consultar, modificar y cancelar citas con validación de conflictos de horarios y sistema de seguimiento de estados.

---

## Características Principales

### 1. Gestión Completa de Citas (CRUD)
- **Crear**: Agendar nuevas citas con validación de disponibilidad
- **Leer**: Consultar citas individuales o listados con filtros
- **Actualizar**: Modificar fecha, hora, duración, motivo y estado
- **Eliminar**: Cancelación con registro de motivo y auditoría

### 2. Validación de Conflictos
- Detección automática de citas superpuestas para el mismo profesional
- Verificación en tiempo real al crear o modificar citas
- Respuesta HTTP 409 Conflict con información detallada del conflicto

### 3. Estados de Cita
- **Pendiente**: Cita agendada esperando confirmación
- **Confirmada**: Cita confirmada por el paciente/sistema
- **En curso**: Cita en proceso de atención
- **Completada**: Cita finalizada exitosamente
- **Cancelada**: Cita cancelada con registro de motivo
- **No asistió**: Paciente no se presentó a la cita

### 4. Sistema de Recordatorios
- Campo `recordatorio_enviado` para marcar envíos
- Campo `fecha_recordatorio` para registrar cuando se envió
- Propiedad `requiere_recordatorio` para identificar citas que necesitan recordatorio

### 5. Calendario y Disponibilidad
- Endpoint de calendario con formato compatible con librerías de calendario
- Consulta de disponibilidad de profesionales por fecha
- Generación de slots disponibles cada 30 minutos (8:00 - 20:00)

### 6. Estadísticas y Reportes
- Total de citas por estado
- Citas del día, semana y mes
- Métricas de asistencia y cancelaciones

---

## Estructura de Archivos Creados

### Backend - Modelo
```
backend/app/models/cita.py
```
- Modelo SQLAlchemy `Cita` con todos los campos necesarios
- Enum `EstadoCita` con los estados posibles
- Propiedades calculadas: `fecha_hora_fin`, `esta_en_pasado`, `puede_cancelarse`, `requiere_recordatorio`
- Relaciones con `Paciente`, `Profesional` y `Usuario`

### Backend - Schemas
```
backend/app/schemas/cita.py
```
- `CitaCreate`: Schema para crear citas con validaciones
- `CitaUpdate`: Schema para actualizar citas
- `CitaResponse`: Schema completo de respuesta con relaciones
- `CitaListResponse`: Schema resumido para listados
- `CitaCancelar`: Schema para cancelación con motivo
- `CitaCalendarioResponse`: Formato para vista de calendario
- `DisponibilidadResponse`: Respuesta de disponibilidad de profesionales
- `EstadisticasCitas`: Schema de estadísticas

### Backend - Routes/API
```
backend/app/routes/citas.py
```

**Endpoints principales:**

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/citas` | Listar citas con filtros |
| GET | `/api/citas/{id}` | Obtener detalle de cita |
| POST | `/api/citas` | Crear nueva cita |
| PUT | `/api/citas/{id}` | Actualizar cita |
| DELETE | `/api/citas/{id}` | Eliminar cita (uso con precaución) |
| GET | `/api/citas/estadisticas` | Obtener estadísticas |
| GET | `/api/citas/calendario` | Vista de calendario |
| GET | `/api/citas/disponibilidad/{profesional_id}` | Horarios disponibles |
| POST | `/api/citas/{id}/cancelar` | Cancelar cita |
| POST | `/api/citas/{id}/confirmar` | Confirmar cita |
| POST | `/api/citas/{id}/completar` | Marcar como completada |

### Frontend - Templates
```
backend/templates/citas_lista.html
backend/templates/cita_nuevo.html
backend/templates/cita_detalle.html
backend/templates/cita_editar.html
```

**Rutas frontend:**

| Ruta | Template | Descripción |
|------|----------|-------------|
| `/turnos` | citas_lista.html | Lista de citas con filtros |
| `/turnos/nuevo` | cita_nuevo.html | Formulario crear cita |
| `/turnos/{id}` | cita_detalle.html | Ver detalle de cita |
| `/turnos/{id}/editar` | cita_editar.html | Editar cita |

### Base de Datos
```
backend/migrations/001_create_citas_table.sql
```
Script SQL completo para crear la tabla `citas` con:
- Todos los campos necesarios
- Índices optimizados para consultas
- Claves foráneas con integridad referencial
- Constraints de validación
- Triggers opcionales para auditoría

---

## Instalación y Configuración

### 1. Ejecutar Migración de Base de Datos

```bash
# Conectarse a MySQL
mysql -u root -p odontologia_hc

# Ejecutar el script de migración
source D:/pj2026/historias_clinicas_3/backend/migrations/001_create_citas_table.sql
```

**O usando el ORM (recomendado):**

```bash
# Iniciar el servidor - SQLAlchemy creará las tablas automáticamente
cd D:/pj2026/historias_clinicas_3/backend
python main.py
```

### 2. Verificar Instalación

```bash
# Verificar que la tabla se creó correctamente
mysql -u root -p odontologia_hc -e "DESCRIBE citas;"

# Verificar índices
mysql -u root -p odontologia_hc -e "SHOW INDEX FROM citas;"
```

### 3. Reiniciar Servidor

```bash
cd D:/pj2026/historias_clinicas_3/backend
python main.py
```

El módulo estará disponible en:
- **API**: http://localhost:8000/api/citas
- **Frontend**: http://localhost:8000/turnos
- **Documentación**: http://localhost:8000/docs

---

## Uso del API

### Ejemplo 1: Crear una Cita

```bash
curl -X POST "http://localhost:8000/api/citas" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paciente_id": 1,
    "profesional_id": 1,
    "fecha_hora": "2025-11-25T10:00:00",
    "duracion_minutos": 30,
    "motivo": "Control odontológico",
    "notas": "Primera consulta del paciente"
  }'
```

### Ejemplo 2: Listar Citas con Filtros

```bash
# Citas de un profesional en una fecha específica
curl -X GET "http://localhost:8000/api/citas?profesional_id=1&fecha_desde=2025-11-25&fecha_hasta=2025-11-25" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Buscar por nombre de paciente
curl -X GET "http://localhost:8000/api/citas?buscar=Juan" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filtrar por estado
curl -X GET "http://localhost:8000/api/citas?estado=pendiente" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Ejemplo 3: Verificar Disponibilidad

```bash
curl -X GET "http://localhost:8000/api/citas/disponibilidad/1?fecha=2025-11-25&duracion_minutos=30" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Ejemplo 4: Cancelar una Cita

```bash
curl -X POST "http://localhost:8000/api/citas/5/cancelar" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "motivo_cancelacion": "El paciente solicitó reprogramar por motivos personales"
  }'
```

### Ejemplo 5: Obtener Estadísticas

```bash
curl -X GET "http://localhost:8000/api/citas/estadisticas" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Respuesta esperada:**
```json
{
  "total": 150,
  "pendientes": 12,
  "confirmadas": 8,
  "completadas": 120,
  "canceladas": 8,
  "no_asistio": 2,
  "hoy": 5,
  "esta_semana": 25,
  "este_mes": 98
}
```

---

## Validaciones Implementadas

### Validación de Conflictos de Horario

La función `verificar_conflicto_cita()` valida tres escenarios:

1. **Nueva cita comienza durante una existente**
   ```
   Existente: [09:00 - 10:00]
   Nueva:     [09:30 - 10:30] ❌ CONFLICTO
   ```

2. **Nueva cita termina durante una existente**
   ```
   Existente: [09:00 - 10:00]
   Nueva:     [08:30 - 09:30] ❌ CONFLICTO
   ```

3. **Nueva cita engloba completamente una existente**
   ```
   Existente: [09:30 - 10:00]
   Nueva:     [09:00 - 10:30] ❌ CONFLICTO
   ```

### Validaciones en Schemas Pydantic

**CitaCreate:**
- `duracion_minutos`: Entre 15 y 240 minutos
- `fecha_hora`: Debe ser futura (mayor a la fecha/hora actual)

**CitaUpdate:**
- `duracion_minutos`: Entre 15 y 240 minutos (si se proporciona)

### Validaciones en Base de Datos

**Constraints SQL:**
- `chk_duracion_minutos`: Duración entre 15 y 240 minutos
- `chk_fecha_cancelacion`: Si estado es 'cancelada', debe tener fecha de cancelación

---

## Esquema de Base de Datos

```sql
citas
├── id (PK, AUTO_INCREMENT)
├── paciente_id (FK -> pacientes.id, CASCADE)
├── profesional_id (FK -> profesionales.id, RESTRICT)
├── fecha_hora (DATETIME, INDEXED)
├── duracion_minutos (INT, DEFAULT 30)
├── motivo (VARCHAR 255, NULL)
├── notas (TEXT, NULL)
├── estado (ENUM, DEFAULT 'pendiente', INDEXED)
├── recordatorio_enviado (BOOLEAN, DEFAULT FALSE)
├── fecha_recordatorio (DATETIME, NULL)
├── motivo_cancelacion (VARCHAR 255, NULL)
├── cancelado_por_id (FK -> usuarios.id, SET NULL)
├── fecha_cancelacion (DATETIME, NULL)
├── creado_en (DATETIME, AUTO)
└── actualizado_en (DATETIME, AUTO)
```

**Índices:**
- `idx_paciente`: paciente_id
- `idx_profesional`: profesional_id
- `idx_fecha_hora`: fecha_hora
- `idx_estado`: estado
- `idx_fecha_paciente`: (fecha_hora, paciente_id)
- `idx_fecha_profesional`: (fecha_hora, profesional_id)
- `idx_disponibilidad`: (profesional_id, fecha_hora, estado)
- `idx_reportes`: (estado, fecha_hora)

---

## Integración con Otros Módulos

### Pacientes
- Relación: `Paciente.citas` (backref)
- Al eliminar un paciente, se eliminan sus citas (CASCADE)

### Profesionales
- Relación: `Profesional.citas` (backref)
- Al intentar eliminar un profesional con citas, se genera error (RESTRICT)

### Usuarios
- Registro de quien canceló la cita
- Autenticación requerida en todos los endpoints (JWT)

---

## Características Futuras (Roadmap)

### Fase 2: Sistema de Recordatorios Automatizado
- [ ] Integración con servicio de email (SMTP)
- [ ] Integración con WhatsApp Business API
- [ ] Integración con servicio de SMS (Twilio)
- [ ] Configuración de horarios de recordatorio (48h, 24h, 2h antes)
- [ ] Registro de intentos de envío y respuestas

### Fase 3: Citas Periódicas/Recurrentes
- [ ] Tabla `citas_series` para agrupar citas recurrentes
- [ ] Configuración de recurrencia (diaria, semanal, mensual)
- [ ] Fecha de fin de serie
- [ ] Opciones de actualización: solo esta cita, esta y futuras, todas

### Fase 4: Salas/Consultorios
- [ ] Asignación de sala a la cita
- [ ] Validación de conflictos de sala
- [ ] Vista de ocupación por sala

### Fase 5: Lista de Espera
- [ ] Registro de pacientes en espera
- [ ] Notificación automática cuando se libera un horario
- [ ] Priorización de urgencias

### Fase 6: Reportes Avanzados
- [ ] Reporte de asistencia por profesional
- [ ] Reporte de tiempos muertos
- [ ] Análisis de motivos de cancelación
- [ ] Proyección de ingresos por citas agendadas

---

## Troubleshooting

### Error: "Cita con ID X no encontrada"
- Verificar que el ID exista en la base de datos
- Verificar permisos del usuario para acceder a esa cita

### Error: "El profesional ya tiene una cita agendada"
- Conflicto de horario detectado
- Revisar la disponibilidad del profesional con el endpoint `/disponibilidad`
- Ajustar la fecha/hora de la nueva cita

### Error: "La duración debe estar entre 15 y 240 minutos"
- Validación de Pydantic activa
- Ajustar el valor de `duracion_minutos` al rango permitido

### Error: "La fecha de la cita debe ser futura"
- No se permiten citas en el pasado
- Verificar que la fecha/hora sea mayor a la actual

### Citas no aparecen en el frontend
1. Verificar que el token JWT sea válido
2. Abrir DevTools (F12) y revisar errores en Console
3. Verificar que los endpoints API respondan correctamente
4. Limpiar caché del navegador

---

## Soporte Técnico

Para reportar bugs o solicitar nuevas funcionalidades, contactar al equipo de desarrollo o crear un issue en el repositorio del proyecto.

---

## Changelog

### v1.0.0 (2025-11-22)
- Implementación inicial del módulo de citas
- CRUD completo de citas
- Validación de conflictos de horarios
- Sistema de estados (6 estados)
- Endpoints de calendario y disponibilidad
- Estadísticas básicas
- Templates frontend con Alpine.js
- Integración con módulos de Pacientes y Profesionales
