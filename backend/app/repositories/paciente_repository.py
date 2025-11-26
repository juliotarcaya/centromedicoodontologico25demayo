from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from app.repositories.base import BaseRepository
from app.models.paciente import Paciente
from app.models.historia_clinica import HistoriaClinica


class PacienteRepository(BaseRepository[Paciente]):
    def __init__(self, db: Session):
        super().__init__(Paciente, db)

    def get_by_documento(self, tipo: str, numero: str) -> Optional[Paciente]:
        return self.db.query(Paciente).filter(
            Paciente.tipo_documento == tipo,
            Paciente.numero_documento == numero,
            Paciente.activo == True
        ).first()

    def get_with_historia(self, id: int) -> Optional[Paciente]:
        return self.db.query(Paciente).options(
            joinedload(Paciente.historia_clinica).joinedload(HistoriaClinica.episodios)
        ).filter(Paciente.id == id, Paciente.activo == True).first()

    def search(self, query: str, skip: int = 0, limit: int = 20) -> List[Paciente]:
        return self.db.query(Paciente).filter(
            Paciente.activo == True,
            (Paciente.nombres.ilike(f"%{query}%") |
             Paciente.apellidos.ilike(f"%{query}%") |
             Paciente.numero_documento.ilike(f"%{query}%"))
        ).offset(skip).limit(limit).all()

    def get_activos(self, skip: int = 0, limit: int = 100) -> List[Paciente]:
        return self.db.query(Paciente).filter(
            Paciente.activo == True
        ).offset(skip).limit(limit).all()

    def count_activos(self) -> int:
        return self.db.query(Paciente).filter(Paciente.activo == True).count()
