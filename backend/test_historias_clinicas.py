"""
Suite de Tests para el módulo de Historias Clínicas
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

import requests
import json
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:8000"
TOKEN = None


def login():
    """Login para obtener token"""
    global TOKEN
    print("\n" + "="*60)
    print("LOGIN")
    print("="*60)

    # OAuth2PasswordRequestForm requiere application/x-www-form-urlencoded
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={
            "username": "admin@clinica.com",  # OAuth2 usa 'username' aunque sea email
            "password": "admin123"
        }
    )

    if response.status_code == 200:
        TOKEN = response.json()["access_token"]
        print(f"OK - Token obtenido: {TOKEN[:30]}...")
        return True
    else:
        print(f"ERROR - {response.status_code}: {response.text}")
        return False


def get_headers():
    """Headers con autenticación"""
    return {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }


def test_obtener_historia_clinica(paciente_id=1):
    """Test: Obtener historia clínica de un paciente"""
    print("\n" + "="*60)
    print(f"TEST: Obtener Historia Clínica - Paciente {paciente_id}")
    print("="*60)

    response = requests.get(
        f"{BASE_URL}/api/historias-clinicas/paciente/{paciente_id}",
        headers=get_headers()
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"OK - Historia Clínica ID: {data['id']}")
        print(f"     Paciente ID: {data['paciente_id']}")
        print(f"     Episodios: {len(data.get('episodios', []))}")
        return data
    else:
        print(f"ERROR: {response.text}")
        return None


def test_crear_evaluacion(episodio_id):
    """Test: Crear evaluación clínica"""
    print("\n" + "="*60)
    print(f"TEST: Crear Evaluación - Episodio {episodio_id}")
    print("="*60)

    evaluacion_data = {
        "episodio_id": episodio_id,
        "anamnesis": {
            "motivo_consulta": "Control periódico",
            "antecedentes_medicos": ["Hipertensión controlada"],
            "alergias": ["Penicilina"],
            "medicacion_actual": ["Enalapril 10mg"],
            "habitos": {
                "fumador": False,
                "bruxismo": True,
                "higiene_oral": "buena"
            }
        },
        "examen_clinico": {
            "extraoral": {
                "simetria_facial": "normal",
                "atm": "sin alteraciones"
            },
            "intraoral": {
                "mucosa": "normal",
                "lengua": "normal",
                "paladar": "normal"
            },
            "tejidos_blandos": {
                "encias": "inflamación leve",
                "frenillos": "normales"
            }
        },
        "signos_vitales": {
            "presion_arterial": "120/80",
            "frecuencia_cardiaca": 72,
            "temperatura": 36.5
        },
        "notas": "Paciente presenta buena higiene oral. Se recomienda continuar con controles periódicos."
    }

    response = requests.post(
        f"{BASE_URL}/api/historias-clinicas/evaluaciones",
        headers=get_headers(),
        json=evaluacion_data
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 201:
        data = response.json()
        print(f"OK - Evaluación creada ID: {data['id']}")
        return data
    else:
        print(f"ERROR: {response.text}")
        return None


def test_crear_odontograma(evaluacion_id):
    """Test: Crear odontograma"""
    print("\n" + "="*60)
    print(f"TEST: Crear Odontograma - Evaluación {evaluacion_id}")
    print("="*60)

    odontograma_data = {
        "evaluacion_id": evaluacion_id,
        "esquema": "FDI",
        "notas": "Odontograma inicial del paciente",
        "piezas": [
            {
                "pieza_codigo": "11",
                "estado": "sano",
                "caras": None,
                "observaciones": None
            },
            {
                "pieza_codigo": "16",
                "estado": "cariado",
                "caras": '{"oclusal": "caries"}',
                "observaciones": "Caries profunda en cara oclusal"
            },
            {
                "pieza_codigo": "26",
                "estado": "obturado",
                "caras": '{"oclusal": "obturacion"}',
                "observaciones": "Obturación en buen estado"
            }
        ]
    }

    response = requests.post(
        f"{BASE_URL}/api/historias-clinicas/odontogramas",
        headers=get_headers(),
        json=odontograma_data
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 201:
        data = response.json()
        print(f"OK - Odontograma creado ID: {data['id']}")
        print(f"     Piezas registradas: {len(data.get('piezas', []))}")
        return data
    else:
        print(f"ERROR: {response.text}")
        return None


def test_crear_diagnostico(episodio_id):
    """Test: Crear diagnóstico"""
    print("\n" + "="*60)
    print(f"TEST: Crear Diagnóstico - Episodio {episodio_id}")
    print("="*60)

    diagnostico_data = {
        "episodio_id": episodio_id,
        "diagnostico_codigo": "K02.1",
        "pieza_codigo": "16",
        "severidad": "moderada",
        "notas": "Caries de dentina en pieza 16"
    }

    response = requests.post(
        f"{BASE_URL}/api/historias-clinicas/diagnosticos",
        headers=get_headers(),
        json=diagnostico_data
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 201:
        data = response.json()
        print(f"OK - Diagnóstico creado ID: {data['id']}")
        print(f"     Código: {data['diagnostico_codigo']} - Pieza: {data['pieza_codigo']}")
        return data
    else:
        print(f"ERROR: {response.text}")
        return None


def test_crear_procedimiento(episodio_id):
    """Test: Crear procedimiento"""
    print("\n" + "="*60)
    print(f"TEST: Crear Procedimiento - Episodio {episodio_id}")
    print("="*60)

    procedimiento_data = {
        "episodio_id": episodio_id,
        "procedimiento_codigo": "OBTU002",
        "pieza_codigo": "16",
        "cantidad": 1,
        "estado": "pendiente",
        "precio": 4500.00,
        "notas": "Obturación con resina composite"
    }

    response = requests.post(
        f"{BASE_URL}/api/historias-clinicas/procedimientos",
        headers=get_headers(),
        json=procedimiento_data
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 201:
        data = response.json()
        print(f"OK - Procedimiento creado ID: {data['id']}")
        print(f"     Código: {data['procedimiento_codigo']} - Estado: {data['estado']}")
        print(f"     Precio: ${data['precio']}")
        return data
    else:
        print(f"ERROR: {response.text}")
        return None


def test_actualizar_procedimiento(procedimiento_id):
    """Test: Actualizar estado de procedimiento"""
    print("\n" + "="*60)
    print(f"TEST: Actualizar Procedimiento - ID {procedimiento_id}")
    print("="*60)

    update_data = {
        "estado": "completado",
        "notas": "Procedimiento completado satisfactoriamente"
    }

    response = requests.put(
        f"{BASE_URL}/api/historias-clinicas/procedimientos/{procedimiento_id}",
        headers=get_headers(),
        json=update_data
    )

    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"OK - Procedimiento actualizado")
        print(f"     Nuevo estado: {data['estado']}")
        return data
    else:
        print(f"ERROR: {response.text}")
        return None


def test_obtener_catalogos():
    """Test: Obtener catálogos"""
    print("\n" + "="*60)
    print("TEST: Obtener Catálogos")
    print("="*60)

    # Piezas
    response = requests.get(
        f"{BASE_URL}/api/historias-clinicas/catalogos/piezas",
        headers=get_headers()
    )
    if response.status_code == 200:
        piezas = response.json()
        print(f"OK - Piezas dentales: {len(piezas)} registros")
    else:
        print(f"ERROR obteniendo piezas: {response.text}")

    # Diagnósticos
    response = requests.get(
        f"{BASE_URL}/api/historias-clinicas/catalogos/diagnosticos",
        headers=get_headers()
    )
    if response.status_code == 200:
        diagnosticos = response.json()
        print(f"OK - Diagnósticos: {len(diagnosticos)} registros")
    else:
        print(f"ERROR obteniendo diagnósticos: {response.text}")

    # Procedimientos
    response = requests.get(
        f"{BASE_URL}/api/historias-clinicas/catalogos/procedimientos",
        headers=get_headers()
    )
    if response.status_code == 200:
        procedimientos = response.json()
        print(f"OK - Procedimientos: {len(procedimientos)} registros")
    else:
        print(f"ERROR obteniendo procedimientos: {response.text}")


def test_flujo_completo():
    """Test del flujo completo de historia clínica"""
    print("\n" + "="*70)
    print("SUITE DE TESTS - MÓDULO DE HISTORIAS CLÍNICAS ODONTOLÓGICAS")
    print("="*70)

    # 1. Login
    if not login():
        print("\nERROR: No se pudo autenticar")
        return

    # 2. Obtener catálogos
    test_obtener_catalogos()

    # 3. Obtener historia clínica del paciente 13 (creado por datos de prueba)
    historia = test_obtener_historia_clinica(paciente_id=13)
    if not historia:
        print("\nERROR: No se pudo obtener la historia clínica")
        return

    # Necesitamos un episodio para las pruebas
    # Si no hay episodios, deberíamos crear uno primero
    # Por simplicidad, asumimos que existe al menos un episodio

    if len(historia.get('episodios', [])) == 0:
        print("\nWARNING: No hay episodios. Se requiere crear uno primero desde la UI de citas")
        print("         Saltando pruebas que requieren episodio...")
        return

    episodio_id = historia['episodios'][0]['id']
    print(f"\n>>> Usando Episodio ID: {episodio_id}")

    # 4. Crear evaluación
    evaluacion = test_crear_evaluacion(episodio_id)
    if not evaluacion:
        print("\nERROR: No se pudo crear la evaluación")
        return

    # 5. Crear odontograma
    odontograma = test_crear_odontograma(evaluacion['id'])
    if not odontograma:
        print("\nERROR: No se pudo crear el odontograma")
        return

    # 6. Crear diagnóstico
    diagnostico = test_crear_diagnostico(episodio_id)
    if not diagnostico:
        print("\nERROR: No se pudo crear el diagnóstico")
        return

    # 7. Crear procedimiento
    procedimiento = test_crear_procedimiento(episodio_id)
    if not procedimiento:
        print("\nERROR: No se pudo crear el procedimiento")
        return

    # 8. Actualizar procedimiento
    test_actualizar_procedimiento(procedimiento['id'])

    # 9. Ver historia clínica completa actualizada
    print("\n" + "="*60)
    print("RESULTADO FINAL: Historia Clínica Completa")
    print("="*60)
    historia_final = test_obtener_historia_clinica(paciente_id=13)

    if historia_final:
        print(f"\nRESUMEN:")
        print(f"- Historia Clínica ID: {historia_final['id']}")
        print(f"- Paciente ID: {historia_final['paciente_id']}")
        print(f"- Total Episodios: {len(historia_final.get('episodios', []))}")

        for ep in historia_final.get('episodios', []):
            print(f"\n  Episodio {ep['id']}:")
            print(f"    - Fecha: {ep.get('fecha', 'N/A')}")
            print(f"    - Evaluación: {'Sí' if ep.get('evaluacion') else 'No'}")
            print(f"    - Diagnósticos: {len(ep.get('diagnosticos', []))}")
            print(f"    - Procedimientos: {len(ep.get('procedimientos', []))}")
            print(f"    - Anexos: {len(ep.get('anexos', []))}")

    print("\n" + "="*70)
    print("TESTS COMPLETADOS")
    print("="*70)


if __name__ == "__main__":
    test_flujo_completo()
