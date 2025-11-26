"""
Modelo de Especialidad
"""
from sqlalchemy import Column, String, Boolean
from .base import BaseModel


class Especialidad(BaseModel):
    """
    Modelo de Especialidad
    Representa las especialidades médicas/odontológicas disponibles en el sistema
    """

    __tablename__ = "especialidad"

    nombre = Column(String(100), nullable=False, unique=True)
    descripcion = Column(String(255), nullable=True)
    activo = Column(Boolean, default=True, nullable=False)

    # Nota: La relación con Profesional se agregará cuando se implemente
    # la relación muchos a muchos entre profesionales y especialidades
    # profesionales = relationship("Profesional", secondary="profesional_especialidad", back_populates="especialidades")

    def __repr__(self):
        return f"<Especialidad {self.nombre}>"
