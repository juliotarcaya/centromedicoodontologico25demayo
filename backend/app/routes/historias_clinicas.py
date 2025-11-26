"""
Rutas API para Historias Clínicas Odontológicas
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session

from config.database import get_db
from app.auth import get_current_user
from app.models import Usuario
from app.schemas.historia_clinica import (
    HistoriaClinicaResponse,
    HistoriaClinicaDetalleResponse,
    HistoriaClinicaUpdate,
    EpisodioCreate,
    EpisodioResponse,
    EvaluacionCreate,
    EvaluacionUpdate,
    EvaluacionResponse,
    OdontogramaCreate,
    OdontogramaResponse,
    AnexoResponse,
    EpisodioDiagnosticoCreate,
    EpisodioDiagnosticoResponse,
    EpisodioProcedimientoCreate,
    EpisodioProcedimientoUpdate,
    EpisodioProcedimientoResponse,
)
from app.schemas.catalogo import (
    PiezaCatalogoResponse,
    DiagnosticoCatalogoResponse,
    ProcedimientoCatalogoResponse,
)
from app.services.historia_clinica_service import (
    HistoriaClinicaService,
    EpisodioService,
    EvaluacionService,
    OdontogramaService,
    AnexoService,
    DiagnosticoService,
    ProcedimientoService,
)
from app.services.file_upload_service import FileUploadService

router = APIRouter(prefix="/api/historias-clinicas", tags=["Historias Clínicas"])


# ============ HISTORIA CLÍNICA ============

@router.get("/paciente/{paciente_id}")
def get_historia_clinica_paciente(
    paciente_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener historia clínica completa de un paciente"""
    service = HistoriaClinicaService(db)
    historia = service.get_historia_completa(paciente_id)
    if not historia:
        # Si no existe, crearla
        historia = service.get_or_create_by_paciente(paciente_id)
        historia = service.get_historia_completa(paciente_id)

    # Serialización manual para evitar problemas con Pydantic v1
    episodios_data = []
    # Ordenar episodios por fecha descendente (más recientes primero)
    episodios_ordenados = sorted(
        historia.episodios or [],
        key=lambda x: x.fecha,
        reverse=True
    )

    for idx, ep in enumerate(episodios_ordenados):
        # Calcular número de episodio (el más reciente es 1)
        numero_episodio = idx + 1

        episodio_dict = {
            "id": ep.id,
            "historia_id": ep.historia_id,
            "profesional_id": ep.profesional_id,
            "consultorio_id": ep.consultorio_id,
            "fecha": ep.fecha,
            "fecha_inicio": ep.fecha,  # CORREGIDO: Agregar fecha_inicio que espera el frontend
            "numero_episodio": numero_episodio,  # CORREGIDO: Agregar número de episodio
            "motivo": ep.motivo,
            "estado": ep.estado,
            "evaluacion": None,
            "anexos": [],
            "diagnosticos": [],
            "procedimientos": []
        }

        # Evaluación
        if ep.evaluacion:
            episodio_dict["evaluacion"] = {
                "id": ep.evaluacion.id,
                "episodio_id": ep.evaluacion.episodio_id,
                "anamnesis": ep.evaluacion.anamnesis,
                "examen_clinico": ep.evaluacion.examen_clinico,
                "signos_vitales": ep.evaluacion.signos_vitales,
                "notas": ep.evaluacion.notas,
                "creado_en": ep.evaluacion.creado_en,
                "actualizado_en": ep.evaluacion.actualizado_en
            }

        # Anexos
        episodio_dict["anexos"] = [
            {
                "id": a.id,
                "episodio_id": a.episodio_id,
                "tipo": a.tipo,
                "archivo_url": a.archivo_url,
                "meta_data": a.meta_data,
                "creado_en": a.creado_en
            }
            for a in (ep.anexos or [])
        ]

        # Diagnósticos con nombres descriptivos desde el catálogo
        diagnosticos_con_nombre = []
        for d in (ep.diagnosticos or []):
            # Buscar el nombre del diagnóstico en el catálogo
            from app.models import DiagnosticoCatalogo
            diag_catalogo = db.query(DiagnosticoCatalogo).filter(
                DiagnosticoCatalogo.codigo == d.diagnostico_codigo
            ).first()

            diagnosticos_con_nombre.append({
                "id": d.id,
                "episodio_id": d.episodio_id,
                "diagnostico_codigo": d.diagnostico_codigo,
                "diagnostico_nombre": diag_catalogo.nombre if diag_catalogo else d.diagnostico_codigo,  # CORREGIDO: Agregar nombre
                "pieza_codigo": d.pieza_codigo,
                "severidad": d.severidad,
                "notas": d.notas,
                "creado_en": d.creado_en
            })
        episodio_dict["diagnosticos"] = diagnosticos_con_nombre

        # Procedimientos con nombres descriptivos desde el catálogo
        procedimientos_con_nombre = []
        for p in (ep.procedimientos or []):
            # Buscar el nombre del procedimiento en el catálogo
            from app.models import ProcedimientoCatalogo
            proc_catalogo = db.query(ProcedimientoCatalogo).filter(
                ProcedimientoCatalogo.codigo == p.procedimiento_codigo
            ).first()

            procedimientos_con_nombre.append({
                "id": p.id,
                "episodio_id": p.episodio_id,
                "procedimiento_codigo": p.procedimiento_codigo,
                "procedimiento_nombre": proc_catalogo.nombre if proc_catalogo else p.procedimiento_codigo,  # CORREGIDO: Agregar nombre
                "pieza_codigo": p.pieza_codigo,
                "cantidad": p.cantidad,
                "estado": p.estado,
                "precio": float(p.precio) if p.precio else None,
                "notas": p.notas,
                "creado_en": p.creado_en
            })
        episodio_dict["procedimientos"] = procedimientos_con_nombre

        episodios_data.append(episodio_dict)

    result = {
        "id": historia.id,
        "paciente_id": historia.paciente_id,
        "notas": historia.notas,
        "creado_en": historia.creado_en,
        "episodios": episodios_data
    }

    return result


@router.put("/{historia_id}", response_model=HistoriaClinicaResponse)
def actualizar_historia_clinica(
    historia_id: int,
    data: HistoriaClinicaUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Actualizar notas generales de historia clínica"""
    service = HistoriaClinicaService(db)
    return service.update_notas(historia_id, data.notas)


# ============ EVALUACIONES ============

@router.post("/evaluaciones", response_model=EvaluacionResponse, status_code=status.HTTP_201_CREATED)
def crear_evaluacion(
    data: EvaluacionCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear evaluación clínica para un episodio"""
    service = EvaluacionService(db)
    return service.crear_evaluacion(
        episodio_id=data.episodio_id,
        anamnesis=data.anamnesis,
        examen_clinico=data.examen_clinico,
        signos_vitales=data.signos_vitales,
        notas=data.notas
    )


@router.get("/evaluaciones/episodio/{episodio_id}", response_model=EvaluacionResponse)
def get_evaluacion_episodio(
    episodio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener evaluación de un episodio"""
    service = EvaluacionService(db)
    evaluacion = service.get_by_episodio(episodio_id)
    if not evaluacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluación no encontrada"
        )
    return evaluacion


@router.put("/evaluaciones/{evaluacion_id}", response_model=EvaluacionResponse)
def actualizar_evaluacion(
    evaluacion_id: int,
    data: EvaluacionUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Actualizar evaluación clínica"""
    service = EvaluacionService(db)
    return service.actualizar_evaluacion(evaluacion_id, data.model_dump(exclude_unset=True))


# ============ ODONTOGRAMAS ============

@router.post("/odontogramas", response_model=OdontogramaResponse, status_code=status.HTTP_201_CREATED)
def crear_odontograma(
    data: OdontogramaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear odontograma para una evaluación"""
    service = OdontogramaService(db)
    piezas_data = [p.model_dump() for p in data.piezas] if data.piezas else []
    return service.crear_odontograma(
        evaluacion_id=data.evaluacion_id,
        esquema=data.esquema,
        piezas_data=piezas_data,
        notas=data.notas
    )


@router.get("/odontogramas/evaluacion/{evaluacion_id}", response_model=OdontogramaResponse)
def get_odontograma_evaluacion(
    evaluacion_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener odontograma de una evaluación"""
    service = OdontogramaService(db)
    odontograma = service.get_by_evaluacion(evaluacion_id)
    if not odontograma:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Odontograma no encontrado"
        )
    return odontograma


# ============ ANEXOS (IMÁGENES) ============

@router.post("/anexos/upload", response_model=AnexoResponse, status_code=status.HTTP_201_CREATED)
async def subir_anexo(
    episodio_id: int = Form(...),
    tipo: str = Form(...),  # 'radiografia', 'fotografia', 'tomografia', 'documento'
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Subir anexo (imagen o documento) a un episodio"""
    file_service = FileUploadService()
    anexo_service = AnexoService(db)

    # Guardar archivo
    file_url, metadata = await file_service.save_file(file, tipo)

    # Crear registro en BD
    anexo = anexo_service.crear_anexo(
        episodio_id=episodio_id,
        tipo=tipo,
        archivo_url=file_url,
        metadata=metadata
    )

    return anexo


@router.get("/anexos/episodio/{episodio_id}", response_model=List[AnexoResponse])
def get_anexos_episodio(
    episodio_id: int,
    tipo: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener anexos de un episodio, opcionalmente filtrados por tipo"""
    service = AnexoService(db)
    if tipo:
        return service.get_anexos_por_tipo(episodio_id, tipo)
    return service.get_anexos_episodio(episodio_id)


@router.delete("/anexos/{anexo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_anexo(
    anexo_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Eliminar anexo"""
    service = AnexoService(db)
    result = service.eliminar_anexo(anexo_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Anexo no encontrado"
        )
    return None


# ============ DIAGNÓSTICOS ============

@router.post("/diagnosticos", response_model=EpisodioDiagnosticoResponse, status_code=status.HTTP_201_CREATED)
def crear_diagnostico(
    data: EpisodioDiagnosticoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear diagnóstico para un episodio"""
    service = DiagnosticoService(db)
    return service.crear_diagnostico(
        episodio_id=data.episodio_id,
        diagnostico_codigo=data.diagnostico_codigo,
        pieza_codigo=data.pieza_codigo,
        severidad=data.severidad,
        notas=data.notas
    )


@router.get("/diagnosticos/episodio/{episodio_id}", response_model=List[EpisodioDiagnosticoResponse])
def get_diagnosticos_episodio(
    episodio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener diagnósticos de un episodio"""
    service = DiagnosticoService(db)
    return service.get_diagnosticos_episodio(episodio_id)


# ============ PROCEDIMIENTOS ============

@router.post("/procedimientos", response_model=EpisodioProcedimientoResponse, status_code=status.HTTP_201_CREATED)
def crear_procedimiento(
    data: EpisodioProcedimientoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear procedimiento para un episodio"""
    service = ProcedimientoService(db)
    return service.crear_procedimiento(
        episodio_id=data.episodio_id,
        procedimiento_codigo=data.procedimiento_codigo,
        pieza_codigo=data.pieza_codigo,
        cantidad=data.cantidad,
        estado=data.estado,
        precio=data.precio,
        notas=data.notas
    )


@router.put("/procedimientos/{procedimiento_id}", response_model=EpisodioProcedimientoResponse)
def actualizar_procedimiento(
    procedimiento_id: int,
    data: EpisodioProcedimientoUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Actualizar estado de procedimiento"""
    service = ProcedimientoService(db)
    if data.estado:
        return service.actualizar_estado_procedimiento(
            procedimiento_id=procedimiento_id,
            estado=data.estado,
            notas=data.notas
        )
    # Si no hay estado, actualizar otros campos
    from app.repositories.historia_clinica_repository import EpisodioProcedimientoRepository
    repo = EpisodioProcedimientoRepository(service.db)
    proc = repo.update(procedimiento_id, data.model_dump(exclude_unset=True))
    if not proc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Procedimiento no encontrado"
        )
    service.db.commit()
    return proc


@router.get("/procedimientos/episodio/{episodio_id}", response_model=List[EpisodioProcedimientoResponse])
def get_procedimientos_episodio(
    episodio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener procedimientos de un episodio"""
    service = ProcedimientoService(db)
    return service.get_procedimientos_episodio(episodio_id)


# ============ CATÁLOGOS ============

@router.get("/catalogos/piezas", response_model=List[PiezaCatalogoResponse])
def get_catalogo_piezas(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener catálogo de piezas dentales"""
    from app.repositories.historia_clinica_repository import PiezaCatalogoRepository
    repo = PiezaCatalogoRepository(db)
    return repo.get_all()


@router.get("/catalogos/diagnosticos", response_model=List[DiagnosticoCatalogoResponse])
def get_catalogo_diagnosticos(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener catálogo de diagnósticos"""
    service = DiagnosticoService(db)
    return service.get_catalogo_diagnosticos()


@router.get("/catalogos/procedimientos", response_model=List[ProcedimientoCatalogoResponse])
def get_catalogo_procedimientos(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener catálogo de procedimientos"""
    service = ProcedimientoService(db)
    return service.get_catalogo_procedimientos()


# ============ EPISODIOS ============

@router.post("/episodios", status_code=status.HTTP_201_CREATED)
def crear_episodio(
    data: EpisodioCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear nuevo episodio clínico"""
    try:
        service = EpisodioService(db)
        episodio = service.crear_episodio(
            historia_id=data.historia_id,
            consultorio_id=data.consultorio_id,
            profesional_id=data.profesional_id,
            motivo=data.motivo
        )

        # Serialización manual para evitar problemas con Pydantic
        return {
            "id": episodio.id,
            "historia_id": episodio.historia_id,
            "consultorio_id": episodio.consultorio_id,
            "profesional_id": episodio.profesional_id,
            "fecha": episodio.fecha,
            "motivo": episodio.motivo,
            "estado": episodio.estado,
            "creado_en": episodio.creado_en
        }
    except HTTPException:
        # Re-lanzar excepciones HTTP que ya tienen el formato correcto
        raise
    except Exception as e:
        # Capturar cualquier otra excepción y convertirla a HTTPException con detalle
        import traceback
        error_detail = f"Error al crear episodio: {str(e)}"
        print(f"ERROR al crear episodio: {traceback.format_exc()}")  # Log para debugging
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail
        )


@router.get("/episodios/{episodio_id}", response_model=EpisodioResponse)
def get_episodio(
    episodio_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener episodio por ID"""
    service = EpisodioService(db)
    episodio = service.get_by_id(episodio_id)
    if not episodio:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Episodio no encontrado"
        )
    return episodio


@router.get("/episodios/historia/{historia_id}", response_model=List[EpisodioResponse])
def get_episodios_historia(
    historia_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener episodios de una historia"""
    service = EpisodioService(db)
    return service.get_by_historia(historia_id)
