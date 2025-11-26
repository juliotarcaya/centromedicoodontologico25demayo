"""
Modelos de Catálogos (Piezas, Diagnósticos, Procedimientos)
"""
from sqlalchemy import Column, String, Text, Integer, Numeric
from config.database import Base

# Estos catálogos no heredan de BaseModel porque no necesitan id, creado_en, actualizado_en


class PiezaCatalogo(Base):
    """Catálogo de piezas dentales"""

    __tablename__ = "piezas_catalogo"

    codigo = Column(String(10), primary_key=True)
    descripcion = Column(String(100), nullable=True)

    def __repr__(self):
        return f"<PiezaCatalogo {self.codigo}>"


class DiagnosticoCatalogo(Base):
    """Catálogo de diagnósticos odontológicos"""

    __tablename__ = "diagnosticos_catalogo"

    codigo = Column(String(20), primary_key=True)
    nombre = Column(String(120), nullable=False)
    descripcion = Column(Text, nullable=True)

    def __repr__(self):
        return f"<DiagnosticoCatalogo {self.codigo} - {self.nombre}>"


class ProcedimientoCatalogo(Base):
    """Catálogo de procedimientos odontológicos"""

    __tablename__ = "procedimientos_catalogo"

    codigo = Column(String(20), primary_key=True)
    nombre = Column(String(120), nullable=False)
    descripcion = Column(Text, nullable=True)
    duracion_min = Column(Integer, nullable=True)
    precio_base = Column(Numeric(12, 2), nullable=True)

    def __repr__(self):
        return f"<ProcedimientoCatalogo {self.codigo} - {self.nombre}>"
