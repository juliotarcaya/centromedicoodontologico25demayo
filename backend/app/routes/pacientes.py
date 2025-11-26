"""
Rutas CRUD de Pacientes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from config.database import get_db
from app.models import Usuario, Paciente, HistoriaClinica
from app.schemas import (
    PacienteCreate,
    PacienteUpdate,
    PacienteResponse,
    PacienteListResponse,
    EstadisticasPacientes,
)
from app.auth import get_current_user

router = APIRouter(prefix="/pacientes", tags=["Pacientes"])


@router.get("", response_model=List[PacienteListResponse])
async def get_pacientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    activo: Optional[bool] = None,
    buscar: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Lista todos los pacientes con paginación y filtros

    - **skip**: Número de registros a saltar
    - **limit**: Número máximo de registros a retornar
    - **activo**: Filtrar por estado activo/inactivo
    - **buscar**: Buscar por nombre, apellido o documento
    """
    query = db.query(Paciente)

    # Filtrar por estado activo
    if activo is not None:
        query = query.filter(Paciente.activo == activo)

    # Buscar por nombre, apellido o documento
    if buscar:
        search_term = f"%{buscar}%"
        query = query.filter(
            (Paciente.nombre.ilike(search_term)) |
            (Paciente.apellido.ilike(search_term)) |
            (Paciente.documento.ilike(search_term))
        )

    # Ordenar por apellido y nombre
    query = query.order_by(Paciente.apellido, Paciente.nombre)

    # Aplicar paginación
    pacientes = query.offset(skip).limit(limit).all()

    return pacientes


@router.get("/estadisticas", response_model=EstadisticasPacientes)
async def get_estadisticas(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene estadísticas generales de pacientes
    """
    # Fecha del primer día del mes actual
    inicio_mes = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    return {
        "total": db.query(Paciente).count(),
        "activos": db.query(Paciente).filter(Paciente.activo == True).count(),
        "inactivos": db.query(Paciente).filter(Paciente.activo == False).count(),
        "nuevos_mes": db.query(Paciente).filter(
            Paciente.creado_en >= inicio_mes
        ).count(),
    }


@router.get("/{paciente_id}", response_model=PacienteResponse)
async def get_paciente(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene un paciente por ID
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con ID {paciente_id} no encontrado"
        )

    return paciente


@router.post("", response_model=PacienteResponse, status_code=status.HTTP_201_CREATED)
async def create_paciente(
    paciente_data: PacienteCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Crea un nuevo paciente

    También crea automáticamente su historia clínica
    """
    # Verificar si el documento ya existe
    if paciente_data.documento:
        existing_paciente = db.query(Paciente).filter(
            Paciente.documento == paciente_data.documento
        ).first()

        if existing_paciente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un paciente con el documento {paciente_data.documento}"
            )

    # Crear paciente
    nuevo_paciente = Paciente(**paciente_data.dict())

    db.add(nuevo_paciente)
    db.flush()  # Para obtener el ID antes del commit

    # Crear historia clínica automáticamente
    historia = HistoriaClinica(paciente_id=nuevo_paciente.id)
    db.add(historia)

    db.commit()
    db.refresh(nuevo_paciente)

    return nuevo_paciente


@router.put("/{paciente_id}", response_model=PacienteResponse)
async def update_paciente(
    paciente_id: int,
    paciente_data: PacienteUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Actualiza un paciente existente
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con ID {paciente_id} no encontrado"
        )

    # Verificar documento duplicado (si se está cambiando)
    if paciente_data.documento and paciente_data.documento != paciente.documento:
        existing = db.query(Paciente).filter(
            Paciente.documento == paciente_data.documento,
            Paciente.id != paciente_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe otro paciente con el documento {paciente_data.documento}"
            )

    # Actualizar solo los campos proporcionados
    update_data = paciente_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(paciente, field, value)

    db.commit()
    db.refresh(paciente)

    return paciente


@router.delete("/{paciente_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_paciente(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Elimina un paciente (soft delete - marca como inactivo)
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con ID {paciente_id} no encontrado"
        )

    # Soft delete - solo marcar como inactivo
    paciente.activo = False
    db.commit()

    return None


@router.post("/{paciente_id}/reactivar", response_model=PacienteResponse)
async def reactivar_paciente(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Reactiva un paciente que fue marcado como inactivo
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con ID {paciente_id} no encontrado"
        )

    paciente.activo = True
    db.commit()
    db.refresh(paciente)

    return paciente


@router.get("/{paciente_id}/historia")
async def get_historia_clinica(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene la historia clínica de un paciente
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con ID {paciente_id} no encontrado"
        )

    if not paciente.historia_clinica:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El paciente no tiene historia clínica"
        )

    return {
        "id": paciente.historia_clinica.id,
        "paciente_id": paciente.id,
        "paciente_nombre": paciente.nombre_completo,
        "notas": paciente.historia_clinica.notas,
        "creado_en": paciente.historia_clinica.creado_en,
        "episodios_count": len(paciente.historia_clinica.episodios)
    }
