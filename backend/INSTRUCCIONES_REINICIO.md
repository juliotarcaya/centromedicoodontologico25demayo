# Instrucciones para Reiniciar el Servidor

## Problema Identificado

El servidor FastAPI está corriendo con una versión antigua del código y **NO tiene habilitado el auto-reload**.

El código del backend es correcto:
- El schema `EstadisticasCitas` tiene el campo `en_curso: int` (línea 225 de `app/schemas/cita.py`)
- El endpoint `/api/citas/estadisticas` retorna el campo `en_curso` (línea 190 de `app/routes/citas.py`)

Sin embargo, el servidor en ejecución NO retorna este campo, lo que indica que está usando código antiguo.

## Solución: Reiniciar el Servidor Manualmente

### Opción 1: Usando Ctrl+C y Reiniciar

1. Ve a la terminal/consola donde está corriendo el servidor FastAPI
2. Presiona `Ctrl + C` para detener el servidor
3. Reinicia el servidor con el comando que usaste originalmente, por ejemplo:
   ```bash
   python main.py
   ```
   O si usaste uvicorn directamente:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Opción 2: Terminar el Proceso y Reiniciar

1. Identifica el proceso que está usando el puerto 8000:
   ```bash
   netstat -ano | findstr :8000
   ```

2. Anota el PID (última columna). En nuestro caso es: **15992**

3. Termina el proceso:
   ```bash
   taskkill /PID 15992 /F
   ```

4. Reinicia el servidor:
   ```bash
   cd D:\pj2026\historias_clinicas_3\backend
   python main.py
   ```

### Opción 3: Reinicio Rápido con Script

Ejecuta este comando desde el directorio `backend`:

```bash
# Matar el proceso actual
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *uvicorn*" 2>NUL
# O si sabes el PID exacto:
taskkill /PID 15992 /F

# Reiniciar el servidor
python main.py
```

## Verificación

Después de reiniciar el servidor, ejecuta este script de prueba:

```bash
python test_en_curso_endpoint.py
```

Deberías ver:

```
[OK] EXITO: El campo 'en_curso' existe en la respuesta
  Valor de en_curso: 2
```

Y la respuesta del endpoint debe incluir:

```json
{
  "total": 8,
  "pendientes": 4,
  "confirmadas": 0,
  "en_curso": 2,  <-- Este campo debe aparecer
  "completadas": 1,
  "canceladas": 1,
  "no_asistio": 0,
  "hoy": 2,
  "esta_semana": 7,
  "este_mes": 7
}
```

## Nota Importante

Para evitar este problema en el futuro, asegúrate de iniciar el servidor con el flag `--reload`:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

O verifica que en `main.py` la configuración tenga `reload=True` (actualmente usa `reload=settings.debug`).
