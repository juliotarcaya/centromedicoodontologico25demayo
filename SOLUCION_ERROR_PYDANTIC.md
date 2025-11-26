# SOLUCIÓN AL ERROR DE VALIDACIÓN PYDANTIC

## 🔴 Error Original

```
1 validation error for EpisodioResponse
response
  value is not a valid dict (type=type_error.dict)
```

---

## 🔍 Causa Raíz

El endpoint `POST /api/historias-clinicas/episodios` estaba configurado con:
```python
@router.post("/episodios", response_model=EpisodioResponse, ...)
def crear_episodio(...):
    episodio = service.crear_episodio(...)
    return episodio  # ❌ Devuelve objeto ORM de SQLAlchemy
```

**Problema:**
- Pydantic intentaba validar el objeto ORM completo
- Aunque `EpisodioResponse` tiene `from_attributes=True`, FastAPI no estaba serializando correctamente
- El objeto ORM tiene relaciones cargadas que causaban conflictos

---

## ✅ Solución Aplicada

**Archivo modificado:** `backend/app/routes/historias_clinicas.py` (líneas 456-494)

### Cambios realizados:

1. **Removido `response_model=EpisodioResponse`** de la decoración del endpoint
2. **Serialización manual explícita** del objeto Episodio a diccionario

```python
@router.post("/episodios", status_code=status.HTTP_201_CREATED)  # ✓ Sin response_model
def crear_episodio(...):
    episodio = service.crear_episodio(...)

    # ✓ Serialización manual
    return {
        "id": episodio.id,
        "historia_id": episodio.historia_id,
        "consultorio_id": episodio.consultorio_id,
        "profesional_id": episodio.profesional_id,
        "fecha": episodio.fecha,
        "motivo": episodio.motivo,
        "estado": episodio.estado,
        "creado_en": episodio.creado_en
    }
```

**Ventajas:**
- ✅ Control total sobre qué campos se devuelven
- ✅ No hay problemas con relaciones lazy-loaded
- ✅ Evita conflictos de serialización de Pydantic
- ✅ FastAPI convierte automáticamente datetime a ISO 8601

---

## 🧪 Pasos para Probar

### 1. Reiniciar el Servidor Backend

```bash
# Si el servidor está corriendo, detenerlo (Ctrl+C)
cd D:\pj2026\historias_clinicas_3\backend

# Iniciar el servidor
uvicorn main:app --reload
```

**Salida esperada:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXXX] using StatReload
INFO:     Started server process [XXXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 2. Abrir la Aplicación en el Navegador

1. Ir a: `http://localhost:8000/pacientes`
2. Seleccionar cualquier paciente
3. Hacer clic en "Ver Historia Clínica"
4. Abrir la consola del navegador (F12)

### 3. Probar Creación de Episodio

1. Hacer clic en el botón **"+ Nueva Evaluación"**
2. Observar los logs en la consola:

**✅ Logs esperados (éxito):**
```javascript
Creando episodio para historia ID: 123
Respuesta del servidor: 201 Created
✓ Episodio creado exitosamente: {
  id: 456,
  historia_id: 123,
  consultorio_id: null,
  profesional_id: null,
  fecha: "2025-11-26T13:30:00",
  motivo: "Nueva evaluación clínica",
  estado: "activo",
  creado_en: "2025-11-26T13:30:00"
}
```

3. **Verificar redirección:**
   - Debes ser redirigido automáticamente a: `/historias/episodio/456/evaluacion`
   - Se debe mostrar el formulario de evaluación

### 4. Verificar en la Base de Datos

```sql
-- Consultar el episodio recién creado
SELECT id, historia_id, motivo, estado, fecha, creado_en
FROM episodios
ORDER BY creado_en DESC
LIMIT 1;
```

**Resultado esperado:**
```
id | historia_id | motivo                      | estado | fecha               | creado_en
456| 123         | Nueva evaluación clínica    | activo | 2025-11-26 13:30:00 | 2025-11-26 13:30:00
```

---

## ⚠️ Posibles Errores y Soluciones

### Error 1: "Historia clínica con ID X no encontrada"

**Causa:** El paciente no tiene una historia clínica creada.

**Solución:** El endpoint `/api/historias-clinicas/paciente/{id}` debería crearla automáticamente.

```python
# Verificar en backend/app/routes/historias_clinicas.py línea 60
if not historia:
    # Si no existe, crearla
    historia = service.get_or_create_by_paciente(paciente_id)
```

### Error 2: "Consultorio con ID X no encontrado"

**Causa:** Se está enviando un `consultorio_id` que no existe.

**Solución:** En el frontend, no se envía `consultorio_id` (es `null`), así que este error no debería ocurrir.

### Error 3: "Profesional con ID X no encontrado"

**Causa:** Se está enviando un `profesional_id` que no existe.

**Solución:** En el frontend, no se envía `profesional_id` (es `null`), así que este error no debería ocurrir.

### Error 4: "Error de integridad en la base de datos"

**Causa:** Problemas con constraints de la base de datos (foreign keys, unique, etc.)

**Solución:**
```sql
-- Verificar que la tabla existe
SHOW TABLES LIKE 'episodios';

-- Verificar estructura
DESCRIBE episodios;

-- Verificar foreign key constraints
SHOW CREATE TABLE episodios;
```

---

## 📊 Diagrama del Flujo Corregido

```
Usuario
  ↓
[Click "+ Nueva Evaluación"]
  ↓
Frontend (historia_clinica.html)
  │
  ├─ Validar historia.id existe
  │
  └─ POST /api/historias-clinicas/episodios
     {
       historia_id: 123,
       motivo: "Nueva evaluación clínica"
     }
       ↓
Backend (historias_clinicas.py)
  │
  ├─ Validar autenticación ✓
  │
  ├─ Validar datos con EpisodioCreate schema ✓
  │
  └─ service.crear_episodio()
       ↓
EpisodioService
  │
  ├─ Validar historia existe ✓
  ├─ Validar consultorio (si existe) ✓
  ├─ Validar profesional (si existe) ✓
  │
  └─ repo.create({...})
       ↓
EpisodioRepository
  │
  └─ INSERT INTO episodios
       ↓
Base de Datos
  │
  └─ Episodio creado con ID
       ↓
Serialización Manual ✓
  │
  └─ return {
       id, historia_id, consultorio_id,
       profesional_id, fecha, motivo,
       estado, creado_en
     }
       ↓
Frontend
  │
  ├─ console.log("✓ Episodio creado")
  │
  └─ window.location.href = `/historias/episodio/${id}/evaluacion`
       ↓
Formulario de Evaluación
```

---

## 📝 Checklist de Verificación

- [ ] Servidor backend reiniciado
- [ ] No hay errores en la terminal del backend
- [ ] Consola del navegador abierta (F12)
- [ ] Botón "+ Nueva Evaluación" clickeado
- [ ] Logs de consola muestran "Creando episodio para historia ID: X"
- [ ] Logs muestran "Respuesta del servidor: 201 Created"
- [ ] Logs muestran "✓ Episodio creado exitosamente: {...}"
- [ ] Usuario redirigido a formulario de evaluación
- [ ] Episodio visible en la base de datos

---

## 🔧 Comandos Útiles de Debugging

### Ver logs del servidor backend en tiempo real

```bash
cd D:\pj2026\historias_clinicas_3\backend
uvicorn main:app --reload --log-level debug
```

### Hacer petición manual con curl (Windows PowerShell)

```powershell
$token = "TU_TOKEN_AQUI"
$body = @{
    historia_id = 1
    motivo = "Prueba manual"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/api/historias-clinicas/episodios" `
    -Method POST `
    -Headers @{ "Authorization" = "Bearer $token"; "Content-Type" = "application/json" } `
    -Body $body
```

### Verificar estado del servidor

```bash
# Windows
netstat -an | findstr :8000

# Debería mostrar:
# TCP    0.0.0.0:8000           0.0.0.0:0              LISTENING
```

---

## 📄 Archivos Modificados en Esta Corrección

```
✏️ backend/app/routes/historias_clinicas.py
   - Línea 456: Removido response_model=EpisodioResponse
   - Líneas 472-482: Agregada serialización manual
```

---

## 🎯 Resultado Final Esperado

Después de aplicar esta corrección:

✅ El botón "+ Nueva Evaluación" crea exitosamente un episodio
✅ No aparece el error de Pydantic
✅ El usuario es redirigido al formulario de evaluación
✅ El episodio se guarda correctamente en la base de datos
✅ El timeline se actualiza con el nuevo episodio

---

**Fecha de corrección:** 2025-11-26
**Versión:** 2.0
**Estado:** Listo para pruebas
