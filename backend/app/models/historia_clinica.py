"""
Modelo de Historia Clínica
"""
from sqlalchemy import Column, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
from .base import BaseModel


class HistoriaClinica(BaseModel):
    """Modelo de Historia Clínica"""

    __tablename__ = "historias_clinicas"

    paciente_id = Column(
        Integer,
        ForeignKey("pacientes.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )
    notas = Column(Text, nullable=True)

    # Relaciones
    paciente = relationship("Paciente", back_populates="historia_clinica")
    episodios = relationship(
        "Episodio",
        back_populates="historia",
        cascade="all, delete-orphan",
        order_by="desc(Episodio.fecha)"
    )

    def __repr__(self):
        return f"<HistoriaClinica paciente_id={self.paciente_id}>"
