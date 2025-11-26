"""
Servicio de Estadísticas para Dashboard
Proporciona métricas y KPIs del sistema
"""
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, extract
from app.models import (
    Paciente, Cita, HistoriaClinica, Episodio,
    EpisodioProcedimiento, EpisodioDiagnostico,
    ProcedimientoCatalogo, DiagnosticoCatalogo
)


class EstadisticasService:
    """Servicio para cálculo de estadísticas del sistema"""

    def __init__(self, db: Session):
        self.db = db

    def get_estadisticas_generales(self) -> Dict[str, Any]:
        """Obtener estadísticas generales del sistema"""

        # Total de pacientes
        total_pacientes = self.db.query(func.count(Paciente.id)).scalar()
        pacientes_activos = self.db.query(func.count(Paciente.id)).filter(
            Paciente.activo == True
        ).scalar()

        # Total de citas
        total_citas = self.db.query(func.count(Cita.id)).scalar()

        # Citas por estado
        citas_pendientes = self.db.query(func.count(Cita.id)).filter(
            Cita.estado == 'PENDIENTE'
        ).scalar()

        citas_completadas = self.db.query(func.count(Cita.id)).filter(
            Cita.estado == 'COMPLETADA'
        ).scalar()

        # Citas para hoy
        hoy = datetime.now().date()
        citas_hoy = self.db.query(func.count(Cita.id)).filter(
            func.date(Cita.fecha_hora) == hoy
        ).scalar()

        # Total de historias clínicas
        total_historias = self.db.query(func.count(HistoriaClinica.id)).scalar()

        # Total de procedimientos
        total_procedimientos = self.db.query(func.count(EpisodioProcedimiento.id)).scalar()

        procedimientos_completados = self.db.query(func.count(EpisodioProcedimiento.id)).filter(
            EpisodioProcedimiento.estado == 'completado'
        ).scalar()

        procedimientos_pendientes = self.db.query(func.count(EpisodioProcedimiento.id)).filter(
            EpisodioProcedimiento.estado == 'pendiente'
        ).scalar()

        return {
            "pacientes": {
                "total": total_pacientes or 0,
                "activos": pacientes_activos or 0,
                "inactivos": (total_pacientes or 0) - (pacientes_activos or 0)
            },
            "citas": {
                "total": total_citas or 0,
                "pendientes": citas_pendientes or 0,
                "completadas": citas_completadas or 0
            },
            "citas_hoy": citas_hoy or 0,
            "historias_clinicas": {
                "total": total_historias or 0
            },
            "procedimientos": {
                "total": total_procedimientos or 0,
                "completados": procedimientos_completados or 0,
                "pendientes": procedimientos_pendientes or 0
            }
        }

    def get_estadisticas_periodo(
        self,
        fecha_inicio: Optional[datetime] = None,
        fecha_fin: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Obtener estadísticas de un período específico"""

        # Si no se especifica, usar último mes
        if not fecha_fin:
            fecha_fin = datetime.now()
        if not fecha_inicio:
            fecha_inicio = fecha_fin - timedelta(days=30)

        # Pacientes nuevos en el período
        try:
            pacientes_nuevos = self.db.query(func.count(Paciente.id)).filter(
                and_(
                    Paciente.creado_en >= fecha_inicio,
                    Paciente.creado_en <= fecha_fin
                )
            ).scalar()
        except Exception:
            pacientes_nuevos = 0

        # Citas en el período
        citas_periodo = self.db.query(func.count(Cita.id)).filter(
            and_(
                Cita.fecha_hora >= fecha_inicio,
                Cita.fecha_hora <= fecha_fin
            )
        ).scalar()

        # Procedimientos completados en el período - sin filtro de fecha si la columna no existe
        try:
            procedimientos_periodo = self.db.query(func.count(EpisodioProcedimiento.id)).filter(
                and_(
                    EpisodioProcedimiento.creado_en >= fecha_inicio,
                    EpisodioProcedimiento.creado_en <= fecha_fin
                )
            ).scalar()
        except Exception:
            # Si la columna creado_en no existe, contar todos
            procedimientos_periodo = self.db.query(func.count(EpisodioProcedimiento.id)).scalar()

        return {
            "periodo": {
                "inicio": fecha_inicio.isoformat(),
                "fin": fecha_fin.isoformat()
            },
            "pacientes_nuevos": pacientes_nuevos or 0,
            "citas_realizadas": citas_periodo or 0,
            "procedimientos_realizados": procedimientos_periodo or 0
        }

    def get_top_procedimientos(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Obtener los procedimientos más realizados"""

        resultados = self.db.query(
            EpisodioProcedimiento.procedimiento_codigo,
            func.count(EpisodioProcedimiento.id).label('cantidad')
        ).group_by(
            EpisodioProcedimiento.procedimiento_codigo
        ).order_by(
            func.count(EpisodioProcedimiento.id).desc()
        ).limit(limit).all()

        # Enriquecer con información del catálogo
        top_procedimientos = []
        for codigo, cantidad in resultados:
            procedimiento = self.db.query(ProcedimientoCatalogo).filter(
                ProcedimientoCatalogo.codigo == codigo
            ).first()

            top_procedimientos.append({
                "codigo": codigo,
                "nombre": procedimiento.nombre if procedimiento else "Desconocido",
                "cantidad": cantidad
            })

        return top_procedimientos

    def get_top_diagnosticos(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Obtener los diagnósticos más frecuentes"""

        resultados = self.db.query(
            EpisodioDiagnostico.diagnostico_codigo,
            func.count(EpisodioDiagnostico.id).label('cantidad')
        ).group_by(
            EpisodioDiagnostico.diagnostico_codigo
        ).order_by(
            func.count(EpisodioDiagnostico.id).desc()
        ).limit(limit).all()

        # Enriquecer con información del catálogo
        top_diagnosticos = []
        for codigo, cantidad in resultados:
            diagnostico = self.db.query(DiagnosticoCatalogo).filter(
                DiagnosticoCatalogo.codigo == codigo
            ).first()

            top_diagnosticos.append({
                "codigo": codigo,
                "nombre": diagnostico.nombre if diagnostico else "Desconocido",
                "cantidad": cantidad
            })

        return top_diagnosticos

    def get_ingresos_estimados(
        self,
        fecha_inicio: Optional[datetime] = None,
        fecha_fin: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Calcular ingresos estimados por procedimientos"""

        if not fecha_fin:
            fecha_fin = datetime.now()
        if not fecha_inicio:
            fecha_inicio = fecha_fin - timedelta(days=30)

        # Sumar precios de procedimientos completados
        # Sin filtro de fecha si la columna no existe
        try:
            query = self.db.query(
                func.sum(EpisodioProcedimiento.precio).label('total')
            ).filter(
                and_(
                    EpisodioProcedimiento.estado == 'completado',
                    EpisodioProcedimiento.creado_en >= fecha_inicio,
                    EpisodioProcedimiento.creado_en <= fecha_fin
                )
            )
            total_completados = query.scalar() or 0
        except Exception:
            # Si la columna creado_en no existe, contar todos los completados
            query = self.db.query(
                func.sum(EpisodioProcedimiento.precio).label('total')
            ).filter(
                EpisodioProcedimiento.estado == 'completado'
            )
            total_completados = query.scalar() or 0

        # Sumar precios de procedimientos pendientes
        query_pendientes = self.db.query(
            func.sum(EpisodioProcedimiento.precio).label('total')
        ).filter(
            EpisodioProcedimiento.estado == 'pendiente'
        )

        total_pendientes = query_pendientes.scalar() or 0

        return {
            "periodo": {
                "inicio": fecha_inicio.isoformat(),
                "fin": fecha_fin.isoformat()
            },
            "ingresos_completados": float(total_completados),
            "ingresos_pendientes": float(total_pendientes),
            "total_estimado": float(total_completados + total_pendientes)
        }

    def get_citas_por_mes(self, anio: Optional[int] = None) -> List[Dict[str, Any]]:
        """Obtener cantidad de citas agrupadas por mes"""

        if not anio:
            anio = datetime.now().year

        resultados = self.db.query(
            extract('month', Cita.fecha_hora).label('mes'),
            func.count(Cita.id).label('cantidad')
        ).filter(
            extract('year', Cita.fecha_hora) == anio
        ).group_by(
            extract('month', Cita.fecha_hora)
        ).order_by(
            extract('month', Cita.fecha_hora)
        ).all()

        meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

        citas_por_mes = []
        for mes, cantidad in resultados:
            citas_por_mes.append({
                "mes": meses[int(mes) - 1],
                "mes_numero": int(mes),
                "cantidad": cantidad
            })

        return citas_por_mes
