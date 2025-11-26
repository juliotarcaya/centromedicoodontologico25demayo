# TESTING - Formulario de Evaluación Clínica

## 🔴 PROBLEMA IDENTIFICADO Y CORREGIDO

### Error Original:
```
localhost:8000 dice
Error al guardar: Error de validación
```

**Código HTTP:** 422 (Unprocessable Content)

### Causa Raíz:
El formulario estaba enviando datos en formato **STRING** cuando el backend esperaba **OBJETOS JSON**:

```javascript
// ❌ ANTES (INCORRECTO)
const anamnesis = `Motivo: ${this.formData.anamnesis.motivo_consulta}\n...`; // STRING
const examenClinico = `Inspección Oral: ${this.formData.examen.inspeccion_oral}\n...`; // STRING
const signosVitales = JSON.stringify(this.formData.vitales); // STRING

// ✅ AHORA (CORRECTO)
const anamnesis = {
    motivo_consulta: this.formData.anamnesis.motivo_consulta,
    enfermedad_actual: this.formData.anamnesis.enfermedad_actual,
    // ... objeto completo
};
```

---

## ✅ SOLUCIÓN APLICADA

**Archivo modificado:** `backend/templates/evaluacion_formulario.html`

### Cambios realizados:

1. **Anamnesis:** Ahora se envía como objeto JSON con campos estructurados
2. **Examen Clínico:** Ahora se envía como objeto JSON con campos estructurados
3. **Signos Vitales:** Ahora se envía como objeto JSON con conversión de tipos (int/float)
4. **Logs mejorados:** Emojis y mensajes claros en consola para debugging
5. **Manejo de errores mejorado:** Mensajes detallados con ubicación del error

---

## 🧪 INSTRUCCIONES DE TESTING

### PASO 1: Reiniciar el Servidor

**⚠️ MUY IMPORTANTE:** El servidor DEBE reiniciarse para cargar los cambios.

```bash
# Ejecutar el script de reinicio
D:\pj2026\historias_clinicas_3\REINICIAR_SERVIDOR.bat
```

O manualmente:
```bash
cd D:\pj2026\historias_clinicas_3\backend
python -m uvicorn main:app --reload
```

---

### PASO 2: Abrir el Formulario de Evaluación

1. Abre el navegador: `http://localhost:8000/pacientes`
2. Selecciona un paciente
3. Click en **"Ver Historia Clínica"**
4. Click en **"+ Nueva Evaluación"** (este botón ahora funciona gracias a la corrección anterior)
5. Serás redirigido a: `http://localhost:8000/historias/episodio/{ID}/evaluacion`

---

### PASO 3: Abrir la Consola del Navegador

**IMPORTANTE:** Abre la consola **ANTES** de comenzar a llenar el formulario.

- **Chrome/Edge:** Presiona `F12` o `Ctrl+Shift+I`
- **Firefox:** Presiona `F12` o `Ctrl+Shift+K`

---

### PASO 4: Llenar el Formulario

#### 📋 Sección 1: Anamnesis (REQUERIDO)

| Campo | Requerido | Ejemplo |
|-------|-----------|---------|
| Motivo de Consulta | ✅ Sí | "Dolor en muela superior derecha" |
| Enfermedad Actual | ❌ No | "Dolor intenso desde hace 3 días" |
| Antecedentes Médicos | ❌ No | "Hipertensión controlada" |
| ¿Tiene alergias? | ❌ No | Seleccionar Sí/No |
| Especificar Alergias | ❌ No | "Penicilina" (solo si marcó "Sí") |

**Después de llenar:** Click en **"Siguiente"**

---

#### 🩺 Sección 2: Examen Clínico (REQUERIDO)

| Campo | Requerido | Ejemplo |
|-------|-----------|---------|
| Inspección Oral | ✅ Sí | "Cavidad oral bien hidratada, sin lesiones visibles" |
| Tejidos Blandos | ❌ No | "Encías levemente inflamadas en zona posteroinferior" |
| Tejidos Duros | ❌ No | "Pieza 16 con caries profunda" |
| Hallazgos Relevantes | ❌ No | "Presencia de sarro supragingival" |

**Después de llenar:** Click en **"Siguiente"**

---

#### ❤️ Sección 3: Signos Vitales (OPCIONAL)

| Campo | Requerido | Ejemplo | Rango |
|-------|-----------|---------|-------|
| Presión Arterial | ❌ No | "120/80" | Formato: sistólica/diastólica |
| Frecuencia Cardíaca | ❌ No | 75 | 40-200 lpm |
| Temperatura | ❌ No | 36.5 | 35-42 °C |
| Saturación O₂ | ❌ No | 98 | 70-100 % |
| Peso | ❌ No | 70.5 | 1-300 kg |
| Talla | ❌ No | 170 | 50-250 cm |
| Observaciones | ❌ No | "Paciente estable" | - |

**Después de llenar:** Click en **"Siguiente"**

---

#### 🦷 Sección 4: Odontograma (OPCIONAL)

1. Selecciona el marcador: **Afectado**, **Tratado**, o **Ausente**
2. Haz clic en las piezas dentales del diagrama
3. Las piezas se marcarán con colores:
   - 🔴 **Rojo:** Afectado
   - 🟢 **Verde:** Tratado
   - ⚫ **Gris:** Ausente
4. Agrega notas si es necesario

**Sistema FDI:** Los dientes se numeran del 11-48:
- Cuadrante 1: Superior derecha (11-18)
- Cuadrante 2: Superior izquierda (21-28)
- Cuadrante 3: Inferior izquierda (31-38)
- Cuadrante 4: Inferior derecha (41-48)

**Después de llenar:** Click en **"Siguiente"**

---

#### 📸 Sección 5: Anexos e Imágenes (OPCIONAL)

1. Selecciona el tipo de anexo: **Radiografía**, **Fotografía**, **Tomografía**, o **Documento**
2. Arrastra archivos o haz clic para seleccionar
3. Formatos aceptados: JPG, PNG, PDF (máx. 5MB)
4. Agrega notas generales si es necesario

**Después de llenar:** Click en **"Finalizar y Guardar"**

---

### PASO 5: Verificar Logs en Consola

Cuando hagas clic en **"Finalizar y Guardar"**, deberías ver en la consola:

#### ✅ Logs Exitosos:
```javascript
📤 Enviando evaluación: {
  episodio_id: 28,
  anamnesis: {
    motivo_consulta: "Dolor en muela superior derecha",
    enfermedad_actual: "Dolor intenso desde hace 3 días",
    ...
  },
  examen_clinico: {
    inspeccion_oral: "Cavidad oral bien hidratada...",
    ...
  },
  signos_vitales: {
    presion_arterial: "120/80",
    frecuencia_cardiaca: 75,
    ...
  },
  notas: "..."
}

📥 Respuesta del servidor: 201 Created

✅ Evaluación creada: {
  id: 123,
  episodio_id: 28,
  anamnesis: {...},
  ...
}
```

**Resultado:** Aparecerá un alert "Evaluación guardada exitosamente" y serás redirigido a la historia clínica.

---

#### ❌ Logs de Error:

Si hay un error, verás:
```javascript
📤 Enviando evaluación: {...}
📥 Respuesta del servidor: 422 Unprocessable Content
❌ Error del servidor: {
  detail: [
    {
      loc: ["body", "anamnesis"],
      msg: "value is not a valid dict",
      type: "type_error.dict"
    }
  ]
}
```

**Resultado:** Aparecerá un alert con el error detallado.

---

### PASO 6: Verificar en Base de Datos

```sql
-- Ver la evaluación recién creada
SELECT id, episodio_id, anamnesis, examen_clinico, signos_vitales, notas, creado_en
FROM evaluaciones
ORDER BY creado_en DESC
LIMIT 1;

-- Ver odontograma (si se creó)
SELECT id, evaluacion_id, esquema, notas
FROM odontogramas
WHERE evaluacion_id = (SELECT id FROM evaluaciones ORDER BY creado_en DESC LIMIT 1);

-- Ver piezas dentales marcadas (si hay)
SELECT id, odontograma_id, pieza_codigo, estado
FROM odontograma_piezas
WHERE odontograma_id = (SELECT id FROM odontogramas ORDER BY creado_en DESC LIMIT 1);

-- Ver anexos subidos (si hay)
SELECT id, episodio_id, tipo, archivo_url, meta_data, creado_en
FROM anexos
WHERE episodio_id = 28
ORDER BY creado_en DESC;
```

---

## 🔍 CASOS DE PRUEBA

### TEST 1: Mínimo Requerido ✅
**Objetivo:** Probar el formulario con solo los campos obligatorios.

**Pasos:**
1. Llenar **Motivo de Consulta** (Anamnesis)
2. Llenar **Inspección Oral** (Examen Clínico)
3. Dejar todo lo demás vacío
4. Guardar

**Resultado Esperado:** ✅ Evaluación guardada exitosamente

---

### TEST 2: Formulario Completo ✅
**Objetivo:** Probar todos los campos del formulario.

**Pasos:**
1. Llenar TODOS los campos de Anamnesis
2. Llenar TODOS los campos de Examen Clínico
3. Llenar TODOS los campos de Signos Vitales
4. Marcar varias piezas dentales en Odontograma
5. Subir 2-3 imágenes en Anexos
6. Guardar

**Resultado Esperado:** ✅ Evaluación guardada con todos los datos

---

### TEST 3: Campos Numéricos Inválidos ❌
**Objetivo:** Probar validación de rangos numéricos.

**Pasos:**
1. Llenar campos obligatorios
2. En Signos Vitales:
   - Frecuencia Cardíaca: 300 (fuera de rango 40-200)
   - Temperatura: 50 (fuera de rango 35-42)
3. Intentar guardar

**Resultado Esperado:** ⚠️ Navegador debe validar antes de enviar (HTML5 validation)

---

### TEST 4: Archivo Muy Grande ❌
**Objetivo:** Probar límite de tamaño de archivos.

**Pasos:**
1. Llenar campos obligatorios
2. En Anexos, intentar subir un archivo > 5MB
3. Guardar

**Resultado Esperado:** ⚠️ Alert: "El archivo {nombre} es muy grande (máx. 5MB)"

---

### TEST 5: Guardar Borrador 💾
**Objetivo:** Probar funcionalidad de borrador.

**Pasos:**
1. Llenar solo algunos campos
2. Click en **"Guardar Borrador"** (botón en el navbar)
3. Verificar que se guarda

**Resultado Esperado:** ✅ Alert: "Borrador guardado"

---

### TEST 6: Navegar Entre Secciones ↔️
**Objetivo:** Probar navegación del stepper.

**Pasos:**
1. Llenar Anamnesis
2. Click "Siguiente" → Ir a Examen Clínico
3. Click "Anterior" → Volver a Anamnesis
4. Verificar que los datos se mantienen

**Resultado Esperado:** ✅ Datos no se pierden al navegar

---

## 📊 CHECKLIST DE VERIFICACIÓN

- [ ] Servidor backend reiniciado con el script `REINICIAR_SERVIDOR.bat`
- [ ] Consola del navegador abierta (F12)
- [ ] Formulario de evaluación cargado correctamente
- [ ] TEST 1: Mínimo requerido → ✅ Evaluación guardada
- [ ] TEST 2: Formulario completo → ✅ Todos los datos guardados
- [ ] TEST 3: Validación de rangos funciona
- [ ] TEST 4: Límite de archivos funciona
- [ ] TEST 5: Borrador se guarda correctamente
- [ ] TEST 6: Navegación entre secciones funciona
- [ ] Logs en consola muestran emojis y mensajes claros
- [ ] Datos visibles en base de datos
- [ ] Redirección a historia clínica después de guardar

---

## 🐛 POSIBLES ERRORES Y SOLUCIONES

### Error 1: "Error al guardar: Error de validación"
**Causa:** El servidor antiguo sigue corriendo.
**Solución:** Reinicia el servidor con `REINICIAR_SERVIDOR.bat`

---

### Error 2: "Episodio no encontrado"
**Causa:** El episodio_id no existe en la base de datos.
**Solución:**
```sql
SELECT id FROM episodios WHERE id = 28;
```
Si no existe, crea un episodio nuevo desde la historia clínica.

---

### Error 3: "Cannot read properties of null"
**Causa:** El formulario no cargó correctamente.
**Solución:** Recarga la página (F5) y verifica que Alpine.js está funcionando.

---

### Error 4: "401 Unauthorized"
**Causa:** El token de sesión expiró.
**Solución:** Cierra sesión y vuelve a iniciar sesión.

---

### Error 5: "404 Not Found" al guardar anexos
**Causa:** El endpoint de anexos no está implementado.
**Solución:** Los anexos son opcionales. Puedes continuar sin ellos.

---

## 📝 NOTAS IMPORTANTES

1. **Campos obligatorios:**
   - ✅ Motivo de Consulta (Anamnesis)
   - ✅ Inspección Oral (Examen Clínico)
   - ❌ Todo lo demás es opcional

2. **Conversión de tipos:**
   - Frecuencia Cardíaca, Saturación O₂, Talla → `parseInt()`
   - Temperatura, Peso → `parseFloat()`
   - Presión Arterial → String (formato "120/80")

3. **Formato de datos:**
   - Anamnesis → Objeto JSON (no string)
   - Examen Clínico → Objeto JSON (no string)
   - Signos Vitales → Objeto JSON (no string)

4. **Odontograma:**
   - Sistema FDI (11-48)
   - Estados: "afectado", "tratado", "ausente", "sano"
   - Se guarda en tabla separada `odontogramas`

5. **Anexos:**
   - Máximo 5MB por archivo
   - Formatos: JPG, PNG, PDF
   - Se suben después de crear la evaluación

---

## 🎯 RESULTADO ESPERADO FINAL

Después de completar todos los tests:

✅ Formulario de evaluación funciona correctamente
✅ Datos se guardan en formato JSON (no strings)
✅ Validaciones funcionan
✅ Logs claros en consola
✅ Mensajes de error detallados
✅ Redirección automática después de guardar
✅ Datos visibles en base de datos
✅ Odontograma se guarda correctamente (si se usa)
✅ Anexos se suben correctamente (si se usan)

---

**Fecha de creación:** 2025-11-26
**Versión:** 1.0
**Módulo:** Historias Clínicas - Formulario de Evaluación
**Estado:** Listo para testing
