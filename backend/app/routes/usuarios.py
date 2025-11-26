"""
Rutas CRUD de Usuarios (Solo Administradores)
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from config.database import get_db
from app.models import Usuario, Rol
from app.schemas import (
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioResponse,
    UsuarioDetailResponse,
)
from app.auth import get_current_user, hash_password

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


def require_admin(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    """Verifica que el usuario actual sea administrador"""
    if not any(rol.nombre == "ADMIN" for rol in current_user.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol de administrador"
        )
    return current_user


@router.get("", response_model=List[UsuarioDetailResponse])
def get_usuarios(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    activo: Optional[bool] = None,
    buscar: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """
    Lista todos los usuarios con paginación y filtros
    Solo accesible para administradores
    """
    query = db.query(Usuario)

    # Filtrar por estado activo
    if activo is not None:
        query = query.filter(Usuario.activo == activo)

    # Buscar por nombre, apellido o email
    if buscar:
        search_term = f"%{buscar}%"
        query = query.filter(
            (Usuario.nombre.ilike(search_term)) |
            (Usuario.apellido.ilike(search_term)) |
            (Usuario.email.ilike(search_term))
        )

    # Ordenar por apellido y nombre
    query = query.order_by(Usuario.apellido, Usuario.nombre)

    # Aplicar paginación
    usuarios = query.offset(skip).limit(limit).all()

    return usuarios


@router.get("/{usuario_id}", response_model=UsuarioDetailResponse)
def get_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """
    Obtiene un usuario por ID
    Solo accesible para administradores
    """
    usuario = db.query(Usuario)\
        .filter(Usuario.id == usuario_id)\
        .first()

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    return usuario


@router.post("", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def create_usuario(
    usuario_data: UsuarioCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """
    Crea un nuevo usuario
    Solo accesible para administradores
    """
    # Verificar si el email ya existe
    existing_usuario = db.query(Usuario)\
        .filter(Usuario.email == usuario_data.email)\
        .first()

    if existing_usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )

    # Crear nuevo usuario
    nuevo_usuario = Usuario(
        email=usuario_data.email,
        nombre=usuario_data.nombre,
        apellido=usuario_data.apellido,
        hash_password=hash_password(usuario_data.password),
        activo=True
    )

    # Asignar roles si se proporcionan
    if usuario_data.rol_ids:
        roles = db.query(Rol).filter(Rol.id.in_(usuario_data.rol_ids)).all()
        nuevo_usuario.roles = roles

    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)

    return nuevo_usuario


@router.put("/{usuario_id}", response_model=UsuarioResponse)
def update_usuario(
    usuario_id: int,
    usuario_data: UsuarioUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """
    Actualiza un usuario existente
    Solo accesible para administradores
    """
    usuario = db.query(Usuario)\
        .filter(Usuario.id == usuario_id)\
        .first()

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    # Actualizar campos si se proporcionan
    if usuario_data.nombre is not None:
        usuario.nombre = usuario_data.nombre

    if usuario_data.apellido is not None:
        usuario.apellido = usuario_data.apellido

    if usuario_data.activo is not None:
        usuario.activo = usuario_data.activo

    # Actualizar roles si se proporcionan
    if usuario_data.rol_ids is not None:
        roles = db.query(Rol).filter(Rol.id.in_(usuario_data.rol_ids)).all()
        usuario.roles = roles

    db.commit()
    db.refresh(usuario)

    return usuario


@router.delete("/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """
    Desactiva un usuario (borrado lógico)
    Solo accesible para administradores
    """
    if usuario_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes desactivar tu propio usuario"
        )

    usuario = db.query(Usuario)\
        .filter(Usuario.id == usuario_id)\
        .first()

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    usuario.activo = False
    db.commit()

    return None


@router.post("/{usuario_id}/activar", response_model=UsuarioResponse)
def activar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """
    Activa un usuario previamente desactivado
    Solo accesible para administradores
    """
    usuario = db.query(Usuario)\
        .filter(Usuario.id == usuario_id)\
        .first()

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    usuario.activo = True
    db.commit()
    db.refresh(usuario)

    return usuario
