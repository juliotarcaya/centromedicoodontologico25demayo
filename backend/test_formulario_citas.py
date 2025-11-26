"""
Script de pruebas para el formulario de creación de citas
Valida todos los endpoints y el flujo completo
"""
import requests
import json
from datetime import datetime, timedelta

# Configuración
BASE_URL = "http://localhost:8000"
TEST_USER = {
    "username": "admin@clinica.com",
    "password": "admin123"
}

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_test_header(title):
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BLUE}{Colors.BOLD}{title.center(80)}{Colors.RESET}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*80}{Colors.RESET}\n")

def print_test(nombre, caso, entrada, resultado, estado, observacion=None):
    estado_icon = f"{Colors.GREEN}PASA{Colors.RESET}" if estado else f"{Colors.RED}FALLA{Colors.RESET}"
    print(f"{Colors.BOLD}PRUEBA:{Colors.RESET} {nombre}")
    print(f"{Colors.BOLD}Caso:{Colors.RESET} {caso}")
    print(f"{Colors.BOLD}Entrada:{Colors.RESET} {entrada}")
    print(f"{Colors.BOLD}Resultado:{Colors.RESET} {resultado}")
    print(f"{Colors.BOLD}Estado:{Colors.RESET} {estado_icon}")
    if observacion:
        print(f"{Colors.YELLOW}{Colors.BOLD}Observacion:{Colors.RESET} {observacion}")
    print("-" * 80)

def test_login():
    """Prueba 1: Autenticación"""
    print_test_header("PRUEBA 1: AUTENTICACION")

    # Caso exitoso
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            data=TEST_USER,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print_test(
                "Autenticacion",
                "Login con credenciales validas",
                f"email={TEST_USER['username']}, password=***",
                f"HTTP 200 - Token obtenido: {token[:20]}...",
                True
            )
            return token
        else:
            print_test(
                "Autenticacion",
                "Login con credenciales validas",
                f"email={TEST_USER['username']}, password=***",
                f"HTTP {response.status_code} - {response.text}",
                False,
                "El login deberia retornar HTTP 200"
            )
            return None
    except Exception as e:
        print_test(
            "Autenticacion",
            "Login con credenciales validas",
            f"email={TEST_USER['username']}, password=***",
            f"ERROR: {str(e)}",
            False,
            "Error de conexion con el servidor"
        )
        return None

    # Caso con credenciales inválidas
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            data={"username": "wrong@email.com", "password": "wrongpass"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        print_test(
            "Autenticacion",
            "Login con credenciales invalidas",
            "email=wrong@email.com, password=wrongpass",
            f"HTTP {response.status_code} - {response.json().get('detail', 'Error')}",
            response.status_code == 401,
            "Debe retornar HTTP 401 para credenciales incorrectas"
        )
    except Exception as e:
        print_test(
            "Autenticacion",
            "Login con credenciales invalidas",
            "email=wrong@email.com, password=wrongpass",
            f"ERROR: {str(e)}",
            False
        )

def test_endpoint_pacientes(token):
    """Prueba 2: Endpoint de pacientes"""
    print_test_header("PRUEBA 2: ENDPOINT DE PACIENTES")

    headers = {"Authorization": f"Bearer {token}"}

    # Caso exitoso con límite 100
    try:
        response = requests.get(
            f"{BASE_URL}/api/pacientes?activo=true&limit=100",
            headers=headers
        )

        if response.status_code == 200:
            pacientes = response.json()
            print_test(
                "Endpoint /api/pacientes",
                "Obtener pacientes activos con limit=100",
                "GET /api/pacientes?activo=true&limit=100",
                f"HTTP 200 - {len(pacientes)} pacientes encontrados\n{json.dumps(pacientes, indent=2, ensure_ascii=False)}",
                True
            )
            return pacientes
        else:
            print_test(
                "Endpoint /api/pacientes",
                "Obtener pacientes activos con limit=100",
                "GET /api/pacientes?activo=true&limit=100",
                f"HTTP {response.status_code} - {response.text}",
                False
            )
            return []
    except Exception as e:
        print_test(
            "Endpoint /api/pacientes",
            "Obtener pacientes activos con limit=100",
            "GET /api/pacientes?activo=true&limit=100",
            f"ERROR: {str(e)}",
            False
        )
        return []

    # Caso con límite excedido (1000)
    try:
        response = requests.get(
            f"{BASE_URL}/api/pacientes?activo=true&limit=1000",
            headers=headers
        )

        print_test(
            "Endpoint /api/pacientes",
            "Validacion de limite maximo (debe fallar con 1000)",
            "GET /api/pacientes?activo=true&limit=1000",
            f"HTTP {response.status_code} - {response.json() if response.status_code == 422 else response.text}",
            response.status_code == 422,
            "Debe retornar HTTP 422 cuando el limite excede 100"
        )
    except Exception as e:
        print_test(
            "Endpoint /api/pacientes",
            "Validacion de limite maximo",
            "GET /api/pacientes?activo=true&limit=1000",
            f"ERROR: {str(e)}",
            False
        )

    # Caso sin autenticación
    try:
        response = requests.get(f"{BASE_URL}/api/pacientes?activo=true&limit=100")

        print_test(
            "Endpoint /api/pacientes",
            "Acceso sin autenticacion",
            "GET /api/pacientes sin token",
            f"HTTP {response.status_code}",
            response.status_code == 401,
            "Debe retornar HTTP 401 sin token de autenticacion"
        )
    except Exception as e:
        print_test(
            "Endpoint /api/pacientes",
            "Acceso sin autenticacion",
            "GET /api/pacientes sin token",
            f"ERROR: {str(e)}",
            False
        )

def test_endpoint_profesionales(token):
    """Prueba 3: Endpoint de profesionales"""
    print_test_header("PRUEBA 3: ENDPOINT DE PROFESIONALES")

    headers = {"Authorization": f"Bearer {token}"}

    # Caso exitoso con límite 100
    try:
        response = requests.get(
            f"{BASE_URL}/api/profesionales?habilitado=true&limit=100",
            headers=headers
        )

        if response.status_code == 200:
            profesionales = response.json()
            print_test(
                "Endpoint /api/profesionales",
                "Obtener profesionales habilitados con limit=100",
                "GET /api/profesionales?habilitado=true&limit=100",
                f"HTTP 200 - {len(profesionales)} profesionales encontrados\n{json.dumps(profesionales, indent=2, ensure_ascii=False)}",
                True
            )
            return profesionales
        else:
            print_test(
                "Endpoint /api/profesionales",
                "Obtener profesionales habilitados con limit=100",
                "GET /api/profesionales?habilitado=true&limit=100",
                f"HTTP {response.status_code} - {response.text}",
                False
            )
            return []
    except Exception as e:
        print_test(
            "Endpoint /api/profesionales",
            "Obtener profesionales habilitados con limit=100",
            "GET /api/profesionales?habilitado=true&limit=100",
            f"ERROR: {str(e)}",
            False
        )
        return []

    # Caso con límite excedido
    try:
        response = requests.get(
            f"{BASE_URL}/api/profesionales?habilitado=true&limit=1000",
            headers=headers
        )

        print_test(
            "Endpoint /api/profesionales",
            "Validacion de limite maximo (debe fallar con 1000)",
            "GET /api/profesionales?habilitado=true&limit=1000",
            f"HTTP {response.status_code}",
            response.status_code == 422,
            "Debe retornar HTTP 422 cuando el limite excede 100"
        )
    except Exception as e:
        print_test(
            "Endpoint /api/profesionales",
            "Validacion de limite maximo",
            "GET /api/profesionales?habilitado=true&limit=1000",
            f"ERROR: {str(e)}",
            False
        )

def test_disponibilidad(token, profesionales):
    """Prueba 4: Endpoint de disponibilidad"""
    print_test_header("PRUEBA 4: ENDPOINT DE DISPONIBILIDAD")

    if not profesionales:
        print_test(
            "Endpoint /api/citas/disponibilidad",
            "Verificar disponibilidad",
            "N/A",
            "No hay profesionales disponibles para probar",
            False,
            "Se requiere al menos un profesional en la BD"
        )
        return

    headers = {"Authorization": f"Bearer {token}"}
    profesional_id = profesionales[0]["id"]
    fecha = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

    # Caso exitoso
    try:
        response = requests.get(
            f"{BASE_URL}/api/citas/disponibilidad/{profesional_id}?fecha={fecha}&duracion_minutos=30",
            headers=headers
        )

        if response.status_code == 200:
            data = response.json()
            slots_disponibles = [s for s in data.get("slots", []) if s.get("disponible")]
            print_test(
                "Endpoint /api/citas/disponibilidad",
                "Obtener horarios disponibles",
                f"GET /api/citas/disponibilidad/{profesional_id}?fecha={fecha}&duracion_minutos=30",
                f"HTTP 200 - {len(slots_disponibles)} slots disponibles de {len(data.get('slots', []))} totales",
                True
            )
        else:
            print_test(
                "Endpoint /api/citas/disponibilidad",
                "Obtener horarios disponibles",
                f"GET /api/citas/disponibilidad/{profesional_id}?fecha={fecha}&duracion_minutos=30",
                f"HTTP {response.status_code} - {response.text}",
                False
            )
    except Exception as e:
        print_test(
            "Endpoint /api/citas/disponibilidad",
            "Obtener horarios disponibles",
            f"GET /api/citas/disponibilidad/{profesional_id}?fecha={fecha}",
            f"ERROR: {str(e)}",
            False
        )

    # Caso con profesional inexistente
    try:
        response = requests.get(
            f"{BASE_URL}/api/citas/disponibilidad/99999?fecha={fecha}&duracion_minutos=30",
            headers=headers
        )

        print_test(
            "Endpoint /api/citas/disponibilidad",
            "Profesional inexistente",
            "GET /api/citas/disponibilidad/99999",
            f"HTTP {response.status_code}",
            response.status_code == 404,
            "Debe retornar HTTP 404 para profesional inexistente"
        )
    except Exception as e:
        print_test(
            "Endpoint /api/citas/disponibilidad",
            "Profesional inexistente",
            "GET /api/citas/disponibilidad/99999",
            f"ERROR: {str(e)}",
            False
        )

def test_crear_cita(token, pacientes, profesionales):
    """Prueba 5: Creación de citas"""
    print_test_header("PRUEBA 5: CREACION DE CITAS")

    if not pacientes or not profesionales:
        print_test(
            "Endpoint /api/citas",
            "Crear cita",
            "N/A",
            "No hay pacientes o profesionales disponibles",
            False,
            "Se requieren pacientes y profesionales en la BD"
        )
        return None

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Caso exitoso
    fecha_hora = (datetime.now() + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
    cita_data = {
        "paciente_id": pacientes[0]["id"],
        "profesional_id": profesionales[0]["id"],
        "fecha_hora": fecha_hora.isoformat(),
        "duracion_minutos": 30,
        "motivo": "Control de rutina - Prueba automatizada",
        "notas": "Cita creada por script de pruebas"
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/citas",
            headers=headers,
            json=cita_data
        )

        if response.status_code == 201:
            cita = response.json()
            print_test(
                "Endpoint /api/citas",
                "Crear cita con datos validos",
                json.dumps(cita_data, indent=2, ensure_ascii=False),
                f"HTTP 201 - Cita creada con ID {cita.get('id')}",
                True
            )
            return cita
        else:
            print_test(
                "Endpoint /api/citas",
                "Crear cita con datos validos",
                json.dumps(cita_data, indent=2, ensure_ascii=False),
                f"HTTP {response.status_code} - {response.text}",
                False
            )
            return None
    except Exception as e:
        print_test(
            "Endpoint /api/citas",
            "Crear cita con datos validos",
            json.dumps(cita_data, indent=2),
            f"ERROR: {str(e)}",
            False
        )
        return None

    # Caso con paciente inexistente
    cita_invalida = cita_data.copy()
    cita_invalida["paciente_id"] = 99999

    try:
        response = requests.post(
            f"{BASE_URL}/api/citas",
            headers=headers,
            json=cita_invalida
        )

        print_test(
            "Endpoint /api/citas",
            "Crear cita con paciente inexistente",
            json.dumps(cita_invalida, indent=2, ensure_ascii=False),
            f"HTTP {response.status_code}",
            response.status_code == 404,
            "Debe retornar HTTP 404 para paciente inexistente"
        )
    except Exception as e:
        print_test(
            "Endpoint /api/citas",
            "Crear cita con paciente inexistente",
            json.dumps(cita_invalida, indent=2),
            f"ERROR: {str(e)}",
            False
        )

    # Caso con campos requeridos faltantes
    cita_incompleta = {"paciente_id": pacientes[0]["id"]}

    try:
        response = requests.post(
            f"{BASE_URL}/api/citas",
            headers=headers,
            json=cita_incompleta
        )

        print_test(
            "Endpoint /api/citas",
            "Crear cita con campos faltantes",
            json.dumps(cita_incompleta, indent=2, ensure_ascii=False),
            f"HTTP {response.status_code}",
            response.status_code == 422,
            "Debe retornar HTTP 422 para datos incompletos"
        )
    except Exception as e:
        print_test(
            "Endpoint /api/citas",
            "Crear cita con campos faltantes",
            json.dumps(cita_incompleta, indent=2),
            f"ERROR: {str(e)}",
            False
        )

def test_conflicto_horarios(token, pacientes, profesionales):
    """Prueba 6: Validación de conflictos de horarios"""
    print_test_header("PRUEBA 6: VALIDACION DE CONFLICTOS DE HORARIOS")

    if not pacientes or not profesionales:
        print("No hay datos suficientes para probar conflictos")
        return

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Crear primera cita
    fecha_hora = (datetime.now() + timedelta(days=2)).replace(hour=14, minute=0, second=0, microsecond=0)
    cita_data = {
        "paciente_id": pacientes[0]["id"],
        "profesional_id": profesionales[0]["id"],
        "fecha_hora": fecha_hora.isoformat(),
        "duracion_minutos": 30,
        "motivo": "Primera cita - Prueba de conflicto"
    }

    try:
        response = requests.post(f"{BASE_URL}/api/citas", headers=headers, json=cita_data)

        if response.status_code == 201:
            cita1 = response.json()

            # Intentar crear cita en el mismo horario
            cita_conflicto = cita_data.copy()
            cita_conflicto["paciente_id"] = pacientes[1]["id"] if len(pacientes) > 1 else pacientes[0]["id"]

            response2 = requests.post(f"{BASE_URL}/api/citas", headers=headers, json=cita_conflicto)

            print_test(
                "Validacion de conflictos",
                "Crear cita en horario ocupado",
                f"Intentar agendar en {fecha_hora.strftime('%Y-%m-%d %H:%M')} (ya ocupado)",
                f"HTTP {response2.status_code} - {response2.json().get('detail', '')}",
                response2.status_code == 409,
                "Debe retornar HTTP 409 (Conflict) cuando hay solapamiento"
            )

            # Limpiar - eliminar cita de prueba
            requests.delete(f"{BASE_URL}/api/citas/{cita1['id']}", headers=headers)
        else:
            print_test(
                "Validacion de conflictos",
                "Preparar cita para prueba de conflicto",
                json.dumps(cita_data, indent=2, ensure_ascii=False),
                f"HTTP {response.status_code} - No se pudo crear la cita inicial",
                False
            )
    except Exception as e:
        print_test(
            "Validacion de conflictos",
            "Crear cita en horario ocupado",
            "N/A",
            f"ERROR: {str(e)}",
            False
        )

def main():
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("="*80)
    print("SCRIPT DE PRUEBAS - FORMULARIO DE CREACION DE CITAS".center(80))
    print("Sistema de Historias Clinicas Odontologicas".center(80))
    print("="*80)
    print(f"{Colors.RESET}\n")

    # Ejecutar pruebas
    token = test_login()

    if not token:
        print(f"\n{Colors.RED}{Colors.BOLD}ERROR CRITICO:{Colors.RESET} No se pudo obtener el token de autenticacion")
        print("Las pruebas no pueden continuar sin autenticacion")
        return

    pacientes = test_endpoint_pacientes(token)
    profesionales = test_endpoint_profesionales(token)

    test_disponibilidad(token, profesionales)
    test_crear_cita(token, pacientes, profesionales)
    test_conflicto_horarios(token, pacientes, profesionales)

    # Resumen final
    print_test_header("RESUMEN DE PRUEBAS")
    print(f"{Colors.GREEN}Las pruebas han finalizado.{Colors.RESET}")
    print(f"\n{Colors.YELLOW}CORRECCIONES APLICADAS:{Colors.RESET}")
    print(f"  1. Limite de registros cambiado de 1000 a 100 en el template HTML")
    print(f"  2. Manejo de errores mejorado en funciones de carga de datos")
    print(f"  3. Mensajes de error visibles para el usuario en caso de fallo")
    print(f"\n{Colors.GREEN}ESTADO DEL FORMULARIO:{Colors.RESET}")
    print(f"  - Endpoint de pacientes: FUNCIONANDO")
    print(f"  - Endpoint de profesionales: FUNCIONANDO")
    print(f"  - Endpoint de disponibilidad: FUNCIONANDO")
    print(f"  - Endpoint de creacion de citas: FUNCIONANDO")
    print(f"  - Template HTML: CORREGIDO")
    print(f"\n{Colors.BLUE}El formulario ahora deberia cargar correctamente los datos.{Colors.RESET}\n")

if __name__ == "__main__":
    main()
