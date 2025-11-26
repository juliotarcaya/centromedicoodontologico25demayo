"""
Modelos de Diagnósticos y Procedimientos asociados a Episodios
"""
from sqlalchemy import Column, Integer, ForeignKey, String, Text, Numeric
from sqlalchemy.orm import relationship
from .base import BaseModel


class EpisodioDiagnostico(BaseModel):
    """Diagnóstico asociado a un episodio"""

    __tablename__ = "episodio_diagnostico"

    episodio_id = Column(
        Integer,
        ForeignKey("episodios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    diagnostico_codigo = Column(
        String(20),
        ForeignKey("diagnosticos_catalogo.codigo", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    pieza_codigo = Column(
        String(10),
        ForeignKey("piezas_catalogo.codigo", ondelete="SET NULL"),
        nullable=True
    )

    # Severidad: 'leve', 'moderada', 'severa'
    severidad = Column(String(20), nullable=True)

    notas = Column(Text, nullable=True)

    # Relaciones
    episodio = relationship("Episodio", back_populates="diagnosticos")
    diagnostico = relationship("DiagnosticoCatalogo")

    def __repr__(self):
        return f"<EpisodioDiagnostico episodio={self.episodio_id} codigo={self.diagnostico_codigo}>"


class EpisodioProcedimiento(BaseModel):
    """Procedimiento realizado o planificado en un episodio"""

    __tablename__ = "episodio_procedimiento"

    episodio_id = Column(
        Integer,
        ForeignKey("episodios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    procedimiento_codigo = Column(
        String(20),
        ForeignKey("procedimientos_catalogo.codigo", ondelete="RESTRICT"),
        nullable=False
    )

    pieza_codigo = Column(
        String(10),
        ForeignKey("piezas_catalogo.codigo", ondelete="SET NULL"),
        nullable=True
    )

    cantidad = Column(Integer, nullable=False, default=1)

    # Estado: 'pendiente', 'en_proceso', 'completado', 'cancelado'
    estado = Column(String(20), nullable=False, default="pendiente", index=True)

    precio = Column(Numeric(12, 2), nullable=True)

    notas = Column(Text, nullable=True)

    # Relaciones
    episodio = relationship("Episodio", back_populates="procedimientos")
    procedimiento = relationship("ProcedimientoCatalogo")

    def __repr__(self):
        return f"<EpisodioProcedimiento episodio={self.episodio_id} codigo={self.procedimiento_codigo} estado={self.estado}>"
