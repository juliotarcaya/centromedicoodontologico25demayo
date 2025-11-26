from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from datetime import datetime
from app.models.base import Base


class AuditLog(Base):
    """
    Modelo para registro de auditoría inmutable.
    Registra todas las acciones realizadas sobre entidades del sistema.
    """
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    accion = Column(String(20), nullable=False)  # CREATE, READ, UPDATE, DELETE
    entidad = Column(String(50), nullable=False)  # paciente, historia_clinica, etc
    entidad_id = Column(Integer, nullable=True)
    datos_anteriores = Column(JSON, nullable=True)
    datos_nuevos = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
