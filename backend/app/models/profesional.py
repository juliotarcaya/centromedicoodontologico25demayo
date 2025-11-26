"""
Modelo de Profesional
"""
from sqlalchemy import Column, String, Integer, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel


class Profesional(BaseModel):
    """Modelo de Profesional odontólogo"""

    __tablename__ = "profesionales"

    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), unique=True, nullable=True)
    matricula = Column(String(50), unique=True, nullable=False)
    especialidad = Column(String(80), nullable=True)
    horario = Column(JSON, nullable=True)  # Horarios en formato JSON
    habilitado = Column(Boolean, default=True)

    # Relaciones
    usuario = relationship("Usuario", back_populates="profesional")
    episodios = relationship(
        "Episodio",
        back_populates="profesional",
        foreign_keys="Episodio.profesional_id"
    )
    # Las siguientes relaciones estan comentadas hasta que se implementen los modelos
    # turnos = relationship(
    #     "Turno",
    #     back_populates="profesional",
    #     foreign_keys="Turno.profesional_id"
    # )
    # disponibilidad = relationship(
    #     "DisponibilidadProfesional",
    #     back_populates="profesional",
    #     cascade="all, delete-orphan"
    # )

    @property
    def nombre_completo(self) -> str:
        """Retorna el nombre completo del profesional"""
        if self.usuario:
            return self.usuario.nombre_completo
        return f"Profesional {self.matricula}"

    def __repr__(self):
        return f"<Profesional {self.matricula} - {self.especialidad}>"
