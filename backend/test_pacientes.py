import requests

BASE_URL = "http://127.0.0.1:5000/api/pacientes"  # Ajusta al puerto/host real

def listar_pacientes():
    response = requests.get(BASE_URL)
    if response.status_code == 200:
        print("✅ Pacientes obtenidos correctamente:")
        print(response.json())
    else:
        print(f"❌ Error {response.status_code}: {response.text}")

def crear_paciente():
    nuevo_paciente = {
        "nombre": "Juan Pérez",
        "dni": "12345678",
        "edad": 45
    }
    response = requests.post(BASE_URL, json=nuevo_paciente)
    if response.status_code == 201:
        print("✅ Paciente creado:")
        print(response.json())
    else:
        print(f"❌ Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    listar_pacientes()
    crear_paciente()
    listar_pacientes()
