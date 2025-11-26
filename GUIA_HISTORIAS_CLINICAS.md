# Guía de Usuario - Módulo de Historias Clínicas Odontológicas

## Introducción

El módulo de Historias Clínicas es un sistema completo para la gestión de registros odontológicos que cumple con las mejores prácticas internacionales y estándares de accesibilidad web (WCAG 2.1 AA).

## Características Principales

### 1. Sistema de Numeración FDI
- Implementa el sistema internacional de numeración dental FDI (Fédération Dentaire Internationale)
- Soporte completo para 52 piezas dentales:
  - Cuadrantes 1-4: Dientes permanentes (32 piezas)
  - Cuadrantes 5-8: Dientes temporales/deciduos (20 piezas)

### 2. Gestión Integral de Episodios Clínicos
- **Evaluaciones clínicas**: Anamnesis, examen clínico, signos vitales
- **Odontogramas interactivos**: Registro visual del estado de cada pieza dental
- **Diagnósticos**: Codificación ICD-10 para diagnósticos odontológicos
- **Procedimientos**: Catálogo de procedimientos con precios y estados
- **Anexos**: Gestión de imágenes (radiografías, fotografías) y documentos

### 3. Interfaz Responsiva y Accesible
- Diseño mobile-first con breakpoints para tablet y desktop
- Contraste de colores 4.5:1 (WCAG 2.1 AA)
- Objetivos táctiles de 44px mínimo
- Navegación completa por teclado
- Soporte para lectores de pantalla

## Acceso al Módulo

### Desde el Dashboard
1. Iniciar sesión en el sistema
2. En el Dashboard, sección "Acciones Rápidas"
3. Hacer clic en "Historias Clínicas"
4. Se mostrará la lista de pacientes

### URL Directa
- Lista de pacientes: `http://localhost:8000/historias`

## Flujo de Trabajo

### 1. Buscar y Seleccionar Paciente

**Ubicación**: `/historias`

**Funcionalidades**:
- Búsqueda en tiempo real por nombre, apellido o documento
- Grid responsivo de tarjetas de pacientes
- Indicadores visuales de información del paciente

**Acciones**:
- Escribir en el campo de búsqueda para filtrar pacientes
- Hacer clic en una tarjeta para ver la historia clínica completa

### 2. Visualizar Historia Clínica

**Ubicación**: `/historias/paciente/{id}`

**Secciones (Tabs)**:

#### Tab 1: Evaluaciones
- Lista cronológica de todas las evaluaciones realizadas
- Ver detalles de anamnesis, examen clínico y signos vitales
- Acceso rápido a cada evaluación

#### Tab 2: Odontograma
- Visualización del estado actual de todas las piezas dentales
- Código de colores:
  - Verde: Sano
  - Amarillo: Cariado
  - Azul: Obturado
  - Gris: Ausente
  - Rojo: Extracción indicada
- Sistema FDI completo con 52 piezas

#### Tab 3: Anexos
- Galería de imágenes (radiografías, fotografías intraorales/extraorales)
- Lista de documentos adjuntos
- Metadata: fecha de carga, tipo, tamaño

#### Tab 4: Diagnósticos
- Historial completo de diagnósticos
- Códigos ICD-10
- Piezas afectadas
- Severidad y notas clínicas

#### Tab 5: Procedimientos
- Lista de procedimientos realizados y planificados
- Estados: pendiente, en_progreso, completado, cancelado
- Precios y totales
- Fechas de realización

### 3. Crear Nueva Evaluación Clínica

**Ubicación**: `/historias/episodio/{episodio_id}/evaluacion`

**Formulario de 5 Pasos**:

#### Paso 1: Anamnesis
Recopilar información del paciente:
- Motivo de consulta
- Antecedentes médicos generales
- Alergias conocidas
- Medicación actual
- Hábitos:
  - Fumador (sí/no)
  - Bruxismo (sí/no)
  - Higiene oral (excelente/buena/regular/deficiente)

#### Paso 2: Examen Clínico
Registro detallado de:
- **Examen Extraoral**:
  - Simetría facial
  - ATM (articulación temporomandibular)
  - Ganglios linfáticos
- **Examen Intraoral**:
  - Mucosa oral
  - Lengua
  - Paladar
  - Piso de boca
- **Tejidos Blandos**:
  - Estado de encías
  - Frenillos
  - Labios

#### Paso 3: Signos Vitales
Mediciones clínicas:
- Presión arterial (formato: 120/80)
- Frecuencia cardíaca (latidos por minuto)
- Temperatura corporal (°C)
- Frecuencia respiratoria
- Saturación de oxígeno (%)

#### Paso 4: Odontograma Interactivo
Marcar estado de piezas dentales:
1. Seleccionar herramienta (estado):
   - Sano
   - Afectado (cariado)
   - Tratado (obturado)
   - Ausente
   - Por extraer
2. Hacer clic en piezas para aplicar estado
3. Agregar observaciones por pieza
4. Sistema guarda automáticamente al avanzar

#### Paso 5: Anexos (Opcional)
Subir archivos:
- **Imágenes**: radiografías, fotografías clínicas
  - Formatos: JPG, PNG, GIF, BMP, TIFF
  - Tamaño máximo: 10 MB por archivo
- **Documentos**: PDF, informes de laboratorio
- Método: arrastrar y soltar o seleccionar archivos
- Se guarda automáticamente con metadata

**Navegación**:
- Botones "Anterior" y "Siguiente" para moverse entre pasos
- Indicador visual de progreso (1/5, 2/5, etc.)
- Botón "Guardar" al final del proceso

## API REST

### Autenticación
Todos los endpoints requieren autenticación JWT:
```bash
Authorization: Bearer {token}
```

### Endpoints Principales

#### Obtener Historia Clínica
```bash
GET /api/historias-clinicas/paciente/{paciente_id}
```
Retorna historia completa con todos los episodios, evaluaciones, diagnósticos y procedimientos.

#### Crear Evaluación
```bash
POST /api/historias-clinicas/evaluaciones
Content-Type: application/json

{
  "episodio_id": 1,
  "anamnesis": {...},
  "examen_clinico": {...},
  "signos_vitales": {...},
  "notas": "..."
}
```

#### Crear Odontograma
```bash
POST /api/historias-clinicas/odontogramas
Content-Type: application/json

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
  ]
}
```

#### Subir Anexo
```bash
POST /api/historias-clinicas/anexos/upload
Content-Type: multipart/form-data

episodio_id: 1
tipo: radiografia
file: [archivo]
```

#### Crear Diagnóstico
```bash
POST /api/historias-clinicas/diagnosticos
Content-Type: application/json

{
  "episodio_id": 1,
  "diagnostico_codigo": "K02.1",
  "pieza_codigo": "16",
  "severidad": "moderada",
  "notas": "Caries de dentina"
}
```

#### Crear Procedimiento
```bash
POST /api/historias-clinicas/procedimientos
Content-Type: application/json

{
  "episodio_id": 1,
  "procedimiento_codigo": "OBTU002",
  "pieza_codigo": "16",
  "cantidad": 1,
  "estado": "pendiente",
  "precio": 4500.00,
  "notas": "Obturación con resina"
}
```

### Catálogos

#### Piezas Dentales
```bash
GET /api/historias-clinicas/catalogos/piezas
```
Retorna las 52 piezas del sistema FDI.

#### Diagnósticos
```bash
GET /api/historias-clinicas/catalogos/diagnosticos
```
Retorna catálogo de diagnósticos odontológicos con códigos ICD-10.

#### Procedimientos
```bash
GET /api/historias-clinicas/catalogos/procedimientos
```
Retorna catálogo de procedimientos con precios base y duración estimada.

## Pruebas

### Script de Pruebas Automatizado
```bash
cd backend
python test_historias_clinicas.py
```

Este script ejecuta:
1. Login y obtención de token
2. Consulta de catálogos
3. Obtención de historia clínica
4. Creación de evaluación completa
5. Creación de odontograma con piezas
6. Creación de diagnósticos
7. Creación de procedimientos
8. Actualización de estado de procedimientos
9. Verificación de historia clínica completa

### Ejemplos con cURL
```bash
bash EJEMPLOS_API_HISTORIAS_CLINICAS.sh
```

Script interactivo que demuestra paso a paso el uso de la API.

## Estructura de Archivos

### Backend
```
backend/
├── app/
│   ├── models/
│   │   ├── evaluacion.py          # Modelo de evaluación clínica
│   │   ├── odontograma.py         # Modelos de odontograma
│   │   ├── episodio_clinico.py    # Diagnósticos y procedimientos
│   │   ├── anexo.py               # Anexos/archivos adjuntos
│   │   └── catalogo.py            # Catálogos de referencia
│   │
│   ├── schemas/
│   │   ├── historia_clinica.py    # Schemas Pydantic (30+)
│   │   └── catalogo.py            # Schemas de catálogos
│   │
│   ├── repositories/
│   │   └── historia_clinica_repository.py  # 9 repositorios
│   │
│   ├── services/
│   │   ├── historia_clinica_service.py     # 6 servicios
│   │   └── file_upload_service.py          # Gestión de archivos
│   │
│   └── routes/
│       └── historias_clinicas.py           # 15 endpoints REST
│
├── templates/
│   ├── historias_lista.html               # Lista de pacientes
│   ├── historia_clinica.html              # Vista de historia
│   └── evaluacion_formulario.html         # Formulario de evaluación
│
├── poblar_catalogos_odontologicos.py      # Script de población
├── test_historias_clinicas.py             # Suite de tests
└── main.py                                # Integración con app

Documentación/
├── MODULO_HISTORIAS_CLINICAS.md           # Documentación técnica
├── EJEMPLOS_API_HISTORIAS_CLINICAS.sh     # Ejemplos API
└── GUIA_HISTORIAS_CLINICAS.md            # Esta guía
```

## Base de Datos

### Tablas Principales

1. **historias_clinicas**: Contenedor principal por paciente
2. **episodios**: Eventos clínicos (citas)
3. **evaluaciones**: Evaluaciones clínicas detalladas
4. **odontogramas**: Registros de estado dental
5. **odontograma_pieza**: Estado individual de cada pieza
6. **episodio_diagnostico**: Diagnósticos por episodio
7. **episodio_procedimiento**: Procedimientos por episodio
8. **anexos**: Archivos adjuntos

### Tablas de Catálogo

1. **piezas_catalogo**: 52 piezas dentales FDI
2. **diagnosticos_catalogo**: Diagnósticos ICD-10
3. **procedimientos_catalogo**: Procedimientos odontológicos

## Características Técnicas

### Tecnologías Frontend
- **Alpine.js**: Framework reactivo ligero
- **Tailwind CSS**: Diseño utility-first
- **Fetch API**: Comunicación con backend
- **LocalStorage**: Persistencia de sesión

### Tecnologías Backend
- **FastAPI**: Framework web asíncrono
- **SQLAlchemy**: ORM para base de datos
- **Pydantic**: Validación de datos
- **JWT**: Autenticación stateless

### Seguridad
- Autenticación JWT obligatoria
- Validación de tipos de archivo
- Límites de tamaño de archivo (10 MB)
- Sanitización de nombres de archivo
- CORS configurado
- Rate limiting
- SQL injection prevention (ORM)

### Rendimiento
- Queries optimizadas con joinedload
- Índices en foreign keys
- Paginación disponible en endpoints
- Compresión de respuestas JSON
- Cache de catálogos

## Mejores Prácticas de Uso

### Para Profesionales de la Salud

1. **Registro Completo**: Llenar todos los campos de anamnesis para tener un historial completo
2. **Odontograma Actualizado**: Actualizar el odontograma en cada evaluación
3. **Documentación Visual**: Subir radiografías y fotografías relevantes
4. **Codificación Correcta**: Usar códigos ICD-10 apropiados para diagnósticos
5. **Seguimiento de Procedimientos**: Actualizar estados de procedimientos (pendiente → completado)

### Para Administradores

1. **Catálogos**: Mantener actualizados precios de procedimientos
2. **Respaldos**: Realizar backups regulares de historias clínicas
3. **Permisos**: Configurar roles apropiados (solo profesionales pueden crear evaluaciones)
4. **Almacenamiento**: Monitorear espacio en disco para anexos
5. **Auditoría**: Revisar logs de acceso a historias clínicas

## Solución de Problemas

### La historia clínica no se muestra
- Verificar que el paciente existe en el sistema
- Verificar token JWT válido
- Revisar consola del navegador para errores

### No puedo subir imágenes
- Verificar tamaño de archivo (máx 10 MB)
- Verificar formato (JPG, PNG, GIF, BMP, TIFF)
- Verificar permisos de escritura en static/uploads/

### El odontograma no se guarda
- Verificar que existe una evaluación previa
- Asegurarse de usar códigos FDI válidos (11-18, 21-28, etc.)
- Revicar que el estado sea válido (sano, cariado, obturado, ausente, etc.)

### Errores de validación
- Revisar que todos los campos obligatorios estén completos
- Verificar formato de datos (ej: presión arterial debe ser "120/80")
- Consultar documentación de schemas en MODULO_HISTORIAS_CLINICAS.md

## Documentación Adicional

- **Documentación Técnica Completa**: `MODULO_HISTORIAS_CLINICAS.md`
- **Ejemplos de API**: `EJEMPLOS_API_HISTORIAS_CLINICAS.sh`
- **Suite de Tests**: `backend/test_historias_clinicas.py`
- **Documentación API Interactiva**: `http://localhost:8000/docs`

## Soporte

Para reportar problemas o solicitar nuevas funcionalidades, consultar con el equipo de desarrollo del sistema.

---

**Versión del Módulo**: 1.0
**Última Actualización**: 2025-11-24
**Compatibilidad**: Sistema de Historias Clínicas Odontológicas v1.0+
