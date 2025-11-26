# CLAUDE.md - AI Assistant Guide

## Project Overview

**Sistema de Historias Clínicas Odontológicas** (Dental Clinic Management System)
A production-ready web application for managing dental clinic operations including patient records, appointments, medical histories, odontograms, and clinical evaluations.

**Version:** 1.0.0
**Status:** Production
**Last Updated:** November 2025
**Primary Language:** Spanish (ES)
**Code Language:** Python 3.11+

---

## Quick Start for AI Assistants

### Critical Information
- **Pydantic Version:** V1 (NOT V2) - Always use `orm_mode = True`, NEVER `from_attributes = True`
- **JWT Token:** The `sub` claim MUST be a STRING, not an integer
- **DateTime:** Always use `from app.utils import utcnow` (never `datetime.utcnow()` - deprecated in Python 3.13)
- **Database:** MySQL 8.0 on AWS RDS with `expire_on_commit=False` in session config
- **Branch:** Always develop on `claude/claude-md-mig7e4zkxpbt70lq-01BhPd6U9voZXa5seCGgqgLt`

### Common Pitfalls
1. **Pydantic V1 vs V2:** This project uses Pydantic 1.10.14 - check schemas before adding `from_attributes`
2. **JWT sub field:** Always convert user ID to string: `data={"sub": str(usuario.id)}`
3. **SQLAlchemy sessions:** Objects may detach after commit - use `expire_on_commit=False`
4. **Base imports:** Always import `Base` from `config.database`, not create new instances

### Test Credentials
```
Admin:      admin@clinica.com / admin123
Doctor:     doctor@clinica.com / password123
Secretary:  secretaria@clinica.com / password123
```

---

## Tech Stack

### Backend
- **Framework:** FastAPI 0.109.0 (Python 3.11+)
- **ORM:** SQLAlchemy 2.0.25
- **Database:** MySQL 8.0.43 (AWS RDS)
- **Authentication:** JWT with python-jose[cryptography] 3.3.0
- **Password Hashing:** Passlib[bcrypt] 1.7.4
- **Validation:** Pydantic 1.10.14 (V1)
- **Server:** Uvicorn 0.27.0 (ASGI)

### Frontend
- **Template Engine:** Jinja2 3.1.3
- **CSS Framework:** Tailwind CSS 3.x (CDN)
- **JavaScript:** Alpine.js (reactive components) + HTMX (partial updates) + Vanilla JS
- **Icons:** Lucide Icons
- **Design:** Custom clinical design system with WCAG 2.1 AA compliance

### Database
- **Type:** MySQL 8.0
- **Host:** AWS RDS (historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com)
- **Database:** odontologia_hc
- **Character Set:** utf8mb4_unicode_ci
- **Connection Pool:** pool_size=10, max_overflow=20

---

## Architecture

### Pattern: Layered Architecture with Repository Pattern

```
┌─────────────────────────────────────────────────┐
│  Presentation Layer (Jinja2 + Tailwind + JS)   │
├─────────────────────────────────────────────────┤
│  API Layer (FastAPI Routes + Middleware)       │
├─────────────────────────────────────────────────┤
│  Validation Layer (Pydantic Schemas V1)        │
├─────────────────────────────────────────────────┤
│  Service Layer (Business Logic)                │
├─────────────────────────────────────────────────┤
│  Repository Layer (Data Access Abstraction)    │
├─────────────────────────────────────────────────┤
│  Model Layer (SQLAlchemy ORM)                  │
├─────────────────────────────────────────────────┤
│  Persistence Layer (MySQL Database)            │
└─────────────────────────────────────────────────┘
```

### Design Patterns Used
- **Repository Pattern:** Generic `BaseRepository` with specialized repositories
- **Service Layer Pattern:** Business logic in service classes
- **Dependency Injection:** FastAPI's `Depends()` for DB sessions and auth
- **DTO Pattern:** Pydantic schemas for validation and serialization
- **Mixin Pattern:** `TimestampMixin` for common fields

---

## Directory Structure

```
centromedicoodontologico25demayo/
├── backend/
│   ├── app/
│   │   ├── auth/                    # Authentication & authorization
│   │   │   ├── dependencies.py      # Auth dependencies (get_current_user, require_roles)
│   │   │   ├── jwt.py               # JWT token creation/validation
│   │   │   └── password.py          # Bcrypt password hashing
│   │   ├── core/                    # Core utilities
│   │   │   ├── logging_config.py    # Logging configuration
│   │   │   └── rate_limit.py        # Rate limiting
│   │   ├── infrastructure/          # Infrastructure services
│   │   │   ├── audit.py             # Audit trail logging
│   │   │   └── encryption.py        # PII encryption
│   │   ├── models/                  # SQLAlchemy ORM models (20+ models)
│   │   │   ├── base.py              # BaseModel with timestamps
│   │   │   ├── usuario.py           # User model
│   │   │   ├── paciente.py          # Patient model
│   │   │   ├── cita.py              # Appointment model
│   │   │   ├── historia_clinica.py  # Medical record model
│   │   │   ├── odontograma.py       # Odontogram (dental chart)
│   │   │   └── catalogo.py          # Catalogs (pieces, diagnoses, procedures)
│   │   ├── repositories/            # Repository pattern implementations
│   │   │   ├── base_repository.py   # Generic CRUD operations
│   │   │   └── *_repository.py      # Specialized repositories
│   │   ├── routes/                  # API endpoints (9 routers)
│   │   │   ├── auth.py              # /api/auth/*
│   │   │   ├── pacientes.py         # /api/pacientes/*
│   │   │   ├── citas.py             # /api/citas/*
│   │   │   ├── historias_clinicas.py # /api/historias-clinicas/*
│   │   │   └── usuarios.py          # /api/usuarios/*
│   │   ├── schemas/                 # Pydantic V1 validation schemas
│   │   │   ├── auth.py              # Auth DTOs
│   │   │   ├── paciente.py          # Patient DTOs
│   │   │   └── cita.py              # Appointment DTOs
│   │   ├── services/                # Business logic services
│   │   └── utils/                   # Utility functions (utcnow!)
│   ├── config/
│   │   ├── database.py              # SQLAlchemy config (Base, engine, session)
│   │   └── settings.py              # Environment variables
│   ├── static/
│   │   ├── css/
│   │   │   └── clinical-design-system.css  # Custom design system
│   │   └── js/
│   │       └── dashboard.js         # Dashboard interactivity
│   ├── templates/                   # Jinja2 templates (22 files)
│   │   ├── base.html                # Base template
│   │   ├── login.html               # Login page
│   │   ├── dashboard.html           # Dashboard
│   │   ├── pacientes_lista.html     # Patient list
│   │   ├── citas_lista.html         # Appointment list
│   │   └── historia_clinica.html    # Medical record view
│   ├── migrations/                  # Database migration scripts
│   ├── main.py                      # Application entry point
│   ├── requirements.txt             # Python dependencies
│   └── .env.example                 # Environment variables template
├── .claude/
│   ├── agents/                      # Custom Claude agents (14 agents)
│   └── settings.local.json          # Permissions configuration
├── docs/                            # Additional documentation
├── README.md                        # User-facing documentation
├── CONTEXTO_PROYECTO.md             # Project context and issues resolved
├── GUIA_HISTORIAS_CLINICAS.md       # Medical records guide
├── MODULO_CITAS_COMPLETO.md         # Appointments module documentation
└── CLAUDE.md                        # This file (AI assistant guide)
```

**Key Statistics:**
- 68 Python files in `/backend/app`
- 20+ SQLAlchemy models
- 9 API routers with 50+ endpoints
- 22 HTML templates
- 48 markdown documentation files
- 14 custom Claude agents

---

## Key Conventions

### 1. Naming Conventions

**Python Code:**
- Variables/functions/methods: `snake_case`
- Classes: `PascalCase` (e.g., `PacienteService`, `UsuarioRepository`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `ACCESS_TOKEN_EXPIRE_MINUTES`)
- Private methods: `_leading_underscore`

**Database:**
- Tables: `snake_case`, plural (e.g., `pacientes`, `historias_clinicas`)
- Columns: `snake_case` (e.g., `fecha_nacimiento`, `tipo_documento`)
- Foreign keys: `{entity}_id` (e.g., `paciente_id`, `profesional_id`)
- Association tables: `{entity1}_{entity2}` (e.g., `usuario_rol`, `rol_permiso`)

**API Endpoints:**
- Format: `/api/{resource-plural}` (kebab-case)
- Examples: `/api/pacientes`, `/api/historias-clinicas`, `/api/citas`

### 2. Model Patterns

**All models must:**
- Inherit from `BaseModel` (provides `id`, `creado_en`, `actualizado_en`)
- Use `TimestampMixin` for automatic timestamp management
- Define `__tablename__` explicitly
- Include `__repr__` for debugging
- Use properties for computed values

**Example:**
```python
from app.models.base import BaseModel
from sqlalchemy import Column, String, Date

class Paciente(BaseModel):
    __tablename__ = "pacientes"

    documento = Column(String(20), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    fecha_nacimiento = Column(Date, nullable=False)

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

    @property
    def edad(self):
        from datetime import date
        today = date.today()
        return today.year - self.fecha_nacimiento.year

    def __repr__(self):
        return f"<Paciente {self.documento}: {self.nombre_completo}>"
```

**Enums:**
```python
import enum

class EstadoCita(str, enum.Enum):
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    EN_CURSO = "EN_CURSO"
    COMPLETADA = "COMPLETADA"
    CANCELADA = "CANCELADA"
    NO_ASISTIO = "NO_ASISTIO"
```

### 3. Schema Patterns (Pydantic V1)

**CRITICAL:** This project uses **Pydantic V1** (1.10.14)

**Schema Types:**
- `{Entity}Base` - Base schema with common fields
- `{Entity}Create` - For POST requests (without ID)
- `{Entity}Update` - For PUT/PATCH requests (optional fields)
- `{Entity}Response` - For API responses (with ID and timestamps)
- `{Entity}ListResponse` - For list endpoints (wrapper with items)

**Example:**
```python
from pydantic import BaseModel, EmailStr, Field
from datetime import date
from typing import Optional

class PacienteBase(BaseModel):
    documento: str
    nombre: str
    apellido: str
    fecha_nacimiento: date
    email: Optional[EmailStr] = None

class PacienteCreate(PacienteBase):
    pass

class PacienteUpdate(BaseModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    email: Optional[EmailStr] = None

class PacienteResponse(PacienteBase):
    id: int
    edad: int
    creado_en: datetime
    actualizado_en: datetime

    class Config:
        orm_mode = True  # IMPORTANT: NOT from_attributes (Pydantic V2)
```

**IMPORTANT Configuration:**
- **Pydantic V1:** Use `class Config: orm_mode = True`
- **Pydantic V2:** Would use `model_config = ConfigDict(from_attributes=True)`
- This project uses V1 - always use `orm_mode = True`

### 4. Repository Pattern

**Base Repository:**
```python
from typing import Generic, TypeVar, Type, List, Optional
from sqlalchemy.orm import Session

T = TypeVar('T')

class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T], db: Session):
        self.model = model
        self.db = db

    def get_by_id(self, id: int) -> Optional[T]:
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def create(self, data: dict) -> T:
        obj = self.model(**data)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, id: int, data: dict) -> Optional[T]:
        obj = self.get_by_id(id)
        if not obj:
            return None
        for key, value in data.items():
            setattr(obj, key, value)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, id: int) -> bool:
        obj = self.get_by_id(id)
        if not obj:
            return False
        self.db.delete(obj)
        self.db.commit()
        return True
```

**Specialized Repository:**
```python
from app.models.paciente import Paciente

class PacienteRepository(BaseRepository[Paciente]):
    def __init__(self, db: Session):
        super().__init__(Paciente, db)

    def get_by_documento(self, documento: str) -> Optional[Paciente]:
        return self.db.query(Paciente).filter(
            Paciente.documento == documento
        ).first()

    def search(self, query: str) -> List[Paciente]:
        return self.db.query(Paciente).filter(
            or_(
                Paciente.nombre.ilike(f"%{query}%"),
                Paciente.apellido.ilike(f"%{query}%"),
                Paciente.documento.ilike(f"%{query}%")
            )
        ).all()
```

### 5. Service Layer Pattern

**Services encapsulate business logic:**
```python
from app.repositories.paciente_repository import PacienteRepository
from app.infrastructure.audit import log_audit

class PacienteService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = PacienteRepository(db)

    def crear_paciente(self, data: dict, usuario_id: int):
        # Business logic: check duplicates
        existing = self.repository.get_by_documento(data['documento'])
        if existing:
            raise HTTPException(status_code=400, detail="Paciente ya existe")

        # Create patient
        paciente = self.repository.create(data)

        # Audit log
        log_audit(self.db, usuario_id, "CREATE", "pacientes", paciente.id)

        return paciente
```

### 6. Route Conventions

**FastAPI Routes:**
```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.auth.dependencies import get_current_user, require_roles
from app.config.database import get_db
from app.schemas.paciente import PacienteResponse, PacienteCreate
from app.services.paciente_service import PacienteService

router = APIRouter(prefix="/api/pacientes", tags=["Pacientes"])

@router.get("/", response_model=List[PacienteResponse])
def listar_pacientes(
    skip: int = 0,
    limit: int = 100,
    buscar: Optional[str] = None,
    db: Session = Depends(get_db),
    usuario = Depends(get_current_user)
):
    """Lista todos los pacientes con paginación y búsqueda opcional."""
    service = PacienteService(db)
    return service.listar(skip, limit, buscar)

@router.post("/", response_model=PacienteResponse, status_code=201)
def crear_paciente(
    data: PacienteCreate,
    db: Session = Depends(get_db),
    usuario = Depends(require_roles("ADMIN", "SECRETARIA"))
):
    """Crea un nuevo paciente."""
    service = PacienteService(db)
    return service.crear(data.dict(), usuario.id)
```

**Route Best Practices:**
- Always specify `response_model` for type safety and automatic validation
- Use `Depends(get_current_user)` for authentication
- Use `Depends(require_roles(...))` for role-based authorization
- Document endpoints with docstrings (appears in OpenAPI docs)
- Return appropriate HTTP status codes (200, 201, 404, 422, etc.)

### 7. Authentication & Authorization

**JWT Token Creation:**
```python
# In app/routes/auth.py
from app.auth.jwt import create_access_token

data = {
    "sub": str(usuario.id),  # MUST be string!
    "email": usuario.email
}
token = create_access_token(data)
```

**Protected Routes:**
```python
# Require authentication only
@router.get("/profile")
def get_profile(usuario = Depends(get_current_user)):
    return usuario

# Require specific roles
@router.post("/pacientes")
def crear_paciente(
    data: PacienteCreate,
    usuario = Depends(require_roles("ADMIN", "SECRETARIA"))
):
    pass

# Require specific permissions
@router.delete("/pacientes/{id}")
def eliminar_paciente(
    id: int,
    usuario = Depends(require_permissions("pacientes.eliminar"))
):
    pass
```

### 8. Database Conventions

**DateTime Handling:**
```python
# ALWAYS use this utility (Python 3.13 compatible)
from app.utils import utcnow

# NEVER use datetime.utcnow() - deprecated in 3.12, removed in 3.13
from datetime import datetime
now = utcnow()  # ✅ Correct
now = datetime.utcnow()  # ❌ Wrong - will fail in Python 3.13
```

**Session Configuration:**
```python
# config/database.py
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False  # IMPORTANT: Prevents detached objects
)
```

**Soft Deletes:**
```python
# Don't delete, mark as inactive
paciente.activo = False
db.commit()

# Filter active records by default
pacientes = db.query(Paciente).filter(Paciente.activo == True).all()
```

**Relationships:**
```python
from sqlalchemy.orm import relationship

class HistoriaClinica(BaseModel):
    __tablename__ = "historias_clinicas"

    paciente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=False)

    # Relationship with back_populates
    paciente = relationship("Paciente", back_populates="historia_clinica")
    episodios = relationship("Episodio", back_populates="historia_clinica", cascade="all, delete-orphan")
```

**Avoid N+1 Queries:**
```python
from sqlalchemy.orm import joinedload

# Load related data in single query
paciente = db.query(Paciente).options(
    joinedload(Paciente.historia_clinica).joinedload(HistoriaClinica.episodios)
).filter(Paciente.id == id).first()
```

### 9. Frontend Conventions

**Template Structure:**
```jinja2
{% extends "base.html" %}

{% block title %}Pacientes{% endblock %}

{% block content %}
<div x-data="pacientesComponent()">
    <!-- Content with Alpine.js reactivity -->
</div>
{% endblock %}

{% block scripts %}
<script>
function pacientesComponent() {
    return {
        pacientes: [],
        loading: false,
        async loadPacientes() {
            this.loading = true;
            const response = await fetch('/api/pacientes', {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                }
            });
            this.pacientes = await response.json();
            this.loading = false;
        }
    }
}
</script>
{% endblock %}
```

**Authentication in Frontend:**
```javascript
// Store token after login
localStorage.setItem('token', data.access_token);

// Include in all API requests
const token = localStorage.getItem('token');
fetch('/api/endpoint', {
    headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    }
});

// Logout
localStorage.removeItem('token');
window.location.href = '/login';
```

**Error Handling:**
```javascript
async function fetchData() {
    try {
        const response = await fetch('/api/endpoint');
        if (!response.ok) {
            if (response.status === 401) {
                // Redirect to login
                window.location.href = '/login';
                return;
            }
            throw new Error(`HTTP ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('Error:', error);
        alert('Error al cargar datos');
    }
}
```

### 10. Error Handling

**Backend Error Responses:**
```python
from fastapi import HTTPException

# Standard error
raise HTTPException(status_code=404, detail="Paciente no encontrado")

# Error with field details
raise HTTPException(
    status_code=422,
    detail={
        "message": "Datos inválidos",
        "errors": {
            "email": "Email inválido",
            "documento": "Documento ya existe"
        }
    }
)
```

**Custom Exception Handler:**
```python
# In main.py
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Error de base de datos"}
    )
```

---

## Development Workflows

### Starting Development

**1. Setup Environment:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

**2. Configure Environment:**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

**3. Start Server:**
```bash
cd backend
python main.py
# Server runs on http://localhost:8000
```

**4. Access Application:**
- Web UI: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Login with: admin@clinica.com / admin123

### Creating New Features

**Step-by-step workflow:**

1. **Create Model** (`app/models/{entity}.py`)
   - Inherit from `BaseModel`
   - Define table and columns
   - Add relationships
   - Add properties for computed fields

2. **Create Schema** (`app/schemas/{entity}.py`)
   - Define Base, Create, Update, Response schemas
   - Use `orm_mode = True` in Config (Pydantic V1)

3. **Create Repository** (`app/repositories/{entity}_repository.py`)
   - Extend `BaseRepository`
   - Add domain-specific queries

4. **Create Service** (`app/services/{entity}_service.py`)
   - Implement business logic
   - Add audit logging

5. **Create Routes** (`app/routes/{entity}.py`)
   - Define CRUD endpoints
   - Add authentication/authorization
   - Document with docstrings

6. **Register Router** (`main.py`)
   ```python
   from app.routes import entity
   app.include_router(entity.router)
   ```

7. **Create Templates** (`templates/{entity}_*.html`)
   - List view
   - Create/edit forms
   - Detail view

8. **Test Endpoints**
   - Use Swagger UI at `/docs`
   - Write automated tests

### Database Migrations

**Adding a new model or column:**

1. **Update model** in `app/models/`
2. **Create migration SQL** in `backend/migrations/`
3. **Run migration:**
   ```bash
   mysql -u user -p odontologia_hc < migrations/YYYYMMDD_description.sql
   ```

**Example migration:**
```sql
-- migrations/20251126_add_telefono_secundario.sql
ALTER TABLE pacientes
ADD COLUMN telefono_secundario VARCHAR(20) AFTER telefono;

ALTER TABLE pacientes
ADD INDEX idx_telefono_secundario (telefono_secundario);
```

---

## Testing

### Running Tests

**Execute all tests:**
```bash
cd backend
pytest
```

**With coverage:**
```bash
pytest --cov=app tests/
```

**Specific test file:**
```bash
pytest tests/test_pacientes.py
```

### Test Structure

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_login():
    response = client.post(
        "/api/auth/login",
        data={
            "username": "admin@clinica.com",
            "password": "admin123"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_create_paciente():
    # Login first
    login_response = client.post("/api/auth/login", data={...})
    token = login_response.json()["access_token"]

    # Create patient
    response = client.post(
        "/api/pacientes",
        json={
            "documento": "12345678",
            "nombre": "Test",
            "apellido": "Patient",
            "fecha_nacimiento": "1990-01-01"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
```

### Manual Testing with curl

**Login:**
```bash
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@clinica.com&password=admin123" \
  | jq -r '.access_token')
```

**List patients:**
```bash
curl "http://localhost:8000/api/pacientes" \
  -H "Authorization: Bearer $TOKEN"
```

**Create patient:**
```bash
curl -X POST "http://localhost:8000/api/pacientes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "documento": "12345678",
    "nombre": "María",
    "apellido": "González",
    "fecha_nacimiento": "1990-05-15"
  }'
```

---

## Custom Claude Agents

This project includes 14 specialized Claude agents in `.claude/agents/`:

### Available Agents

1. **code-reviewer-es** - Spanish code review agent
   - Reviews code quality, bugs, security
   - Responds in Spanish
   - Use after implementing features

2. **senior-software-architect** - Architecture decisions
   - Technology comparisons
   - Design pattern recommendations
   - Architectural analysis

3. **technical-executor** - Production code implementation
   - Implements based on architectural guidelines
   - Production-ready code

4. **automated-tester / tester-turnos** - Automated testing
   - End-to-end flow validation
   - Error handling verification
   - Data consistency audits

5. **ui-clinica-designer** - Clinical UI/UX design
   - Responsive layouts
   - WCAG 2.1 accessibility
   - CSS validation

6. **agenda-medica-configurable** - Appointment system specialist
   - Scheduling workflows
   - Reminder systems
   - Conflict detection

7. **clinical-records-architect** - Medical records architecture
   - Database schema design
   - Security recommendations
   - Content strategy

8. **diseno-web-clinico** - Clinical web design
   - Modern design trends 2025
   - UI/UX for healthcare
   - Color palettes

9. **marketing-digital-seo** - Digital marketing & SEO
   - SEO optimization
   - Content strategy
   - Social media

10. **clinical-systems-orchestrator** - System orchestration
    - Multi-agent coordination
    - Complex workflow management

### When to Use Agents

**After completing implementation:**
```bash
# Automatic code review after implementing a feature
[Assistant uses code-reviewer-es agent proactively]
```

**For architecture decisions:**
```
User: "Should I use PostgreSQL or MongoDB?"
Assistant: [Invokes senior-software-architect agent]
```

**For testing:**
```
User: "Test the appointments module"
Assistant: [Invokes tester-turnos agent]
```

---

## Common Issues & Solutions

### 1. 401 Unauthorized Error

**Problem:** JWT token not working
**Cause:** The `sub` claim must be a STRING, not an integer

**Solution:**
```python
# ✅ Correct
data = {"sub": str(usuario.id), "email": usuario.email}
token = create_access_token(data)

# ❌ Wrong
data = {"sub": usuario.id}  # Will fail!
```

**Decoding:**
```python
# Convert back to int
usuario_id = int(payload.get("sub"))
```

### 2. Pydantic ValidationError

**Problem:** "value is not a valid dict"
**Cause:** Using Pydantic V2 syntax in V1 project

**Solution:**
```python
# ✅ Correct (Pydantic V1)
class UsuarioResponse(BaseModel):
    class Config:
        orm_mode = True

# ❌ Wrong (Pydantic V2 syntax)
class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
```

### 3. SQLAlchemy DetachedInstanceError

**Problem:** Cannot access attributes after commit
**Cause:** Default `expire_on_commit=True`

**Solution:**
```python
# In config/database.py
SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False  # Add this!
)
```

### 4. Multiple Instances of Base

**Problem:** "Table 'X' is already defined"
**Cause:** Creating multiple `Base = declarative_base()` instances

**Solution:**
```python
# ✅ Correct - Always import from config.database
from config.database import Base

# ❌ Wrong - Don't create new instances
from sqlalchemy.ext.declarative import declarative_base
Base = declarative_base()  # Don't do this!
```

### 5. DateTime Deprecated Warning

**Problem:** `datetime.utcnow()` deprecated in Python 3.12+

**Solution:**
```python
# ✅ Correct
from app.utils import utcnow
now = utcnow()

# ❌ Wrong
from datetime import datetime
now = datetime.utcnow()  # Deprecated!
```

### 6. Frontend Roles Showing "undefined"

**Problem:** Roles display as "undefined" in UI
**Cause:** Backend returns `["ADMIN"]` but frontend expects `[{nombre: "ADMIN"}]`

**Solution:**
```javascript
// ✅ Correct
${rol}

// ❌ Wrong
${rol.nombre}
```

### 7. Filters Not Working

**Problem:** HTMX filters not updating table
**Cause:** Mixing HTMX with JavaScript inconsistently

**Solution:** Use pure JavaScript or pure HTMX, not both:
```javascript
// Pure JavaScript approach
function loadData() {
    const params = new URLSearchParams({
        estado: document.getElementById('filtroEstado').value,
        buscar: document.getElementById('buscar').value
    });

    fetch(`/api/endpoint?${params}`, {
        headers: {'Authorization': `Bearer ${token}`}
    })
    .then(r => r.json())
    .then(data => renderTable(data));
}
```

---

## Security Guidelines

### Authentication

- **JWT Tokens:** 30-minute expiration (configurable)
- **Refresh Tokens:** 7-day expiration
- **Password Hashing:** bcrypt with cost factor 12
- **Login Attempts:** 5 attempts before 15-minute lockout

### Authorization

**Role-Based Access Control (RBAC):**
```python
ADMIN          # Full access to all modules
ODONTOLOGO     # Access to patients, medical records, appointments
SECRETARIA     # Access to patients, appointments, basic admin
RECEPCIONISTA  # Access to appointments, limited patient info
```

**Permission-Based Access Control:**
```python
# Define permissions
pacientes.ver
pacientes.crear
pacientes.editar
pacientes.eliminar
```

### Data Protection

**PII Encryption:**
- Sensitive fields encrypted at rest
- Fernet symmetric encryption
- Keys stored in environment variables

**Audit Trail:**
- All CREATE, UPDATE, DELETE operations logged
- Includes: user_id, action, table, record_id, timestamp, IP

**SQL Injection Prevention:**
- SQLAlchemy ORM (parameterized queries)
- Never use string concatenation for queries

**XSS Prevention:**
- Jinja2 auto-escaping enabled
- Sanitize user inputs
- CSP headers configured

### Best Practices

1. **Never log sensitive data** (passwords, tokens, personal info)
2. **Validate all inputs** with Pydantic schemas
3. **Use HTTPS** in production
4. **Rate limiting** on authentication endpoints
5. **Regular security audits** of dependencies
6. **Strong SECRET_KEY** (256-bit minimum)
7. **Rotate tokens** after password changes
8. **Soft deletes** for data integrity

---

## Git Workflow

### Branch Strategy

**Development Branch:** `claude/claude-md-mig7e4zkxpbt70lq-01BhPd6U9voZXa5seCGgqgLt`

**IMPORTANT:** Always develop and push to this branch!

### Commit Guidelines

**Commit Message Format:**
```
<type>: <description>

[optional body]

[optional footer]
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Adding tests
- `chore:` Maintenance tasks

**Examples:**
```bash
git commit -m "feat: add appointment reminder system"
git commit -m "fix: resolve Pydantic V1 compatibility issue in schemas"
git commit -m "docs: update API endpoint documentation"
```

### Committing Changes

**When to commit:**
- After completing a feature
- After fixing a bug
- After significant refactoring
- When explicitly asked by the user

**How to commit:**
```bash
# Check status
git status

# Stage changes
git add app/routes/pacientes.py app/schemas/paciente.py

# Commit with descriptive message
git commit -m "feat: add patient search functionality"

# Push to remote
git push -u origin claude/claude-md-mig7e4zkxpbt70lq-01BhPd6U9voZXa5seCGgqgLt
```

**NEVER:**
- Commit `.env` files
- Commit secrets or credentials
- Use `--force` without explicit user permission
- Skip pre-commit hooks (unless explicitly requested)

---

## API Reference

### Base URL
```
http://localhost:8000/api
```

### Authentication Endpoints

```
POST   /api/auth/login           # Login with email/password
POST   /api/auth/refresh         # Refresh access token
GET    /api/auth/me              # Get current user info
POST   /api/auth/logout          # Logout (invalidate token)
```

### Patient Endpoints

```
GET    /api/pacientes                      # List patients
POST   /api/pacientes                      # Create patient
GET    /api/pacientes/{id}                 # Get patient by ID
PUT    /api/pacientes/{id}                 # Update patient
DELETE /api/pacientes/{id}                 # Soft delete patient
GET    /api/pacientes/estadisticas         # Patient statistics
```

### Appointment Endpoints

```
GET    /api/citas                          # List appointments
POST   /api/citas                          # Create appointment
GET    /api/citas/{id}                     # Get appointment
PUT    /api/citas/{id}                     # Update appointment
POST   /api/citas/{id}/confirmar           # Confirm appointment
POST   /api/citas/{id}/iniciar             # Start consultation
POST   /api/citas/{id}/completar           # Complete consultation
POST   /api/citas/{id}/cancelar            # Cancel appointment
GET    /api/citas/estadisticas             # Appointment statistics
GET    /api/citas/calendario               # Calendar view
```

### Medical Records Endpoints

```
GET    /api/historias-clinicas             # List medical records
POST   /api/historias-clinicas             # Create medical record
GET    /api/historias-clinicas/{id}        # Get medical record
PUT    /api/historias-clinicas/{id}        # Update medical record
GET    /api/historias-clinicas/{id}/episodios  # List episodes
POST   /api/historias-clinicas/{id}/episodios  # Create episode
```

### Common Query Parameters

- `skip` - Pagination offset (default: 0)
- `limit` - Page size (default: 100, max: 100)
- `buscar` - Search term (searches across multiple fields)
- `estado` - Filter by status
- `fecha_desde` - Start date for date range filters
- `fecha_hasta` - End date for date range filters
- `activo` - Filter by active status (true/false)

### Response Format

**Success Response:**
```json
{
  "id": 1,
  "nombre": "María",
  "apellido": "González",
  "documento": "12345678",
  "creado_en": "2025-11-26T10:30:00Z",
  "actualizado_en": "2025-11-26T10:30:00Z"
}
```

**Error Response:**
```json
{
  "detail": "Paciente no encontrado"
}
```

**Validation Error:**
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

---

## Database Schema Reference

### Core Models

**Usuario** - System users
```python
id: int (PK)
email: str (unique)
hash_password: str
nombre: str
apellido: str
activo: bool
ultimo_login: datetime
intentos_fallidos: int
bloqueado_hasta: datetime
creado_en: datetime
actualizado_en: datetime
```

**Paciente** - Patients
```python
id: int (PK)
tipo_documento: str (DNI, CUIT/CUIL)
documento: str (unique)
nombre: str
apellido: str
fecha_nacimiento: date
sexo: str
email: str
telefono: str
telefono_whatsapp: str
direccion: str
ciudad: str
provincia: str
codigo_postal: str
activo: bool
creado_en: datetime
actualizado_en: datetime
```

**Cita** - Appointments
```python
id: int (PK)
paciente_id: int (FK)
profesional_id: int (FK)
fecha_hora: datetime
duracion_minutos: int
estado: EstadoCita (PENDIENTE, CONFIRMADA, EN_CURSO, etc.)
motivo: str
notas: text
observaciones: text
fecha_cancelacion: datetime
motivo_cancelacion: str
recordatorio_enviado: bool
creado_en: datetime
actualizado_en: datetime
```

**HistoriaClinica** - Medical Records
```python
id: int (PK)
paciente_id: int (FK, unique)
notas: text
creado_en: datetime
actualizado_en: datetime
```

### Relationships

```
Usuario 1:1 Profesional
Paciente 1:1 HistoriaClinica
HistoriaClinica 1:N Episodio
Episodio 1:1 Evaluacion
Episodio N:M DiagnosticoCatalogo
Episodio N:M ProcedimientoCatalogo
Paciente N:M Cita M:1 Profesional
```

---

## Environment Variables

### Required Variables

```env
# Database
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=odontologia_hc
DATABASE_URL=mysql+pymysql://user:pass@host:3306/db

# Security
SECRET_KEY=your-256-bit-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENCRYPTION_KEY=your-44-char-fernet-key-here

# Application
APP_NAME=Sistema de Historias Clínicas Odontológicas
APP_VERSION=1.0.0
DEBUG=False
ENVIRONMENT=production
HOST=0.0.0.0
PORT=8000

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log
```

### Generating Keys

**SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**ENCRYPTION_KEY (Fernet):**
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

## Performance Optimization

### Database Optimization

**Connection Pooling:**
```python
engine = create_engine(
    DATABASE_URL,
    pool_size=10,           # Base connections
    max_overflow=20,        # Additional connections
    pool_pre_ping=True,     # Check connection before use
    pool_recycle=3600       # Recycle connections every hour
)
```

**Query Optimization:**
```python
# Use indexes
Column("email", String(255), index=True)
Column("documento", String(20), index=True, unique=True)

# Eager loading to avoid N+1
query = db.query(Paciente).options(
    joinedload(Paciente.historia_clinica)
)

# Pagination
query = query.offset(skip).limit(limit)

# Selective loading
query = db.query(Paciente.id, Paciente.nombre, Paciente.apellido)
```

### Caching Strategies

**Response Caching:**
```python
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

# Cache frequently accessed data
@router.get("/estadisticas")
@cache(expire=300)  # 5 minutes
async def get_estadisticas():
    return calculate_statistics()
```

---

## Deployment

### Production Checklist

- [ ] Change `DEBUG=False` in `.env`
- [ ] Generate strong `SECRET_KEY` and `ENCRYPTION_KEY`
- [ ] Configure HTTPS/SSL certificates
- [ ] Set up firewall rules (only ports 80, 443 open)
- [ ] Configure reverse proxy (Nginx/Apache)
- [ ] Set up database backups (daily)
- [ ] Configure logging to external service (Sentry, CloudWatch)
- [ ] Enable rate limiting
- [ ] Set up monitoring (Prometheus, Grafana)
- [ ] Configure CORS for production domains
- [ ] Remove test credentials
- [ ] Set up CI/CD pipeline
- [ ] Configure database connection pooling
- [ ] Set up CDN for static assets

### Production Deployment (Docker)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

**Docker Compose:**
```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=mysql+pymysql://user:pass@db:3306/odontologia_hc
    depends_on:
      - db

  db:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: root_password
      MYSQL_DATABASE: odontologia_hc
    volumes:
      - mysql_data:/var/lib/mysql

volumes:
  mysql_data:
```

---

## Additional Resources

### Documentation Files

- `README.md` - User-facing project overview
- `CONTEXTO_PROYECTO.md` - Project context and resolved issues
- `GUIA_HISTORIAS_CLINICAS.md` - Medical records module guide
- `MODULO_CITAS_COMPLETO.md` - Appointments module documentation
- `GUIA_MIGRACION.md` - Database migration guide
- `AUDITORIA_ARQUITECTONICA_2025-11-23.md` - Architectural audit

### API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

### Key Directories

- `/backend/app/models/` - Database models (20+ files)
- `/backend/app/routes/` - API endpoints (9 routers)
- `/backend/app/schemas/` - Pydantic validation schemas
- `/backend/templates/` - Jinja2 HTML templates
- `/.claude/agents/` - Custom Claude agents (14 agents)

---

## Quick Reference Card

### Most Common Tasks

**Create a new endpoint:**
```python
# 1. Model: app/models/entity.py
class Entity(BaseModel):
    __tablename__ = "entities"
    nombre = Column(String(100), nullable=False)

# 2. Schema: app/schemas/entity.py
class EntityResponse(BaseModel):
    id: int
    nombre: str
    class Config:
        orm_mode = True  # Pydantic V1!

# 3. Route: app/routes/entity.py
@router.get("/", response_model=List[EntityResponse])
def listar(db: Session = Depends(get_db)):
    return db.query(Entity).all()

# 4. Register: main.py
app.include_router(entity.router)
```

**Test an endpoint:**
```bash
# Login
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/login" \
  -d "username=admin@clinica.com&password=admin123" \
  | jq -r '.access_token')

# Call endpoint
curl "http://localhost:8000/api/endpoint" \
  -H "Authorization: Bearer $TOKEN"
```

**Fix Pydantic error:**
```python
# Change this (V2):
model_config = ConfigDict(from_attributes=True)

# To this (V1):
class Config:
    orm_mode = True
```

**Fix JWT error:**
```python
# Token creation - sub MUST be string:
data = {"sub": str(usuario.id)}

# Token decoding - convert back to int:
usuario_id = int(payload["sub"])
```

---

## Support & Maintenance

### Getting Help

- Check `/docs` for API documentation
- Review `CONTEXTO_PROYECTO.md` for known issues
- Search documentation files in root directory
- Consult custom Claude agents for specialized tasks

### Reporting Issues

When reporting issues, include:
1. Steps to reproduce
2. Expected vs actual behavior
3. Error messages and stack traces
4. Environment details (Python version, OS)
5. Relevant code snippets

### Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/nueva-funcionalidad`
3. Commit changes: `git commit -m "feat: add nueva funcionalidad"`
4. Push to branch: `git push origin feature/nueva-funcionalidad`
5. Open pull request

---

**Document Version:** 1.0.0
**Created:** November 2025
**For:** AI Assistants (Claude, GitHub Copilot, etc.)
**Maintainer:** Development Team

---

## Appendix: Key Files Reference

### Configuration Files
- `backend/main.py` - Application entry point (FastAPI app)
- `backend/config/database.py` - Database configuration
- `backend/config/settings.py` - Environment variables
- `backend/requirements.txt` - Python dependencies
- `.env` - Environment variables (DO NOT COMMIT)

### Core Application Files
- `backend/app/auth/jwt.py` - JWT token handling
- `backend/app/auth/dependencies.py` - Auth dependencies
- `backend/app/models/base.py` - Base model with timestamps
- `backend/app/utils.py` - Utility functions (utcnow!)

### Documentation
- `README.md` - Project overview
- `CONTEXTO_PROYECTO.md` - Development context
- `CLAUDE.md` - This file (AI guide)

### Testing
- `backend/test_suite_completo.py` - Complete test suite
- `EJEMPLOS_API_HISTORIAS_CLINICAS.sh` - API testing script

---

*This document is maintained for AI assistants working on the project. Keep it updated as the codebase evolves.*
