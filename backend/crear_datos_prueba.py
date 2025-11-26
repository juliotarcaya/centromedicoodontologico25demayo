"""
Script para crear datos de prueba en la base de datos
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy.orm import Session
from config.database import SessionLocal
from app.models import Paciente, Profesional, Usuario, Cita, Episodio
from datetime import datetime, timedelta

def crear_datos_prueba():
    """Crea datos de prueba necesarios para testing"""
    db: Session = SessionLocal()

    try:
        print("="*60)
        print("CREANDO DATOS DE PRUEBA")
        print("="*60)

        # 1. Verificar si ya existe el paciente de prueba
        paciente = db.query(Paciente).filter(Paciente.documento == "12345678").first()

        if not paciente:
            print("\n[1/5] Creando paciente de prueba...")
            paciente = Paciente(
                tipo_documento="DNI",
                documento="12345678",
                nombre="Juan",
                apellido="Pérez",
                fecha_nacimiento=datetime(1985, 5, 15),
                sexo="M",
                email="juan.perez@email.com",
                telefono="1234567890",
                direccion="Calle Falsa 123",
                ciudad="Buenos Aires",
                provincia="Buenos Aires",
                activo=True
            )
            db.add(paciente)
            db.flush()
            print(f"   OK - Paciente creado - ID: {paciente.id}")
        else:
            print(f"\n[1/5] Paciente ya existe - ID: {paciente.id}")

        # 2. Verificar si existe profesional
        profesional = db.query(Profesional).first()
        if not profesional:
            print("\n[2/5] ERROR: No hay profesionales en la base de datos")
            print("   Necesitas crear al menos un profesional desde la UI")
            return
        else:
            print(f"\n[2/5] Profesional encontrado - ID: {profesional.id}")

        # 3. Crear una cita para el paciente
        cita_existente = db.query(Cita).filter(
            Cita.paciente_id == paciente.id,
            Cita.estado == "COMPLETADA"
        ).first()

        if not cita_existente:
            print("\n[3/5] Creando cita de prueba...")
            cita = Cita(
                paciente_id=paciente.id,
                profesional_id=profesional.id,
                fecha_hora=datetime.now() - timedelta(days=1),
                duracion_minutos=30,
                motivo="Control general",
                estado="COMPLETADA"
            )
            db.add(cita)
            db.flush()
            print(f"   OK - Cita creada - ID: {cita.id}")
        else:
            cita = cita_existente
            print(f"\n[3/5] Cita ya existe - ID: {cita.id}")

        # 4. Crear episodio (necesario para la evaluación)
        print("\n[4/5] Creando episodio de prueba...")
        # Primero crear la historia clínica si no existe
        from app.models import HistoriaClinica
        historia = db.query(HistoriaClinica).filter(
            HistoriaClinica.paciente_id == paciente.id
        ).first()

        if not historia:
            historia = HistoriaClinica(paciente_id=paciente.id)
            db.add(historia)
            db.flush()
            print(f"   OK - Historia Clinica creada - ID: {historia.id}")
        else:
            print(f"   Historia clinica ya existe - ID: {historia.id}")

        # Crear episodio directamente (evitando problemas con BaseModel)
        episodio = Episodio(
            historia_id=historia.id,
            profesional_id=profesional.id,
            fecha=cita.fecha_hora,
            motivo="Control general",
            estado="abierto"
        )
        db.add(episodio)
        db.flush()
        print(f"   OK - Episodio creado - ID: {episodio.id}")

        # 5. Commit de todos los cambios
        print("\n[5/5] Guardando cambios en la base de datos...")
        db.commit()
        print("   OK - Cambios guardados correctamente")

        print("\n" + "="*60)
        print("DATOS DE PRUEBA CREADOS EXITOSAMENTE")
        print("="*60)
        print(f"\nPaciente ID: {paciente.id}")
        print(f"Cita ID: {cita.id}")
        print(f"Episodio ID: {episodio.id}")
        print("\nPuedes ejecutar ahora: python test_historias_clinicas.py")

    except Exception as e:
        print(f"\nERROR: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    crear_datos_prueba()
