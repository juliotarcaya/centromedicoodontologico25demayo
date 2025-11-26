"""
Rutas CRUD de Profesionales
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from config.database import get_db
from app.models import Usuario, Profesional
from app.schemas import (
    ProfesionalCreate,
    ProfesionalUpdate,
    ProfesionalResponse,
    ProfesionalListResponse,
)
from app.auth import get_current_user

router = APIRouter(prefix="/profesionales", tags=["Profesionales"])


@router.get("", response_model=List[ProfesionalListResponse])
async def get_profesionales(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    habilitado: Optional[bool] = None,
    buscar: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Lista todos los profesionales con paginacion y filtros

    - **skip**: Numero de registros a saltar
    - **limit**: Numero maximo de registros a retornar
    - **habilitado**: Filtrar por estado habilitado/deshabilitado
    - **buscar**: Buscar por matricula o especialidad
    """
    query = db.query(Profesional)

    # Filtrar por habilitado
    if habilitado is not None:
        query = query.filter(Profesional.habilitado == habilitado)

    # Buscar por matricula o especialidad
    if buscar:
        search_term = f"%{buscar}%"
        query = query.filter(
            (Profesional.matricula.ilike(search_term)) |
            (Profesional.especialidad.ilike(search_term))
        )

    # Ordenar por matricula
    query = query.order_by(Profesional.matricula)

    # Aplicar paginacion
    profesionales = query.offset(skip).limit(limit).all()

    # Agregar nombre_completo desde la relacion usuario
    result = []
    for prof in profesionales:
        prof_dict = {
            "id": prof.id,
            "matricula": prof.matricula,
            "especialidad": prof.especialidad,
            "habilitado": prof.habilitado,
            "nombre_completo": prof.nombre_completo
        }
        result.append(prof_dict)

    return result


@router.get("/{profesional_id}", response_model=ProfesionalResponse)
async def get_profesional(
    profesional_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene un profesional por ID
    """
    profesional = db.query(Profesional).filter(Profesional.id == profesional_id).first()

    if not profesional:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profesional con ID {profesional_id} no encontrado"
        )

    return profesional


@router.post("", response_model=ProfesionalResponse, status_code=status.HTTP_201_CREATED)
async def create_profesional(
    profesional_data: ProfesionalCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Crea un nuevo profesional
    """
    # Verificar si la matricula ya existe
    existing_profesional = db.query(Profesional).filter(
        Profesional.matricula == profesional_data.matricula
    ).first()

    if existing_profesional:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un profesional con la matricula {profesional_data.matricula}"
        )

    # Verificar si el usuario_id existe (si se proporciona)
    if profesional_data.usuario_id:
        usuario = db.query(Usuario).filter(Usuario.id == profesional_data.usuario_id).first()
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe un usuario con ID {profesional_data.usuario_id}"
            )

        # Verificar que el usuario no este ya asignado a otro profesional
        existing_user_prof = db.query(Profesional).filter(
            Profesional.usuario_id == profesional_data.usuario_id
        ).first()
        if existing_user_prof:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este usuario ya esta asignado a otro profesional"
            )

    # Crear profesional
    nuevo_profesional = Profesional(**profesional_data.dict())

    db.add(nuevo_profesional)
    db.commit()
    db.refresh(nuevo_profesional)

    return nuevo_profesional


@router.put("/{profesional_id}", response_model=ProfesionalResponse)
async def update_profesional(
    profesional_id: int,
    profesional_data: ProfesionalUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Actualiza un profesional existente
    """
    profesional = db.query(Profesional).filter(Profesional.id == profesional_id).first()

    if not profesional:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profesional con ID {profesional_id} no encontrado"
        )

    # Verificar matricula duplicada (si se esta cambiando)
    if profesional_data.matricula and profesional_data.matricula != profesional.matricula:
        existing = db.query(Profesional).filter(
            Profesional.matricula == profesional_data.matricula,
            Profesional.id != profesional_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe otro profesional con la matricula {profesional_data.matricula}"
            )

    # Verificar usuario_id si se proporciona
    if profesional_data.usuario_id and profesional_data.usuario_id != profesional.usuario_id:
        usuario = db.query(Usuario).filter(Usuario.id == profesional_data.usuario_id).first()
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe un usuario con ID {profesional_data.usuario_id}"
            )

        existing_user_prof = db.query(Profesional).filter(
            Profesional.usuario_id == profesional_data.usuario_id,
            Profesional.id != profesional_id
        ).first()
        if existing_user_prof:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este usuario ya esta asignado a otro profesional"
            )

    # Actualizar solo los campos proporcionados
    update_data = profesional_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profesional, field, value)

    db.commit()
    db.refresh(profesional)

    return profesional


@router.delete("/{profesional_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profesional(
    profesional_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Elimina un profesional (soft delete - marca como inactivo)
    """
    profesional = db.query(Profesional).filter(Profesional.id == profesional_id).first()

    if not profesional:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profesional con ID {profesional_id} no encontrado"
        )

    # Soft delete - solo marcar como inactivo
    profesional.habilitado = False
    db.commit()

    return None


@router.post("/{profesional_id}/reactivar", response_model=ProfesionalResponse)
async def reactivar_profesional(
    profesional_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Reactiva un profesional que fue marcado como inactivo
    """
    profesional = db.query(Profesional).filter(Profesional.id == profesional_id).first()

    if not profesional:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profesional con ID {profesional_id} no encontrado"
        )

    profesional.habilitado = True
    db.commit()
    db.refresh(profesional)

    return profesional
