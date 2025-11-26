"""
Servicio para Historia Clínica y módulos relacionados
"""
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models import (
    HistoriaClinica,
    Episodio,
    Evaluacion,
    Odontograma,
    Anexo,
    EpisodioDiagnostico,
    EpisodioProcedimiento,
)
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


class HistoriaClinicaService:
    """Servicio para gestión de historias clínicas"""

    def __init__(self, db: Session):
        self.db = db
        self.hc_repo = HistoriaClinicaRepository(db)

    def get_or_create_by_paciente(self, paciente_id: int) -> HistoriaClinica:
        """Obtener o crear historia clínica para un paciente"""
        # Validar existencia del paciente
        from app.models import Paciente

        paciente = self.db.query(Paciente).filter(Paciente.id == paciente_id).first()

        if not paciente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Paciente con ID {paciente_id} no encontrado"
            )

        historia = self.hc_repo.get_by_paciente_id(paciente_id)
        if not historia:
            from sqlalchemy.exc import IntegrityError
            try:
                historia = self.hc_repo.create({"paciente_id": paciente_id})
                self.db.commit()
            except IntegrityError:
                # Otra transacción ya la creó (race condition)
                self.db.rollback()
                historia = self.hc_repo.get_by_paciente_id(paciente_id)
                if not historia:
                    raise
        return historia

    def get_historia_completa(self, paciente_id: int) -> Optional[HistoriaClinica]:
        """Obtener historia clínica completa con episodios"""
        historia = self.hc_repo.get_by_paciente_id(paciente_id)
        if not historia:
            return None
        return self.hc_repo.get_with_episodios(historia.id)

    def update_notas(self, historia_id: int, notas: str) -> HistoriaClinica:
        """Actualizar notas generales de la historia clínica"""
        historia = self.hc_repo.update(historia_id, {"notas": notas})
        if not historia:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Historia clínica no encontrada"
            )
        self.db.commit()
        return historia


class EpisodioService:
    """Servicio para episodios clínicos"""

    def __init__(self, db: Session):
        self.db = db
        self.repo = EpisodioRepository(db)

    def crear_episodio(
        self,
        historia_id: int,
        consultorio_id: Optional[int] = None,
        profesional_id: Optional[int] = None,
        motivo: Optional[str] = None
    ) -> Episodio:
        """Crear nuevo episodio"""
        from fastapi import HTTPException, status
        from sqlalchemy.exc import IntegrityError

        try:
            # Validar que la historia existe
            historia = self.db.query(HistoriaClinica).filter(
                HistoriaClinica.id == historia_id
            ).first()
            if not historia:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Historia clínica con ID {historia_id} no encontrada"
                )

            # Validar consultorio si se proporciona
            if consultorio_id is not None:
                from app.models import Consultorio
                consultorio = self.db.query(Consultorio).filter(
                    Consultorio.id == consultorio_id
                ).first()
                if not consultorio:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Consultorio con ID {consultorio_id} no encontrado"
                    )

            # Validar profesional si se proporciona
            if profesional_id is not None:
                from app.models import Profesional
                profesional = self.db.query(Profesional).filter(
                    Profesional.id == profesional_id
                ).first()
                if not profesional:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Profesional con ID {profesional_id} no encontrado"
                    )

            # Crear el episodio
            episodio = self.repo.create({
                "historia_id": historia_id,
                "consultorio_id": consultorio_id,
                "profesional_id": profesional_id,
                "motivo": motivo,
                "estado": "activo"  # CORREGIDO: Cambiar de "abierto" a "activo"
            })
            self.db.commit()
            self.db.refresh(episodio)
            return episodio

        except HTTPException:
            # Re-lanzar excepciones HTTP
            self.db.rollback()
            raise
        except IntegrityError as e:
            # Error de integridad de base de datos (foreign keys, constraints, etc.)
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error de integridad en la base de datos: {str(e.orig)}"
            )
        except Exception as e:
            # Cualquier otro error
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error inesperado al crear episodio: {str(e)}"
            )

    def get_by_id(self, episodio_id: int) -> Optional[Episodio]:
        """Obtener episodio por ID"""
        return self.repo.get_by_id(episodio_id)

    def get_by_historia(self, historia_id: int) -> List[Episodio]:
        """Obtener episodios de una historia"""
        return self.repo.get_by_historia_id(historia_id)


class EvaluacionService:
    """Servicio para evaluaciones clínicas"""

    def __init__(self, db: Session):
        self.db = db
        self.eval_repo = EvaluacionRepository(db)

    def crear_evaluacion(
        self,
        episodio_id: int,
        anamnesis: Optional[Dict[str, Any]] = None,
        examen_clinico: Optional[Dict[str, Any]] = None,
        signos_vitales: Optional[Dict[str, Any]] = None,
        notas: Optional[str] = None
    ) -> Evaluacion:
        """Crear evaluación clínica para un episodio"""
        # Validar existencia del episodio
        episodio = self.db.query(Episodio).filter(Episodio.id == episodio_id).first()
        if not episodio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Episodio con ID {episodio_id} no encontrado"
            )

        evaluacion = self.eval_repo.create({
            "episodio_id": episodio_id,
            "anamnesis": anamnesis,
            "examen_clinico": examen_clinico,
            "signos_vitales": signos_vitales,
            "notas": notas
        })
        self.db.commit()
        self.db.refresh(evaluacion)
        return evaluacion

    def actualizar_evaluacion(
        self,
        evaluacion_id: int,
        datos: Dict[str, Any]
    ) -> Evaluacion:
        """Actualizar evaluación clínica"""
        evaluacion = self.eval_repo.update(evaluacion_id, datos)
        if not evaluacion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Evaluación no encontrada"
            )
        self.db.commit()
        return evaluacion

    def get_by_episodio(self, episodio_id: int) -> Optional[Evaluacion]:
        """Obtener evaluación por episodio"""
        return self.eval_repo.get_by_episodio_id(episodio_id)


class OdontogramaService:
    """Servicio para odontogramas"""

    def __init__(self, db: Session):
        self.db = db
        self.odonto_repo = OdontogramaRepository(db)

    def crear_odontograma(
        self,
        evaluacion_id: int,
        esquema: str = "FDI",
        piezas_data: List[Dict[str, Any]] = None,
        notas: Optional[str] = None
    ) -> Odontograma:
        """Crear odontograma con piezas"""
        odontograma_data = {
            "evaluacion_id": evaluacion_id,
            "esquema": esquema,
            "notas": notas
        }

        if piezas_data:
            odontograma = self.odonto_repo.create_with_piezas(
                odontograma_data,
                piezas_data
            )
        else:
            odontograma = self.odonto_repo.create(odontograma_data)

        self.db.commit()
        return odontograma

    def actualizar_pieza(
        self,
        pieza_id: int,
        estado: Optional[str] = None,
        caras: Optional[str] = None,
        observaciones: Optional[str] = None
    ) -> Any:
        """Actualizar pieza dental en odontograma"""
        datos = {}
        if estado is not None:
            datos["estado"] = estado
        if caras is not None:
            datos["caras"] = caras
        if observaciones is not None:
            datos["observaciones"] = observaciones

        pieza = self.odonto_repo.update_pieza(pieza_id, datos)
        if not pieza:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pieza dental no encontrada"
            )
        self.db.commit()
        return pieza

    def get_by_evaluacion(self, evaluacion_id: int) -> Optional[Odontograma]:
        """Obtener odontograma por evaluación"""
        return self.odonto_repo.get_by_evaluacion_id(evaluacion_id)


class AnexoService:
    """Servicio para anexos (imágenes y documentos)"""

    def __init__(self, db: Session):
        self.db = db
        self.anexo_repo = AnexoRepository(db)

    def crear_anexo(
        self,
        episodio_id: int,
        tipo: str,
        archivo_url: str,
        meta_data: Optional[Dict[str, Any]] = None
    ) -> Anexo:
        """Crear anexo"""
        anexo = self.anexo_repo.create({
            "episodio_id": episodio_id,
            "tipo": tipo,
            "archivo_url": archivo_url,
            "meta_data": meta_data
        })
        self.db.commit()
        return anexo

    def get_anexos_episodio(self, episodio_id: int) -> List[Anexo]:
        """Obtener todos los anexos de un episodio"""
        return self.anexo_repo.get_by_episodio_id(episodio_id)

    def get_anexos_por_tipo(self, episodio_id: int, tipo: str) -> List[Anexo]:
        """Obtener anexos por tipo"""
        return self.anexo_repo.get_by_tipo(episodio_id, tipo)

    def eliminar_anexo(self, anexo_id: int) -> bool:
        """Eliminar anexo"""
        result = self.anexo_repo.delete(anexo_id)
        if result:
            self.db.commit()
        return result


class DiagnosticoService:
    """Servicio para diagnósticos"""

    def __init__(self, db: Session):
        self.db = db
        self.diag_repo = EpisodioDiagnosticoRepository(db)
        self.catalogo_repo = DiagnosticoCatalogoRepository(db)

    def crear_diagnostico(
        self,
        episodio_id: int,
        diagnostico_codigo: str,
        pieza_codigo: Optional[str] = None,
        severidad: Optional[str] = None,
        notas: Optional[str] = None
    ) -> EpisodioDiagnostico:
        """Crear diagnóstico para un episodio"""
        # Validar existencia del episodio
        episodio = self.db.query(Episodio).filter(Episodio.id == episodio_id).first()
        if not episodio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Episodio con ID {episodio_id} no encontrado"
            )

        # Validar código de diagnóstico existe en catálogo
        from app.models import DiagnosticoCatalogo
        diagnostico_catalogo = self.db.query(DiagnosticoCatalogo).filter(
            DiagnosticoCatalogo.codigo == diagnostico_codigo
        ).first()
        if not diagnostico_catalogo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Diagnóstico con código {diagnostico_codigo} no encontrado en catálogo"
            )

        diagnostico = self.diag_repo.create({
            "episodio_id": episodio_id,
            "diagnostico_codigo": diagnostico_codigo,
            "pieza_codigo": pieza_codigo,
            "severidad": severidad,
            "notas": notas
        })
        self.db.flush()
        return diagnostico

    def get_diagnosticos_episodio(self, episodio_id: int) -> List[EpisodioDiagnostico]:
        """Obtener diagnósticos de un episodio"""
        return self.diag_repo.get_by_episodio_id(episodio_id)

    def get_catalogo_diagnosticos(self):
        """Obtener catálogo de diagnósticos"""
        return self.catalogo_repo.get_all()


class ProcedimientoService:
    """Servicio para procedimientos"""

    def __init__(self, db: Session):
        self.db = db
        self.proc_repo = EpisodioProcedimientoRepository(db)
        self.catalogo_repo = ProcedimientoCatalogoRepository(db)

    def crear_procedimiento(
        self,
        episodio_id: int,
        procedimiento_codigo: str,
        pieza_codigo: Optional[str] = None,
        cantidad: int = 1,
        estado: str = "pendiente",
        precio: Optional[float] = None,
        notas: Optional[str] = None
    ) -> EpisodioProcedimiento:
        """Crear procedimiento para un episodio"""
        # Validar que el procedimiento existe en el catálogo
        proc_cat = self.catalogo_repo.get_by_codigo(procedimiento_codigo)
        if not proc_cat:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Procedimiento {procedimiento_codigo} no encontrado en catálogo"
            )

        # Si no se especifica precio, usar precio base del catálogo
        if precio is None and proc_cat.precio_base:
            precio = float(proc_cat.precio_base)

        procedimiento = self.proc_repo.create({
            "episodio_id": episodio_id,
            "procedimiento_codigo": procedimiento_codigo,
            "pieza_codigo": pieza_codigo,
            "cantidad": cantidad,
            "estado": estado,
            "precio": precio,
            "notas": notas
        })
        self.db.commit()
        return procedimiento

    def actualizar_estado_procedimiento(
        self,
        procedimiento_id: int,
        estado: str,
        notas: Optional[str] = None
    ) -> EpisodioProcedimiento:
        """Actualizar estado de un procedimiento"""
        datos = {"estado": estado}
        if notas:
            datos["notas"] = notas

        procedimiento = self.proc_repo.update(procedimiento_id, datos)
        if not procedimiento:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Procedimiento no encontrado"
            )
        self.db.commit()
        return procedimiento

    def get_procedimientos_episodio(self, episodio_id: int) -> List[EpisodioProcedimiento]:
        """Obtener procedimientos de un episodio"""
        return self.proc_repo.get_by_episodio_id(episodio_id)

    def get_catalogo_procedimientos(self):
        """Obtener catálogo de procedimientos"""
        return self.catalogo_repo.get_all()
