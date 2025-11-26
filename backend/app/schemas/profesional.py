"""
Schemas de Profesional
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class ProfesionalBase(BaseModel):
    """Schema base de Profesional"""
    matricula: str
    especialidad: Optional[str] = None
    horario: Optional[Dict[str, Any]] = None
    habilitado: Optional[bool] = True


class ProfesionalCreate(ProfesionalBase):
    """Schema para crear profesional"""
    usuario_id: Optional[int] = None

    class Config:
        schema_extra = {
            "example": {
                "usuario_id": 1,
                "matricula": "MP-12345",
                "especialidad": "Odontologia General",
                "horario": {
                    "lunes": {"inicio": "09:00", "fin": "17:00"},
                    "martes": {"inicio": "09:00", "fin": "17:00"}
                },
                "habilitado": True
            }
        }


class ProfesionalUpdate(BaseModel):
    """Schema para actualizar profesional"""
    usuario_id: Optional[int] = None
    matricula: Optional[str] = None
    especialidad: Optional[str] = None
    horario: Optional[Dict[str, Any]] = None
    habilitado: Optional[bool] = None


class ProfesionalResponse(ProfesionalBase):
    """Schema para respuesta de profesional"""
    id: int
    usuario_id: Optional[int] = None
    creado_en: datetime
    nombre_completo: Optional[str] = None

    class Config:
        orm_mode = True


class ProfesionalListResponse(BaseModel):
    """Schema para lista de profesionales"""
    id: int
    matricula: str
    especialidad: Optional[str]
    habilitado: Optional[bool] = True
    nombre_completo: Optional[str] = None

    class Config:
        orm_mode = True
