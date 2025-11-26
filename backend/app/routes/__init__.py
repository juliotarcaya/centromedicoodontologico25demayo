"""
Rutas de la API
"""
from .auth import router as auth_router
from .pacientes import router as pacientes_router
from .usuarios import router as usuarios_router
from .roles import router as roles_router
from .profesionales import router as profesionales_router
from .citas import router as citas_router
from .notificaciones import router as notificaciones_router
from .historias_clinicas import router as historias_clinicas_router
from .estadisticas import router as estadisticas_router

__all__ = [
    "auth_router",
    "pacientes_router",
    "usuarios_router",
    "roles_router",
    "profesionales_router",
    "citas_router",
    "notificaciones_router",
    "historias_clinicas_router",
    "estadisticas_router",
]
