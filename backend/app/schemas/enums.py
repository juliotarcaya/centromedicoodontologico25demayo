"""
Enumeraciones para validación de datos del módulo de historias clínicas
"""
from enum import Enum


class TipoAnexo(str, Enum):
    """Tipos de anexos permitidos"""
    RADIOGRAFIA = "radiografia"
    FOTOGRAFIA = "fotografia"
    TOMOGRAFIA = "tomografia"
    DOCUMENTO = "documento"


class EstadoProcedimiento(str, Enum):
    """Estados de un procedimiento odontológico"""
    PENDIENTE = "pendiente"
    EN_PROCESO = "en_proceso"
    COMPLETADO = "completado"
    CANCELADO = "cancelado"


class Severidad(str, Enum):
    """Niveles de severidad para diagnósticos"""
    LEVE = "leve"
    MODERADA = "moderada"
    SEVERA = "severa"


class EstadoPieza(str, Enum):
    """Estados posibles de una pieza dental"""
    SANO = "sano"
    CARIADO = "cariado"
    OBTURADO = "obturado"
    CORONA = "corona"
    AUSENTE = "ausente"
    IMPLANTE = "implante"
    PROTESIS = "protesis"
    ENDODONCIA = "endodoncia"


class EsquemaOdontograma(str, Enum):
    """Esquemas de numeración dental"""
    FDI = "FDI"
    UNIVERSAL = "Universal"
    PALMER = "Palmer"


class EstadoEpisodio(str, Enum):
    """Estados posibles de un episodio clínico"""
    ACTIVO = "activo"
    COMPLETADO = "completado"
    CANCELADO = "cancelado"
