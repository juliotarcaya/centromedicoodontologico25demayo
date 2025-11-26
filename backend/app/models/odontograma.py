"""
Modelo de Odontograma
"""
from sqlalchemy import Column, Integer, ForeignKey, String, Text
from sqlalchemy.orm import relationship
from .base import BaseModel


class Odontograma(BaseModel):
    """Modelo de Odontograma - diagrama del estado dental"""

    __tablename__ = "odontogramas"

    evaluacion_id = Column(
        Integer,
        ForeignKey("evaluaciones.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    # Esquema utilizado: 'FDI', 'Universal', 'Palmer'
    esquema = Column(String(20), nullable=False, default="FDI")

    notas = Column(Text, nullable=True)

    # Relaciones
    evaluacion = relationship("Evaluacion", back_populates="odontograma")
    piezas = relationship(
        "OdontogramaPieza",
        back_populates="odontograma",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Odontograma evaluacion_id={self.evaluacion_id} esquema={self.esquema}>"


class OdontogramaPieza(BaseModel):
    """Modelo de Pieza Dental en el Odontograma"""

    __tablename__ = "odontograma_pieza"

    odontograma_id = Column(
        Integer,
        ForeignKey("odontogramas.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Código de pieza según esquema (ej: '11', '21', '31' en FDI)
    pieza_codigo = Column(
        String(10),
        ForeignKey("piezas_catalogo.codigo", ondelete="RESTRICT"),
        nullable=False
    )

    # Estado: 'sano', 'cariado', 'obturado', 'corona', 'ausente', 'implante', etc.
    estado = Column(String(40), nullable=False)

    # Caras afectadas en formato JSON
    # {
    #   "oclusal": "caries" | "obturacion" | null,
    #   "vestibular": ...,
    #   "lingual": ...,
    #   "mesial": ...,
    #   "distal": ...
    # }
    caras = Column(Text, nullable=True)  # JSON como texto

    observaciones = Column(Text, nullable=True)

    # Relaciones
    odontograma = relationship("Odontograma", back_populates="piezas")

    def __repr__(self):
        return f"<OdontogramaPieza {self.pieza_codigo} - {self.estado}>"
