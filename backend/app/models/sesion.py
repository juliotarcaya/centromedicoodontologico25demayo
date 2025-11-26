"""
Modelo de Sesión
"""
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from config.database import Base
from app.utils import utcnow


class Sesion(Base):
    """Modelo de Sesión de usuario"""

    __tablename__ = "sesiones"

    id = Column(String(36), primary_key=True)  # UUID
    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    iniciado_en = Column(DateTime, default=utcnow, nullable=False)
    expiracion = Column(DateTime, nullable=False)
    ip = Column(String(45), nullable=True)
    ua = Column(Text, nullable=True)  # User Agent

    # Relaciones
    usuario = relationship("Usuario", back_populates="sesiones")

    @property
    def esta_expirada(self) -> bool:
        """Verifica si la sesión está expirada"""
        return utcnow() > self.expiracion

    def __repr__(self):
        return f"<Sesion {self.id} - usuario_id={self.usuario_id}>"
