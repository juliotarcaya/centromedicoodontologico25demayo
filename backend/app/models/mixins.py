"""
Mixins para modelos SQLAlchemy.
"""
from sqlalchemy import event
from app.infrastructure.encryption import encrypt_pii, decrypt_pii


class PIIFieldsMixin:
    """
    Mixin para modelos con campos PII que necesitan cifrado automático.

    Uso:
        class Patient(Base, PIIFieldsMixin):
            _pii_fields = ['nombre', 'documento', 'telefono', 'email']
            # ... resto del modelo

        # Registrar listeners después de definir el modelo
        Patient.register_pii_listeners()
    """

    # Lista de campos a cifrar - sobrescribir en cada modelo
    _pii_fields: list[str] = []

    @classmethod
    def _encrypt_pii_fields(cls, mapper, connection, target):
        """Cifra los campos PII antes de insertar/actualizar."""
        for field in cls._pii_fields:
            value = getattr(target, field, None)
            if value and not str(value).startswith('gAAAAA'):  # Ya cifrado
                setattr(target, field, encrypt_pii(value))

    @classmethod
    def _decrypt_pii_fields(cls, target, context):
        """Descifra los campos PII al cargar desde la BD."""
        for field in cls._pii_fields:
            value = getattr(target, field, None)
            if value and str(value).startswith('gAAAAA'):  # Cifrado con Fernet
                setattr(target, field, decrypt_pii(value))

    @classmethod
    def register_pii_listeners(cls):
        """Registra los listeners de SQLAlchemy para cifrado automático."""
        event.listen(cls, 'before_insert', cls._encrypt_pii_fields)
        event.listen(cls, 'before_update', cls._encrypt_pii_fields)
        event.listen(cls, 'load', cls._decrypt_pii_fields)
