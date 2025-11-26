"""
Script para verificar el endpoint de estadísticas
"""
import requests

# Token de autenticación (ajustar según sea necesario)
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzY0MDQyMDAwfQ.test"

headers = {"Authorization": f"Bearer {token}"}

print("=" * 80)
print("VERIFICACIÓN DEL ENDPOINT /api/citas/estadisticas")
print("=" * 80)

try:
    response = requests.get("http://localhost:8000/api/citas/estadisticas", headers=headers)
    print(f"\nStatus Code: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print("\nRespuesta del endpoint:")
        print(f"  total: {data.get('total')}")
        print(f"  pendientes: {data.get('pendientes')}")
        print(f"  confirmadas: {data.get('confirmadas')}")
        print(f"  en_curso: {data.get('en_curso')}")
        print(f"  completadas: {data.get('completadas')}")
        print(f"  canceladas: {data.get('canceladas')}")
        print(f"  no_asistio: {data.get('no_asistio')}")
        print(f"  hoy: {data.get('hoy')}")
        print(f"  esta_semana: {data.get('esta_semana')}")
        print(f"  este_mes: {data.get('este_mes')}")
    else:
        print(f"\nError: {response.text}")

except Exception as e:
    print(f"\nError al hacer la petición: {e}")

print("\n" + "=" * 80)
