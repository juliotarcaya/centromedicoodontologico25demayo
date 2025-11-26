# 🦷 Sistema de Historias Clínicas Odontológicas

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)](https://www.mysql.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Sistema integral de gestión de historias clínicas para consultorios odontológicos, desarrollado con FastAPI, MySQL y diseño moderno con Tailwind CSS.

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Tecnologías](#-tecnologías)
- [Arquitectura](#-arquitectura)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [API Endpoints](#-api-endpoints)
- [Diagramas](#-diagramas)
- [Uso](#-uso)
- [Contribuir](#-contribuir)

## ✨ Características

### 🏥 Gestión de Pacientes
- ✅ Registro completo de pacientes con datos personales y médicos
- ✅ Sistema de búsqueda y filtrado avanzado
- ✅ Historial clínico digital
- ✅ Estado activo/inactivo
- ✅ Cálculo automático de edad

### 📅 Sistema de Citas (Turnos)
- ✅ Agenda de citas con calendario visual
- ✅ Estados de citas: Pendiente, Confirmada, En Curso, Completada, Cancelada, No Asistió
- ✅ Filtros por estado, fecha y profesional
- ✅ Estadísticas en tiempo real
- ✅ Detección de conflictos de horarios
- ✅ Sistema de recordatorios

### 👨‍⚕️ Gestión de Profesionales
- ✅ Registro de odontólogos con matrícula
- ✅ Especialidades médicas
- ✅ Horarios de atención
- ✅ Vinculación con usuarios del sistema

### 👥 Usuarios y Roles
- ✅ Sistema de autenticación JWT
- ✅ Roles y permisos granulares
- ✅ Gestión de usuarios (Admin, Profesional, Recepcionista)
- ✅ Seguridad con bcrypt
- ✅ Control de intentos de login
- ✅ Sesiones con timeout

### 📊 Dashboard Analítico
- ✅ Estadísticas de pacientes en tiempo real
- ✅ Estadísticas de citas por estado
- ✅ Citas del día actual
- ✅ Tarjetas interactivas con filtros
- ✅ Diseño responsive moderno

### 🎨 Interfaz de Usuario
- ✅ Diseño moderno con Tailwind CSS
- ✅ Modo oscuro completo
- ✅ Animaciones y transiciones suaves
- ✅ Componentes reutilizables
- ✅ Responsive design (móvil, tablet, desktop)
- ✅ Búsqueda rápida con Ctrl+K

## 🛠 Tecnologías

### Backend
- **FastAPI** - Framework web moderno y rápido
- **SQLAlchemy** - ORM para Python
- **MySQL** - Base de datos relacional
- **Pydantic** - Validación de datos
- **PyJWT** - Autenticación JWT
- **Passlib** - Hash de contraseñas con bcrypt
- **Python-Jose** - JWT encoding/decoding
- **Uvicorn** - Servidor ASGI

### Frontend
- **Jinja2** - Motor de templates
- **Tailwind CSS** - Framework CSS utility-first
- **Alpine.js** - Framework JavaScript reactivo
- **Lucide Icons** - Iconos modernos
- **Vanilla JavaScript** - Lógica del cliente

### Herramientas
- **Git** - Control de versiones
- **Claude Code** - Asistente de desarrollo con IA

## 🏗 Arquitectura

```mermaid
graph TB
    subgraph "Cliente"
        A[Navegador Web]
    end

    subgraph "Servidor Web"
        B[Uvicorn + FastAPI]
        C[Jinja2 Templates]
    end

    subgraph "Capa de Aplicación"
        D[Routes/Controllers]
        E[Auth Middleware]
        F[Schemas/Validation]
    end

    subgraph "Capa de Datos"
        G[SQLAlchemy ORM]
        H[Models]
    end

    subgraph "Base de Datos"
        I[(MySQL)]
    end

    A -->|HTTP/HTTPS| B
    B --> C
    B --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### Patrón de Arquitectura

El sistema sigue una **arquitectura en capas MVC modificada**:

1. **Capa de Presentación** - Templates Jinja2 + JavaScript
2. **Capa de API** - FastAPI Routes + Controllers
3. **Capa de Lógica de Negocio** - Servicios y Validaciones
4. **Capa de Datos** - SQLAlchemy ORM + Models
5. **Capa de Persistencia** - MySQL Database

## 📁 Estructura del Proyecto

```
historias_clinicas_3/
├── backend/
│   ├── app/
│   │   ├── models/          # Modelos SQLAlchemy
│   │   │   ├── usuario.py
│   │   │   ├── paciente.py
│   │   │   ├── profesional.py
│   │   │   ├── cita.py
│   │   │   └── historia_clinica.py
│   │   ├── routes/          # Endpoints de la API
│   │   │   ├── auth.py
│   │   │   ├── pacientes.py
│   │   │   ├── profesionales.py
│   │   │   ├── citas.py
│   │   │   ├── usuarios.py
│   │   │   └── roles.py
│   │   ├── schemas/         # Schemas Pydantic
│   │   │   ├── paciente.py
│   │   │   ├── cita.py
│   │   │   ├── auth.py
│   │   │   └── __init__.py
│   │   ├── auth.py          # Autenticación JWT
│   │   └── utils.py         # Utilidades
│   ├── config/
│   │   └── database.py      # Configuración de BD
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css
│   │   └── js/
│   │       └── dashboard.js
│   ├── templates/           # Templates Jinja2
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── pacientes.html
│   │   ├── citas_lista.html
│   │   └── ...
│   ├── main.py             # Punto de entrada
│   └── requirements.txt    # Dependencias
├── .env                    # Variables de entorno
└── README.md              # Este archivo
```

## 🚀 Instalación

### Prerequisitos

- Python 3.11 o superior
- MySQL 8.0 o superior
- Git

### Pasos de Instalación

1. **Clonar el repositorio**

```bash
git clone https://github.com/tu-usuario/historias_clinicas_3.git
cd historias_clinicas_3
```

2. **Crear entorno virtual**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instalar dependencias**

```bash
cd backend
pip install -r requirements.txt
```

4. **Configurar base de datos MySQL**

```sql
CREATE DATABASE odontologia_hc CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'odonto_user'@'localhost' IDENTIFIED BY 'tu_password';
GRANT ALL PRIVILEGES ON odontologia_hc.* TO 'odonto_user'@'localhost';
FLUSH PRIVILEGES;
```

5. **Configurar variables de entorno**

Crear archivo `.env` en la raíz del proyecto:

```env
# Base de Datos
DATABASE_URL=mysql+pymysql://odonto_user:tu_password@localhost:3306/odontologia_hc

# JWT
SECRET_KEY=tu_clave_secreta_muy_segura_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Aplicación
DEBUG=True
```

6. **Iniciar el servidor**

```bash
cd backend
python main.py
```

El servidor estará disponible en: http://localhost:8000

## ⚙️ Configuración

### Variables de Entorno

| Variable | Descripción | Valor por Defecto |
|----------|-------------|-------------------|
| `DATABASE_URL` | URL de conexión a MySQL | - |
| `SECRET_KEY` | Clave secreta para JWT | - |
| `ALGORITHM` | Algoritmo de encriptación JWT | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Tiempo de expiración del token | 30 |
| `DEBUG` | Modo debug | False |

### Usuario por Defecto

El sistema crea un usuario administrador por defecto:

- **Email:** admin@clinica.com
- **Password:** admin123
- **Rol:** Administrador

⚠️ **Importante:** Cambiar estas credenciales en producción.

## 📡 API Endpoints

### Autenticación

```
POST   /api/auth/login          # Login de usuario
POST   /api/auth/refresh        # Refresh token
POST   /api/auth/logout         # Logout
```

### Pacientes

```
GET    /api/pacientes                    # Listar pacientes
POST   /api/pacientes                    # Crear paciente
GET    /api/pacientes/{id}               # Obtener paciente
PUT    /api/pacientes/{id}               # Actualizar paciente
DELETE /api/pacientes/{id}               # Eliminar paciente
GET    /api/pacientes/estadisticas       # Estadísticas
GET    /api/pacientes/{id}/historia      # Historia clínica
```

### Citas (Turnos)

```
GET    /api/citas                        # Listar citas
POST   /api/citas                        # Crear cita
GET    /api/citas/{id}                   # Obtener cita
PUT    /api/citas/{id}                   # Actualizar cita
DELETE /api/citas/{id}                   # Cancelar cita
GET    /api/citas/estadisticas           # Estadísticas
GET    /api/citas/calendario             # Vista calendario
```

### Profesionales

```
GET    /api/profesionales                # Listar profesionales
POST   /api/profesionales                # Crear profesional
GET    /api/profesionales/{id}           # Obtener profesional
PUT    /api/profesionales/{id}           # Actualizar profesional
DELETE /api/profesionales/{id}           # Eliminar profesional
```

### Usuarios

```
GET    /api/usuarios                     # Listar usuarios
POST   /api/usuarios                     # Crear usuario
GET    /api/usuarios/{id}                # Obtener usuario
PUT    /api/usuarios/{id}                # Actualizar usuario
DELETE /api/usuarios/{id}                # Eliminar usuario
```

## 📊 Diagramas

### Diagrama de Flujo - Autenticación

```mermaid
sequenceDiagram
    participant U as Usuario
    participant F as Frontend
    participant API as FastAPI
    participant DB as MySQL

    U->>F: Ingresa credenciales
    F->>API: POST /api/auth/login
    API->>DB: Verifica credenciales
    DB-->>API: Usuario válido
    API->>API: Genera JWT token
    API-->>F: Token + datos usuario
    F->>F: Guarda token en localStorage
    F-->>U: Redirige a dashboard

    Note over F,API: Todas las peticiones incluyen: Authorization: Bearer {token}

    F->>API: GET /api/pacientes (con token)
    API->>API: Valida token
    API->>DB: Consulta pacientes
    DB-->>API: Lista de pacientes
    API-->>F: JSON response
    F-->>U: Muestra datos
```

### Diagrama de Flujo - Gestión de Citas

```mermaid
flowchart TD
    A[Usuario accede a /turnos] --> B{¿Está autenticado?}
    B -->|No| C[Redirige a login]
    B -->|Sí| D[Carga página de citas]
    D --> E[Fetch /api/citas/estadisticas]
    D --> F[Fetch /api/citas]
    E --> G[Renderiza tarjetas de estadísticas]
    F --> H[Renderiza tabla de citas]

    G --> I{Usuario hace click en tarjeta}
    I --> J[Aplica filtro por estado]
    J --> K[Fetch /api/citas?estado=X]
    K --> L[Actualiza tabla con resultados]

    H --> M{Usuario selecciona filtro}
    M --> N[Fetch /api/citas con filtros]
    N --> L

    H --> O{Usuario hace click en cita}
    O --> P[Abre modal de detalles]
    P --> Q{¿Editar o Cancelar?}
    Q -->|Editar| R[PUT /api/citas/{id}]
    Q -->|Cancelar| S[DELETE /api/citas/{id}]
    R --> T[Recarga datos]
    S --> T
```

### Modelo de Datos - Diagrama ER

```mermaid
erDiagram
    USUARIO ||--o{ USUARIO_ROL : tiene
    ROL ||--o{ USUARIO_ROL : asigna
    ROL ||--o{ ROL_PERMISO : tiene
    PERMISO ||--o{ ROL_PERMISO : asigna

    USUARIO ||--o| PROFESIONAL : es
    PROFESIONAL ||--o{ CITA : atiende

    PACIENTE ||--o{ CITA : solicita
    PACIENTE ||--|| HISTORIA_CLINICA : tiene
    HISTORIA_CLINICA ||--o{ EPISODIO : contiene

    PROFESIONAL ||--o{ ESPECIALIDAD : tiene

    USUARIO {
        int id PK
        string email UK
        string hash_password
        string nombre
        string apellido
        bool activo
        datetime creado_en
    }

    PACIENTE {
        int id PK
        string documento UK
        string nombre
        string apellido
        date fecha_nacimiento
        string telefono
        string email
        bool activo
        datetime creado_en
    }

    PROFESIONAL {
        int id PK
        int usuario_id FK
        string matricula UK
        string especialidad
        json horario
        bool habilitado
    }

    CITA {
        int id PK
        int paciente_id FK
        int profesional_id FK
        datetime fecha_hora
        int duracion_minutos
        string estado
        string motivo
        text notas
    }

    HISTORIA_CLINICA {
        int id PK
        int paciente_id FK UK
        text notas
        datetime creado_en
    }
```

### Arquitectura de Capas

```mermaid
graph TD
    subgraph "Capa de Presentación"
        A[Templates HTML/Jinja2]
        B[CSS/Tailwind]
        C[JavaScript/Alpine]
    end

    subgraph "Capa de API REST"
        D[FastAPI Routes]
        E[Auth Middleware]
        F[CORS Middleware]
    end

    subgraph "Capa de Validación"
        G[Pydantic Schemas]
        H[Custom Validators]
    end

    subgraph "Capa de Lógica de Negocio"
        I[Business Logic]
        J[Services]
    end

    subgraph "Capa de Datos"
        K[SQLAlchemy Models]
        L[Query Builders]
    end

    subgraph "Capa de Persistencia"
        M[(MySQL Database)]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

## 💻 Uso

### Acceso al Sistema

1. **Login**
   - Acceder a: http://localhost:8000
   - Ingresar credenciales de administrador
   - Click en "Iniciar Sesión"

2. **Dashboard**
   - Vista general de estadísticas
   - Tarjetas interactivas clickeables
   - Accesos rápidos a módulos principales

3. **Gestión de Pacientes**
   - Acceder desde `/pacientes`
   - Buscar, filtrar y ordenar pacientes
   - Crear nuevo paciente con formulario completo
   - Ver/editar detalles de paciente

4. **Gestión de Citas**
   - Acceder desde `/turnos`
   - Ver lista de citas con filtros
   - Crear nueva cita
   - Estados: Pendiente → Confirmada → En Curso → Completada
   - Cancelar citas con motivo

5. **Gestión de Profesionales**
   - Acceder desde `/profesionales`
   - Registrar odontólogos
   - Asignar especialidades
   - Configurar horarios

### Atajos de Teclado

- `Ctrl+K` o `Cmd+K` - Búsqueda rápida global
- `ESC` - Cerrar modales/búsqueda

### Filtros en Citas

**Por Estado:**
- Click en tarjetas de estadísticas
- Selección desde combo box

**Por Fecha:**
- Campo de fecha individual
- Click en tarjeta "Citas de Hoy"

**Búsqueda:**
- Por nombre de paciente
- Por motivo de consulta

## 🔒 Seguridad

### Implementaciones de Seguridad

✅ **Autenticación JWT** con tokens de acceso
✅ **Hash de contraseñas** con bcrypt
✅ **Validación de datos** con Pydantic
✅ **Protección CSRF**
✅ **Control de intentos de login**
✅ **Bloqueo temporal de usuarios**
✅ **Sanitización de inputs**
✅ **Headers de seguridad HTTP**
✅ **CORS configurado**

### Recomendaciones de Producción

- [ ] Usar HTTPS (SSL/TLS)
- [ ] Configurar firewall
- [ ] Limitar rate limiting
- [ ] Backup automático de BD
- [ ] Logging centralizado
- [ ] Monitoreo de errores (Sentry)
- [ ] Variables de entorno seguras
- [ ] Cambiar credenciales por defecto

## 🧪 Testing

```bash
# Ejecutar tests
pytest

# Con coverage
pytest --cov=app tests/

# Tests específicos
pytest tests/test_auth.py
```

## 📈 Mejoras Futuras

- [ ] Sistema de recordatorios automáticos (Email/SMS)
- [ ] Módulo de facturación e ingresos
- [ ] Historias clínicas digitales completas
- [ ] Integración con laboratorios
- [ ] Expedientes digitales
- [ ] Firma digital de documentos
- [ ] API pública con rate limiting
- [ ] App móvil (React Native)
- [ ] Módulo de reportes avanzados
- [ ] Integración con obras sociales
- [ ] Sistema de chat interno

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea tu feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la branch (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 👥 Autores

- **Desarrollador Principal** - Sistema desarrollado con asistencia de Claude Code

## 🙏 Agradecimientos

- FastAPI por el excelente framework
- Tailwind CSS por el sistema de diseño
- Lucide Icons por los iconos modernos
- Anthropic Claude por la asistencia en desarrollo

---

**Versión:** 1.0.0
**Última actualización:** Noviembre 2025
**Estado:** Producción

Para soporte o consultas: support@example.com
