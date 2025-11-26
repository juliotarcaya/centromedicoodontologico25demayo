"""
Script para verificar que el endpoint /api/citas/estadisticas
retorna correctamente el campo en_curso
"""
import requests
import json

def test_estadisticas_endpoint():
    """Prueba el endpoint de estadísticas"""

    # URL del endpoint
    url = "http://localhost:8000/api/citas/estadisticas"

    # Solicitar token (debes ajustar estas credenciales si son diferentes)
    login_url = "http://localhost:8000/api/auth/login"
    login_data = {
        "username": "admin@clinica.com",  # Ajusta según tus credenciales
        "password": "admin123"  # Ajusta según tus credenciales
    }

    try:
        # Obtener token
        print("Intentando autenticar...")
        login_response = requests.post(login_url, data=login_data)

        if login_response.status_code == 200:
            token_data = login_response.json()
            token = token_data.get("access_token")
            print(f"Autenticación exitosa. Token: {token[:20]}...")

            # Hacer petición al endpoint de estadísticas
            headers = {
                "Authorization": f"Bearer {token}"
            }

            print("\nConsultando endpoint de estadísticas...")
            response = requests.get(url, headers=headers)

            if response.status_code == 200:
                estadisticas = response.json()

                print("\n=== RESPUESTA DEL ENDPOINT ===")
                print(json.dumps(estadisticas, indent=2, ensure_ascii=False))

                # Verificar que existe el campo en_curso
                if "en_curso" in estadisticas:
                    print(f"\n[OK] EXITO: El campo 'en_curso' existe en la respuesta")
                    print(f"  Valor de en_curso: {estadisticas['en_curso']}")

                    # Verificar todos los campos esperados
                    campos_esperados = [
                        "total", "pendientes", "confirmadas", "en_curso",
                        "completadas", "canceladas", "no_asistio", "hoy",
                        "esta_semana", "este_mes"
                    ]

                    print("\n=== VERIFICACION DE CAMPOS ===")
                    for campo in campos_esperados:
                        if campo in estadisticas:
                            print(f"  [OK] {campo}: {estadisticas[campo]}")
                        else:
                            print(f"  [ERROR] {campo}: FALTA")

                else:
                    print(f"\n[ERROR] El campo 'en_curso' NO existe en la respuesta")
                    print(f"  Campos disponibles: {list(estadisticas.keys())}")
            else:
                print(f"\n[ERROR] Respuesta del endpoint: {response.status_code}")
                print(f"  Detalle: {response.text}")
        else:
            print(f"\n[ERROR] Error en autenticacion: {login_response.status_code}")
            print(f"  Detalle: {login_response.text}")

    except requests.exceptions.ConnectionError:
        print("\n[ERROR] No se pudo conectar al servidor")
        print("  Verifica que el servidor este corriendo en http://localhost:8000")
    except Exception as e:
        print(f"\n[ERROR] Error inesperado: {e}")


if __name__ == "__main__":
    test_estadisticas_endpoint()
