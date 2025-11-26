"""
Modelo de Consultorio
"""
from sqlalchemy import Column, String, Text, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel


class Consultorio(BaseModel):
    """Modelo de Consultorio"""

    __tablename__ = "consultorios"

    nombre = Column(String(100), nullable=False)
    direccion = Column(Text, nullable=True)
    telefono = Column(String(30), nullable=True)
    activo = Column(Boolean, default=True, nullable=False)

    # Relaciones
    episodios = relationship("Episodio", back_populates="consultorio")
    # Las siguientes relaciones estan comentadas hasta que se implementen los modelos
    # turnos = relationship("Turno", back_populates="consultorio")
    # disponibilidad = relationship("DisponibilidadProfesional", back_populates="consultorio")

    def __repr__(self):
        return f"<Consultorio {self.nombre}>"
