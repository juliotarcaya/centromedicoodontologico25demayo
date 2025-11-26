"""
Schemas de autenticación
"""
from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List, Any
from datetime import datetime


class Token(BaseModel):
    """Schema para respuesta de token JWT"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    """Schema para datos del token decodificado"""
    usuario_id: Optional[int] = None
    email: Optional[str] = None


class LoginRequest(BaseModel):
    """Schema para solicitud de login"""
    email: EmailStr
    password: str

    class Config:
        json_schema_extra = {
            "example": {
                "email": "doctor@clinica.com",
                "password": "password123"
            }
        }


class UsuarioBase(BaseModel):
    """Schema base de Usuario"""
    email: EmailStr
    nombre: str
    apellido: str


class UsuarioCreate(UsuarioBase):
    """Schema para crear usuario"""
    password: str
    rol_ids: Optional[List[int]] = []

    @validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Valida que la contraseña sea segura"""
        if len(v) < 6:
            raise ValueError('La contraseña debe tener al menos 6 caracteres')
        if not any(c.isdigit() for c in v):
            raise ValueError('La contraseña debe contener al menos un número')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "email": "nuevo@clinica.com",
                "nombre": "Juan",
                "apellido": "Pérez",
                "password": "Password123",
                "rol_ids": [2]
            }
        }


class UsuarioUpdate(BaseModel):
    """Schema para actualizar usuario"""
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    activo: Optional[bool] = None
    rol_ids: Optional[List[int]] = None


class UsuarioResponse(UsuarioBase):
    """Schema para respuesta de usuario"""
    id: int
    activo: bool
    ultimo_login: Optional[datetime] = None
    creado_en: datetime
    roles: List[str] = []

    @validator('roles', pre=True, always=True)
    @classmethod
    def convert_roles(cls, v: Any) -> List[str]:
        """Convierte objetos Rol a lista de nombres"""
        if isinstance(v, list):
            # Si ya es una lista de strings, retornarla
            if all(isinstance(item, str) for item in v):
                return v
            # Si es una lista de objetos Rol, convertir a nombres
            return [rol.nombre if hasattr(rol, 'nombre') else str(rol) for rol in v]
        return []

    class Config:
        orm_mode = True


class UsuarioDetailResponse(UsuarioResponse):
    """Schema detallado para respuesta de usuario"""
    debe_cambiar_password: bool
    intentos_login: int
    bloqueado_hasta: Optional[datetime] = None

    class Config:
        orm_mode = True
