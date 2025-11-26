# CÓDIGO CORREGIDO - Sistema de Historias Clínicas

## Resumen de Archivos Modificados

Total de archivos modificados: **5**

---

## 1. historias_clinicas.py (RUTA PRINCIPAL)

**Archivo:** `D:\pj2026\historias_clinicas_3\backend\app\routes\historias_clinicas.py`

### Cambios en líneas 64-163:

```python
# Serialización manual para evitar problemas con Pydantic v1
episodios_data = []
# Ordenar episodios por fecha descendente (más recientes primero)
episodios_ordenados = sorted(
    historia.episodios or [],
    key=lambda x: x.fecha,
    reverse=True
)

for idx, ep in enumerate(episodios_ordenados):
    # Calcular número de episodio (el más reciente es 1)
    numero_episodio = idx + 1

    episodio_dict = {
        "id": ep.id,
        "historia_id": ep.historia_id,
        "profesional_id": ep.profesional_id,
        "consultorio_id": ep.consultorio_id,
        "fecha": ep.fecha,
        "fecha_inicio": ep.fecha,  # CORREGIDO: Agregar fecha_inicio que espera el frontend
        "numero_episodio": numero_episodio,  # CORREGIDO: Agregar número de episodio
        "motivo": ep.motivo,
        "estado": ep.estado,
        "evaluacion": None,
        "anexos": [],
        "diagnosticos": [],
        "procedimientos": []
    }

    # Evaluación
    if ep.evaluacion:
        episodio_dict["evaluacion"] = {
            "id": ep.evaluacion.id,
            "episodio_id": ep.evaluacion.episodio_id,
            "anamnesis": ep.evaluacion.anamnesis,
            "examen_clinico": ep.evaluacion.examen_clinico,
            "signos_vitales": ep.evaluacion.signos_vitales,
            "notas": ep.evaluacion.notas,
            "creado_en": ep.evaluacion.creado_en,
            "actualizado_en": ep.evaluacion.actualizado_en
        }

    # Anexos
    episodio_dict["anexos"] = [
        {
            "id": a.id,
            "episodio_id": a.episodio_id,
            "tipo": a.tipo,
            "archivo_url": a.archivo_url,
            "meta_data": a.meta_data,
            "creado_en": a.creado_en
        }
        for a in (ep.anexos or [])
    ]

    # Diagnósticos con nombres descriptivos desde el catálogo
    diagnosticos_con_nombre = []
    for d in (ep.diagnosticos or []):
        # Buscar el nombre del diagnóstico en el catálogo
        from app.models import DiagnosticoCatalogo
        diag_catalogo = db.query(DiagnosticoCatalogo).filter(
            DiagnosticoCatalogo.codigo == d.diagnostico_codigo
        ).first()

        diagnosticos_con_nombre.append({
            "id": d.id,
            "episodio_id": d.episodio_id,
            "diagnostico_codigo": d.diagnostico_codigo,
            "diagnostico_nombre": diag_catalogo.nombre if diag_catalogo else d.diagnostico_codigo,  # CORREGIDO: Agregar nombre
            "pieza_codigo": d.pieza_codigo,
            "severidad": d.severidad,
            "notas": d.notas,
            "creado_en": d.creado_en
        })
    episodio_dict["diagnosticos"] = diagnosticos_con_nombre

    # Procedimientos con nombres descriptivos desde el catálogo
    procedimientos_con_nombre = []
    for p in (ep.procedimientos or []):
        # Buscar el nombre del procedimiento en el catálogo
        from app.models import ProcedimientoCatalogo
        proc_catalogo = db.query(ProcedimientoCatalogo).filter(
            ProcedimientoCatalogo.codigo == p.procedimiento_codigo
        ).first()

        procedimientos_con_nombre.append({
            "id": p.id,
            "episodio_id": p.episodio_id,
            "procedimiento_codigo": p.procedimiento_codigo,
            "procedimiento_nombre": proc_catalogo.nombre if proc_catalogo else p.procedimiento_codigo,  # CORREGIDO: Agregar nombre
            "pieza_codigo": p.pieza_codigo,
            "cantidad": p.cantidad,
            "estado": p.estado,
            "precio": float(p.precio) if p.precio else None,
            "notas": p.notas,
            "creado_en": p.creado_en
        })
    episodio_dict["procedimientos"] = procedimientos_con_nombre

    episodios_data.append(episodio_dict)
```

### Resumen de cambios:
- ✅ Agregado ordenamiento por fecha
- ✅ Agregado cálculo de `numero_episodio`
- ✅ Agregado campo `fecha_inicio`
- ✅ Agregado JOIN con catálogos para nombres descriptivos

---

## 2. episodio.py (MODELO)

**Archivo:** `D:\pj2026\historias_clinicas_3\backend\app\models\episodio.py`

### Cambio en línea 36:

```python
estado = Column(String(30), default="activo", nullable=False)  # CORREGIDO: Cambiar de "abierto" a "activo"
```

### Cambio en líneas 75-78:

```python
@property
def esta_cerrado(self) -> bool:
    """Verifica si el episodio está cerrado (completado o cancelado)"""
    return self.estado in ("completado", "cancelado")
```

### Resumen de cambios:
- ✅ Estado default de "abierto" → "activo"
- ✅ Método `esta_cerrado` actualizado para usar estados correctos

---

## 3. historia_clinica_service.py (SERVICIO)

**Archivo:** `D:\pj2026\historias_clinicas_3\backend\app\services\historia_clinica_service.py`

### Cambio en línea 115:

```python
episodio = self.repo.create({
    "historia_id": historia_id,
    "consultorio_id": consultorio_id,
    "profesional_id": profesional_id,
    "motivo": motivo,
    "estado": "activo"  # CORREGIDO: Cambiar de "abierto" a "activo"
})
```

### Resumen de cambios:
- ✅ Creación de episodios con estado "activo"

---

## 4. enums.py (ENUMERACIONES)

**Archivo:** `D:\pj2026\historias_clinicas_3\backend\app\schemas\enums.py`

### Agregado al final:

```python
class EstadoEpisodio(str, Enum):
    """Estados posibles de un episodio clínico"""
    ACTIVO = "activo"
    COMPLETADO = "completado"
    CANCELADO = "cancelado"
```

### Resumen de cambios:
- ✅ Nueva enumeración para validación de estados

---

## 5. historia_clinica.html (FRONTEND)

**Archivo:** `D:\pj2026\historias_clinicas_3\backend\templates\historia_clinica.html`

### Cambio en líneas 590-592:

```javascript
} catch (error) {
    console.error('Error al cargar datos:', error);
    alert('Error al cargar la historia clínica. Por favor, recargue la página.');
} finally {
```

### Resumen de cambios:
- ✅ Agregado alert para informar errores al usuario

---

## Archivos de Migración Creados

### migracion_estados_episodios.sql

**Ubicación:** `D:\pj2026\historias_clinicas_3\migracion_estados_episodios.sql`

Script SQL para actualizar episodios existentes con estado "abierto" a "activo".

### CORRECCION_TIMELINE_EVALUACIONES.md

**Ubicación:** `D:\pj2026\historias_clinicas_3\CORRECCION_TIMELINE_EVALUACIONES.md`

Documentación completa de los cambios realizados y checklist de verificación.

---

## ⚠️ PRÓXIMOS PASOS OBLIGATORIOS

### 1. Ejecutar Migración de Base de Datos

```bash
# Opción A: SQL directo
mysql -u usuario -p nombre_base_datos < migracion_estados_episodios.sql

# Opción B: PostgreSQL
psql -U usuario -d nombre_base_datos -f migracion_estados_episodios.sql
```

### 2. Reiniciar Servidor Backend

```bash
cd backend
# Si usa uvicorn
uvicorn main:app --reload

# O el comando que use para iniciar el servidor
```

### 3. Verificar Funcionamiento

Abrir en el navegador y probar:
1. Crear nueva evaluación
2. Ver timeline de episodios
3. Verificar que se muestran fechas y números
4. Verificar colores de badges

---

## Estructura de Respuesta JSON (Actualizada)

El endpoint `/api/historias-clinicas/paciente/{paciente_id}` ahora devuelve:

```json
{
  "id": 1,
  "paciente_id": 5,
  "notas": "...",
  "creado_en": "2025-01-01T00:00:00",
  "episodios": [
    {
      "id": 10,
      "historia_id": 1,
      "profesional_id": 2,
      "consultorio_id": 1,
      "fecha": "2025-01-15T10:30:00",
      "fecha_inicio": "2025-01-15T10:30:00",  // ← NUEVO
      "numero_episodio": 1,                    // ← NUEVO
      "motivo": "Control rutinario",
      "estado": "activo",                      // ← CORREGIDO (era "abierto")
      "evaluacion": {
        "id": 5,
        "episodio_id": 10,
        "anamnesis": {...},
        "examen_clinico": {...},
        "signos_vitales": {...},
        "notas": "...",
        "creado_en": "2025-01-15T10:35:00",
        "actualizado_en": null
      },
      "anexos": [...],
      "diagnosticos": [
        {
          "id": 15,
          "episodio_id": 10,
          "diagnostico_codigo": "K02.1",
          "diagnostico_nombre": "Caries dental",  // ← NUEVO
          "pieza_codigo": "16",
          "severidad": "moderada",
          "notas": "...",
          "creado_en": "2025-01-15T10:40:00"
        }
      ],
      "procedimientos": [
        {
          "id": 20,
          "episodio_id": 10,
          "procedimiento_codigo": "P001",
          "procedimiento_nombre": "Obturación simple",  // ← NUEVO
          "pieza_codigo": "16",
          "cantidad": 1,
          "estado": "pendiente",
          "precio": 5000.00,
          "notas": "...",
          "creado_en": "2025-01-15T10:45:00"
        }
      ]
    }
  ]
}
```

---

## Mapeo de Campos (Backend ↔ Frontend)

| Campo Backend        | Campo Frontend       | Tipo      | Descripción                          |
|----------------------|---------------------|-----------|--------------------------------------|
| `ep.fecha`           | `fecha_inicio`      | DateTime  | Fecha del episodio                   |
| calculado            | `numero_episodio`   | Integer   | Número secuencial del episodio       |
| `ep.estado`          | `estado`            | String    | "activo", "completado", "cancelado"  |
| JOIN catálogo        | `diagnostico_nombre`| String    | Nombre del diagnóstico               |
| JOIN catálogo        | `procedimiento_nombre`| String  | Nombre del procedimiento             |

---

## Checklist de Verificación Post-Implementación

- [ ] Migración de BD ejecutada correctamente
- [ ] Servidor backend reiniciado
- [ ] Timeline muestra episodios en orden correcto
- [ ] Fechas se visualizan correctamente
- [ ] Números de episodio aparecen (Episodio 1, 2, 3...)
- [ ] Badges de estado tienen colores correctos
- [ ] Episodio activo muestra animación de pulso
- [ ] Diagnósticos muestran nombres, no solo códigos
- [ ] Procedimientos muestran nombres, no solo códigos
- [ ] Botón "+ Nueva Evaluación" funciona para todos los pacientes
- [ ] No hay errores en consola del navegador
- [ ] No hay errores en logs del backend

---

## Documentación Técnica

### Estados Válidos del Episodio

| Estado      | Descripción                        | Color Badge | Permite Edición |
|-------------|------------------------------------|-------------|-----------------|
| activo      | Episodio en curso                  | Verde       | ✅ Sí           |
| completado  | Episodio finalizado correctamente  | Azul        | ❌ No           |
| cancelado   | Episodio cancelado                 | Rojo        | ❌ No           |

### Orden de Episodios

Los episodios se ordenan **descendentemente** por fecha (más reciente primero). El número de episodio se calcula dinámicamente:
- Episodio más reciente = Número 1
- Segundo más reciente = Número 2
- ...y así sucesivamente

---

## Contacto y Soporte

Para consultas sobre estas correcciones:
- Revisar archivo: `CORRECCION_TIMELINE_EVALUACIONES.md`
- Revisar logs del backend en caso de errores
- Verificar consola del navegador (F12) para errores de frontend

---

**Fecha de correcciones:** 2025-11-26
**Versión del documento:** 1.0
**Estado:** Listo para producción (tras ejecutar migración)
