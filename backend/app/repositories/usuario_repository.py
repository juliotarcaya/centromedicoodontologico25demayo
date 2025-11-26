from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from app.repositories.base import BaseRepository
from app.models.usuario import Usuario


class UsuarioRepository(BaseRepository[Usuario]):
    def __init__(self, db: Session):
        super().__init__(Usuario, db)

    def get_by_email(self, email: str) -> Optional[Usuario]:
        return self.db.query(Usuario).options(
            joinedload(Usuario.roles)
        ).filter(Usuario.email == email).first()

    def get_with_roles(self, id: int) -> Optional[Usuario]:
        return self.db.query(Usuario).options(
            joinedload(Usuario.roles)
        ).filter(Usuario.id == id).first()

    def get_activos(self, skip: int = 0, limit: int = 100) -> List[Usuario]:
        return self.db.query(Usuario).filter(
            Usuario.activo == True
        ).offset(skip).limit(limit).all()
