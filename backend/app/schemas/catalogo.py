"""
Schemas para Catálogos (Piezas, Diagnósticos, Procedimientos)
"""
from typing import Optional
from pydantic import BaseModel


# ============ PIEZAS DENTALES ============

class PiezaCatalogoCreate(BaseModel):
    """Schema para crear pieza en catálogo"""
    codigo: str
    descripcion: Optional[str] = None


class PiezaCatalogoResponse(BaseModel):
    """Schema de respuesta para pieza dental"""
    codigo: str
    descripcion: Optional[str] = None

    class Config:
        orm_mode = True


# ============ DIAGNÓSTICOS ============

class DiagnosticoCatalogoCreate(BaseModel):
    """Schema para crear diagnóstico en catálogo"""
    codigo: str
    nombre: str
    descripcion: Optional[str] = None


class DiagnosticoCatalogoResponse(BaseModel):
    """Schema de respuesta para diagnóstico"""
    codigo: str
    nombre: str
    descripcion: Optional[str] = None

    class Config:
        orm_mode = True


# ============ PROCEDIMIENTOS ============

class ProcedimientoCatalogoCreate(BaseModel):
    """Schema para crear procedimiento en catálogo"""
    codigo: str
    nombre: str
    descripcion: Optional[str] = None
    duracion_min: Optional[int] = None
    precio_base: Optional[float] = None


class ProcedimientoCatalogoUpdate(BaseModel):
    """Schema para actualizar procedimiento"""
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    duracion_min: Optional[int] = None
    precio_base: Optional[float] = None


class ProcedimientoCatalogoResponse(BaseModel):
    """Schema de respuesta para procedimiento"""
    codigo: str
    nombre: str
    descripcion: Optional[str] = None
    duracion_min: Optional[int] = None
    precio_base: Optional[float] = None

    class Config:
        orm_mode = True
