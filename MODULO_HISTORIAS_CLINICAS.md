# Módulo de Historias Clínicas Odontológicas

## Índice
1. [Descripción General](#descripción-general)
2. [Arquitectura](#arquitectura)
3. [Modelos de Datos](#modelos-de-datos)
4. [API Endpoints](#api-endpoints)
5. [Catálogos](#catálogos)
6. [Ejemplos de Uso](#ejemplos-de-uso)
7. [Testing](#testing)

---

## Descripción General

El módulo de Historias Clínicas Odontológicas es un sistema completo para la gestión de registros médicos dentales que incluye:

- ✅ **Evaluaciones clínicas** con anamnesis, examen clínico y signos vitales
- ✅ **Odontogramas** con sistema FDI (52 piezas dentales)
- ✅ **Gestión de imágenes** (radiografías, fotografías, tomografías)
- ✅ **Diagnósticos** con catálogo CIE-10
- ✅ **Procedimientos** con precios y estados
- ✅ **Seguimiento por episodio** de atención

---

## Arquitectura

### Capas del Sistema

```
┌─────────────────────────────────────────────┐
│           API REST (FastAPI)                │
│  /api/historias-clinicas/*                  │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│          Capa de Servicios                  │
│  - HistoriaClinicaService                   │
│  - EvaluacionService                        │
│  - OdontogramaService                       │
│  - AnexoService                             │
│  - DiagnosticoService                       │
│  - ProcedimientoService                     │
│  - FileUploadService                        │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│         Capa de Repositorios                │
│  - Acceso a datos con SQLAlchemy            │
│  - Queries optimizadas con joins            │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│           Base de Datos MySQL               │
│  - 9 tablas nuevas                          │
│  - 3 catálogos precargados                  │
└─────────────────────────────────────────────┘
```

---

## Modelos de Datos

### 1. HistoriaClinica
Contenedor principal, una por paciente.

```python
{
  "id": int,
  "paciente_id": int,
  "notas": str,
  "creado_en": datetime,
  "episodios": [Episodio]
}
```

### 2. Evaluacion
Evaluación clínica completa de un episodio.

```python
{
  "id": int,
  "episodio_id": int,
  "anamnesis": {
    "motivo_consulta": str,
    "antecedentes_medicos": [str],
    "alergias": [str],
    "medicacion_actual": [str],
    "habitos": {
      "fumador": bool,
      "bruxismo": bool,
      "higiene_oral": str
    }
  },
  "examen_clinico": {
    "extraoral": {},
    "intraoral": {},
    "tejidos_blandos": {}
  },
  "signos_vitales": {
    "presion_arterial": str,
    "frecuencia_cardiaca": int,
    "temperatura": float
  },
  "notas": str
}
```

### 3. Odontograma
Diagrama del estado dental (sistema FDI).

```python
{
  "id": int,
  "evaluacion_id": int,
  "esquema": "FDI",
  "piezas": [
    {
      "pieza_codigo": "16",  // Sistema FDI
      "estado": "cariado",   // sano, cariado, obturado, corona, ausente, implante
      "caras": '{"oclusal": "caries"}',
      "observaciones": str
    }
  ]
}
```

### 4. Anexo
Archivos adjuntos (imágenes, documentos).

```python
{
  "id": int,
  "episodio_id": int,
  "tipo": str,  // 'radiografia', 'fotografia', 'tomografia', 'documento'
  "archivo_url": str,
  "meta_data": {
    "nombre_original": str,
    "tamanio": int,
    "mime_type": str
  }
}
```

### 5. EpisodioDiagnostico
Diagnóstico asociado a un episodio.

```python
{
  "id": int,
  "episodio_id": int,
  "diagnostico_codigo": "K02.1",  // CIE-10
  "pieza_codigo": "16",           // Opcional
  "severidad": "moderada",        // leve, moderada, severa
  "notas": str
}
```

### 6. EpisodioProcedimiento
Procedimiento realizado o planificado.

```python
{
  "id": int,
  "episodio_id": int,
  "procedimiento_codigo": "OBTU002",
  "pieza_codigo": "16",
  "cantidad": 1,
  "estado": "pendiente",  // pendiente, en_proceso, completado, cancelado
  "precio": 4500.00,
  "notas": str
}
```

---

## API Endpoints

### Historias Clínicas

#### GET `/api/historias-clinicas/paciente/{paciente_id}`
Obtiene la historia clínica completa de un paciente.

**Response 200:**
```json
{
  "id": 1,
  "paciente_id": 1,
  "notas": "...",
  "creado_en": "2025-11-24T10:00:00",
  "episodios": [...]
}
```

#### PUT `/api/historias-clinicas/{historia_id}`
Actualiza notas generales de la historia clínica.

**Body:**
```json
{
  "notas": "Nueva nota general"
}
```

---

### Evaluaciones

#### POST `/api/historias-clinicas/evaluaciones`
Crea una evaluación clínica.

**Body:**
```json
{
  "episodio_id": 1,
  "anamnesis": {...},
  "examen_clinico": {...},
  "signos_vitales": {...},
  "notas": "..."
}
```

#### GET `/api/historias-clinicas/evaluaciones/episodio/{episodio_id}`
Obtiene la evaluación de un episodio.

#### PUT `/api/historias-clinicas/evaluaciones/{evaluacion_id}`
Actualiza una evaluación existente.

---

### Odontogramas

#### POST `/api/historias-clinicas/odontogramas`
Crea un odontograma con piezas dentales.

**Body:**
```json
{
  "evaluacion_id": 1,
  "esquema": "FDI",
  "piezas": [
    {
      "pieza_codigo": "16",
      "estado": "cariado",
      "caras": "{\"oclusal\": \"caries\"}",
      "observaciones": "Caries profunda"
    }
  ],
  "notas": "..."
}
```

#### GET `/api/historias-clinicas/odontogramas/evaluacion/{evaluacion_id}`
Obtiene el odontograma de una evaluación.

---

### Anexos (Imágenes)

#### POST `/api/historias-clinicas/anexos/upload`
Sube un archivo (radiografía, fotografía, etc.).

**Form Data:**
- `episodio_id`: int
- `tipo`: string ('radiografia', 'fotografia', 'tomografia', 'documento')
- `file`: archivo

**Validaciones:**
- Imágenes: .jpg, .jpeg, .png, .gif, .bmp, .tiff
- Documentos: .pdf, .doc, .docx
- Tamaño máximo: 10 MB

#### GET `/api/historias-clinicas/anexos/episodio/{episodio_id}?tipo=radiografia`
Obtiene anexos de un episodio, opcionalmente filtrados por tipo.

#### DELETE `/api/historias-clinicas/anexos/{anexo_id}`
Elimina un anexo.

---

### Diagnósticos

#### POST `/api/historias-clinicas/diagnosticos`
Crea un diagnóstico.

**Body:**
```json
{
  "episodio_id": 1,
  "diagnostico_codigo": "K02.1",
  "pieza_codigo": "16",
  "severidad": "moderada",
  "notas": "Caries de dentina"
}
```

#### GET `/api/historias-clinicas/diagnosticos/episodio/{episodio_id}`
Obtiene diagnósticos de un episodio.

---

### Procedimientos

#### POST `/api/historias-clinicas/procedimientos`
Crea un procedimiento.

**Body:**
```json
{
  "episodio_id": 1,
  "procedimiento_codigo": "OBTU002",
  "pieza_codigo": "16",
  "cantidad": 1,
  "estado": "pendiente",
  "precio": 4500.00,
  "notas": "..."
}
```

#### PUT `/api/historias-clinicas/procedimientos/{procedimiento_id}`
Actualiza el estado de un procedimiento.

**Body:**
```json
{
  "estado": "completado",
  "notas": "Procedimiento completado"
}
```

#### GET `/api/historias-clinicas/procedimientos/episodio/{episodio_id}`
Obtiene procedimientos de un episodio.

---

### Catálogos

#### GET `/api/historias-clinicas/catalogos/piezas`
Lista todas las piezas dentales (52 en sistema FDI).

#### GET `/api/historias-clinicas/catalogos/diagnosticos`
Lista todos los diagnósticos disponibles.

#### GET `/api/historias-clinicas/catalogos/procedimientos`
Lista todos los procedimientos disponibles con precios.

---

## Catálogos

### Piezas Dentales (Sistema FDI)

**Dientes Permanentes:**
- Cuadrante 1: 11-18 (Superior derecho)
- Cuadrante 2: 21-28 (Superior izquierdo)
- Cuadrante 3: 31-38 (Inferior izquierdo)
- Cuadrante 4: 41-48 (Inferior derecho)

**Dientes Deciduos:**
- Cuadrante 5: 51-55 (Superior derecho temporal)
- Cuadrante 6: 61-65 (Superior izquierdo temporal)
- Cuadrante 7: 71-75 (Inferior izquierdo temporal)
- Cuadrante 8: 81-85 (Inferior derecho temporal)

### Diagnósticos Precargados

| Código | Nombre | Descripción |
|--------|--------|-------------|
| K02.0 | Caries limitada al esmalte | Caries inicial |
| K02.1 | Caries de dentina | Caries que ha penetrado en la dentina |
| K02.2 | Caries del cemento | Caries radicular |
| K04.0 | Pulpitis | Inflamación de la pulpa dental |
| K04.5 | Periodontitis apical crónica | Infección crónica en el ápice |
| K05.0 | Gingivitis aguda | Inflamación aguda de las encías |
| K05.1 | Gingivitis crónica | Inflamación crónica de las encías |
| K05.3 | Periodontitis crónica | Enfermedad periodontal crónica |
| K08.1 | Pérdida de dientes | Ausencia dental |
| K03.0 | Atrición dental | Desgaste excesivo |
| K10.3 | Alveolitis del maxilar | Inflamación post-extracción |

### Procedimientos Precargados

| Código | Nombre | Duración | Precio Base |
|--------|--------|----------|-------------|
| CONS001 | Consulta odontológica | 30 min | $1,500 |
| OBTU001 | Obturación amalgama | 45 min | $3,500 |
| OBTU002 | Obturación resina | 60 min | $4,500 |
| ENDO001 | Endodoncia unirradicular | 90 min | $12,000 |
| ENDO002 | Endodoncia birradicular | 120 min | $15,000 |
| ENDO003 | Endodoncia multirradicular | 150 min | $18,000 |
| EXTR001 | Extracción simple | 30 min | $3,000 |
| EXTR002 | Extracción compleja | 60 min | $6,000 |
| LIMPZ001 | Limpieza dental | 45 min | $2,500 |
| BLAN001 | Blanqueamiento dental | 90 min | $8,000 |
| RX001 | Radiografía periapical | 10 min | $800 |
| RX002 | Radiografía panorámica | 15 min | $2,000 |
| CORO001 | Corona de porcelana | 120 min | $25,000 |
| IMPL001 | Implante dental | 90 min | $35,000 |

---

## Ejemplos de Uso

### Flujo Completo con curl

#### 1. Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@clinica.com",
    "password": "admin123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

#### 2. Obtener Historia Clínica
```bash
curl -X GET http://localhost:8000/api/historias-clinicas/paciente/1 \
  -H "Authorization: Bearer TOKEN"
```

#### 3. Crear Evaluación
```bash
curl -X POST http://localhost:8000/api/historias-clinicas/evaluaciones \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "episodio_id": 1,
    "anamnesis": {
      "motivo_consulta": "Control periódico",
      "alergias": ["Penicilina"],
      "habitos": {"fumador": false}
    },
    "signos_vitales": {
      "presion_arterial": "120/80",
      "frecuencia_cardiaca": 72
    }
  }'
```

#### 4. Crear Odontograma
```bash
curl -X POST http://localhost:8000/api/historias-clinicas/odontogramas \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "evaluacion_id": 1,
    "esquema": "FDI",
    "piezas": [
      {
        "pieza_codigo": "16",
        "estado": "cariado",
        "caras": "{\"oclusal\": \"caries\"}",
        "observaciones": "Caries profunda"
      }
    ]
  }'
```

#### 5. Subir Radiografía
```bash
curl -X POST http://localhost:8000/api/historias-clinicas/anexos/upload \
  -H "Authorization: Bearer TOKEN" \
  -F "episodio_id=1" \
  -F "tipo=radiografia" \
  -F "file=@radiografia.jpg"
```

#### 6. Crear Diagnóstico
```bash
curl -X POST http://localhost:8000/api/historias-clinicas/diagnosticos \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "episodio_id": 1,
    "diagnostico_codigo": "K02.1",
    "pieza_codigo": "16",
    "severidad": "moderada"
  }'
```

#### 7. Crear Procedimiento
```bash
curl -X POST http://localhost:8000/api/historias-clinicas/procedimientos \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "episodio_id": 1,
    "procedimiento_codigo": "OBTU002",
    "pieza_codigo": "16",
    "estado": "pendiente",
    "precio": 4500
  }'
```

---

## Testing

### Ejecutar Tests Automatizados

```bash
cd backend
python test_historias_clinicas.py
```

El script de testing ejecuta un flujo completo:
1. Login
2. Obtener catálogos
3. Obtener historia clínica
4. Crear evaluación
5. Crear odontograma
6. Crear diagnóstico
7. Crear procedimiento
8. Actualizar procedimiento
9. Verificar historia clínica completa

### Tests Unitarios

Para testing más exhaustivo, se recomienda usar pytest:

```bash
pip install pytest pytest-asyncio
pytest backend/tests/ -v
```

---

## Mejores Prácticas

### 1. Seguridad
- ✅ Todos los endpoints requieren autenticación (Bearer token)
- ✅ Validación de tipos de archivo en uploads
- ✅ Límite de tamaño de archivo (10MB)
- ⚠️ **Pendiente**: Implementar control de acceso por roles

### 2. Validación de Datos
- ✅ Schemas Pydantic para validación automática
- ✅ Validación de códigos contra catálogos
- ✅ Foreign key constraints en base de datos

### 3. Performance
- ✅ Uso de eager loading (joinedload) para relaciones
- ✅ Índices en columnas frecuentemente consultadas
- ✅ Paginación en endpoints de listado

### 4. Mantenibilidad
- ✅ Separación en capas (routes → services → repositories)
- ✅ Código documentado con docstrings
- ✅ Nombres descriptivos y convenciones consistentes

---

## Próximas Mejoras Sugeridas

1. **Control de Permisos**: Implementar decoradores de autorización por rol
2. **Versionado de Odontogramas**: Mantener historial de cambios
3. **Firma Digital**: Para consentimientos informados
4. **Integración con PACS**: Para gestión avanzada de imágenes médicas
5. **Reportes PDF**: Generar informes descargables
6. **Notificaciones**: Alertas de procedimientos pendientes
7. **Búsqueda Avanzada**: Filtros complejos en historia clínica
8. **Exportación**: Formatos HL7 FHIR para interoperabilidad

---

## Soporte y Contacto

Para reportar issues o contribuir:
- GitHub: [repositorio del proyecto]
- Email: dev@clinica.com

**Versión del Módulo**: 1.0.0
**Última actualización**: 2025-11-24
