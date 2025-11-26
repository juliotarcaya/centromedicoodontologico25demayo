"""
Script de debug para diagnosticar el error de creación de citas
"""
import sys
from datetime import datetime
from pathlib import Path

# Agregar el directorio backend al path
sys.path.insert(0, str(Path(__file__).parent))

from app.schemas.cita import CitaCreate
from pydantic import ValidationError
import json


def test_pydantic_validation():
    """Prueba la validación de Pydantic con los datos del frontend"""

    # Datos exactos que envía el frontend
    datos_frontend = {
        "paciente_id": 4,
        "profesional_id": 2,
        "fecha_hora": "2025-12-12T16:15:00",
        "duracion_minutos": 60,
        "motivo": "examen odontologico",
        "notas": "quiero saber cuantos parees osn 3 botas"
    }

    print("=" * 80)
    print("TEST 1: Validación de Pydantic")
    print("=" * 80)
    print(f"\nDatos de entrada:")
    print(json.dumps(datos_frontend, indent=2))

    try:
        # Intentar crear el objeto CitaCreate
        cita = CitaCreate(**datos_frontend)
        print(f"\nEXITO: CitaCreate validado correctamente")
        print(f"\nDatos validados:")
        print(f"  - paciente_id: {cita.paciente_id}")
        print(f"  - profesional_id: {cita.profesional_id}")
        print(f"  - fecha_hora: {cita.fecha_hora}")
        print(f"  - fecha_hora type: {type(cita.fecha_hora)}")
        print(f"  - duracion_minutos: {cita.duracion_minutos}")
        print(f"  - motivo: {cita.motivo}")
        print(f"  - notas: {cita.notas}")

        # Verificar el validator de fecha futura
        print(f"\nComparacion de fechas:")
        ahora_utc = datetime.utcnow()
        ahora_local = datetime.now()
        print(f"  - datetime.utcnow(): {ahora_utc}")
        print(f"  - datetime.now():    {ahora_local}")
        print(f"  - fecha_hora cita:   {cita.fecha_hora}")
        print(f"  - Tiene timezone?:   {cita.fecha_hora.tzinfo}")
        print(f"\n  - cita.fecha_hora < datetime.utcnow(): {cita.fecha_hora < ahora_utc}")
        print(f"  - cita.fecha_hora < datetime.now():    {cita.fecha_hora < ahora_local}")

        return cita

    except ValidationError as e:
        print(f"\nERROR de validacion de Pydantic:")
        print(json.dumps(e.errors(), indent=2))
        return None
    except Exception as e:
        print(f"\nERROR inesperado: {type(e).__name__}")
        print(f"   Mensaje: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def test_database_operation():
    """Prueba la operación en la base de datos"""
    from config.database import SessionLocal
    from app.models import Paciente, Profesional, Cita
    from app.routes.citas import verificar_conflicto_cita
    from datetime import timedelta

    print("\n" + "=" * 80)
    print("TEST 2: Operación de Base de Datos")
    print("=" * 80)

    db = SessionLocal()

    try:
        # Verificar que exista el paciente
        paciente = db.query(Paciente).filter(Paciente.id == 4).first()
        if paciente:
            print(f"\nPaciente encontrado: {paciente.nombre} {paciente.apellido}")
        else:
            print(f"\nPaciente ID 4 NO encontrado")
            return

        # Verificar que exista el profesional
        profesional = db.query(Profesional).filter(Profesional.id == 2).first()
        if profesional:
            print(f"Profesional encontrado: {profesional.matricula}")
        else:
            print(f"Profesional ID 2 NO encontrado")
            return

        # Probar verificación de conflictos
        print(f"\nVerificando conflictos de horario...")
        fecha_hora = datetime(2025, 12, 12, 16, 15)

        try:
            conflicto = verificar_conflicto_cita(
                db=db,
                profesional_id=2,
                fecha_hora=fecha_hora,
                duracion_minutos=60
            )

            if conflicto:
                print(f"Conflicto encontrado: Cita ID {conflicto.id} a las {conflicto.fecha_hora}")
            else:
                print(f"No hay conflictos de horario")

        except Exception as e:
            print(f"ERROR en verificar_conflicto_cita:")
            print(f"   Tipo: {type(e).__name__}")
            print(f"   Mensaje: {str(e)}")
            import traceback
            traceback.print_exc()

    finally:
        db.close()


def test_json_parsing():
    """Prueba el parsing de JSON tal como lo recibe FastAPI"""
    print("\n" + "=" * 80)
    print("TEST 3: Parsing JSON")
    print("=" * 80)

    json_str = '{"paciente_id": 4, "profesional_id": 2, "fecha_hora": "2025-12-12T16:15:00", "duracion_minutos": 60, "motivo": "examen odontologico", "notas": "test"}'

    try:
        datos = json.loads(json_str)
        print(f"\nJSON parseado correctamente:")
        print(json.dumps(datos, indent=2))

        # Ahora intentar validar con Pydantic
        cita = CitaCreate(**datos)
        print(f"\nPydantic valido correctamente los datos del JSON")

    except Exception as e:
        print(f"\nERROR: {type(e).__name__}")
        print(f"   Mensaje: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\nDIAGNOSTICO DE ERROR EN CREACION DE CITAS")
    print("=" * 80)

    # Test 1: Validación Pydantic
    cita_obj = test_pydantic_validation()

    # Test 2: JSON parsing
    test_json_parsing()

    # Test 3: Base de datos (solo si Pydantic pasó)
    if cita_obj:
        test_database_operation()

    print("\n" + "=" * 80)
    print("FIN DEL DIAGNÓSTICO")
    print("=" * 80)
