from app.repositories.base import BaseRepository
from app.repositories.paciente_repository import PacienteRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.repositories.historia_clinica_repository import (
    HistoriaClinicaRepository,
    EpisodioRepository,
    EvaluacionRepository,
    OdontogramaRepository,
    AnexoRepository,
    EpisodioDiagnosticoRepository,
    EpisodioProcedimientoRepository,
    PiezaCatalogoRepository,
    DiagnosticoCatalogoRepository,
    ProcedimientoCatalogoRepository,
)

__all__ = [
    "BaseRepository",
    "PacienteRepository",
    "UsuarioRepository",
    "HistoriaClinicaRepository",
    "EpisodioRepository",
    "EvaluacionRepository",
    "OdontogramaRepository",
    "AnexoRepository",
    "EpisodioDiagnosticoRepository",
    "EpisodioProcedimientoRepository",
    "PiezaCatalogoRepository",
    "DiagnosticoCatalogoRepository",
    "ProcedimientoCatalogoRepository",
]
