"""
Schemas de Especialidad
"""
from pydantic import BaseModel
from typing import Optional


class EspecialidadBase(BaseModel):
    """Schema base de Especialidad"""
    nombre: str
    descripcion: Optional[str] = None


class EspecialidadResponse(EspecialidadBase):
    """
    Schema para respuesta de especialidad
    Incluye todos los campos necesarios para la API
    """
    id: int
    activo: bool

    class Config:
        orm_mode = True
