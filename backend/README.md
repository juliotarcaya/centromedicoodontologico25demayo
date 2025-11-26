# Backend - Sistema de Historias Clínicas Odontológicas

API REST desarrollada con FastAPI para la gestión de historias clínicas odontológicas.

## 🚀 Tecnologías

- **Python 3.11+**
- **FastAPI** - Framework web moderno y rápido
- **SQLAlchemy** - ORM para base de datos
- **MySQL** - Base de datos
- **JWT** - Autenticación con tokens
- **Pydantic** - Validación de datos
- **Uvicorn** - Servidor ASGI

## 📋 Requisitos Previos

- Python 3.11 o superior
- MySQL 5.7+ o MariaDB 10.2+
- pip (gestor de paquetes de Python)
- Base de datos `odontologia_hc` creada y con las mejoras aplicadas

## 🔧 Instalación

### 1. Crear entorno virtual

```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

El archivo `.env` ya está creado con valores por defecto. **IMPORTANTE: Actualiza estos valores:**

```env
# Ajusta la contraseña de tu base de datos MySQL
DB_PASSWORD=tu_password_real

# Cambia el SECRET_KEY en producción (genera uno aleatorio)
SECRET_KEY=tu_secret_key_super_segura_cambiar_en_produccion
```

### 4. Inicializar la base de datos

El sistema creará las tablas automáticamente al iniciar si no existen. Para poblar con datos de prueba:

```bash
python init_db.py
```

## ▶️ Ejecutar la Aplicación

### Modo Desarrollo (con auto-reload)

```bash
python main.py
```

O con uvicorn directamente:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Modo Producción

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

La API estará disponible en:
- **API**: http://localhost:8000
- **Documentación Swagger**: http://localhost:8000/docs
- **Documentación ReDoc**: http://localhost:8000/redoc

## 📚 Documentación de la API

### Endpoints Principales

#### Autenticación

```http
POST /api/auth/login
POST /api/auth/register
GET  /api/auth/me
POST /api/auth/logout
```

#### Pacientes

```http
GET    /api/pacientes              # Listar pacientes
GET    /api/pacientes/{id}         # Obtener paciente
POST   /api/pacientes              # Crear paciente
PUT    /api/pacientes/{id}         # Actualizar paciente
DELETE /api/pacientes/{id}         # Eliminar paciente (soft delete)
POST   /api/pacientes/{id}/reactivar  # Reactivar paciente
GET    /api/pacientes/{id}/historia   # Historia clínica
```

### Ejemplos de Uso

#### 1. Registro de Usuario

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "doctor@clinica.com",
    "nombre": "Juan",
    "apellido": "Pérez",
    "password": "password123"
  }'
```

#### 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=doctor@clinica.com&password=password123"
```

Respuesta:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### 3. Crear Paciente (requiere autenticación)

```bash
curl -X POST "http://localhost:8000/api/pacientes" \
  -H "Authorization: Bearer {tu_token_aqui}" \
  -H "Content-Type: application/json" \
  -d '{
    "tipo_documento": "DNI",
    "documento": "12345678",
    "nombre": "María",
    "apellido": "González",
    "fecha_nacimiento": "1990-05-15",
    "sexo": "Femenino",
    "email": "maria@email.com",
    "telefono": "+54 11 1234-5678"
  }'
```

#### 4. Listar Pacientes

```bash
curl -X GET "http://localhost:8000/api/pacientes?skip=0&limit=10" \
  -H "Authorization: Bearer {tu_token_aqui}"
```

#### 5. Buscar Pacientes

```bash
curl -X GET "http://localhost:8000/api/pacientes?buscar=maria" \
  -H "Authorization: Bearer {tu_token_aqui}"
```

## 🔒 Autenticación

Todos los endpoints (excepto login y register) requieren autenticación JWT.

**Header requerido:**
```
Authorization: Bearer {access_token}
```

El token expira en 30 minutos por defecto (configurable en `.env`).

## 🗂️ Estructura del Proyecto

```
backend/
├── app/
│   ├── auth/              # Autenticación y seguridad
│   │   ├── dependencies.py
│   │   ├── jwt.py
│   │   └── password.py
│   ├── models/            # Modelos SQLAlchemy
│   │   ├── base.py
│   │   ├── usuario.py
│   │   ├── paciente.py
│   │   ├── profesional.py
│   │   ├── historia_clinica.py
│   │   ├── episodio.py
│   │   ├── consultorio.py
│   │   ├── rol.py
│   │   └── sesion.py
│   ├── routes/            # Endpoints de la API
│   │   ├── auth.py
│   │   └── pacientes.py
│   ├── schemas/           # Schemas de Pydantic
│   │   ├── auth.py
│   │   └── paciente.py
│   ├── services/          # Lógica de negocio
│   └── utils/             # Utilidades
├── config/                # Configuración
│   ├── database.py
│   └── settings.py
├── tests/                 # Tests unitarios
├── .env                   # Variables de entorno
├── .env.example           # Ejemplo de variables
├── main.py                # Punto de entrada
├── requirements.txt       # Dependencias
└── README.md             # Este archivo
```

## 🧪 Testing

```bash
pytest
```

Con cobertura:
```bash
pytest --cov=app tests/
```

## 🛡️ Seguridad

### Características Implementadas:

- ✅ **JWT Authentication** - Tokens seguros
- ✅ **Password Hashing** - Bcrypt
- ✅ **Intentos de Login** - Límite de 5 intentos
- ✅ **Bloqueo Temporal** - 15 minutos tras 5 intentos fallidos
- ✅ **CORS** - Configurado para frontend
- ✅ **Validación de Datos** - Pydantic schemas
- ✅ **SQL Injection Protection** - SQLAlchemy ORM
- ✅ **Soft Delete** - Los registros no se eliminan físicamente

### Recomendaciones:

- Cambiar `SECRET_KEY` en producción
- Usar HTTPS en producción
- Configurar firewall para MySQL
- Implementar rate limiting
- Habilitar logs de auditoría

## 📊 Base de Datos

### Modelos Implementados:

- ✅ Usuario
- ✅ Rol y Permiso (RBAC)
- ✅ Paciente
- ✅ Profesional
- ✅ Historia Clínica
- ✅ Episodio
- ✅ Consultorio
- ✅ Sesión

### Pendientes (Fase 2):

- ⏳ Turnos
- ⏳ Facturas
- ⏳ Obras Sociales
- ⏳ Alergias
- ⏳ Antecedentes Médicos
- ⏳ Medicación Actual
- ⏳ Odontogramas
- ⏳ Notificaciones

## 🐛 Troubleshooting

### Error: Can't connect to MySQL server

```bash
# Verifica que MySQL esté corriendo
mysql -u root -p

# Verifica las credenciales en .env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_password
```

### Error: Module not found

```bash
# Reinstala las dependencias
pip install -r requirements.txt --force-reinstall
```

### Error: Database doesn't exist

```bash
# Crea la base de datos
mysql -u root -p
CREATE DATABASE odontologia_hc CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 📝 Próximos Pasos

1. ✅ Backend básico funcional
2. ⏳ Tests unitarios
3. ⏳ Endpoints de turnos
4. ⏳ Endpoints de facturas
5. ⏳ Sistema de notificaciones
6. ⏳ Upload de archivos
7. ⏳ Reportes y estadísticas
8. ⏳ WebSockets para notificaciones en tiempo real

## 👥 Roles del Sistema

- **ADMIN** - Administrador con acceso total
- **ODONTOLOGO** - Profesional odontólogo
- **SECRETARIA** - Personal administrativo
- **RECEPCIONISTA** - Personal de recepción

## 📞 Soporte

Para reportar bugs o sugerir mejoras, contacta al equipo de desarrollo.

---

**Versión:** 1.0.0
**Última actualización:** 2025-11-20
