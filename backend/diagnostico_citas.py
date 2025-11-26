"""
Script de diagnóstico para problemas de citas
Investiga:
1. Por qué la estadística 'en_curso' retorna 0
2. Por qué el filtro 'HOY' trae fechas incorrectas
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

def main():
    db = SessionLocal()

    print("=" * 80)
    print("DIAGNÓSTICO DE PROBLEMAS EN SISTEMA DE CITAS")
    print("=" * 80)
    print()

    # 1. Verificar conteo de citas por estado
    print("1. ANÁLISIS DE ESTADOS DE CITAS")
    print("-" * 80)

    # Contar todas las citas
    total_citas = db.query(Cita).count()
    print(f"Total de citas en la base de datos: {total_citas}")
    print()

    # Contar por cada estado
    print("Conteo por estado:")
    for estado in _EstadoCita:
        count = db.query(Cita).filter(Cita.estado == estado).count()
        print(f"  - {estado.value}: {count}")
    print()

    # Verificar específicamente EN_CURSO
    print("Verificación específica de EN_CURSO:")
    citas_en_curso = db.query(Cita).filter(Cita.estado == _EstadoCita.EN_CURSO).all()
    print(f"  Total encontradas: {len(citas_en_curso)}")

    if citas_en_curso:
        print("  Detalles de citas EN_CURSO:")
        for cita in citas_en_curso:
            print(f"    - ID: {cita.id}, Estado DB: {cita.estado}, Fecha: {cita.fecha_hora}")
    else:
        print("  ¡No hay citas con estado EN_CURSO en la base de datos!")

    # Verificar estados como están almacenados en la BD
    print("\nVerificación de valores RAW en la base de datos:")
    raw_estados = db.query(Cita.estado, func.count(Cita.id)).group_by(Cita.estado).all()
    for estado, count in raw_estados:
        print(f"  - '{estado}': {count}")
    print()

    # 2. Verificar filtro de fecha HOY
    print("2. ANÁLISIS DEL FILTRO 'HOY'")
    print("-" * 80)

    hoy = datetime.now().date()
    print(f"Fecha actual del sistema (hoy): {hoy}")
    print()

    # Consulta tal como está en el endpoint /estadisticas
    count_hoy = db.query(Cita).filter(func.date(Cita.fecha_hora) == hoy).count()
    print(f"Citas con fecha HOY según endpoint /estadisticas: {count_hoy}")

    # Obtener todas las citas y verificar sus fechas
    print("\nTodas las citas en la base de datos con sus fechas:")
    todas_citas = db.query(Cita).order_by(Cita.fecha_hora.desc()).all()

    for cita in todas_citas:
        fecha_cita = cita.fecha_hora.date() if cita.fecha_hora else None
        es_hoy = "SÍ" if fecha_cita == hoy else "NO"
        print(f"  - ID: {cita.id}, Fecha: {cita.fecha_hora}, Es HOY: {es_hoy}, Estado: {cita.estado}")
    print()

    # Consulta tal como se hace en GET /api/citas con filtros de fecha
    print("3. ANÁLISIS DEL FILTRO DE FECHA EN GET /api/citas")
    print("-" * 80)

    # Simular lo que hace el frontend cuando hace clic en "HOY"
    fecha_desde = datetime.combine(hoy, datetime.min.time())
    fecha_hasta = datetime.combine(hoy, datetime.max.time())

    print(f"fecha_desde: {fecha_desde}")
    print(f"fecha_hasta: {fecha_hasta}")
    print()

    # Query como en el endpoint GET /api/citas
    citas_filtradas = db.query(Cita).filter(
        Cita.fecha_hora >= fecha_desde,
        Cita.fecha_hora <= fecha_hasta
    ).all()

    print(f"Citas encontradas con el filtro de fecha: {len(citas_filtradas)}")
    if citas_filtradas:
        print("Detalles:")
        for cita in citas_filtradas:
            print(f"  - ID: {cita.id}, Fecha: {cita.fecha_hora}, Estado: {cita.estado}")
    else:
        print("  ¡No se encontraron citas para HOY!")

    print()
    print("=" * 80)
    print("FIN DEL DIAGNÓSTICO")
    print("=" * 80)

    db.close()

if __name__ == "__main__":
    main()
