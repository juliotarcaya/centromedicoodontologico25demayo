"""
Modelo de Paciente
"""
from sqlalchemy import Column, String, Date, Boolean, Text
from sqlalchemy.orm import relationship
from .base import BaseModel


class Paciente(BaseModel):
    """Modelo de Paciente"""

    __tablename__ = "pacientes"

    # Identificación
    tipo_documento = Column(String(20), default="DNI")
    documento = Column(String(30), unique=True, nullable=True, index=True)
    cuit_cuil = Column(String(13), nullable=True, index=True)

    # Datos personales
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False, index=True)
    fecha_nacimiento = Column(Date, nullable=True)
    sexo = Column(String(20), nullable=True)
    grupo_sanguineo = Column(String(5), nullable=True)
    estado_civil = Column(String(20), nullable=True)
    ocupacion = Column(String(100), nullable=True)

    # Contacto
    email = Column(String(120), nullable=True)
    telefono = Column(String(30), nullable=True)
    whatsapp = Column(String(30), nullable=True)

    # Dirección
    direccion = Column(Text, nullable=True)
    ciudad = Column(String(100), nullable=True)
    provincia = Column(String(100), nullable=True)
    codigo_postal = Column(String(10), nullable=True)

    # Estado
    activo = Column(Boolean, default=True, nullable=False)

    # Relaciones
    historia_clinica = relationship(
        "HistoriaClinica",
        back_populates="paciente",
        uselist=False,
        cascade="all, delete-orphan"
    )
    # Las siguientes relaciones estan comentadas hasta que se implementen los modelos
    # obras_sociales = relationship(
    #     "PacienteObraSocial",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # autorizaciones = relationship(
    #     "Autorizacion",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # contactos_emergencia = relationship(
    #     "ContactoEmergencia",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # alergias = relationship(
    #     "Alergia",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # antecedentes = relationship(
    #     "AntecedenteMedico",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # medicaciones = relationship(
    #     "MedicacionActual",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # turnos = relationship(
    #     "Turno",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # facturas = relationship(
    #     "Factura",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # notificaciones = relationship(
    #     "Notificacion",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )
    # contactos = relationship(
    #     "PacienteContacto",
    #     back_populates="paciente",
    #     cascade="all, delete-orphan"
    # )

    @property
    def nombre_completo(self) -> str:
        """Retorna el nombre completo del paciente"""
        return f"{self.nombre} {self.apellido}"

    @property
    def edad(self) -> int:
        """Calcula la edad del paciente"""
        if self.fecha_nacimiento:
            from datetime import date
            today = date.today()
            return today.year - self.fecha_nacimiento.year - (
                (today.month, today.day) <
                (self.fecha_nacimiento.month, self.fecha_nacimiento.day)
            )
        return None

    def __repr__(self):
        return f"<Paciente {self.nombre_completo} - {self.documento}>"
