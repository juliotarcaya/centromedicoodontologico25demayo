"""
Modelo base con campos comunes
"""
from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.ext.declarative import declared_attr
from config.database import Base
from app.utils import utcnow


class TimestampMixin:
    """Mixin para agregar campos de timestamps automáticos"""

    @declared_attr
    def creado_en(cls):
        return Column(DateTime, default=utcnow, nullable=False)

    @declared_attr
    def actualizado_en(cls):
        return Column(
            DateTime, default=utcnow, onupdate=utcnow, nullable=True
        )


class BaseModel(Base, TimestampMixin):
    """
    Modelo base abstracto con ID y timestamps
    Todos los modelos heredan de esta clase
    """

    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    def to_dict(self):
        """Convierte el modelo a diccionario"""
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
