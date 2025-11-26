import os
import pymysql
import requests

BASE_URL = "http://127.0.0.1:5000/api/pacientes"  # Ajusta al puerto/host real

def test_connection():
    """Prueba la conexión a la base de datos"""
    db_host = os.getenv('DB_HOST')
    db_port = int(os.getenv('DB_PORT', 3306))
    db_user = os.getenv('DB_USER')
    db_password = os.getenv('DB_PASSWORD')
    db_name = os.getenv('DB_NAME')

    try:
        conn = pymysql.connect(
            host=db_host,
            port=db_port,
            user=db_user,
            password=db_password,
            database=db_name
        )
        print("✅ Conexión a la base de datos exitosa")
        conn.close()
    except Exception as e:
        print(f"❌ Error de conexión a la base de datos: {e}")

def listar_pacientes():
    """Prueba GET al endpoint de pacientes"""
    try:
        response = requests.get(BASE_URL)
        if response.status_code == 200:
            print("✅ Pacientes obtenidos correctamente:")
            print(response.json())
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"❌ Error al conectar con el endpoint: {e}")

def crear_paciente():
    """Prueba POST al endpoint de pacientes"""
    nuevo_paciente = {
        "nombre": "Juan Pérez",
        "dni": "12345678",
        "edad": 45
    }
    try:
        response = requests.post(BASE_URL, json=nuevo_paciente)
        if response.status_code in (200, 201):
            print("✅ Paciente creado:")
            print(response.json())
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"❌ Error al conectar con el endpoint: {e}")

if __name__ == "__main__":
    print("=== Paso 1: Probar conexión a la base de datos ===")
    test_connection()

    print("\n=== Paso 2: Listar pacientes ===")
    listar_pacientes()

    print("\n=== Paso 3: Crear paciente ===")
    crear_paciente()

    print("\n=== Paso 4: Listar pacientes nuevamente ===")
    listar_pacientes()
