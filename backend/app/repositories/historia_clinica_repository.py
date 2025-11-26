"""
Repositorio para Historia Clínica y módulos relacionados
"""
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from app.models import (
    HistoriaClinica,
    Episodio,
    Evaluacion,
    Odontograma,
    OdontogramaPieza,
    Anexo,
    EpisodioDiagnostico,
    EpisodioProcedimiento,
    PiezaCatalogo,
    DiagnosticoCatalogo,
    ProcedimientoCatalogo,
)
from .base import BaseRepository


class HistoriaClinicaRepository(BaseRepository[HistoriaClinica]):
    """Repositorio para Historia Clínica"""

    def __init__(self, db: Session):
        super().__init__(HistoriaClinica, db)

    def get_by_paciente_id(self, paciente_id: int) -> Optional[HistoriaClinica]:
        """Obtener historia clínica por ID de paciente"""
        return self.db.query(HistoriaClinica).filter(
            HistoriaClinica.paciente_id == paciente_id
        ).first()

    def get_with_episodios(self, historia_id: int) -> Optional[HistoriaClinica]:
        """Obtener historia clínica con episodios y todas sus relaciones cargadas"""
        from sqlalchemy.orm import selectinload

        return self.db.query(HistoriaClinica).options(
            selectinload(HistoriaClinica.episodios).selectinload(Episodio.evaluacion),
            selectinload(HistoriaClinica.episodios).selectinload(Episodio.anexos),
            selectinload(HistoriaClinica.episodios).selectinload(Episodio.diagnosticos),
            selectinload(HistoriaClinica.episodios).selectinload(Episodio.procedimientos)
        ).filter(HistoriaClinica.id == historia_id).first()


class EpisodioRepository(BaseRepository[Episodio]):
    """Repositorio para Episodios"""

    def __init__(self, db: Session):
        super().__init__(Episodio, db)

    def get_by_historia_id(self, historia_id: int) -> List[Episodio]:
        """Obtener episodios por historia"""
        return self.db.query(Episodio).filter(
            Episodio.historia_id == historia_id
        ).order_by(Episodio.fecha.desc()).all()


class EvaluacionRepository(BaseRepository[Evaluacion]):
    """Repositorio para Evaluaciones"""

    def __init__(self, db: Session):
        super().__init__(Evaluacion, db)

    def get_by_episodio_id(self, episodio_id: int) -> Optional[Evaluacion]:
        """Obtener evaluación por ID de episodio"""
        return self.db.query(Evaluacion).filter(
            Evaluacion.episodio_id == episodio_id
        ).first()

    def get_with_odontograma(self, evaluacion_id: int) -> Optional[Evaluacion]:
        """Obtener evaluación con odontograma cargado"""
        return self.db.query(Evaluacion).options(
            joinedload(Evaluacion.odontograma).joinedload(Odontograma.piezas)
        ).filter(Evaluacion.id == evaluacion_id).first()


class OdontogramaRepository(BaseRepository[Odontograma]):
    """Repositorio para Odontogramas"""

    def __init__(self, db: Session):
        super().__init__(Odontograma, db)

    def get_by_evaluacion_id(self, evaluacion_id: int) -> Optional[Odontograma]:
        """Obtener odontograma por ID de evaluación"""
        return self.db.query(Odontograma).options(
            joinedload(Odontograma.piezas)
        ).filter(Odontograma.evaluacion_id == evaluacion_id).first()

    def create_with_piezas(self, odontograma_data: dict, piezas_data: List[dict]) -> Odontograma:
        """Crear odontograma con sus piezas"""
        odontograma = Odontograma(**odontograma_data)
        self.db.add(odontograma)
        self.db.flush()

        for pieza_data in piezas_data:
            pieza = OdontogramaPieza(
                odontograma_id=odontograma.id,
                **pieza_data
            )
            self.db.add(pieza)

        self.db.flush()
        return odontograma

    def update_pieza(self, pieza_id: int, pieza_data: dict) -> Optional[OdontogramaPieza]:
        """Actualizar pieza dental"""
        pieza = self.db.query(OdontogramaPieza).filter(
            OdontogramaPieza.id == pieza_id
        ).first()
        if pieza:
            for key, value in pieza_data.items():
                setattr(pieza, key, value)
            self.db.flush()
        return pieza


class AnexoRepository(BaseRepository[Anexo]):
    """Repositorio para Anexos"""

    def __init__(self, db: Session):
        super().__init__(Anexo, db)

    def get_by_episodio_id(self, episodio_id: int) -> List[Anexo]:
        """Obtener anexos por ID de episodio"""
        return self.db.query(Anexo).filter(
            Anexo.episodio_id == episodio_id
        ).all()

    def get_by_tipo(self, episodio_id: int, tipo: str) -> List[Anexo]:
        """Obtener anexos por tipo (radiografia, fotografia, etc.)"""
        return self.db.query(Anexo).filter(
            Anexo.episodio_id == episodio_id,
            Anexo.tipo == tipo
        ).all()


class EpisodioDiagnosticoRepository(BaseRepository[EpisodioDiagnostico]):
    """Repositorio para Diagnósticos de Episodio"""

    def __init__(self, db: Session):
        super().__init__(EpisodioDiagnostico, db)

    def get_by_episodio_id(self, episodio_id: int) -> List[EpisodioDiagnostico]:
        """Obtener diagnósticos por ID de episodio"""
        return self.db.query(EpisodioDiagnostico).filter(
            EpisodioDiagnostico.episodio_id == episodio_id
        ).all()


class EpisodioProcedimientoRepository(BaseRepository[EpisodioProcedimiento]):
    """Repositorio para Procedimientos de Episodio"""

    def __init__(self, db: Session):
        super().__init__(EpisodioProcedimiento, db)

    def get_by_episodio_id(self, episodio_id: int) -> List[EpisodioProcedimiento]:
        """Obtener procedimientos por ID de episodio"""
        return self.db.query(EpisodioProcedimiento).filter(
            EpisodioProcedimiento.episodio_id == episodio_id
        ).all()

    def get_by_estado(self, episodio_id: int, estado: str) -> List[EpisodioProcedimiento]:
        """Obtener procedimientos por estado"""
        return self.db.query(EpisodioProcedimiento).filter(
            EpisodioProcedimiento.episodio_id == episodio_id,
            EpisodioProcedimiento.estado == estado
        ).all()


# ============ REPOSITORIOS DE CATÁLOGOS ============

class PiezaCatalogoRepository:
    """Repositorio para Catálogo de Piezas Dentales"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[PiezaCatalogo]:
        """Obtener todas las piezas del catálogo"""
        return self.db.query(PiezaCatalogo).all()

    def get_by_codigo(self, codigo: str) -> Optional[PiezaCatalogo]:
        """Obtener pieza por código"""
        return self.db.query(PiezaCatalogo).filter(
            PiezaCatalogo.codigo == codigo
        ).first()

    def create(self, pieza_data: dict) -> PiezaCatalogo:
        """Crear pieza en catálogo"""
        pieza = PiezaCatalogo(**pieza_data)
        self.db.add(pieza)
        self.db.flush()
        return pieza


class DiagnosticoCatalogoRepository:
    """Repositorio para Catálogo de Diagnósticos"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[DiagnosticoCatalogo]:
        """Obtener todos los diagnósticos"""
        return self.db.query(DiagnosticoCatalogo).all()

    def get_by_codigo(self, codigo: str) -> Optional[DiagnosticoCatalogo]:
        """Obtener diagnóstico por código"""
        return self.db.query(DiagnosticoCatalogo).filter(
            DiagnosticoCatalogo.codigo == codigo
        ).first()

    def create(self, diagnostico_data: dict) -> DiagnosticoCatalogo:
        """Crear diagnóstico en catálogo"""
        diagnostico = DiagnosticoCatalogo(**diagnostico_data)
        self.db.add(diagnostico)
        self.db.flush()
        return diagnostico


class ProcedimientoCatalogoRepository:
    """Repositorio para Catálogo de Procedimientos"""

    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[ProcedimientoCatalogo]:
        """Obtener todos los procedimientos"""
        return self.db.query(ProcedimientoCatalogo).all()

    def get_by_codigo(self, codigo: str) -> Optional[ProcedimientoCatalogo]:
        """Obtener procedimiento por código"""
        return self.db.query(ProcedimientoCatalogo).filter(
            ProcedimientoCatalogo.codigo == codigo
        ).first()

    def create(self, procedimiento_data: dict) -> ProcedimientoCatalogo:
        """Crear procedimiento en catálogo"""
        procedimiento = ProcedimientoCatalogo(**procedimiento_data)
        self.db.add(procedimiento)
        self.db.flush()
        return procedimiento

    def update(self, codigo: str, procedimiento_data: dict) -> Optional[ProcedimientoCatalogo]:
        """Actualizar procedimiento"""
        procedimiento = self.get_by_codigo(codigo)
        if procedimiento:
            for key, value in procedimiento_data.items():
                if value is not None:
                    setattr(procedimiento, key, value)
            self.db.flush()
        return procedimiento
