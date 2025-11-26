from sqlalchemy.orm import Session
from typing import Optional, List
from app.repositories.usuario_repository import UsuarioRepository
from app.models.usuario import Usuario
from app.infrastructure.audit import log_action
from app.auth.password import hash_password, verify_password
from fastapi import Request, HTTPException, status


class UsuarioService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = UsuarioRepository(db)

    def crear_usuario(
        self,
        datos: dict,
        usuario_id: int,
        request: Request = None
    ) -> Usuario:
        # Verificar duplicado por email
        existente = self.repository.get_by_email(datos.get("email"))
        if existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe un usuario con ese email"
            )

        # Verificar duplicado por username
        if datos.get("username"):
            existente_username = self.repository.get_by_username(datos.get("username"))
            if existente_username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un usuario con ese nombre de usuario"
                )

        # Hashear password
        if "password" in datos:
            datos["hash_password"] = hash_password(datos.pop("password"))

        # Crear usuario
        usuario = self.repository.create(datos)

        # Auditoría (sin incluir password)
        datos_auditoria = {k: v for k, v in datos.items() if k != "hash_password"}
        log_action(
            db=self.db,
            usuario_id=usuario_id,
            accion="CREATE",
            entidad="usuario",
            entidad_id=usuario.id,
            datos_nuevos=datos_auditoria,
            request=request
        )

        self.repository.commit()
        return usuario

    def obtener_usuario(self, id: int) -> Optional[Usuario]:
        usuario = self.repository.get_by_id(id)
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        return usuario

    def obtener_por_email(self, email: str) -> Optional[Usuario]:
        return self.repository.get_by_email(email)

    def obtener_por_username(self, username: str) -> Optional[Usuario]:
        return self.repository.get_by_username(username)

    def actualizar_usuario(
        self,
        id: int,
        datos: dict,
        usuario_id: int,
        request: Request = None
    ) -> Usuario:
        usuario = self.repository.get_by_id(id)
        if not usuario or not usuario.activo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )

        # Verificar email único si se está actualizando
        if datos.get("email") and datos["email"] != usuario.email:
            existente = self.repository.get_by_email(datos["email"])
            if existente:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ya existe un usuario con ese email"
                )

        datos_anteriores = {
            "nombre": usuario.nombre,
            "apellido": usuario.apellido,
            "email": usuario.email,
            "rol": usuario.rol
        }

        # Hashear password si se está actualizando
        if "password" in datos:
            datos["hash_password"] = hash_password(datos.pop("password"))

        usuario = self.repository.update(id, datos)

        # Auditoría (sin incluir password)
        datos_auditoria = {k: v for k, v in datos.items() if k != "hash_password"}
        log_action(
            db=self.db,
            usuario_id=usuario_id,
            accion="UPDATE",
            entidad="usuario",
            entidad_id=id,
            datos_anteriores=datos_anteriores,
            datos_nuevos=datos_auditoria,
            request=request
        )

        self.repository.commit()
        return usuario

    def eliminar_usuario(
        self,
        id: int,
        usuario_id: int,
        request: Request = None
    ) -> bool:
        usuario = self.repository.get_by_id(id)
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )

        # No permitir auto-eliminación
        if id == usuario_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No puede eliminar su propio usuario"
            )

        self.repository.soft_delete(id)

        log_action(
            db=self.db,
            usuario_id=usuario_id,
            accion="DELETE",
            entidad="usuario",
            entidad_id=id,
            request=request
        )

        self.repository.commit()
        return True

    def autenticar(self, email: str, password: str) -> Optional[Usuario]:
        usuario = self.repository.get_by_email(email)
        if not usuario or not usuario.activo:
            return None
        if not verify_password(password, usuario.hash_password):
            return None
        return usuario

    def cambiar_password(
        self,
        id: int,
        password_actual: str,
        password_nuevo: str,
        request: Request = None
    ) -> bool:
        usuario = self.repository.get_by_id(id)
        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )

        if not verify_password(password_actual, usuario.hash_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Contraseña actual incorrecta"
            )

        self.repository.update(id, {"hash_password": hash_password(password_nuevo)})

        log_action(
            db=self.db,
            usuario_id=id,
            accion="UPDATE",
            entidad="usuario",
            entidad_id=id,
            datos_nuevos={"campo": "password"},
            request=request
        )

        self.repository.commit()
        return True

    def listar_usuarios(self, skip: int = 0, limit: int = 100) -> tuple[List[Usuario], int]:
        usuarios = self.repository.get_activos(skip, limit)
        total = self.repository.count_activos()
        return usuarios, total

    def listar_por_rol(self, rol: str, skip: int = 0, limit: int = 100) -> List[Usuario]:
        return self.repository.get_by_rol(rol, skip, limit)
