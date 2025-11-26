"""
Script de prueba para crear cita a través de la API
Captura el error específico
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from fastapi.testclient import TestClient
from backend.main import app
from datetime import datetime, timedelta

client = TestClient(app)

# Primero hacer login
login_response = client.post(
    "/api/auth/login",
    data={
        "username": "admin@clinica.com",
        "password": "admin123"
    }
)

if login_response.status_code != 200:
    print(f"Error en login: {login_response.json()}")
    sys.exit(1)

token = login_response.json()["access_token"]
print(f"Login exitoso, token obtenido")

# Intentar crear cita
fecha_futura = (datetime.utcnow() + timedelta(days=7)).isoformat()

cita_data = {
    "paciente_id": 2,
    "profesional_id": 1,
    "fecha_hora": fecha_futura,
    "duracion_minutos": 30,
    "motivo": "Control odontologico",
    "notas": "Prueba desde API"
}

print(f"\nIntentando crear cita:")
print(f"  Datos: {cita_data}")

response = client.post(
    "/api/citas",
    json=cita_data,
    headers={"Authorization": f"Bearer {token}"}
)

print(f"\nRespuesta:")
print(f"  Status Code: {response.status_code}")
print(f"  Body: {response.json()}")

if response.status_code == 201:
    print("\nCita creada exitosamente!")
else:
    print(f"\nERROR al crear cita")
