"""Script simple para probar creación de cita"""
import requests
import json

# Login
print("=== Login ==")
login_resp = requests.post(
    "http://localhost:8000/api/auth/login",
    data={"username": "admin@clinica.com", "password": "admin123"}
)
print(f"Status: {login_resp.status_code}")

if login_resp.status_code != 200:
    print(f"Error en login: {login_resp.text}")
    exit(1)

token = login_resp.json()["access_token"]
print(f"Token obtenido: {token[:30]}...")

# Crear cita
print("\n=== Creando cita ===")
cita_data = {
    "paciente_id": 2,
    "profesional_id": 1,
    "fecha_hora": "2025-12-15T10:00:00",
    "duracion_minutos": 30,
    "motivo": "Control odontológico",
    "notas": "Prueba después del fix"
}

print(f"Datos: {json.dumps(cita_data, indent=2)}")

cita_resp = requests.post(
    "http://localhost:8000/api/citas",
    json=cita_data,
    headers={"Authorization": f"Bearer {token}"}
)

print(f"\nStatus: {cita_resp.status_code}")
print(f"Respuesta:\n{json.dumps(cita_resp.json(), indent=2, ensure_ascii=False)}")

if cita_resp.status_code == 201:
    print("\n✓✓✓ CITA CREADA EXITOSAMENTE ✓✓✓")
else:
    print(f"\n✗✗✗ ERROR: {cita_resp.status_code} ✗✗✗")
