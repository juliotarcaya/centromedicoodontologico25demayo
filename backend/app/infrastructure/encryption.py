"""
Módulo de cifrado para datos PII (Personally Identifiable Information).
Utiliza Fernet (AES-128-CBC) para cifrado simétrico.
"""
from cryptography.fernet import Fernet
import base64
import os
from typing import Optional


class PIIEncryption:
    """Clase para cifrar/descifrar datos PII sensibles."""

    def __init__(self):
        key = os.getenv("ENCRYPTION_KEY")
        if not key:
            # En desarrollo, generar una clave temporal
            key = Fernet.generate_key().decode()
            print("WARNING: Usando clave de cifrado temporal. Configure ENCRYPTION_KEY en producción.")

        # Asegurar que la clave tenga el formato correcto para Fernet
        if len(key) != 44:  # Fernet keys son 32 bytes base64 = 44 chars
            # Si no es válida, crear una desde la clave proporcionada
            key = base64.urlsafe_b64encode(key.encode()[:32].ljust(32, b'0')).decode()

        self.fernet = Fernet(key.encode() if isinstance(key, str) else key)

    def encrypt(self, data: Optional[str]) -> Optional[str]:
        """Cifra una cadena de texto."""
        if not data:
            return data
        return self.fernet.encrypt(data.encode()).decode()

    def decrypt(self, encrypted_data: Optional[str]) -> Optional[str]:
        """Descifra una cadena de texto cifrada."""
        if not encrypted_data:
            return encrypted_data
        try:
            return self.fernet.decrypt(encrypted_data.encode()).decode()
        except Exception:
            # Si falla el descifrado, devolver el dato original (para migración)
            return encrypted_data


# Singleton
_encryption: Optional[PIIEncryption] = None


def get_encryption() -> PIIEncryption:
    """Obtiene la instancia singleton del cifrador."""
    global _encryption
    if _encryption is None:
        _encryption = PIIEncryption()
    return _encryption


def encrypt_pii(data: Optional[str]) -> Optional[str]:
    """Función de conveniencia para cifrar datos PII."""
    return get_encryption().encrypt(data)


def decrypt_pii(data: Optional[str]) -> Optional[str]:
    """Función de conveniencia para descifrar datos PII."""
    return get_encryption().decrypt(data)


def generate_encryption_key() -> str:
    """Genera una nueva clave de cifrado válida para Fernet."""
    return Fernet.generate_key().decode()
