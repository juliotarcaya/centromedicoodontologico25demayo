# Guía de Uso - Módulo de Citas/Turnos

## Instalación y Configuración

### 1. Ejecutar Migración de Base de Datos

```bash
# Conectarse a MySQL
mysql -u root -p odontologia_hc

# Ejecutar el script de migración
source D:\pj2026\historias_clinicas_3\backend\migrations\001_create_citas_table.sql

# Verificar creación
DESCRIBE citas;
SHOW INDEX FROM citas;
```

### 2. Verificar Configuración del Backend

Los archivos ya están configurados correctamente. Solo asegúrese de que el servidor esté corriendo:

```bash
cd D:\pj2026\historias_clinicas_3\backend
python main.py
```

El servidor debería iniciar en `http://localhost:8000`

---

## Uso de la API REST

### Autenticación

Todos los endpoints requieren un token JWT. Primero, obtenga el token:

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "password"}'

# Respuesta
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

Use este token en el header de todas las peticiones:
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

### Ejemplos de Uso de Endpoints

#### 1. Crear una Nueva Cita

```bash
curl -X POST http://localhost:8000/api/citas \
  -H "Authorization: Bearer {TOKEN}" \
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

**Respuesta exitosa (201):**
```json
{
  "id": 1,
  "paciente_id": 1,
  "profesional_id": 1,
  "fecha_hora": "2025-11-25T10:00:00",
  "duracion_minutos": 30,
  "motivo": "Control odontológico",
  "notas": "Primera consulta del paciente",
  "estado": "pendiente",
  "recordatorio_enviado": false,
  "fecha_recordatorio": null,
  "motivo_cancelacion": null,
  "fecha_cancelacion": null,
  "creado_en": "2025-11-22T15:30:00",
  "actualizado_en": null,
  "paciente": {
    "id": 1,
    "nombre": "Juan",
    "apellido": "Pérez",
    "documento": "12345678",
    "telefono": "+5491123456789",
    "email": "juan@example.com"
  },
  "profesional": {
    "id": 1,
    "matricula": "MP12345",
    "especialidad": "Odontología General",
    "nombre_completo": "Dr. María García"
  }
}
```

**Error de conflicto (409):**
```json
{
  "detail": "El profesional ya tiene una cita agendada a las 10:00"
}
```

---

#### 2. Listar Citas con Filtros

```bash
# Todas las citas
curl -X GET http://localhost:8000/api/citas \
  -H "Authorization: Bearer {TOKEN}"

# Filtrar por paciente
curl -X GET "http://localhost:8000/api/citas?paciente_id=1" \
  -H "Authorization: Bearer {TOKEN}"

# Filtrar por profesional y estado
curl -X GET "http://localhost:8000/api/citas?profesional_id=1&estado=confirmada" \
  -H "Authorization: Bearer {TOKEN}"

# Filtrar por rango de fechas
curl -X GET "http://localhost:8000/api/citas?fecha_desde=2025-11-25&fecha_hasta=2025-11-30" \
  -H "Authorization: Bearer {TOKEN}"

# Búsqueda por texto
curl -X GET "http://localhost:8000/api/citas?buscar=control" \
  -H "Authorization: Bearer {TOKEN}"

# Con paginación
curl -X GET "http://localhost:8000/api/citas?skip=0&limit=10" \
  -H "Authorization: Bearer {TOKEN}"
```

---

#### 3. Verificar Disponibilidad de Profesional

```bash
curl -X GET "http://localhost:8000/api/citas/disponibilidad/1?fecha=2025-11-25&duracion_minutos=30" \
  -H "Authorization: Bearer {TOKEN}"
```

**Respuesta:**
```json
{
  "profesional_id": 1,
  "fecha": "2025-11-25",
  "slots": [
    {
      "fecha_hora": "2025-11-25T08:00:00",
      "disponible": true,
      "motivo": null
    },
    {
      "fecha_hora": "2025-11-25T08:30:00",
      "disponible": true,
      "motivo": null
    },
    {
      "fecha_hora": "2025-11-25T09:00:00",
      "disponible": false,
      "motivo": "Ocupado: Juan Pérez"
    }
  ]
}
```

---

#### 4. Confirmar una Cita

```bash
curl -X POST http://localhost:8000/api/citas/1/confirmar \
  -H "Authorization: Bearer {TOKEN}"
```

**Respuesta:**
```json
{
  "id": 1,
  "estado": "confirmada",
  ...
}
```

---

#### 5. Cancelar una Cita

```bash
curl -X POST http://localhost:8000/api/citas/1/cancelar \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "motivo_cancelacion": "El paciente solicitó reprogramar"
  }'
```

**Respuesta:**
```json
{
  "id": 1,
  "estado": "cancelada",
  "motivo_cancelacion": "El paciente solicitó reprogramar",
  "cancelado_por_id": 5,
  "fecha_cancelacion": "2025-11-22T16:00:00",
  ...
}
```

---

#### 6. Obtener Estadísticas

```bash
curl -X GET http://localhost:8000/api/citas/estadisticas \
  -H "Authorization: Bearer {TOKEN}"
```

**Respuesta:**
```json
{
  "total": 150,
  "pendientes": 20,
  "confirmadas": 35,
  "completadas": 80,
  "canceladas": 10,
  "no_asistio": 5,
  "hoy": 8,
  "esta_semana": 45,
  "este_mes": 120
}
```

---

#### 7. Vista de Calendario

```bash
curl -X GET "http://localhost:8000/api/citas/calendario?fecha_desde=2025-11-25&fecha_hasta=2025-11-30&profesional_id=1" \
  -H "Authorization: Bearer {TOKEN}"
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "title": "Juan Pérez",
    "start": "2025-11-25T10:00:00",
    "end": "2025-11-25T10:30:00",
    "backgroundColor": "#DBEAFE",
    "borderColor": "#3B82F6",
    "profesional_id": 1,
    "paciente_id": 1,
    "estado": "confirmada",
    "motivo": "Control odontológico"
  }
]
```

---

#### 8. Actualizar una Cita

```bash
curl -X PUT http://localhost:8000/api/citas/1 \
  -H "Authorization: Bearer {TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "fecha_hora": "2025-11-25T11:00:00",
    "duracion_minutos": 45,
    "motivo": "Control odontológico - Modificado"
  }'
```

---

#### 9. Marcar No Asistió

```bash
curl -X POST http://localhost:8000/api/citas/1/marcar-no-asistio \
  -H "Authorization: Bearer {TOKEN}"
```

---

#### 10. Iniciar Consulta

```bash
curl -X POST http://localhost:8000/api/citas/1/iniciar \
  -H "Authorization: Bearer {TOKEN}"
```

---

#### 11. Completar Consulta

```bash
curl -X POST http://localhost:8000/api/citas/1/completar \
  -H "Authorization: Bearer {TOKEN}"
```

---

## Uso del Frontend

### Acceder a la Lista de Citas

1. Abra el navegador en `http://localhost:8000`
2. Inicie sesión con sus credenciales
3. Navegue a `/turnos`

**Funcionalidades:**
- Búsqueda en tiempo real por paciente o motivo
- Filtro por estado (pendiente, confirmada, etc.)
- Filtro por fecha
- Ver estadísticas en cards
- Click en "Nueva Cita" para crear

---

### Crear una Nueva Cita

1. Click en "Nueva Cita" o navegue a `/turnos/nuevo`
2. Seleccione el paciente del dropdown
3. Seleccione el profesional del dropdown
4. Elija la fecha (mínimo hoy)
5. Seleccione la hora (horario 8:00-20:00)
6. Elija la duración (15, 30, 45, 60, 90, 120 minutos)
7. **Verifique disponibilidad:** Al seleccionar profesional y fecha, se mostrarán los horarios disponibles
8. Ingrese motivo (opcional)
9. Agregue notas (opcional)
10. Click en "Agendar Cita"

**Validaciones automáticas:**
- No permite fechas pasadas
- Detecta conflictos de horarios
- Muestra horarios ocupados vs disponibles

---

### Ver Detalle de una Cita

1. En la lista, click en el ícono de ojo
2. O navegue a `/turnos/{id}`

**Acciones disponibles según estado:**
- **Pendiente:** Confirmar, Editar, Cancelar
- **Confirmada:** Iniciar, Completar, Editar, Cancelar
- **En curso:** Completar, Cancelar

**Información mostrada:**
- Datos del paciente (con link a ficha)
- Datos del profesional (con link a perfil)
- Detalles de la cita
- Estado de recordatorios
- Información de cancelación (si aplica)

---

### Editar una Cita

1. En el detalle, click en "Editar"
2. O navegue a `/turnos/{id}/editar`

**Limitaciones:**
- Solo editable si estado = PENDIENTE o CONFIRMADA
- No se puede cambiar paciente ni profesional (debe cancelar y crear nueva)

**Campos editables:**
- Fecha y hora
- Duración
- Estado (pendiente, confirmada, en_curso, completada)
- Motivo
- Notas

---

### Cancelar una Cita

1. En el detalle, click en "Cancelar"
2. Se abrirá un modal
3. Ingrese el motivo de cancelación (obligatorio)
4. Click en "Confirmar Cancelación"

**Registro de auditoría:**
- Motivo de cancelación
- Usuario que canceló
- Fecha y hora de cancelación

---

## Estados de Cita - Guía Rápida

| Estado | Color | Descripción | Acciones Posibles |
|--------|-------|-------------|-------------------|
| PENDIENTE | Amarillo | Cita creada, esperando confirmación | Confirmar, Editar, Cancelar, Marcar No Asistió |
| CONFIRMADA | Azul | Paciente confirmó asistencia | Iniciar, Completar, Editar, Cancelar, Marcar No Asistió |
| EN_CURSO | Verde claro | Consulta en progreso | Completar, Cancelar |
| COMPLETADA | Verde | Consulta finalizada exitosamente | (final) |
| CANCELADA | Rojo | Cita cancelada | (final) |
| NO_ASISTIO | Gris | Paciente no asistió | (final) |

---

## Códigos de Error Comunes

| Código | Descripción | Solución |
|--------|-------------|----------|
| 401 | No autenticado | Verificar token JWT, volver a iniciar sesión |
| 404 | Cita no encontrada | Verificar que el ID existe |
| 409 | Conflicto de horarios | Elegir otro horario o profesional |
| 422 | Error de validación | Revisar datos enviados (formato, campos requeridos) |
| 400 | Petición inválida | Revisar lógica de negocio (ej: no se puede confirmar una cita completada) |

---

## Mejores Prácticas

### Para Desarrollo

1. **Siempre validar disponibilidad antes de crear:**
   ```javascript
   // En frontend
   await verificarDisponibilidad(profesional_id, fecha, duracion);
   // Luego crear la cita
   ```

2. **Manejar errores de conflicto:**
   ```javascript
   try {
     await crearCita(data);
   } catch (error) {
     if (error.status === 409) {
       mostrarMensaje('Horario ocupado, elija otro');
     }
   }
   ```

3. **Usar estados correctamente:**
   - PENDIENTE: Recién creada
   - CONFIRMADA: Paciente confirmó (puede ser automático o manual)
   - EN_CURSO: Al iniciar la consulta
   - COMPLETADA: Al finalizar la consulta
   - CANCELADA: Si se cancela antes de la consulta
   - NO_ASISTIO: Si el paciente no llegó

### Para Producción

1. **Implementar sistema de recordatorios:**
   - Crear worker background (Celery)
   - Consultar citas con `requiere_recordatorio = True`
   - Enviar por email/SMS/WhatsApp
   - Actualizar `recordatorio_enviado` y `fecha_recordatorio`

2. **Reportes:**
   - Usar endpoint de estadísticas para dashboard
   - Exportar citas a Excel para reportes mensuales
   - Analizar tasa de no-asistencia por profesional

3. **Auditoría:**
   - Revisar campo `cancelado_por_id` para auditar cancelaciones
   - Registrar cambios de estado en tabla de auditoría
   - Mantener logs de acciones críticas

---

## Integración con Otros Módulos

### Con Historia Clínica

Al completar una cita, puede crear automáticamente un episodio:

```python
@router.post("/{cita_id}/completar-con-episodio", response_model=CitaResponse)
async def completar_cita_con_episodio(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    cita = db.query(Cita).filter(Cita.id == cita_id).first()
    # ... validaciones ...

    # Crear episodio
    episodio = Episodio(
        paciente_id=cita.paciente_id,
        profesional_id=cita.profesional_id,
        fecha=cita.fecha_hora,
        motivo=cita.motivo,
        notas=cita.notas
    )
    db.add(episodio)

    # Completar cita
    cita.estado = EstadoCita.COMPLETADA
    db.commit()

    return cita
```

### Con Sistema de Facturación

Al completar una cita, puede generar una factura automática:

```python
factura = Factura(
    paciente_id=cita.paciente_id,
    fecha=cita.fecha_hora,
    items=[
        FacturaItem(
            descripcion=cita.motivo,
            cantidad=1,
            precio_unitario=obtener_precio_consulta(cita.profesional_id)
        )
    ]
)
```

---

## Troubleshooting

### La cita no se crea (Error 409)

**Problema:** Conflicto de horarios
**Solución:**
1. Verificar disponibilidad del profesional para esa fecha/hora
2. Usar endpoint `GET /api/citas/disponibilidad/{profesional_id}`
3. Elegir un slot disponible

---

### No se pueden editar citas completadas

**Problema:** Intento de editar cita con estado final
**Solución:**
- Las citas completadas, canceladas o no asistidas no se pueden editar
- Si necesita corregir datos, cancele y cree una nueva

---

### Paciente o profesional no aparece en dropdown

**Problema:** Datos no cargados o inactivos
**Solución:**
1. Verificar que paciente esté activo: `GET /api/pacientes?activo=true`
2. Verificar que profesional esté habilitado: `GET /api/profesionales?habilitado=true`
3. Si existen pero no aparecen, revisar logs del frontend

---

### Error 401 en todas las peticiones

**Problema:** Token JWT expirado o inválido
**Solución:**
1. Verificar que el token esté en localStorage
2. Verificar formato del header: `Authorization: Bearer {token}`
3. Volver a iniciar sesión para obtener nuevo token

---

## Soporte

Para reportar bugs o solicitar nuevas funcionalidades, contacte al equipo de desarrollo o abra un issue en el repositorio del proyecto.

**Documentación API completa:** http://localhost:8000/docs
