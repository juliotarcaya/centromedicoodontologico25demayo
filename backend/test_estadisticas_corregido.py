"""
Script de prueba para verificar que las correcciones funcionan
"""
import sys
from pathlib import Path

# Agregar el directorio backend al path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from datetime import datetime, date
from sqlalchemy import func
from config.database import SessionLocal
from app.models import Cita
from app.models.cita import EstadoCita as _EstadoCita

def test_estadisticas():
    """Prueba el endpoint de estadísticas simulado"""
    db = SessionLocal()

    print("=" * 80)
    print("PRUEBA DE CORRECCIÓN - ESTADÍSTICAS DE CITAS")
    print("=" * 80)
    print()

    hoy = datetime.now().date()
    inicio_semana = hoy - timedelta(days=hoy.weekday())
    inicio_mes = hoy.replace(day=1)

    # Simular lo que hace el endpoint /estadisticas
    estadisticas = {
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

    print("ESTADÍSTICAS CALCULADAS:")
    print("-" * 80)
    for key, value in estadisticas.items():
        print(f"  {key}: {value}")

    print()
    print("VERIFICACIÓN DEL CAMPO 'en_curso':")
    print("-" * 80)

    if estadisticas['en_curso'] == 2:
        print("  ✓ CORRECTO: El campo 'en_curso' muestra 2 citas (esperado)")
    else:
        print(f"  ✗ ERROR: El campo 'en_curso' muestra {estadisticas['en_curso']} (esperado: 2)")

    print()
    print("VERIFICACIÓN DEL CAMPO 'hoy':")
    print("-" * 80)
    print(f"  Fecha actual: {hoy}")
    print(f"  Citas para hoy: {estadisticas['hoy']}")

    # Listar las citas de hoy
    citas_hoy = db.query(Cita).filter(func.date(Cita.fecha_hora) == hoy).all()
    if citas_hoy:
        print(f"  Detalles de las {len(citas_hoy)} cita(s) de hoy:")
        for cita in citas_hoy:
            print(f"    - ID: {cita.id}, Fecha: {cita.fecha_hora}, Estado: {cita.estado.value}")
    else:
        print("  No hay citas para hoy")

    print()
    print("=" * 80)
    print("FIN DE LA PRUEBA")
    print("=" * 80)

    db.close()

if __name__ == "__main__":
    from datetime import timedelta
    test_estadisticas()
