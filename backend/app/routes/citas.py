"""
Rutas CRUD de Citas/Turnos
Sistema de Agenda Médica
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
from typing import List, Optional, Annotated
from datetime import datetime, date, timedelta
from config.database import get_db
from app.utils import utcnow
from app.models import Usuario, Cita, Paciente, Profesional
from app.models.cita import EstadoCita as _EstadoCita  # Importar con nombre privado
from app.schemas import (
    CitaCreate,
    CitaUpdate,
    CitaResponse,
    CitaListResponse,
    CitaCancelar,
    CitaCalendarioResponse,
    DisponibilidadResponse,
    DisponibilidadSlot,
    EstadisticasCitas,
)
from app.auth import get_current_user

router = APIRouter(prefix="/citas", tags=["Citas"])


def parse_estado_cita(estado_str: str):
    """
    Convierte un string de estado (en minúsculas o mayúsculas) al enum EstadoCita del modelo.
    Usado para normalizar el parámetro estado del query string.
    """
    return _EstadoCita(estado_str.upper())


def verificar_conflicto_cita(
    db: Session,
    profesional_id: int,
    fecha_hora: datetime,
    duracion_minutos: int,
    cita_id: Optional[int] = None
) -> Optional[Cita]:
    """
    Verifica si existe un conflicto de horario para el profesional.

    Args:
        db: Sesión de base de datos
        profesional_id: ID del profesional
        fecha_hora: Fecha y hora de inicio de la cita
        duracion_minutos: Duración de la cita en minutos
        cita_id: ID de la cita actual (para excluir en actualizaciones)

    Returns:
        Cita que causa conflicto o None si no hay conflicto
    """
    fecha_hora_fin = fecha_hora + timedelta(minutes=duracion_minutos)

    # Buscar citas del mismo profesional que no estén canceladas
    query = db.query(Cita).filter(
        Cita.profesional_id == profesional_id,
        Cita.estado.notin_([_EstadoCita.CANCELADA, _EstadoCita.NO_ASISTIO]),
    )

    # Excluir la cita actual si se está actualizando
    if cita_id:
        query = query.filter(Cita.id != cita_id)

    # Verificar solapamiento de horarios
    # Obtener todas las citas del profesional y verificar en Python
    citas_existentes = query.all()

    for cita in citas_existentes:
        cita_fin = cita.fecha_hora + timedelta(minutes=cita.duracion_minutos)

        # Verificar solapamiento
        if (fecha_hora < cita_fin and fecha_hora_fin > cita.fecha_hora):
            return cita

    return None


@router.get("", response_model=List[CitaListResponse])
async def get_citas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    paciente_id: Optional[int] = None,
    profesional_id: Optional[int] = None,
    estado: Optional[str] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    buscar: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Lista todas las citas con filtros y paginación

    - **skip**: Número de registros a saltar
    - **limit**: Número máximo de registros a retornar
    - **paciente_id**: Filtrar por paciente
    - **profesional_id**: Filtrar por profesional
    - **estado**: Filtrar por estado de la cita (acepta minúsculas o mayúsculas)
    - **fecha_desde**: Filtrar desde fecha
    - **fecha_hasta**: Filtrar hasta fecha
    - **buscar**: Buscar por nombre de paciente o motivo
    """
    query = db.query(Cita).join(Paciente).join(Profesional)

    # Aplicar filtros
    if paciente_id:
        query = query.filter(Cita.paciente_id == paciente_id)

    if profesional_id:
        query = query.filter(Cita.profesional_id == profesional_id)

    # Normalizar estado: convertir de minúsculas a mayúsculas
    if estado:
        try:
            # Convertir a mayúsculas para coincidir con el enum del modelo
            estado_normalizado = parse_estado_cita(estado)
            query = query.filter(Cita.estado == estado_normalizado)
        except ValueError:
            # Si el estado no es válido, lanzar error con valores válidos
            valores_validos = [e.value.lower() for e in _EstadoCita]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado '{estado}' no es válido. Valores permitidos: {', '.join(valores_validos)}"
            )

    if fecha_desde:
        query = query.filter(Cita.fecha_hora >= datetime.combine(fecha_desde, datetime.min.time()))

    if fecha_hasta:
        query = query.filter(Cita.fecha_hora <= datetime.combine(fecha_hasta, datetime.max.time()))

    if buscar:
        search_term = f"%{buscar}%"
        query = query.filter(
            or_(
                Paciente.nombre.ilike(search_term),
                Paciente.apellido.ilike(search_term),
                Cita.motivo.ilike(search_term)
            )
        )

    # Ordenar por fecha (más recientes primero)
    query = query.order_by(Cita.fecha_hora.desc())

    # Aplicar paginación
    citas = query.offset(skip).limit(limit).all()

    # Construir respuesta con nombres
    resultado = []
    for cita in citas:
        cita_dict = {
            "id": cita.id,
            "paciente_id": cita.paciente_id,
            "profesional_id": cita.profesional_id,
            "fecha_hora": cita.fecha_hora,
            "duracion_minutos": cita.duracion_minutos,
            "motivo": cita.motivo,
            "estado": cita.estado.value.lower(),
            "paciente_nombre": cita.paciente.nombre_completo if cita.paciente else None,
            "profesional_nombre": cita.profesional.nombre_completo if cita.profesional else None,
            "profesional_especialidad": cita.profesional.especialidad if cita.profesional else None,
        }
        resultado.append(CitaListResponse(**cita_dict))

    return resultado


@router.get("/estadisticas", response_model=EstadisticasCitas)
async def get_estadisticas(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene estadísticas generales de citas
    """
    hoy = datetime.now().date()
    inicio_semana = hoy - timedelta(days=hoy.weekday())
    inicio_mes = hoy.replace(day=1)

    return {
        "total": db.query(Cita).count(),
        "pendientes": db.query(Cita).filter(Cita.estado == _EstadoCita.PENDIENTE).count(),
        "confirmadas": db.query(Cita).filter(Cita.estado == _EstadoCita.CONFIRMADA).count(),
        "en_curso": db.query(Cita).filter(Cita.estado == _EstadoCita.EN_CURSO).count(),
        "completadas": db.query(Cita).filter(Cita.estado == _EstadoCita.COMPLETADA).count(),
        "canceladas": db.query(Cita).filter(Cita.estado == _EstadoCita.CANCELADA).count(),
        "no_asistio": db.query(Cita).filter(Cita.estado == _EstadoCita.NO_ASISTIO).count(),
        "hoy": db.query(Cita).filter(
            func.date(Cita.fecha_hora) == hoy
        ).count(),
        "esta_semana": db.query(Cita).filter(
            Cita.fecha_hora >= datetime.combine(inicio_semana, datetime.min.time())
        ).count(),
        "este_mes": db.query(Cita).filter(
            Cita.fecha_hora >= datetime.combine(inicio_mes, datetime.min.time())
        ).count(),
    }


@router.get("/calendario", response_model=List[CitaCalendarioResponse])
async def get_calendario(
    fecha_desde: date = Query(..., description="Fecha de inicio del calendario"),
    fecha_hasta: date = Query(..., description="Fecha de fin del calendario"),
    profesional_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene citas en formato calendario para un rango de fechas
    """
    query = db.query(Cita).filter(
        Cita.fecha_hora >= datetime.combine(fecha_desde, datetime.min.time()),
        Cita.fecha_hora <= datetime.combine(fecha_hasta, datetime.max.time())
    )

    if profesional_id:
        query = query.filter(Cita.profesional_id == profesional_id)

    citas = query.all()

    # Mapeo de colores por estado
    colores = {
        _EstadoCita.PENDIENTE: {"bg": "#FEF3C7", "border": "#F59E0B"},  # Amarillo
        _EstadoCita.CONFIRMADA: {"bg": "#DBEAFE", "border": "#3B82F6"},  # Azul
        _EstadoCita.EN_CURSO: {"bg": "#D1FAE5", "border": "#10B981"},  # Verde claro
        _EstadoCita.COMPLETADA: {"bg": "#10B981", "border": "#059669"},  # Verde
        _EstadoCita.CANCELADA: {"bg": "#FEE2E2", "border": "#EF4444"},  # Rojo
        _EstadoCita.NO_ASISTIO: {"bg": "#E5E7EB", "border": "#6B7280"},  # Gris
    }

    resultado = []
    for cita in citas:
        color = colores.get(cita.estado, {"bg": "#E5E7EB", "border": "#6B7280"})
        evento = {
            "id": cita.id,
            "title": cita.paciente.nombre_completo if cita.paciente else "Paciente desconocido",
            "start": cita.fecha_hora,
            "end": cita.fecha_hora_fin,
            "backgroundColor": color["bg"],
            "borderColor": color["border"],
            "profesional_id": cita.profesional_id,
            "paciente_id": cita.paciente_id,
            "estado": cita.estado.value.lower(),
            "motivo": cita.motivo,
        }
        resultado.append(CitaCalendarioResponse(**evento))

    return resultado


@router.get("/disponibilidad/{profesional_id}", response_model=DisponibilidadResponse)
async def get_disponibilidad(
    profesional_id: int,
    fecha: date = Query(..., description="Fecha para verificar disponibilidad"),
    duracion_minutos: int = Query(30, ge=15, le=240),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene los horarios disponibles de un profesional para una fecha específica
    Genera slots cada 30 minutos de 8:00 a 20:00
    """
    # Verificar que el profesional existe
    profesional = db.query(Profesional).filter(Profesional.id == profesional_id).first()
    if not profesional:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profesional con ID {profesional_id} no encontrado"
        )

    # Generar slots de 8:00 a 20:00 cada 30 minutos
    slots = []
    hora_inicio = datetime.combine(fecha, datetime.min.time().replace(hour=8))
    hora_fin = datetime.combine(fecha, datetime.min.time().replace(hour=20))

    # Obtener todas las citas del profesional para esa fecha
    citas_dia = db.query(Cita).filter(
        Cita.profesional_id == profesional_id,
        func.date(Cita.fecha_hora) == fecha,
        Cita.estado.notin_([_EstadoCita.CANCELADA, _EstadoCita.NO_ASISTIO])
    ).all()

    tiempo_actual = hora_inicio
    while tiempo_actual < hora_fin:
        # Verificar si el slot está ocupado
        ocupado = False
        motivo_ocupado = None

        tiempo_slot_fin = tiempo_actual + timedelta(minutes=duracion_minutos)

        for cita in citas_dia:
            cita_fin = cita.fecha_hora_fin
            # Verificar solapamiento
            if (tiempo_actual < cita_fin and tiempo_slot_fin > cita.fecha_hora):
                ocupado = True
                motivo_ocupado = f"Ocupado: {cita.paciente.nombre_completo if cita.paciente else 'Cita existente'}"
                break

        slots.append(DisponibilidadSlot(
            fecha_hora=tiempo_actual,
            disponible=not ocupado,
            motivo=motivo_ocupado
        ))

        tiempo_actual += timedelta(minutes=30)

    return DisponibilidadResponse(
        profesional_id=profesional_id,
        fecha=fecha,
        slots=slots
    )


@router.get("/{cita_id}", response_model=CitaResponse)
async def get_cita(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene una cita por ID
    """
    cita = db.query(Cita).options(
        joinedload(Cita.paciente),
        joinedload(Cita.profesional)
    ).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    return cita


@router.post("", response_model=CitaResponse, status_code=status.HTTP_201_CREATED)
async def create_cita(
    cita_data: CitaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Crea una nueva cita

    Valida:
    - Que el paciente exista
    - Que el profesional exista
    - Que no haya conflicto de horarios
    - Que la fecha sea futura
    """
    # Verificar que el paciente existe
    paciente = db.query(Paciente).filter(Paciente.id == cita_data.paciente_id).first()
    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paciente con ID {cita_data.paciente_id} no encontrado"
        )

    # Verificar que el profesional existe
    profesional = db.query(Profesional).filter(Profesional.id == cita_data.profesional_id).first()
    if not profesional:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profesional con ID {cita_data.profesional_id} no encontrado"
        )

    # Verificar conflictos de horario
    conflicto = verificar_conflicto_cita(
        db=db,
        profesional_id=cita_data.profesional_id,
        fecha_hora=cita_data.fecha_hora,
        duracion_minutos=cita_data.duracion_minutos
    )

    if conflicto:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El profesional ya tiene una cita agendada a las {conflicto.fecha_hora.strftime('%H:%M')}"
        )

    # Crear la cita
    nueva_cita = Cita(
        **cita_data.dict(),
        estado=_EstadoCita.PENDIENTE,
        recordatorio_enviado=False
    )
    db.add(nueva_cita)
    db.commit()
    db.refresh(nueva_cita)

    # Recargar con las relaciones necesarias para CitaResponse
    nueva_cita = db.query(Cita).options(
        joinedload(Cita.paciente),
        joinedload(Cita.profesional)
    ).filter(Cita.id == nueva_cita.id).first()

    return nueva_cita


@router.put("/{cita_id}", response_model=CitaResponse)
async def update_cita(
    cita_id: int,
    cita_data: CitaUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Actualiza una cita existente

    Valida conflictos de horario si se cambia fecha/hora o duración
    """
    cita = db.query(Cita).options(
        joinedload(Cita.paciente),
        joinedload(Cita.profesional)
    ).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    # Si se está actualizando fecha_hora o duración, verificar conflictos
    if cita_data.fecha_hora or cita_data.duracion_minutos:
        nueva_fecha = cita_data.fecha_hora if cita_data.fecha_hora else cita.fecha_hora
        nueva_duracion = cita_data.duracion_minutos if cita_data.duracion_minutos else cita.duracion_minutos

        conflicto = verificar_conflicto_cita(
            db=db,
            profesional_id=cita.profesional_id,
            fecha_hora=nueva_fecha,
            duracion_minutos=nueva_duracion,
            cita_id=cita_id
        )

        if conflicto:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El profesional ya tiene una cita agendada a las {conflicto.fecha_hora.strftime('%H:%M')}"
            )

    # Actualizar solo los campos proporcionados
    update_data = cita_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(cita, field, value)

    db.commit()
    db.refresh(cita)

    return cita


@router.post("/{cita_id}/cancelar", response_model=CitaResponse)
async def cancelar_cita(
    cita_id: int,
    cancelacion_data: CitaCancelar,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Cancela una cita

    Registra el motivo de cancelación y el usuario que la canceló
    """
    cita = db.query(Cita).options(
        joinedload(Cita.paciente),
        joinedload(Cita.profesional)
    ).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    if not cita.puede_cancelarse:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta cita no puede ser cancelada (ya pasó o está en un estado final)"
        )

    cita.estado = _EstadoCita.CANCELADA
    cita.motivo_cancelacion = cancelacion_data.motivo_cancelacion
    cita.cancelado_por_id = current_user.id
    cita.fecha_cancelacion = utcnow()

    db.commit()
    db.refresh(cita)

    return cita


@router.post("/{cita_id}/confirmar", response_model=CitaResponse)
async def confirmar_cita(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Confirma una cita pendiente
    """
    cita = db.query(Cita).options(
        joinedload(Cita.paciente),
        joinedload(Cita.profesional)
    ).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    if cita.estado != _EstadoCita.PENDIENTE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se pueden confirmar citas pendientes"
        )

    cita.estado = _EstadoCita.CONFIRMADA
    db.commit()
    db.refresh(cita)

    return cita


@router.post("/{cita_id}/completar", response_model=CitaResponse)
async def completar_cita(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Marca una cita como completada
    """
    cita = db.query(Cita).options(
        joinedload(Cita.paciente),
        joinedload(Cita.profesional)
    ).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    if cita.estado not in [_EstadoCita.CONFIRMADA, _EstadoCita.EN_CURSO]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se pueden completar citas confirmadas o en curso"
        )

    cita.estado = _EstadoCita.COMPLETADA
    db.commit()
    db.refresh(cita)

    return cita


@router.post("/{cita_id}/marcar-no-asistio", response_model=CitaResponse)
async def marcar_no_asistio(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Marca una cita como no asistida

    Solo se puede marcar como no asistida si la cita estaba confirmada o pendiente
    """
    cita = db.query(Cita).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    if cita.estado not in [_EstadoCita.PENDIENTE, _EstadoCita.CONFIRMADA]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se pueden marcar como no asistidas las citas pendientes o confirmadas"
        )

    cita.estado = _EstadoCita.NO_ASISTIO
    db.commit()
    db.refresh(cita)

    return cita


@router.post("/{cita_id}/iniciar", response_model=CitaResponse)
async def iniciar_cita(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Marca una cita como en curso

    Solo se puede iniciar si la cita está confirmada
    """
    cita = db.query(Cita).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    if cita.estado != _EstadoCita.CONFIRMADA:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se pueden iniciar citas confirmadas"
        )

    cita.estado = _EstadoCita.EN_CURSO
    db.commit()
    db.refresh(cita)

    return cita


@router.delete("/{cita_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_cita(
    cita_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Elimina una cita permanentemente (usar con precaución)

    Es recomendable usar el endpoint de cancelar en lugar de eliminar
    """
    cita = db.query(Cita).filter(Cita.id == cita_id).first()

    if not cita:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cita con ID {cita_id} no encontrada"
        )

    db.delete(cita)
    db.commit()

    return None

