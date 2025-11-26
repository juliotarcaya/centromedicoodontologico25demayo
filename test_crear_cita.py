"""
Script de prueba para crear una cita y capturar errores
"""
import sys
sys.path.append('backend')

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from config.database import SessionLocal, engine
from app.models import Cita, Paciente, Profesional, EstadoCita

def test_crear_cita():
    db = SessionLocal()
    try:
        # Verificar que existan pacientes y profesionales
        print("=== Verificando datos existentes ===")
        pacientes = db.query(Paciente).limit(5).all()
        print(f"Pacientes disponibles: {len(pacientes)}")
        for p in pacientes:
            print(f"  - ID: {p.id}, Nombre: {p.nombre} {p.apellido}")

        profesionales = db.query(Profesional).limit(5).all()
        print(f"\nProfesionales disponibles: {len(profesionales)}")
        for prof in profesionales:
            print(f"  - ID: {prof.id}, Matrícula: {prof.matricula}")

        if not pacientes or not profesionales:
            print("\nERROR: No hay pacientes o profesionales en la BD")
            return

        # Intentar crear una cita
        print("\n=== Intentando crear cita ===")
        fecha_futura = datetime.utcnow() + timedelta(days=7)

        nueva_cita = Cita(
            paciente_id=pacientes[0].id,
            profesional_id=profesionales[0].id,
            fecha_hora=fecha_futura,
            duracion_minutos=30,
            motivo="Control odontológico",
            notas="Prueba de creación de cita",
            estado=EstadoCita.PENDIENTE,
            recordatorio_enviado=False
        )

        print(f"Cita a crear:")
        print(f"  - Paciente ID: {nueva_cita.paciente_id}")
        print(f"  - Profesional ID: {nueva_cita.profesional_id}")
        print(f"  - Fecha/Hora: {nueva_cita.fecha_hora}")
        print(f"  - Duración: {nueva_cita.duracion_minutos} min")
        print(f"  - Estado: {nueva_cita.estado}")

        db.add(nueva_cita)
        db.commit()
        db.refresh(nueva_cita)

        print(f"\n✓ Cita creada exitosamente con ID: {nueva_cita.id}")

    except Exception as e:
        print(f"\n✗ ERROR al crear cita:")
        print(f"  Tipo: {type(e).__name__}")
        print(f"  Mensaje: {str(e)}")

        # Detalles adicionales si es error de SQLAlchemy
        if hasattr(e, 'orig'):
            print(f"  Error original: {e.orig}")

        import traceback
        print("\nTraceback completo:")
        traceback.print_exc()

        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_crear_cita()
