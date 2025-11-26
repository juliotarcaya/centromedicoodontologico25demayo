"""
Schemas de Roles y Permisos
"""
from pydantic import BaseModel
from typing import Optional


class RolBase(BaseModel):
    """Schema base de Rol"""
    nombre: str
    descripcion: Optional[str] = None


class RolResponse(RolBase):
    """Schema para respuesta de rol"""
    id: int

    class Config:
        orm_mode = True
