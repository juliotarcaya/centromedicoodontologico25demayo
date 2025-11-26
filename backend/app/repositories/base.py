from typing import TypeVar, Generic, Type, List, Optional
from sqlalchemy.orm import Session
from app.models.base import Base

T = TypeVar("T", bound=Base)

class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T], db: Session):
        self.model = model
        self.db = db

    def get_by_id(self, id: int) -> Optional[T]:
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def create(self, obj_data: dict) -> T:
        obj = self.model(**obj_data)
        self.db.add(obj)
        self.db.flush()
        return obj

    def update(self, id: int, obj_data: dict) -> Optional[T]:
        obj = self.get_by_id(id)
        if obj:
            for key, value in obj_data.items():
                setattr(obj, key, value)
            self.db.flush()
        return obj

    def delete(self, id: int) -> bool:
        obj = self.get_by_id(id)
        if obj:
            self.db.delete(obj)
            self.db.flush()
            return True
        return False

    def soft_delete(self, id: int) -> Optional[T]:
        obj = self.get_by_id(id)
        if obj and hasattr(obj, 'activo'):
            obj.activo = False
            self.db.flush()
        return obj

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()
