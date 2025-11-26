"""
Rutas de autenticación
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from config.database import get_db
from config.settings import settings
from app.utils import utcnow
from app.models import Usuario
from app.schemas import (
    Token,
    LoginRequest,
    UsuarioCreate,
    UsuarioResponse,
    UsuarioDetailResponse,
)
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)
from app.core.rate_limit import limiter

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Endpoint de login

    Autentica al usuario y retorna un token JWT
    """
    # Buscar usuario por email
    usuario = db.query(Usuario).filter(Usuario.email == form_data.username).first()

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verificar si está bloqueado
    if usuario.esta_bloqueado:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Usuario bloqueado hasta {usuario.bloqueado_hasta}",
        )

    # Verificar contraseña
    if not verify_password(form_data.password, usuario.hash_password):
        # Incrementar intentos fallidos
        usuario.intentos_login += 1

        # Bloquear si excede el límite (5 intentos)
        if usuario.intentos_login >= 5:
            usuario.bloqueado_hasta = utcnow() + timedelta(minutes=15)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Demasiados intentos fallidos. Usuario bloqueado por 15 minutos.",
            )

        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verificar que esté activo
    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario inactivo",
        )

    # Login exitoso - resetear intentos
    usuario.intentos_login = 0
    usuario.ultimo_login = utcnow()
    db.commit()

    # Crear token (sub debe ser string según especificación JWT)
    access_token = create_access_token(
        data={"sub": str(usuario.id), "email": usuario.email}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.access_token_expire_minutes * 60  # en segundos
    }


def require_admin(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    """Verifica que el usuario actual sea administrador"""
    if not any(rol.nombre == "ADMIN" for rol in current_user.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol de administrador"
        )
    return current_user


@router.post("/register", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def register(
    usuario_data: UsuarioCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_admin)
):
    """
    Endpoint de registro de usuarios

    Crea un nuevo usuario en el sistema
    """
    # Verificar si el email ya existe
    existing_user = db.query(Usuario).filter(Usuario.email == usuario_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )

    # Crear nuevo usuario
    nuevo_usuario = Usuario(
        email=usuario_data.email,
        nombre=usuario_data.nombre,
        apellido=usuario_data.apellido,
        hash_password=hash_password(usuario_data.password),
        activo=True,
    )

    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)

    # Preparar respuesta
    response = UsuarioResponse(
        id=nuevo_usuario.id,
        email=nuevo_usuario.email,
        nombre=nuevo_usuario.nombre,
        apellido=nuevo_usuario.apellido,
        activo=nuevo_usuario.activo,
        ultimo_login=nuevo_usuario.ultimo_login,
        creado_en=nuevo_usuario.creado_en,
        roles=[rol.nombre for rol in nuevo_usuario.roles]
    )

    return response


@router.get("/me", response_model=UsuarioDetailResponse)
async def get_current_user_info(
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene la información del usuario actual

    Requiere autenticación
    """
    return UsuarioDetailResponse(
        id=current_user.id,
        email=current_user.email,
        nombre=current_user.nombre,
        apellido=current_user.apellido,
        activo=current_user.activo,
        ultimo_login=current_user.ultimo_login,
        creado_en=current_user.creado_en,
        debe_cambiar_password=current_user.debe_cambiar_password,
        intentos_login=current_user.intentos_login,
        bloqueado_hasta=current_user.bloqueado_hasta,
        roles=[rol.nombre for rol in current_user.roles]
    )


@router.post("/logout")
async def logout(current_user: Usuario = Depends(get_current_user)):
    """
    Endpoint de logout

    En JWT no hay logout real (stateless), pero este endpoint
    puede usarse para registrar el logout en logs/auditoría
    """
    return {
        "message": "Logout exitoso",
        "usuario": current_user.email
    }
