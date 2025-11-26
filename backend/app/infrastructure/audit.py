from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog
from fastapi import Request


def log_action(
    db: Session,
    usuario_id: int | None,
    accion: str,
    entidad: str,
    entidad_id: int | None = None,
    datos_anteriores: dict | None = None,
    datos_nuevos: dict | None = None,
    request: Request | None = None
) -> AuditLog:
    """
    Registra una acción en el audit trail.

    Args:
        db: Sesión de base de datos
        usuario_id: ID del usuario que realiza la acción
        accion: Tipo de acción (CREATE, READ, UPDATE, DELETE)
        entidad: Nombre de la entidad afectada
        entidad_id: ID de la entidad afectada
        datos_anteriores: Estado anterior de la entidad (para UPDATE/DELETE)
        datos_nuevos: Nuevo estado de la entidad (para CREATE/UPDATE)
        request: Request de FastAPI para extraer IP y User-Agent

    Returns:
        AuditLog: Registro de auditoría creado
    """
    ip = request.client.host if request and request.client else None
    user_agent = request.headers.get("user-agent") if request else None

    audit = AuditLog(
        usuario_id=usuario_id,
        accion=accion,
        entidad=entidad,
        entidad_id=entidad_id,
        datos_anteriores=datos_anteriores,
        datos_nuevos=datos_nuevos,
        ip_address=ip,
        user_agent=user_agent
    )
    db.add(audit)
    db.commit()
    db.refresh(audit)
    return audit
