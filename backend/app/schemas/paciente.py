"""
Schemas de Paciente
"""
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import date, datetime


class PacienteBase(BaseModel):
    """Schema base de Paciente"""
    tipo_documento: str = "DNI"
    documento: Optional[str] = None
    cuit_cuil: Optional[str] = None
    nombre: str
    apellido: str
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[str] = None
    grupo_sanguineo: Optional[str] = None
    estado_civil: Optional[str] = None
    ocupacion: Optional[str] = None
    email: Optional[EmailStr] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    provincia: Optional[str] = None
    codigo_postal: Optional[str] = None


class PacienteCreate(PacienteBase):
    """Schema para crear paciente"""

    class Config:
        json_schema_extra = {
            "example": {
                "tipo_documento": "DNI",
                "documento": "12345678",
                "nombre": "Maria",
                "apellido": "Gonzalez",
                "fecha_nacimiento": "1990-05-15",
                "sexo": "Femenino",
                "grupo_sanguineo": "A+",
                "email": "maria.gonzalez@email.com",
                "telefono": "+54 11 1234-5678",
                "direccion": "Av. Corrientes 1234",
                "ciudad": "Buenos Aires",
                "provincia": "CABA",
                "codigo_postal": "1043"
            }
        }


class PacienteUpdate(BaseModel):
    """Schema para actualizar paciente"""
    tipo_documento: Optional[str] = None
    documento: Optional[str] = None
    cuit_cuil: Optional[str] = None
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[str] = None
    grupo_sanguineo: Optional[str] = None
    estado_civil: Optional[str] = None
    ocupacion: Optional[str] = None
    email: Optional[EmailStr] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    provincia: Optional[str] = None
    codigo_postal: Optional[str] = None
    activo: Optional[bool] = None


class PacienteResponse(PacienteBase):
    """Schema para respuesta de paciente"""
    id: int
    activo: bool
    creado_en: datetime
    edad: Optional[int] = None

    @validator('edad', always=True, pre=True)
    def calcular_edad(cls, v, values):
        fecha_nac = values.get('fecha_nacimiento')
        if fecha_nac:
            today = date.today()
            return today.year - fecha_nac.year - (
                (today.month, today.day) < (fecha_nac.month, fecha_nac.day)
            )
        return None

    class Config:
        orm_mode = True


class PacienteListResponse(BaseModel):
    """Schema para lista de pacientes"""
    id: int
    documento: Optional[str]
    nombre: str
    apellido: str
    telefono: Optional[str]
    email: Optional[str]
    activo: bool
    fecha_nacimiento: Optional[date] = None
    edad: Optional[int] = None

    @validator('edad', always=True, pre=True)
    def calcular_edad(cls, v, values):
        fecha_nac = values.get('fecha_nacimiento')
        if fecha_nac:
            today = date.today()
            return today.year - fecha_nac.year - (
                (today.month, today.day) < (fecha_nac.month, fecha_nac.day)
            )
        return None

    class Config:
        orm_mode = True


class EstadisticasPacientes(BaseModel):
    """Schema para estadísticas de pacientes"""
    total: int
    activos: int
    inactivos: int
    nuevos_mes: int  # Nuevos pacientes en el mes actual

