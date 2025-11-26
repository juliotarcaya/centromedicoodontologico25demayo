"""
Rutas de Roles
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from config.database import get_db
from app.models import Rol
from app.auth import get_current_user

router = APIRouter(prefix="/roles", tags=["Roles"])


class RolResponse(BaseModel):
    """Schema para respuesta de rol"""
    id: int
    nombre: str
    descripcion: str = None

    class Config:
        orm_mode = True


@router.get("", response_model=List[RolResponse])
def get_roles(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Lista todos los roles disponibles
    Requiere autenticación
    """
    roles = db.query(Rol).order_by(Rol.nombre).all()
    return roles
