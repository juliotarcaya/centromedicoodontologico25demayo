"""
Modelo de Evaluación Clínica
"""
from sqlalchemy import Column, Integer, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel


class Evaluacion(BaseModel):
    """Modelo de Evaluación Clínica en un episodio"""

    __tablename__ = "evaluaciones"

    episodio_id = Column(
        Integer,
        ForeignKey("episodios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Anamnesis en formato JSON
    # {
    #   "motivo_consulta": str,
    #   "antecedentes_medicos": [],
    #   "alergias": [],
    #   "medicacion_actual": [],
    #   "habitos": {...}
    # }
    anamnesis = Column(JSON, nullable=True)

    # Examen clínico en formato JSON
    # {
    #   "extraoral": {...},
    #   "intraoral": {...},
    #   "tejidos_blandos": {...},
    #   "oclusion": {...}
    # }
    examen_clinico = Column(JSON, nullable=True)

    # Signos vitales en formato JSON
    # {
    #   "presion_arterial": str,
    #   "frecuencia_cardiaca": int,
    #   "temperatura": float
    # }
    signos_vitales = Column(JSON, nullable=True)

    notas = Column(Text, nullable=True)

    # Relaciones
    episodio = relationship("Episodio", back_populates="evaluacion")
    odontograma = relationship(
        "Odontograma",
        back_populates="evaluacion",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Evaluacion episodio_id={self.episodio_id}>"
