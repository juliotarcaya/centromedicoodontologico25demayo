"""
Modelo de Episodio
"""
from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Text
from sqlalchemy.orm import relationship
from .base import BaseModel
from app.utils import utcnow


class Episodio(BaseModel):
    """Modelo de Episodio de atención"""

    __tablename__ = "episodios"

    historia_id = Column(
        Integer,
        ForeignKey("historias_clinicas.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    consultorio_id = Column(
        Integer,
        ForeignKey("consultorios.id", ondelete="SET NULL"),
        nullable=True
    )
    profesional_id = Column(
        Integer,
        ForeignKey("profesionales.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    fecha = Column(DateTime, default=utcnow, nullable=False, index=True)
    actualizado_en = Column(DateTime, default=utcnow, onupdate=utcnow)
    actualizado_por = Column(Integer, nullable=True)
    motivo = Column(Text, nullable=True)
    estado = Column(String(30), default="activo", nullable=False)  # CORREGIDO: Cambiar de "abierto" a "activo"

    # Relaciones
    historia = relationship("HistoriaClinica", back_populates="episodios")
    consultorio = relationship("Consultorio", back_populates="episodios")
    profesional = relationship("Profesional", back_populates="episodios", foreign_keys=[profesional_id])

    # Relaciones del módulo de historias clínicas
    evaluacion = relationship(
        "Evaluacion",
        back_populates="episodio",
        uselist=False,
        cascade="all, delete-orphan"
    )
    anexos = relationship(
        "Anexo",
        back_populates="episodio",
        cascade="all, delete-orphan"
    )
    diagnosticos = relationship(
        "EpisodioDiagnostico",
        back_populates="episodio",
        cascade="all, delete-orphan"
    )
    procedimientos = relationship(
        "EpisodioProcedimiento",
        back_populates="episodio",
        cascade="all, delete-orphan"
    )

    # Las siguientes relaciones estan comentadas hasta que se implementen los modelos
    # consentimientos = relationship(
    #     "Consentimiento",
    #     back_populates="episodio",
    #     cascade="all, delete-orphan"
    # )
    # facturas = relationship("Factura", back_populates="episodio")
    # turnos = relationship("Turno", back_populates="episodio")

    @property
    def esta_cerrado(self) -> bool:
        """Verifica si el episodio está cerrado (completado o cancelado)"""
        return self.estado in ("completado", "cancelado")

    def __repr__(self):
        return f"<Episodio {self.id} - {self.fecha} - {self.estado}>"
