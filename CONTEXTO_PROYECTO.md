# CONTEXTO DEL PROYECTO - Sistema de Historias Clínicas Odontológicas

## Fecha última actualización: 2025-11-25

---

## 1. DESCRIPCIÓN GENERAL

Sistema de gestión de historias clínicas odontológicas desarrollado con:
- **Backend**: FastAPI (Python)
- **Frontend**: Jinja2 Templates + HTMX + Alpine.js + TailwindCSS
- **Base de datos**: MySQL 8.0.43 en AWS RDS
- **Autenticación**: JWT (JSON Web Tokens)

---

## 2. ESTRUCTURA DEL PROYECTO

```
D:\pj2026\historias_clinicas_3\
├── backend/
│   ├── app/
│   │   ├── auth/
│   │   │   ├── __init__.py
│   │   │   ├── dependencies.py    # Dependencias de autenticación (get_current_user, require_roles)
│   │   │   ├── jwt.py             # Creación y decodificación de tokens JWT
│   │   │   └── password.py        # Hash y verificación de contraseñas (bcrypt)
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── usuario.py         # Modelo Usuario
│   │   │   ├── rol.py             # Modelos Rol, Permiso, tablas intermedias
│   │   │   ├── paciente.py        # Modelo Paciente
│   │   │   ├── profesional.py     # Modelo Profesional
│   │   │   └── ...
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py            # Endpoints /api/auth/login, /register, /me, /logout
│   │   │   ├── usuarios.py        # CRUD /api/usuarios
│   │   │   ├── pacientes.py       # CRUD /api/pacientes
│   │   │   └── roles.py           # GET /api/roles (creado pero no registrado como router separado)
│   │   └── schemas/
│   │       ├── __init__.py
│   │       ├── auth.py            # Token, LoginRequest, UsuarioCreate, UsuarioResponse, etc.
│   │       ├── paciente.py        # PacienteCreate, PacienteResponse, etc.
│   │       └── rol.py             # RolBase, RolResponse
│   ├── config/
│   │   ├── database.py            # Configuración SQLAlchemy (expire_on_commit=False)
│   │   └── settings.py            # Variables de entorno y configuración
│   ├── templates/
│   │   ├── base.html              # Template base con estilos
│   │   ├── login.html             # Página de login
│   │   ├── dashboard.html         # Dashboard principal
│   │   ├── usuarios_lista.html    # Lista de usuarios (CORREGIDO)
│   │   ├── usuario_nuevo.html     # Formulario nuevo usuario
│   │   ├── usuario_editar.html    # Formulario editar usuario
│   │   ├── pacientes_lista.html   # Lista de pacientes
│   │   ├── paciente_nuevo.html    # Formulario nuevo paciente
│   │   └── ...
│   ├── static/
│   │   └── css/
│   │       └── styles.css         # Estilos personalizados
│   ├── main.py                    # Punto de entrada FastAPI
│   ├── requirements.txt           # Dependencias Python
│   └── .env                       # Variables de entorno (NO commitear)
```

---

## 3. CONFIGURACIÓN DE BASE DE DATOS

### Conexión AWS RDS MySQL
```
Host: historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com
Puerto: 3306
Base de datos: odontologia_hc
Usuario: admin
```

### Tablas principales:
- `usuarios` - Usuarios del sistema
- `roles` - Roles (ADMIN, ODONTOLOGO, SECRETARIA, RECEPCIONISTA)
- `permisos` - Permisos del sistema
- `usuario_rol` - Relación N:M usuarios-roles
- `rol_permiso` - Relación N:M roles-permisos
- `pacientes` - Pacientes
- `profesionales` - Profesionales de salud
- `historias_clinicas` - Historias clínicas
- `episodios` - Episodios/consultas
- `consultorios` - Consultorios
- `sesiones` - Sesiones de usuario

---

## 4. PROBLEMAS RESUELTOS

### 4.1 Error 401 Unauthorized persistente
**Causa**: JWT requiere que el claim `sub` sea STRING, no INT.

**Solución**:
- `app/routes/auth.py` línea 90: `data={"sub": str(usuario.id), "email": usuario.email}`
- `app/auth/jwt.py`: Convertir de vuelta a int: `usuario_id: int = int(sub) if sub else None`

### 4.2 Error Pydantic "value is not a valid dict"
**Causa**: Proyecto usa Pydantic V1 pero los schemas tenían sintaxis V2.

**Solución**:
- Cambiar `from_attributes = True` por `orm_mode = True` en todos los schemas:
  - `app/schemas/auth.py` - UsuarioResponse, UsuarioDetailResponse
  - `app/schemas/rol.py` - RolResponse

### 4.3 Roles mostrándose como "undefined" en la tabla de usuarios
**Causa**: Frontend esperaba objetos `{nombre: "ADMIN"}` pero API devuelve strings `["ADMIN"]`.

**Solución**:
- `templates/usuarios_lista.html` línea 196: Cambiar `${r.nombre}` por `${r}`

### 4.4 Filtro de estado no funcionaba en lista de usuarios
**Causa**: Mezcla inconsistente de HTMX y JavaScript.

**Solución**:
- Reescribir el sistema de filtros usando JavaScript puro:
  - Función `loadUsuarios()` que construye URL con parámetros
  - Función `debounceSearch()` para búsqueda con delay
  - Evento `DOMContentLoaded` para cargar inicial

### 4.5 Endpoint /api/roles no funcionaba
**Causa**: Schema RolResponse tenía `from_attributes = True` (Pydantic V2).

**Solución**:
- Cambiar a `orm_mode = True` en `app/schemas/rol.py`

### 4.6 Error al inicializar modelos de historias clínicas (2025-11-25)
**Causa**: Los modelos de catálogo (`catalogo.py`) usaban una instancia diferente de `Base` creada con `declarative_base()` en lugar de usar la `Base` compartida de `config.database`.

**Solución**:
- Cambiar `from sqlalchemy.ext.declarative import declarative_base` por `from config.database import Base` en `app/models/catalogo.py`

### 4.7 Error Pydantic en endpoints de catálogos (2025-11-25)
**Causa**: Los schemas de catálogos usaban sintaxis Pydantic V2 (`model_config = ConfigDict(from_attributes=True)`).

**Solución**:
- Cambiar a sintaxis Pydantic V1 con `class Config: orm_mode = True` en:
  - `app/schemas/catalogo.py` - PiezaCatalogoResponse
  - `app/schemas/catalogo.py` - DiagnosticoCatalogoResponse
  - `app/schemas/catalogo.py` - ProcedimientoCatalogoResponse

---

## 5. MÓDULOS IMPLEMENTADOS

### 5.1 Autenticación ✅
- [x] Login con JWT
- [x] Logout
- [x] Endpoint /api/auth/me
- [x] Protección de rutas con dependencias
- [x] Bloqueo por intentos fallidos

### 5.2 Gestión de Usuarios ✅
- [x] Listar usuarios con filtros (activo/inactivo/todos)
- [x] Buscar usuarios por nombre/apellido/email
- [x] Crear usuario con roles
- [x] Editar usuario
- [x] Activar/desactivar usuario
- [x] Botón volver al dashboard

### 5.3 Gestión de Pacientes (parcial)
- [x] Modelo de datos
- [x] Endpoints CRUD básicos
- [ ] Frontend completo
- [ ] Búsqueda avanzada

### 5.4 Historias Clínicas ✅
- [x] Modelos de datos (HistoriaClinica, Evaluacion, Odontograma, Anexo, etc.)
- [x] Catálogos (PiezaCatalogo, DiagnosticoCatalogo, ProcedimientoCatalogo)
- [x] Endpoints API completos (/api/historias-clinicas/*)
- [x] Templates frontend (historias_lista.html, historia_clinica.html, evaluacion_formulario.html)
- [x] Acceso desde dashboard
- [x] Sistema FDI con 52 piezas dentales

---

## 6. CREDENCIALES DE PRUEBA

```
Email: admin@clinica.com
Password: admin123
Rol: ADMIN

Email: doctor@clinica.com
Password: password123
Rol: ODONTOLOGO

Email: secretaria@clinica.com
Password: password123
Rol: SECRETARIA
```

---

## 7. COMANDOS ÚTILES

### Iniciar servidor de desarrollo
```bash
cd backend
python main.py
```
Servidor disponible en: http://localhost:8000

### Documentación API
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Probar endpoints con curl
```bash
# Login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@clinica.com&password=admin123"

# Obtener usuarios (requiere token)
curl -X GET "http://localhost:8000/api/usuarios" \
  -H "Authorization: Bearer <TOKEN>"

# Obtener roles
curl -X GET "http://localhost:8000/api/roles" \
  -H "Authorization: Bearer <TOKEN>"
```

---

## 8. ARCHIVOS CLAVE MODIFICADOS

| Archivo | Cambio | Fecha |
|---------|--------|-------|
| `app/routes/auth.py:90` | `sub` como string | 2025-11-21 |
| `app/auth/jwt.py:68` | Conversión sub a int | 2025-11-21 |
| `app/schemas/auth.py:89,99` | `orm_mode = True` | 2025-11-21 |
| `app/schemas/rol.py:19` | `orm_mode = True` | 2025-11-21 |
| `templates/usuarios_lista.html:196` | `${r}` en lugar de `${r.nombre}` | 2025-11-21 |
| `templates/usuarios_lista.html` | Sistema de filtros con JS puro | 2025-11-21 |
| `config/database.py` | `expire_on_commit=False` | 2025-11-21 |
| `app/models/catalogo.py:5` | Usar Base de config.database | 2025-11-25 |
| `app/schemas/catalogo.py` | Cambiar a `orm_mode = True` en todos los Response | 2025-11-25 |

---

## 9. PRÓXIMOS PASOS SUGERIDOS

1. **Completar módulo de Pacientes**
   - Frontend de lista con filtros
   - Formularios de alta/edición
   - Búsqueda avanzada

2. **Implementar Historias Clínicas**
   - Modelo de datos
   - Relación con pacientes
   - Episodios/consultas

3. **Odontograma**
   - Componente visual interactivo
   - Registro de piezas dentales
   - Estados y tratamientos

4. **Turnos/Citas**
   - Calendario
   - Disponibilidad de profesionales

5. **Reportes**
   - Estadísticas
   - Exportación PDF

---

## 10. NOTAS IMPORTANTES

- **Pydantic V1**: Este proyecto usa Pydantic V1. Usar `orm_mode = True`, NO `from_attributes = True`
- **JWT sub**: Siempre debe ser STRING según la especificación JWT
- **Uvicorn reload**: A veces no aplica cambios correctamente. Reiniciar manualmente el servidor si hay problemas.
- **Token expiración**: 30 minutos por defecto

---

## 11. DEPENDENCIAS PRINCIPALES

```
fastapi==0.109.0
uvicorn==0.27.0
sqlalchemy==2.0.25
pymysql==1.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
pydantic[email]==1.10.14
python-multipart==0.0.6
jinja2==3.1.3
```

---

*Documento generado para mantener contexto entre sesiones de desarrollo.*
