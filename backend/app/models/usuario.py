"""
Modelo de Usuario
"""
from sqlalchemy import Column, String, Boolean, DateTime, Integer
from sqlalchemy.orm import relationship
from config.database import Base
from app.utils import utcnow


class Usuario(Base):
    """Modelo de Usuario del sistema"""

    __tablename__ = "usuarios"

    # Campos básicos
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    hash_password = Column(String(255), nullable=False)

    # Control de acceso
    activo = Column(Boolean, default=True, nullable=False)
    creado_en = Column(DateTime, default=utcnow, nullable=False)

    # Seguridad
    intentos_login = Column(Integer, default=0, nullable=False)
    bloqueado_hasta = Column(DateTime, nullable=True)
    debe_cambiar_password = Column(Boolean, default=False, nullable=False)
    password_cambiado_en = Column(DateTime, nullable=True)

    # Auditoría
    ultimo_login = Column(DateTime, nullable=True)
    ultimo_ip = Column(String(45), nullable=True)

    # Relaciones
    profesional = relationship(
        "Profesional", back_populates="usuario", uselist=False, cascade="all, delete-orphan"
    )
    sesiones = relationship(
        "Sesion", back_populates="usuario", cascade="all, delete-orphan"
    )
    roles = relationship(
        "Rol", secondary="usuario_rol", back_populates="usuarios"
    )
    # Las siguientes relaciones estan comentadas hasta que se implementen los modelos
    # tokens_recuperacion = relationship(
    #     "RecuperacionPassword", back_populates="usuario", cascade="all, delete-orphan"
    # )
    # tokens_google = relationship(
    #     "GoogleToken", back_populates="usuario", cascade="all, delete-orphan"
    # )
    # notificaciones = relationship(
    #     "Notificacion", back_populates="usuario", cascade="all, delete-orphan"
    # )
    # turnos_creados = relationship(
    #     "Turno", foreign_keys="Turno.creado_por", back_populates="creador"
    # )

    @property
    def nombre_completo(self) -> str:
        """Retorna el nombre completo del usuario"""
        return f"{self.nombre} {self.apellido}"

    @property
    def es_profesional(self) -> bool:
        """Verifica si el usuario es un profesional"""
        return self.profesional is not None

    @property
    def esta_bloqueado(self) -> bool:
        """Verifica si el usuario está bloqueado"""
        if self.bloqueado_hasta:
            return utcnow() < self.bloqueado_hasta
        return False

    @property
    def roles_nombres(self) -> list:
        """Retorna lista de nombres de roles como strings"""
        return [rol.nombre for rol in self.roles]

    def __repr__(self):
        return f"<Usuario {self.email}>"
