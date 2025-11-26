"""
Modelo de Anexo (imágenes, radiografías, documentos)
"""
from sqlalchemy import Column, Integer, ForeignKey, String, Text, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel


class Anexo(BaseModel):
    """Modelo de Anexo - imágenes y documentos adjuntos a episodios"""

    __tablename__ = "anexos"

    episodio_id = Column(
        Integer,
        ForeignKey("episodios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Tipo de anexo: 'radiografia', 'fotografia', 'tomografia', 'documento', etc.
    tipo = Column(String(40), nullable=False)

    # URL o path del archivo
    archivo_url = Column(Text, nullable=False)

    # Metadata adicional en formato JSON
    # {
    #   "nombre_original": str,
    #   "tamanio": int,
    #   "mime_type": str,
    #   "dimensiones": {"width": int, "height": int},
    #   "descripcion": str,
    #   "pieza_dental": str (opcional, si aplica a una pieza específica)
    # }
    # Usamos 'meta_data' porque 'metadata' es palabra reservada de SQLAlchemy
    meta_data = Column("metadata", JSON, nullable=True)

    # Relaciones
    episodio = relationship("Episodio", back_populates="anexos")

    def __repr__(self):
        return f"<Anexo {self.tipo} - episodio_id={self.episodio_id}>"
