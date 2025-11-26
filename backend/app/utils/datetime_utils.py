"""
Utilidades centralizadas para manejo de fechas y horas.

IMPORTANTE: datetime.utcnow() fue deprecado en Python 3.12 y removido en 3.13.
Este módulo centraliza el manejo de fechas UTC para facilitar mantenimiento.
"""
from datetime import datetime, timezone, timedelta
from typing import Optional


def utcnow() -> datetime:
    """
    Retorna la fecha/hora actual en UTC con timezone awareness.

    Reemplaza: datetime.utcnow() (deprecado en Python 3.12+)
    Usa: datetime.now(timezone.utc)

    Returns:
        datetime: Fecha/hora actual en UTC con timezone awareness
    """
    return datetime.now(timezone.utc)


def utc_from_timestamp(timestamp: float) -> datetime:
    """
    Convierte un timestamp UNIX a datetime UTC con timezone awareness.

    Args:
        timestamp: Timestamp UNIX (segundos desde epoch)

    Returns:
        datetime: Fecha/hora en UTC con timezone awareness
    """
    return datetime.fromtimestamp(timestamp, tz=timezone.utc)


def make_aware(dt: datetime, tz: timezone = timezone.utc) -> datetime:
    """
    Añade timezone awareness a un datetime naive.

    Args:
        dt: Datetime sin timezone
        tz: Timezone a aplicar (default: UTC)

    Returns:
        datetime: Datetime con timezone awareness
    """
    if dt.tzinfo is not None:
        return dt
    return dt.replace(tzinfo=tz)


def is_past(dt: datetime) -> bool:
    """
    Verifica si una fecha está en el pasado.

    Args:
        dt: Datetime a verificar

    Returns:
        bool: True si la fecha está en el pasado
    """
    now = utcnow()
    # Asegurar que ambos tengan timezone para comparación correcta
    if dt.tzinfo is None:
        dt = make_aware(dt)
    return dt < now


def is_future(dt: datetime) -> bool:
    """
    Verifica si una fecha está en el futuro.

    Args:
        dt: Datetime a verificar

    Returns:
        bool: True si la fecha está en el futuro
    """
    return not is_past(dt)


def add_minutes(dt: datetime, minutes: int) -> datetime:
    """
    Añade minutos a un datetime.

    Args:
        dt: Datetime base
        minutes: Minutos a añadir

    Returns:
        datetime: Datetime resultante
    """
    return dt + timedelta(minutes=minutes)


def add_days(dt: datetime, days: int) -> datetime:
    """
    Añade días a un datetime.

    Args:
        dt: Datetime base
        days: Días a añadir

    Returns:
        datetime: Datetime resultante
    """
    return dt + timedelta(days=days)


def time_until(dt: datetime) -> Optional[timedelta]:
    """
    Calcula el tiempo restante hasta una fecha.

    Args:
        dt: Datetime futuro

    Returns:
        timedelta: Tiempo restante, o None si la fecha ya pasó
    """
    now = utcnow()
    if dt.tzinfo is None:
        dt = make_aware(dt)

    if dt < now:
        return None
    return dt - now


def hours_until(dt: datetime) -> Optional[float]:
    """
    Calcula las horas restantes hasta una fecha.

    Args:
        dt: Datetime futuro

    Returns:
        float: Horas restantes, o None si la fecha ya pasó
    """
    delta = time_until(dt)
    if delta is None:
        return None
    return delta.total_seconds() / 3600
