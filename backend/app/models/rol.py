"""
Modelos de Roles y Permisos
"""
from sqlalchemy import Column, String, Integer, ForeignKey, Table, Text
from sqlalchemy.orm import relationship
from .base import BaseModel
from config.database import Base


# Tabla intermedia para la relación muchos a muchos entre Usuario y Rol
usuario_rol = Table(
    'usuario_rol',
    Base.metadata,
    Column('usuario_id', Integer, ForeignKey('usuarios.id', ondelete="CASCADE"), primary_key=True),
    Column('rol_id', Integer, ForeignKey('roles.id', ondelete="CASCADE"), primary_key=True)
)

# Tabla intermedia para la relación muchos a muchos entre Rol y Permiso
rol_permiso = Table(
    'rol_permiso',
    Base.metadata,
    Column('rol_id', Integer, ForeignKey('roles.id', ondelete="CASCADE"), primary_key=True),
    Column('permiso_id', Integer, ForeignKey('permisos.id', ondelete="CASCADE"), primary_key=True)
)


class Rol(Base):
    """Modelo de Rol"""

    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(50), unique=True, nullable=False)
    descripcion = Column(Text, nullable=True)

    # Relaciones
    usuarios = relationship(
        "Usuario",
        secondary=usuario_rol,
        back_populates="roles"
    )
    permisos = relationship(
        "Permiso",
        secondary=rol_permiso,
        back_populates="roles"
    )

    def tiene_permiso(self, clave_permiso: str) -> bool:
        """Verifica si el rol tiene un permiso específico"""
        return any(p.clave == clave_permiso for p in self.permisos)

    def __repr__(self):
        return f"<Rol {self.nombre}>"


class Permiso(Base):
    """Modelo de Permiso"""

    __tablename__ = "permisos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    clave = Column(String(100), unique=True, nullable=False)
    descripcion = Column(Text, nullable=True)

    # Relaciones
    roles = relationship(
        "Rol",
        secondary=rol_permiso,
        back_populates="permisos"
    )

    def __repr__(self):
        return f"<Permiso {self.clave}>"
