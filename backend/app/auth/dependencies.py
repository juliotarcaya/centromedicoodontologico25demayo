"""
Dependencias de autenticación para FastAPI
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session, joinedload
from config.database import get_db
from app.models import Usuario, Rol
from app.auth.jwt import decode_access_token

# OAuth2 scheme para obtener el token del header Authorization
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Usuario:
    """
    Obtiene el usuario actual desde el token JWT

    Args:
        token: Token JWT del header Authorization
        db: Sesión de base de datos

    Returns:
        Usuario autenticado

    Raises:
        HTTPException: Si el token es inválido o el usuario no existe
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Decodificar token
    token_data = decode_access_token(token)
    if token_data is None or token_data.usuario_id is None:
        raise credentials_exception

    # Buscar usuario en la base de datos
    usuario = db.query(Usuario)\
        .filter(Usuario.id == token_data.usuario_id)\
        .first()

    if usuario is None:
        raise credentials_exception

    # Verificar que el usuario esté activo
    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario inactivo"
        )

    # Cargar roles AHORA mientras la sesión está activa
    # Esto fuerza la carga de la relación
    _ = len(usuario.roles)
    for rol in usuario.roles:
        _ = rol.nombre
        _ = len(rol.permisos)
        for permiso in rol.permisos:
            _ = permiso.clave

    # No necesitamos db.expunge() porque expire_on_commit=False
    # está configurado en database.py

    return usuario


def get_current_active_user(
    current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    """
    Verifica que el usuario actual esté activo

    Args:
        current_user: Usuario obtenido del token

    Returns:
        Usuario activo

    Raises:
        HTTPException: Si el usuario no está activo
    """
    if not current_user.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario inactivo"
        )
    return current_user


def require_roles(*roles: str):
    """
    Decorator para requerir roles específicos

    Usage:
        @app.get("/admin")
        async def admin_route(user: Usuario = Depends(require_roles("ADMIN"))):
            ...

    Args:
        *roles: Nombres de roles requeridos

    Returns:
        Función de dependencia
    """
    def role_checker(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        user_roles = [rol.nombre for rol in current_user.roles]

        if not any(role in user_roles for role in roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Se requiere uno de los siguientes roles: {', '.join(roles)}"
            )

        return current_user

    return role_checker


def require_permissions(*permissions: str):
    """
    Decorator para requerir permisos específicos

    Usage:
        @app.get("/pacientes")
        async def get_pacientes(user: Usuario = Depends(require_permissions("pacientes.ver"))):
            ...

    Args:
        *permissions: Claves de permisos requeridos

    Returns:
        Función de dependencia
    """
    def permission_checker(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        user_permissions = []
        for rol in current_user.roles:
            user_permissions.extend([p.clave for p in rol.permisos])

        if not any(perm in user_permissions for perm in permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Se requiere uno de los siguientes permisos: {', '.join(permissions)}"
            )

        return current_user

    return permission_checker
