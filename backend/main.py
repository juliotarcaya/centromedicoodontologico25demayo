"""
Aplicación principal FastAPI
Sistema de Historias Clínicas Odontológicas
"""
# Actualizado - rutas de historias clinicas agregadas
from fastapi import FastAPI, Request, status, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import SQLAlchemyError
from slowapi.errors import RateLimitExceeded
import logging
from pathlib import Path
from config.settings import settings
from config.database import init_db, close_db, get_db
from app.routes import (
    auth_router,
    pacientes_router,
    usuarios_router,
    profesionales_router,
    citas_router,
    notificaciones_router,
    historias_clinicas_router,
    estadisticas_router
)
from app.models import Rol, Especialidad
from app.schemas import RolResponse, EspecialidadResponse
from app.auth import get_current_user
from app.core import limiter, rate_limit_exceeded_handler, setup_logging
from sqlalchemy.orm import Session

# Configurar logging estructurado
setup_logging()
logger = logging.getLogger(__name__)

# Directorios base
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

# Crear aplicación FastAPI
app = FastAPI(
    title=settings.app_name,
    description="API REST para gestión de historias clínicas odontológicas",
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configurar Rate Limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

# Configurar templates y archivos estáticos
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


# Event handlers
@app.on_event("startup")
async def startup_event():
    """
    Ejecuta al iniciar la aplicación
    """
    logger.info(f"Iniciando {settings.app_name} v{settings.app_version}")
    logger.info(f"Entorno: {settings.environment}")

    # Inicializar base de datos (crear tablas si no existen)
    try:
        init_db()
        logger.info("Base de datos inicializada correctamente")
    except Exception as e:
        logger.error(f"Error al inicializar base de datos: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Ejecuta al cerrar la aplicación
    """
    logger.info("Cerrando aplicación...")
    close_db()
    logger.info("Aplicación cerrada correctamente")


# Manejadores de errores
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Maneja errores de validación de Pydantic
    """
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Error de validación",
            "errors": exc.errors()
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """
    Maneja errores de base de datos
    """
    import traceback
    error_traceback = traceback.format_exc()
    logger.error(f"Error de base de datos: {exc}")
    logger.error(f"Traceback: {error_traceback}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Error interno del servidor",
            "message": "Ha ocurrido un error con la base de datos",
            "debug_info": str(exc) if settings.debug else None,
            "traceback": error_traceback if settings.debug else None
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Maneja errores generales no capturados
    """
    logger.error(f"Error no capturado: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Error interno del servidor",
            "message": str(exc) if settings.debug else "Ha ocurrido un error inesperado"
        }
    )


# Rutas principales del frontend
@app.get("/", tags=["Frontend"])
async def home(request: Request):
    """
    Página principal - Redirige al login
    """
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/dashboard", tags=["Frontend"])
async def dashboard(request: Request):
    """
    Dashboard principal
    """
    return templates.TemplateResponse("dashboard.html", {"request": request})


# Rutas del módulo de pacientes
@app.get("/pacientes", tags=["Frontend"])
async def pacientes_lista(request: Request):
    """
    Lista de pacientes
    """
    return templates.TemplateResponse("pacientes_lista.html", {"request": request})


@app.get("/pacientes/nuevo", tags=["Frontend"])
async def paciente_nuevo(request: Request):
    """
    Formulario para crear nuevo paciente
    """
    return templates.TemplateResponse("paciente_nuevo.html", {"request": request})


@app.get("/pacientes/{paciente_id}", tags=["Frontend"])
async def paciente_detalle(request: Request, paciente_id: int):
    """
    Ver detalle de un paciente
    """
    return templates.TemplateResponse("paciente_detalle.html", {
        "request": request,
        "paciente_id": paciente_id
    })


@app.get("/pacientes/{paciente_id}/editar", tags=["Frontend"])
async def paciente_editar(request: Request, paciente_id: int):
    """
    Formulario para editar paciente
    """
    return templates.TemplateResponse("paciente_editar.html", {
        "request": request,
        "paciente_id": paciente_id
    })


# Rutas del módulo de usuarios (solo administradores)
@app.get("/usuarios", tags=["Frontend"])
async def usuarios_lista(request: Request):
    """
    Lista de usuarios del sistema (solo administradores)
    """
    return templates.TemplateResponse("usuarios_lista.html", {"request": request})


@app.get("/usuarios/nuevo", tags=["Frontend"])
async def usuario_nuevo(request: Request):
    """
    Formulario para crear nuevo usuario (solo administradores)
    """
    return templates.TemplateResponse("usuario_nuevo.html", {"request": request})


@app.get("/usuarios/{usuario_id}/editar", tags=["Frontend"])
async def usuario_editar(request: Request, usuario_id: int):
    """
    Formulario para editar usuario (solo administradores)
    """
    return templates.TemplateResponse("usuario_editar.html", {
        "request": request,
        "usuario_id": usuario_id
    })


# Rutas del modulo de profesionales
@app.get("/profesionales", tags=["Frontend"])
async def profesionales_lista(request: Request):
    """
    Lista de profesionales
    """
    return templates.TemplateResponse("profesionales_lista.html", {"request": request})


@app.get("/profesionales/nuevo", tags=["Frontend"])
async def profesional_nuevo(request: Request):
    """
    Formulario para crear nuevo profesional
    """
    return templates.TemplateResponse("profesional_nuevo.html", {"request": request})


@app.get("/profesionales/{profesional_id}", tags=["Frontend"])
async def profesional_detalle(request: Request, profesional_id: int):
    """
    Ver detalle de un profesional
    """
    return templates.TemplateResponse("profesional_detalle.html", {
        "request": request,
        "profesional_id": profesional_id
    })


@app.get("/profesionales/{profesional_id}/editar", tags=["Frontend"])
async def profesional_editar(request: Request, profesional_id: int):
    """
    Formulario para editar profesional
    """
    return templates.TemplateResponse("profesional_editar.html", {
        "request": request,
        "profesional_id": profesional_id
    })


# Rutas del módulo de historias clínicas
@app.get("/historias", tags=["Frontend"])
async def historias_lista(request: Request):
    """
    Lista de pacientes con acceso a historias clínicas
    """
    return templates.TemplateResponse("historias_lista.html", {"request": request})


@app.get("/historias/paciente/{paciente_id}", tags=["Frontend"])
async def historia_clinica_paciente(request: Request, paciente_id: int):
    """
    Ver historia clínica completa de un paciente
    """
    return templates.TemplateResponse("historia_clinica.html", {
        "request": request,
        "paciente_id": paciente_id
    })


@app.get("/historias/episodio/{episodio_id}/evaluacion", tags=["Frontend"])
async def evaluacion_formulario(request: Request, episodio_id: int):
    """
    Formulario para crear/editar evaluación clínica
    """
    return templates.TemplateResponse("evaluacion_formulario.html", {
        "request": request,
        "episodio_id": episodio_id
    })


# Rutas del módulo de citas/turnos


# Rutas del módulo de citas/turnos
@app.get("/turnos", tags=["Frontend"])
async def citas_lista(request: Request):
    """
    Lista de citas/turnos
    """
    return templates.TemplateResponse("citas_lista.html", {"request": request})


@app.get("/turnos/nuevo", tags=["Frontend"])
async def cita_nuevo(request: Request):
    """
    Formulario para crear nueva cita
    """
    return templates.TemplateResponse("cita_nuevo.html", {"request": request})


@app.get("/turnos/{cita_id}", tags=["Frontend"])
async def cita_detalle(request: Request, cita_id: int):
    """
    Ver detalle de una cita
    """
    return templates.TemplateResponse("cita_detalle.html", {
        "request": request,
        "cita_id": cita_id
    })


@app.get("/turnos/{cita_id}/editar", tags=["Frontend"])
async def cita_editar(request: Request, cita_id: int):
    """
    Formulario para editar cita
    """
    return templates.TemplateResponse("cita_editar.html", {
        "request": request,
        "cita_id": cita_id
    })


@app.get("/health", tags=["General"])
async def health_check(db: Session = Depends(get_db)):
    """
    Endpoint de health check para monitoreo
    Verifica conectividad de base de datos
    """
    try:
        # Verificar conexión a base de datos
        db.execute("SELECT 1")
        db_status = "connected"
    except Exception as e:
        logger.error(f"Health check failed - DB error: {e}")
        db_status = "disconnected"
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "app": settings.app_name,
                "version": settings.app_version,
                "database": db_status,
                "environment": settings.environment
            }
        )

    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "database": db_status,
        "environment": settings.environment
    }


@app.get("/api/roles", response_model=list[RolResponse], tags=["Roles"])
def get_roles(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Lista todos los roles disponibles
    """
    roles = db.query(Rol).order_by(Rol.nombre).all()
    return roles


@app.get("/api/especialidades", response_model=list[EspecialidadResponse], tags=["Especialidades"])
def get_especialidades(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Lista todas las especialidades activas ordenadas por nombre
    Requiere autenticación
    """
    especialidades = db.query(Especialidad).filter(
        Especialidad.activo == True
    ).order_by(Especialidad.nombre).all()
    return especialidades


# Registrar routers
app.include_router(auth_router, prefix="/api")
app.include_router(pacientes_router, prefix="/api")
app.include_router(usuarios_router, prefix="/api")
app.include_router(profesionales_router, prefix="/api")
app.include_router(citas_router, prefix="/api")
app.include_router(notificaciones_router, prefix="/api")
app.include_router(historias_clinicas_router)
app.include_router(estadisticas_router, prefix="/api")


# Punto de entrada para desarrollo
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
