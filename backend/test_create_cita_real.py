"""
Prueba de creacion real de cita simulando el endpoint exacto
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from datetime import datetime
from config.database import SessionLocal
from app.models import Cita, Paciente, Profesional
from app.schemas import CitaCreate

def test_create_cita():
    """Simula exactamente lo que hace el endpoint create_cita"""
    db = SessionLocal()

    try:
        print("=" * 80)
        print("SIMULACION EXACTA DEL ENDPOINT create_cita")
        print("=" * 80)

        # Datos exactos del frontend
        cita_data = CitaCreate(
            paciente_id=4,
            profesional_id=2,
            fecha_hora=datetime(2026, 1, 15, 14, 30),
            duracion_minutos=60,
            motivo="test",
            notas="test"
        )

        print(f"\n1. CitaCreate validado:")
        print(f"   - paciente_id: {cita_data.paciente_id}")
        print(f"   - profesional_id: {cita_data.profesional_id}")
        print(f"   - fecha_hora: {cita_data.fecha_hora}")
        print(f"   - duracion_minutos: {cita_data.duracion_minutos}")

        # Verificar paciente
        paciente = db.query(Paciente).filter(Paciente.id == cita_data.paciente_id).first()
        print(f"\n2. Paciente verificado: {paciente.nombre if paciente else 'NO ENCONTRADO'}")

        # Verificar profesional
        profesional = db.query(Profesional).filter(Profesional.id == cita_data.profesional_id).first()
        print(f"3. Profesional verificado: {profesional.matricula if profesional else 'NO ENCONTRADO'}")

        # AQUI ESTA LA LINEA PROBLEMATICA
        print(f"\n4. Creando Cita con: Cita(**cita_data.dict())")
        print(f"   Dict: {cita_data.dict()}")

        try:
            nueva_cita = Cita(**cita_data.dict())
            print(f"   EXITO: Objeto Cita creado en memoria")
            print(f"   - ID: {nueva_cita.id}")
            print(f"   - estado: {nueva_cita.estado}")
            print(f"   - recordatorio_enviado: {nueva_cita.recordatorio_enviado}")

            print(f"\n5. Agregando a la sesion...")
            db.add(nueva_cita)

            print(f"6. Haciendo commit...")
            db.commit()

            print(f"7. Haciendo refresh...")
            db.refresh(nueva_cita)

            print(f"\nEXITO TOTAL!")
            print(f"Cita creada con ID: {nueva_cita.id}")
            print(f"Estado: {nueva_cita.estado}")
            print(f"Fecha/Hora: {nueva_cita.fecha_hora}")

            return nueva_cita

        except Exception as e:
            print(f"\nERROR al crear/guardar Cita:")
            print(f"Tipo: {type(e).__name__}")
            print(f"Mensaje: {str(e)}")

            import traceback
            print(f"\nTraceback completo:")
            traceback.print_exc()

            db.rollback()
            return None

    finally:
        db.close()


if __name__ == "__main__":
    test_create_cita()
