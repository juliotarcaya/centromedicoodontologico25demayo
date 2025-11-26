"""
Utilidades para JSON Web Tokens (JWT)
"""
from datetime import timedelta
from typing import Optional
from jose import JWTError, jwt
from config.settings import settings
from app.schemas import TokenData
from app.utils import utcnow


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Crea un token de acceso JWT

    Args:
        data: Datos a encodificar en el token
        expires_delta: Tiempo de expiración personalizado

    Returns:
        Token JWT como string
    """
    to_encode = data.copy()

    if expires_delta:
        expire = utcnow() + expires_delta
    else:
        expire = utcnow() + timedelta(minutes=settings.access_token_expire_minutes)

    # Agregar tipo de token si no está definido
    if "type" not in to_encode:
        to_encode["type"] = "access"

    to_encode.update({"exp": expire, "iat": utcnow()})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm
    )

    return encoded_jwt


def decode_access_token(token: str) -> Optional[TokenData]:
    """
    Decodifica y verifica un token JWT

    Args:
        token: Token JWT a decodificar

    Returns:
        TokenData con los datos del token o None si es inválido
    """
    import logging
    logger = logging.getLogger(__name__)

    try:
        logger.debug("[JWT] Decodificando token")

        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )

        logger.debug("[JWT] Token decodificado correctamente")

        # Validar que sea un token de tipo access
        token_type = payload.get("type", "access")
        if token_type != "access":
            logger.warning("[JWT] Token rechazado: tipo invalido")
            return None

        # Convertir sub de string a int (JWT requiere que sub sea string)
        sub = payload.get("sub")
        usuario_id: int = int(sub) if sub else None
        email: str = payload.get("email")

        if usuario_id is None:
            logger.debug("[JWT] usuario_id es None")
            return None

        token_data = TokenData(usuario_id=usuario_id, email=email)
        return token_data

    except JWTError as e:
        logger.debug(f"[JWT] Error al decodificar token: {e}")
        return None
    except Exception as e:
        logger.debug(f"[JWT] Error inesperado: {e}")
        return None


def create_refresh_token(usuario_id: int) -> str:
    """
    Crea un refresh token con mayor duración

    Args:
        usuario_id: ID del usuario

    Returns:
        Refresh token JWT
    """
    expires = timedelta(days=settings.refresh_token_expire_days)
    return create_access_token(
        data={"sub": usuario_id, "type": "refresh"},
        expires_delta=expires
    )
