# CORRECCIONES APLICADAS - Timeline de Evaluaciones

## Fecha: 2025-11-26

## Problema Original
El timeline de evaluaciones no funcionaba correctamente para ningún paciente debido a inconsistencias entre backend y frontend.

---

## Cambios Aplicados

### 1. Backend - Serialización de Episodios
**Archivo:** `backend/app/routes/historias_clinicas.py`

**Cambios realizados:**
- ✅ Agregado campo `numero_episodio` calculado dinámicamente
- ✅ Agregado campo `fecha_inicio` (mapeo del campo `fecha`)
- ✅ Agregado ordenamiento de episodios por fecha descendente
- ✅ Agregado `diagnostico_nombre` en la serialización de diagnósticos (con JOIN a catálogo)
- ✅ Agregado `procedimiento_nombre` en la serialización de procedimientos (con JOIN a catálogo)

**Resultado:**
El frontend ahora recibe todos los campos que necesita para renderizar correctamente el timeline.

---

### 2. Modelo de Episodio
**Archivo:** `backend/app/models/episodio.py`

**Cambios realizados:**
- ✅ Cambio del estado default de `"abierto"` a `"activo"` (línea 36)

**Razón:**
El frontend espera los estados: `'activo'`, `'completado'`, `'cancelado'`. El estado `"abierto"` no coincidía con ninguno de estos.

---

### 3. Servicio de Episodios
**Archivo:** `backend/app/services/historia_clinica_service.py`

**Cambios realizados:**
- ✅ Cambio del estado de creación de `"abierto"` a `"activo"` (línea 115)

**Resultado:**
Los nuevos episodios se crean con el estado correcto que espera el frontend.

---

### 4. Enumeraciones
**Archivo:** `backend/app/schemas/enums.py`

**Cambios realizados:**
- ✅ Agregada enumeración `EstadoEpisodio` con valores: `ACTIVO`, `COMPLETADO`, `CANCELADO`

**Uso futuro:**
Esta enumeración puede usarse para validación de datos en los schemas.

---

### 5. Frontend - Manejo de Errores
**Archivo:** `backend/templates/historia_clinica.html`

**Cambios realizados:**
- ✅ Agregado alert al usuario cuando falla la carga de datos (línea 592)

**Resultado:**
Mejor experiencia de usuario al informar errores de conexión.

---

## ⚠️ MIGRACIÓN DE BASE DE DATOS NECESARIA

**IMPORTANTE:** Los episodios existentes en la base de datos tienen estado `"abierto"`, que ya no es válido.

### Opción 1: Migración Manual (SQL)

```sql
-- Actualizar todos los episodios con estado "abierto" a "activo"
UPDATE episodios
SET estado = 'activo'
WHERE estado = 'abierto';
```

### Opción 2: Migración con Alembic

Si está usando Alembic para migraciones, ejecute:

```bash
cd backend
alembic revision -m "Cambiar estado episodios de abierto a activo"
```

Luego edite el archivo de migración generado:

```python
def upgrade():
    op.execute("""
        UPDATE episodios
        SET estado = 'activo'
        WHERE estado = 'abierto'
    """)

def downgrade():
    op.execute("""
        UPDATE episodios
        SET estado = 'abierto'
        WHERE estado = 'activo'
    """)
```

Y ejecute:
```bash
alembic upgrade head
```

---

## Verificación de Correcciones

### Checklist de Pruebas

- [ ] **Crear nueva evaluación**: El botón "+ Nueva Evaluación" crea correctamente un episodio
- [ ] **Visualizar timeline**: Los episodios se muestran en orden cronológico descendente
- [ ] **Número de episodio**: Cada episodio muestra "Episodio N" correctamente
- [ ] **Fecha visible**: Las fechas se muestran en formato legible
- [ ] **Badge de estado**: Los badges tienen el color correcto:
  - Verde para "activo"
  - Azul para "completado"
  - Rojo para "cancelado"
- [ ] **Animación activo**: El episodio activo tiene la animación de pulso
- [ ] **Diagnósticos**: Se muestran con nombres descriptivos, no solo códigos
- [ ] **Procedimientos**: Se muestran con nombres descriptivos, no solo códigos
- [ ] **Funciona para todos los pacientes**: Probar con al menos 3 pacientes diferentes

---

## Impacto en Otros Módulos

### Módulos que usan el modelo Episodio:

1. **✅ Historias Clínicas** (ya corregido)
2. **⚠️ Turnos** (si existe relación): Verificar que usen los estados correctos
3. **⚠️ Facturas** (si existe relación): Verificar que usen los estados correctos
4. **⚠️ Consultorios** (relación existente): No debería verse afectado

### Acciones Recomendadas:

Buscar en todo el código referencias a `estado == "abierto"` o `estado = "abierto"` y reemplazarlas por `"activo"`:

```bash
# Desde la raíz del proyecto
grep -r '"abierto"' backend/app/
grep -r "'abierto'" backend/app/
```

---

## Mejoras Adicionales Implementadas

1. **Ordenamiento consistente**: Los episodios siempre se ordenan por fecha descendente
2. **Performance**: Se agregaron comentarios sobre posible problema N+1 queries
3. **Nombres descriptivos**: Diagnósticos y procedimientos ahora muestran nombres legibles
4. **Feedback al usuario**: Mensajes de error más claros

---

## Mejoras Pendientes (No Críticas)

1. **Eager Loading**: Implementar `joinedload()` para evitar N+1 queries
2. **Usar Pydantic Schemas**: Migrar la serialización manual a schemas de Pydantic v2
3. **Validación de episodios múltiples**: Definir si se permite más de un episodio activo simultáneamente
4. **Permisos**: Validar que el usuario tenga permisos para crear/editar episodios

---

## Contacto
Correcciones realizadas por: Claude Code (Ingeniero de Software Senior)
Fecha: 2025-11-26
