"""
Rutas API para Estadísticas y Dashboard
"""
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from config.database import get_db
from app.auth import get_current_user
from app.models import Usuario
from app.services.estadisticas_service import EstadisticasService

router = APIRouter(prefix="/estadisticas", tags=["Estadísticas"])


@router.get("/generales")
def get_estadisticas_generales(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtener estadísticas generales del sistema

    Retorna:
    - Total de pacientes, citas, historias clínicas
    - Estado de citas y procedimientos
    """
    service = EstadisticasService(db)
    return service.get_estadisticas_generales()


@router.get("/periodo")
def get_estadisticas_periodo(
    fecha_inicio: Optional[str] = Query(None, description="Fecha inicio (ISO format)"),
    fecha_fin: Optional[str] = Query(None, description="Fecha fin (ISO format)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtener estadísticas de un período específico

    Parámetros:
    - fecha_inicio: Fecha de inicio (opcional, default: hace 30 días)
    - fecha_fin: Fecha de fin (opcional, default: hoy)
    """
    inicio = datetime.fromisoformat(fecha_inicio) if fecha_inicio else None
    fin = datetime.fromisoformat(fecha_fin) if fecha_fin else None

    service = EstadisticasService(db)
    return service.get_estadisticas_periodo(inicio, fin)


@router.get("/procedimientos/top")
def get_top_procedimientos(
    limit: int = Query(10, ge=1, le=50, description="Cantidad de resultados"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtener los procedimientos más realizados

    Parámetros:
    - limit: Cantidad de resultados (default: 10, max: 50)
    """
    service = EstadisticasService(db)
    return service.get_top_procedimientos(limit)


@router.get("/diagnosticos/top")
def get_top_diagnosticos(
    limit: int = Query(10, ge=1, le=50, description="Cantidad de resultados"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtener los diagnósticos más frecuentes

    Parámetros:
    - limit: Cantidad de resultados (default: 10, max: 50)
    """
    service = EstadisticasService(db)
    return service.get_top_diagnosticos(limit)


@router.get("/ingresos")
def get_ingresos_estimados(
    fecha_inicio: Optional[str] = Query(None, description="Fecha inicio (ISO format)"),
    fecha_fin: Optional[str] = Query(None, description="Fecha fin (ISO format)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Calcular ingresos estimados por procedimientos

    Parámetros:
    - fecha_inicio: Fecha de inicio (opcional, default: hace 30 días)
    - fecha_fin: Fecha de fin (opcional, default: hoy)

    Retorna:
    - Ingresos de procedimientos completados
    - Ingresos estimados de procedimientos pendientes
    """
    inicio = datetime.fromisoformat(fecha_inicio) if fecha_inicio else None
    fin = datetime.fromisoformat(fecha_fin) if fecha_fin else None

    service = EstadisticasService(db)
    return service.get_ingresos_estimados(inicio, fin)


@router.get("/citas/mensual")
def get_citas_por_mes(
    anio: Optional[int] = Query(None, description="Año (default: año actual)"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtener cantidad de citas agrupadas por mes

    Parámetros:
    - anio: Año para filtrar (opcional, default: año actual)
    """
    service = EstadisticasService(db)
    return service.get_citas_por_mes(anio)
