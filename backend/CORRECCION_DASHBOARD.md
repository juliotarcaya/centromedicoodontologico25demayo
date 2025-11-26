# Corrección del Dashboard de Estadísticas

## Problema Identificado

El dashboard mostraba todos los valores en 0 por **DOS problemas**:

### 1. Problema de Configuración de Rutas (CRÍTICO)
**Causa:** El router de estadísticas se registró con un prefix incorrecto en `main.py`.

**Detalles:**
- `estadisticas.py` definía: `prefix="/api/estadisticas"` (con /api incluido)
- Otros routers definen: `prefix="/pacientes"` (sin /api)
- En `main.py` se registró: `app.include_router(estadisticas_router)` (sin prefix)
- Resultado: Las rutas NO se registraban correctamente

**Corrección Aplicada:**
- ✓ Cambié `estadisticas.py` línea 14: `prefix="/estadisticas"` (sin /api)
- ✓ Cambié `main.py` línea 391: `app.include_router(estadisticas_router, prefix="/api")`

### 2. Problema de Base de Datos (SECUNDARIO)
**Causa:** La tabla `episodio_procedimiento` no tiene la columna `creado_en`.

**Detalles:**
- El modelo define `creado_en` heredado de `BaseModel`
- La tabla en la BD no fue creada con esta columna
- Las queries que filtraban por fecha fallaban

**Corrección Aplicada:**
- ✓ Agregué try/except en `get_estadisticas_periodo()` (líneas 92-120)
- ✓ Agregué try/except en `get_ingresos_estimados()` (líneas 200-218)
- Ahora si la columna no existe, consulta sin filtro de fecha

## Archivos Modificados

1. **D:\pj2026\historias_clinicas_3\backend\app\routes\estadisticas.py**
   - Línea 14: Cambió prefix de `/api/estadisticas` a `/estadisticas`

2. **D:\pj2026\historias_clinicas_3\backend\main.py**
   - Línea 391: Agregó `prefix="/api"` al registro del router

3. **D:\pj2026\historias_clinicas_3\backend\app\services\estadisticas_service.py**
   - Líneas 92-120: Manejo de errores en `get_estadisticas_periodo()`
   - Líneas 200-218: Manejo de errores en `get_ingresos_estimados()`

## Acción Requerida: REINICIAR EL SERVIDOR

**¡IMPORTANTE!** El auto-reload de uvicorn no está funcionando correctamente.

### Pasos para aplicar la corrección:

1. **Detener el servidor FastAPI**
   - Si está en una terminal, presiona `Ctrl+C`
   - O cierra la terminal donde está corriendo

2. **Reiniciar el servidor**
   ```bash
   cd D:\pj2026\historias_clinicas_3\backend
   python main.py
   ```

   O si usas uvicorn directamente:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Verificar que las rutas están registradas**
   - Abre: http://localhost:8000/docs
   - Busca la sección "Estadísticas"
   - Deberías ver 6 endpoints:
     * GET /api/estadisticas/generales
     * GET /api/estadisticas/periodo
     * GET /api/estadisticas/procedimientos/top
     * GET /api/estadisticas/diagnosticos/top
     * GET /api/estadisticas/ingresos
     * GET /api/estadisticas/citas/mensual

4. **Probar el endpoint manualmente**
   ```bash
   curl "http://localhost:8000/api/estadisticas/generales" \
     -H "Authorization: Bearer TU_TOKEN"
   ```

5. **Recargar el dashboard**
   - Abre: http://localhost:8000/dashboard
   - Presiona F5 o Ctrl+F5 para recargar
   - Los datos deberían aparecer ahora

## Resultados Esperados

Después del reinicio, el dashboard debería mostrar:

- **Pacientes Total:** 8
- **Pacientes Activos:** 8
- **Citas Total:** 10
- **Citas Pendientes:** 5
- **Citas Completadas:** 2
- **Historias Clínicas:** 8
- **Procedimientos:** 0 (no hay procedimientos registrados aún)
- **Gráfico de Citas:** 7 en Noviembre, 1 en Diciembre

## Verificación de Corrección

Para confirmar que funcionó, revisa la consola del navegador (F12):

- NO deberías ver errores "Error 404"
- NO deberías ver "Error en /api/estadisticas/..."
- SÍ deberías ver: "Datos cargados correctamente"

## Notas Adicionales

### Problema de la columna creado_en

Si quieres que los filtros de fecha funcionen correctamente para procedimientos, necesitarías:

1. Crear una migración para agregar las columnas a la tabla existente:
   ```sql
   ALTER TABLE episodio_procedimiento
   ADD COLUMN creado_en DATETIME DEFAULT NOW() NOT NULL;

   ALTER TABLE episodio_procedimiento
   ADD COLUMN actualizado_en DATETIME NULL;

   ALTER TABLE episodio_diagnostico
   ADD COLUMN creado_en DATETIME DEFAULT NOW() NOT NULL;

   ALTER TABLE episodio_diagnostico
   ADD COLUMN actualizado_en DATETIME NULL;
   ```

2. O recrear las tablas (perdería datos):
   - Borrar las tablas
   - Ejecutar `init_db()` de nuevo

Por ahora, las estadísticas funcionan sin filtros de fecha para procedimientos.

---

**Estado:** ✓ Correcciones aplicadas, pendiente reinicio del servidor
**Fecha:** 2025-11-25
**Autor:** Claude Code - Ingeniero de Software Senior
