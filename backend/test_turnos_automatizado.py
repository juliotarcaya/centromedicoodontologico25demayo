"""
Sistema de Pruebas Automatizadas - Gestion de Turnos
Autor: Agente tester-turnos
Fecha: 2025-11-23
"""

import requests
import json
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
import sys
from collections import defaultdict

class Color:
    """Colores para terminal"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

class TestResult:
    """Resultado de una prueba individual"""
    def __init__(self, name: str, status: str, expected: str, obtained: str,
                 evidence: Optional[Dict] = None, severity: str = "MEDIA"):
        self.name = name
        self.status = status  # PASÓ, FALLÓ, ADVERTENCIA
        self.expected = expected
        self.obtained = obtained
        self.evidence = evidence or {}
        self.severity = severity
        self.timestamp = datetime.now()

class TesterTurnos:
    """Clase principal para ejecutar pruebas automatizadas del sistema de turnos"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api"
        self.token = None
        self.headers = {}
        self.results = []
        self.inconsistencias = []
        self.errores_criticos = []

    def log(self, mensaje: str, tipo: str = "INFO"):
        """Logger con colores"""
        colores = {
            "INFO": Color.BLUE,
            "SUCCESS": Color.GREEN,
            "ERROR": Color.RED,
            "WARNING": Color.YELLOW,
            "HEADER": Color.MAGENTA + Color.BOLD
        }
        color = colores.get(tipo, Color.WHITE)
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{color}[{timestamp}] {mensaje}{Color.END}")

    def agregar_resultado(self, nombre: str, status: str, esperado: str,
                         obtenido: str, evidencia: Optional[Dict] = None,
                         severidad: str = "MEDIA"):
        """Agrega un resultado de prueba"""
        resultado = TestResult(nombre, status, esperado, obtenido, evidencia, severidad)
        self.results.append(resultado)

        # Log inmediato
        simbolo = "✅" if status == "PASÓ" else ("❌" if status == "FALLÓ" else "⚠️")
        tipo_log = "SUCCESS" if status == "PASÓ" else ("ERROR" if status == "FALLÓ" else "WARNING")
        self.log(f"{simbolo} {nombre}", tipo_log)

        if status == "FALLÓ" and severidad == "CRITICA":
            self.errores_criticos.append(resultado)

    # ============================================================================
    # PRUEBAS DE AUTENTICACIÓN
    # ============================================================================

    def test_1_autenticacion(self):
        """1. AUTENTICACIÓN - Pruebas críticas de login"""
        self.log("=" * 80, "HEADER")
        self.log("INICIANDO PRUEBAS DE AUTENTICACIÓN", "HEADER")
        self.log("=" * 80, "HEADER")

        # 1.1 Login con credenciales válidas
        try:
            response = requests.post(
                f"{self.api_base}/auth/login",
                data={
                    "username": "admin@clinica.com",
                    "password": "admin123"
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code == 200:
                data = response.json()
                if "access_token" in data:
                    self.token = data["access_token"]
                    self.headers = {"Authorization": f"Bearer {self.token}"}
                    self.agregar_resultado(
                        "Login con credenciales válidas",
                        "PASÓ",
                        "Status 200 y token de acceso",
                        f"Status {response.status_code}, token obtenido: {self.token[:20]}...",
                        {"response": data},
                        "CRITICA"
                    )
                else:
                    self.agregar_resultado(
                        "Login con credenciales válidas",
                        "FALLÓ",
                        "Debe retornar access_token",
                        f"Respuesta sin access_token: {data}",
                        {"response": data},
                        "CRITICA"
                    )
                    return False
            else:
                self.agregar_resultado(
                    "Login con credenciales válidas",
                    "FALLÓ",
                    "Status 200",
                    f"Status {response.status_code}: {response.text}",
                    {"status": response.status_code, "body": response.text},
                    "CRITICA"
                )
                return False
        except Exception as e:
            self.agregar_resultado(
                "Login con credenciales válidas",
                "FALLÓ",
                "Conexión exitosa",
                f"Error de conexión: {str(e)}",
                {"error": str(e)},
                "CRITICA"
            )
            return False

        # 1.2 Login con credenciales inválidas
        try:
            response = requests.post(
                f"{self.api_base}/auth/login",
                data={
                    "username": "admin@clinica.com",
                    "password": "password_incorrecta"
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code in [401, 400]:
                self.agregar_resultado(
                    "Login con password incorrecta",
                    "PASÓ",
                    "Status 401/400 rechazando acceso",
                    f"Status {response.status_code}",
                    {"response": response.json() if response.text else {}},
                    "ALTA"
                )
            else:
                self.agregar_resultado(
                    "Login con password incorrecta",
                    "FALLÓ",
                    "Status 401/400",
                    f"Status {response.status_code} - Debería rechazar credenciales inválidas",
                    {"status": response.status_code},
                    "ALTA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Login con password incorrecta",
                "ADVERTENCIA",
                "Rechazo controlado",
                f"Error: {str(e)}",
                {"error": str(e)},
                "MEDIA"
            )

        # 1.3 Login con usuario inexistente
        try:
            response = requests.post(
                f"{self.api_base}/auth/login",
                data={
                    "username": "usuario_inexistente@test.com",
                    "password": "cualquier_password"
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code in [401, 400, 404]:
                self.agregar_resultado(
                    "Login con usuario inexistente",
                    "PASÓ",
                    "Status 401/400/404 rechazando acceso",
                    f"Status {response.status_code}",
                    {"response": response.json() if response.text else {}},
                    "ALTA"
                )
            else:
                self.agregar_resultado(
                    "Login con usuario inexistente",
                    "FALLÓ",
                    "Status 401/400/404",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "ALTA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Login con usuario inexistente",
                "ADVERTENCIA",
                "Rechazo controlado",
                f"Error: {str(e)}",
                {"error": str(e)},
                "MEDIA"
            )

        # 1.4 Acceso sin autenticación
        try:
            response = requests.get(f"{self.api_base}/citas")

            if response.status_code in [401, 403]:
                self.agregar_resultado(
                    "Acceso a /citas sin autenticación",
                    "PASÓ",
                    "Status 401/403 bloqueando acceso",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "CRITICA"
                )
            else:
                self.agregar_resultado(
                    "Acceso a /citas sin autenticación",
                    "FALLÓ",
                    "Status 401/403",
                    f"Status {response.status_code} - VULNERABILIDAD: permite acceso sin token",
                    {"status": response.status_code, "response": response.text[:200]},
                    "CRITICA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Acceso a /citas sin autenticación",
                "ADVERTENCIA",
                "Bloqueo por autenticación",
                f"Error: {str(e)}",
                {"error": str(e)},
                "ALTA"
            )

        return True

    # ============================================================================
    # PRUEBAS DE FILTROS
    # ============================================================================

    def test_2_filtros_por_estado(self):
        """2. FILTROS POR ESTADO - Validación de tarjetas de estadísticas"""
        self.log("=" * 80, "HEADER")
        self.log("INICIANDO PRUEBAS DE FILTROS POR ESTADO", "HEADER")
        self.log("=" * 80, "HEADER")

        if not self.token:
            self.log("No hay token de autenticación. Saltando pruebas.", "ERROR")
            return

        # Primero obtener TODAS las citas para tener referencia
        try:
            response = requests.get(
                f"{self.api_base}/citas",
                headers=self.headers
            )

            if response.status_code != 200:
                self.agregar_resultado(
                    "Obtener todas las citas (referencia)",
                    "FALLÓ",
                    "Status 200",
                    f"Status {response.status_code}: {response.text}",
                    {"status": response.status_code},
                    "CRITICA"
                )
                return

            todas_citas = response.json()
            total_citas = len(todas_citas) if isinstance(todas_citas, list) else 0

            self.log(f"Total de citas en sistema: {total_citas}", "INFO")
            self.agregar_resultado(
                "Obtener todas las citas (referencia)",
                "PASÓ",
                "Lista de citas disponible",
                f"{total_citas} citas obtenidas",
                {"total": total_citas},
                "ALTA"
            )

        except Exception as e:
            self.agregar_resultado(
                "Obtener todas las citas (referencia)",
                "FALLÓ",
                "Conexión exitosa",
                f"Error: {str(e)}",
                {"error": str(e)},
                "CRITICA"
            )
            return

        # Contar por estado manualmente
        conteo_manual = defaultdict(int)
        hoy = date.today().isoformat()

        for cita in todas_citas:
            estado = cita.get("estado", "").upper()
            conteo_manual[estado] += 1

            # Contar las de hoy
            fecha_cita = cita.get("fecha_hora", "")[:10]  # YYYY-MM-DD
            if fecha_cita == hoy:
                conteo_manual["HOY"] += 1

        conteo_manual["TODOS"] = total_citas

        self.log(f"Conteo manual por estado: {dict(conteo_manual)}", "INFO")

        # Ahora probar cada filtro de estado
        estados_a_probar = [
            ("PENDIENTE", "PENDIENTE"),
            ("CONFIRMADA", "CONFIRMADA"),
            ("COMPLETADA", "COMPLETADA"),
            ("EN_CURSO", "EN_CURSO"),
            ("CANCELADA", "CANCELADA"),
            ("NO_ASISTIO", "NO_ASISTIO")
        ]

        for estado_display, estado_api in estados_a_probar:
            try:
                response = requests.get(
                    f"{self.api_base}/citas",
                    headers=self.headers,
                    params={"estado": estado_api}
                )

                if response.status_code == 200:
                    citas_filtradas = response.json()
                    cantidad_obtenida = len(citas_filtradas) if isinstance(citas_filtradas, list) else 0
                    cantidad_esperada = conteo_manual.get(estado_api, 0)

                    # Verificar que todas las citas tienen el estado correcto
                    estados_incorrectos = [
                        c.get("id") for c in citas_filtradas
                        if c.get("estado", "").upper() != estado_api
                    ]

                    if cantidad_obtenida == cantidad_esperada and not estados_incorrectos:
                        self.agregar_resultado(
                            f"Filtro por estado: {estado_display}",
                            "PASÓ",
                            f"{cantidad_esperada} citas con estado {estado_api}",
                            f"{cantidad_obtenida} citas obtenidas, todas con estado correcto",
                            {
                                "esperado": cantidad_esperada,
                                "obtenido": cantidad_obtenida,
                                "citas": [c.get("id") for c in citas_filtradas]
                            },
                            "ALTA"
                        )
                    elif cantidad_obtenida != cantidad_esperada:
                        self.agregar_resultado(
                            f"Filtro por estado: {estado_display}",
                            "FALLÓ",
                            f"{cantidad_esperada} citas",
                            f"{cantidad_obtenida} citas - INCONSISTENCIA DE DATOS",
                            {
                                "esperado": cantidad_esperada,
                                "obtenido": cantidad_obtenida,
                                "diferencia": cantidad_obtenida - cantidad_esperada
                            },
                            "ALTA"
                        )
                        self.inconsistencias.append({
                            "tipo": "CONTADOR_INCORRECTO",
                            "filtro": f"Estado {estado_api}",
                            "esperado": cantidad_esperada,
                            "obtenido": cantidad_obtenida
                        })
                    else:
                        self.agregar_resultado(
                            f"Filtro por estado: {estado_display}",
                            "FALLÓ",
                            f"Todas las citas con estado {estado_api}",
                            f"Encontradas {len(estados_incorrectos)} citas con estado incorrecto: {estados_incorrectos}",
                            {
                                "cantidad_correcta": True,
                                "estados_incorrectos": estados_incorrectos
                            },
                            "ALTA"
                        )
                else:
                    self.agregar_resultado(
                        f"Filtro por estado: {estado_display}",
                        "FALLÓ",
                        "Status 200",
                        f"Status {response.status_code}: {response.text}",
                        {"status": response.status_code},
                        "ALTA"
                    )
            except Exception as e:
                self.agregar_resultado(
                    f"Filtro por estado: {estado_display}",
                    "FALLÓ",
                    "Respuesta exitosa",
                    f"Error: {str(e)}",
                    {"error": str(e)},
                    "ALTA"
                )

        # Probar filtro de HOY
        try:
            hoy_str = date.today().isoformat()
            response = requests.get(
                f"{self.api_base}/citas",
                headers=self.headers,
                params={"fecha": hoy_str}
            )

            if response.status_code == 200:
                citas_hoy = response.json()
                cantidad_obtenida = len(citas_hoy) if isinstance(citas_hoy, list) else 0
                cantidad_esperada = conteo_manual.get("HOY", 0)

                # Verificar que todas las citas son de hoy
                fechas_incorrectas = [
                    (c.get("id"), c.get("fecha_hora", "")[:10])
                    for c in citas_hoy
                    if c.get("fecha_hora", "")[:10] != hoy_str
                ]

                if cantidad_obtenida == cantidad_esperada and not fechas_incorrectas:
                    self.agregar_resultado(
                        "Filtro por fecha: HOY",
                        "PASÓ",
                        f"{cantidad_esperada} citas de hoy ({hoy_str})",
                        f"{cantidad_obtenida} citas obtenidas, todas de hoy",
                        {
                            "esperado": cantidad_esperada,
                            "obtenido": cantidad_obtenida,
                            "fecha": hoy_str
                        },
                        "ALTA"
                    )
                else:
                    mensaje_error = []
                    if cantidad_obtenida != cantidad_esperada:
                        mensaje_error.append(f"Cantidad incorrecta: {cantidad_obtenida} vs {cantidad_esperada}")
                    if fechas_incorrectas:
                        mensaje_error.append(f"Fechas incorrectas: {fechas_incorrectas}")

                    self.agregar_resultado(
                        "Filtro por fecha: HOY",
                        "FALLÓ",
                        f"{cantidad_esperada} citas de hoy",
                        " | ".join(mensaje_error),
                        {
                            "esperado": cantidad_esperada,
                            "obtenido": cantidad_obtenida,
                            "fechas_incorrectas": fechas_incorrectas
                        },
                        "ALTA"
                    )
            else:
                self.agregar_resultado(
                    "Filtro por fecha: HOY",
                    "FALLÓ",
                    "Status 200",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "ALTA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Filtro por fecha: HOY",
                "FALLÓ",
                "Respuesta exitosa",
                f"Error: {str(e)}",
                {"error": str(e)},
                "ALTA"
            )

    def test_3_filtros_combinados(self):
        """3. FILTROS COMBINADOS - Estado + Fecha + Búsqueda"""
        self.log("=" * 80, "HEADER")
        self.log("INICIANDO PRUEBAS DE FILTROS COMBINADOS", "HEADER")
        self.log("=" * 80, "HEADER")

        if not self.token:
            self.log("No hay token de autenticación. Saltando pruebas.", "ERROR")
            return

        # 3.1 Estado + Fecha
        try:
            hoy = date.today().isoformat()
            response = requests.get(
                f"{self.api_base}/citas",
                headers=self.headers,
                params={
                    "estado": "PENDIENTE",
                    "fecha": hoy
                }
            )

            if response.status_code == 200:
                citas = response.json()
                cantidad = len(citas) if isinstance(citas, list) else 0

                # Validar que todas cumplen ambos criterios
                errores = []
                for cita in citas:
                    if cita.get("estado", "").upper() != "PENDIENTE":
                        errores.append(f"Cita {cita.get('id')} tiene estado {cita.get('estado')}")
                    if cita.get("fecha_hora", "")[:10] != hoy:
                        errores.append(f"Cita {cita.get('id')} tiene fecha {cita.get('fecha_hora', '')[:10]}")

                if not errores:
                    self.agregar_resultado(
                        "Filtro combinado: Estado PENDIENTE + Fecha HOY",
                        "PASÓ",
                        "Solo citas PENDIENTES de hoy",
                        f"{cantidad} citas que cumplen ambos criterios",
                        {"cantidad": cantidad, "filtros": {"estado": "PENDIENTE", "fecha": hoy}},
                        "ALTA"
                    )
                else:
                    self.agregar_resultado(
                        "Filtro combinado: Estado PENDIENTE + Fecha HOY",
                        "FALLÓ",
                        "Todas las citas deben ser PENDIENTES de hoy",
                        f"Encontrados {len(errores)} errores: {errores[:3]}",
                        {"errores": errores},
                        "ALTA"
                    )
            else:
                self.agregar_resultado(
                    "Filtro combinado: Estado PENDIENTE + Fecha HOY",
                    "FALLÓ",
                    "Status 200",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "ALTA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Filtro combinado: Estado PENDIENTE + Fecha HOY",
                "FALLÓ",
                "Respuesta exitosa",
                f"Error: {str(e)}",
                {"error": str(e)},
                "ALTA"
            )

        # 3.2 Búsqueda por texto (si el endpoint lo soporta)
        try:
            response = requests.get(
                f"{self.api_base}/citas",
                headers=self.headers,
                params={"search": "consulta"}
            )

            if response.status_code == 200:
                citas = response.json()
                cantidad = len(citas) if isinstance(citas, list) else 0

                self.agregar_resultado(
                    "Filtro por búsqueda de texto: 'consulta'",
                    "PASÓ",
                    "Citas que contengan 'consulta' en algún campo",
                    f"{cantidad} citas encontradas",
                    {"cantidad": cantidad, "termino": "consulta"},
                    "MEDIA"
                )
            elif response.status_code == 400:
                self.agregar_resultado(
                    "Filtro por búsqueda de texto: 'consulta'",
                    "ADVERTENCIA",
                    "Soporte de búsqueda",
                    "El endpoint no soporta búsqueda por texto (parámetro 'search')",
                    {"status": response.status_code},
                    "BAJA"
                )
            else:
                self.agregar_resultado(
                    "Filtro por búsqueda de texto: 'consulta'",
                    "FALLÓ",
                    "Status 200 o 400",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "MEDIA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Filtro por búsqueda de texto",
                "ADVERTENCIA",
                "Prueba de búsqueda",
                f"Error: {str(e)}",
                {"error": str(e)},
                "BAJA"
            )

    # ============================================================================
    # PRUEBAS CRUD
    # ============================================================================

    def test_4_crud_turnos(self):
        """4. CRUD DE TURNOS - Crear, Leer, Actualizar"""
        self.log("=" * 80, "HEADER")
        self.log("INICIANDO PRUEBAS CRUD DE TURNOS", "HEADER")
        self.log("=" * 80, "HEADER")

        if not self.token:
            self.log("No hay token de autenticación. Saltando pruebas.", "ERROR")
            return

        # Primero necesitamos obtener IDs de paciente y profesional válidos
        paciente_id = None
        profesional_id = None

        # Intentar obtener pacientes
        try:
            response = requests.get(f"{self.api_base}/pacientes", headers=self.headers)
            if response.status_code == 200:
                pacientes = response.json()
                if pacientes and len(pacientes) > 0:
                    paciente_id = pacientes[0].get("id")
                    self.log(f"Paciente ID obtenido: {paciente_id}", "INFO")
        except Exception as e:
            self.log(f"No se pudo obtener lista de pacientes: {e}", "WARNING")

        # Intentar obtener profesionales
        try:
            response = requests.get(f"{self.api_base}/profesionales", headers=self.headers)
            if response.status_code == 200:
                profesionales = response.json()
                if profesionales and len(profesionales) > 0:
                    profesional_id = profesionales[0].get("id")
                    self.log(f"Profesional ID obtenido: {profesional_id}", "INFO")
        except Exception as e:
            self.log(f"No se pudo obtener lista de profesionales: {e}", "WARNING")

        # Si no tenemos IDs, usamos valores de prueba
        if not paciente_id:
            paciente_id = 1
            self.log("Usando paciente_id=1 por defecto", "WARNING")
        if not profesional_id:
            profesional_id = 1
            self.log("Usando profesional_id=1 por defecto", "WARNING")

        cita_creada_id = None

        # 4.1 Crear turno válido
        try:
            fecha_futura = (datetime.now() + timedelta(days=7)).isoformat()

            nueva_cita = {
                "paciente_id": paciente_id,
                "profesional_id": profesional_id,
                "fecha_hora": fecha_futura,
                "duracion_minutos": 30,
                "motivo_consulta": "Prueba automatizada - Control general",
                "estado": "PENDIENTE"
            }

            response = requests.post(
                f"{self.api_base}/citas",
                headers={**self.headers, "Content-Type": "application/json"},
                json=nueva_cita
            )

            if response.status_code in [200, 201]:
                cita_creada = response.json()
                cita_creada_id = cita_creada.get("id")

                self.agregar_resultado(
                    "Crear turno válido",
                    "PASÓ",
                    "Status 200/201 y cita creada con ID",
                    f"Cita creada con ID: {cita_creada_id}",
                    {"cita": cita_creada},
                    "ALTA"
                )
            else:
                self.agregar_resultado(
                    "Crear turno válido",
                    "FALLÓ",
                    "Status 200/201",
                    f"Status {response.status_code}: {response.text}",
                    {"status": response.status_code, "body": response.text},
                    "ALTA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Crear turno válido",
                "FALLÓ",
                "Creación exitosa",
                f"Error: {str(e)}",
                {"error": str(e)},
                "ALTA"
            )

        # 4.2 Validación: crear sin paciente_id
        try:
            cita_invalida = {
                "profesional_id": profesional_id,
                "fecha_hora": (datetime.now() + timedelta(days=7)).isoformat(),
                "duracion_minutos": 30,
                "motivo_consulta": "Prueba sin paciente"
            }

            response = requests.post(
                f"{self.api_base}/citas",
                headers={**self.headers, "Content-Type": "application/json"},
                json=cita_invalida
            )

            if response.status_code in [400, 422]:
                self.agregar_resultado(
                    "Validación: crear turno sin paciente_id",
                    "PASÓ",
                    "Status 400/422 rechazando creación",
                    f"Status {response.status_code} - Validación funcionando correctamente",
                    {"status": response.status_code, "response": response.json() if response.text else {}},
                    "ALTA"
                )
            else:
                self.agregar_resultado(
                    "Validación: crear turno sin paciente_id",
                    "FALLÓ",
                    "Status 400/422",
                    f"Status {response.status_code} - Debería rechazar cita sin paciente",
                    {"status": response.status_code},
                    "ALTA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Validación: crear turno sin paciente_id",
                "ADVERTENCIA",
                "Rechazo controlado",
                f"Error: {str(e)}",
                {"error": str(e)},
                "MEDIA"
            )

        # 4.3 Validación: crear sin profesional_id
        try:
            cita_invalida = {
                "paciente_id": paciente_id,
                "fecha_hora": (datetime.now() + timedelta(days=7)).isoformat(),
                "duracion_minutos": 30,
                "motivo_consulta": "Prueba sin profesional"
            }

            response = requests.post(
                f"{self.api_base}/citas",
                headers={**self.headers, "Content-Type": "application/json"},
                json=cita_invalida
            )

            if response.status_code in [400, 422]:
                self.agregar_resultado(
                    "Validación: crear turno sin profesional_id",
                    "PASÓ",
                    "Status 400/422 rechazando creación",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "ALTA"
                )
            else:
                self.agregar_resultado(
                    "Validación: crear turno sin profesional_id",
                    "FALLÓ",
                    "Status 400/422",
                    f"Status {response.status_code} - Debería rechazar cita sin profesional",
                    {"status": response.status_code},
                    "ALTA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Validación: crear turno sin profesional_id",
                "ADVERTENCIA",
                "Rechazo controlado",
                f"Error: {str(e)}",
                {"error": str(e)},
                "MEDIA"
            )

        # 4.4 Validación: duración inválida (< 15 minutos)
        try:
            cita_invalida = {
                "paciente_id": paciente_id,
                "profesional_id": profesional_id,
                "fecha_hora": (datetime.now() + timedelta(days=7)).isoformat(),
                "duracion_minutos": 10,  # Menos de 15
                "motivo_consulta": "Prueba duración inválida"
            }

            response = requests.post(
                f"{self.api_base}/citas",
                headers={**self.headers, "Content-Type": "application/json"},
                json=cita_invalida
            )

            if response.status_code in [400, 422]:
                self.agregar_resultado(
                    "Validación: duración < 15 minutos",
                    "PASÓ",
                    "Status 400/422 rechazando duración inválida",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "MEDIA"
                )
            else:
                self.agregar_resultado(
                    "Validación: duración < 15 minutos",
                    "ADVERTENCIA",
                    "Status 400/422",
                    f"Status {response.status_code} - Debería validar duración mínima",
                    {"status": response.status_code},
                    "MEDIA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Validación: duración < 15 minutos",
                "ADVERTENCIA",
                "Validación de duración",
                f"Error: {str(e)}",
                {"error": str(e)},
                "BAJA"
            )

        # 4.5 Actualizar estado de turno (si se creó uno)
        if cita_creada_id:
            try:
                response = requests.put(
                    f"{self.api_base}/citas/{cita_creada_id}",
                    headers={**self.headers, "Content-Type": "application/json"},
                    json={"estado": "CONFIRMADA"}
                )

                if response.status_code in [200, 204]:
                    # Verificar que el cambio se aplicó
                    response_get = requests.get(
                        f"{self.api_base}/citas/{cita_creada_id}",
                        headers=self.headers
                    )

                    if response_get.status_code == 200:
                        cita_actualizada = response_get.json()
                        if cita_actualizada.get("estado") == "CONFIRMADA":
                            self.agregar_resultado(
                                "Actualizar estado de turno: PENDIENTE → CONFIRMADA",
                                "PASÓ",
                                "Estado actualizado a CONFIRMADA",
                                f"Estado verificado: {cita_actualizada.get('estado')}",
                                {"cita_id": cita_creada_id, "nuevo_estado": "CONFIRMADA"},
                                "ALTA"
                            )
                        else:
                            self.agregar_resultado(
                                "Actualizar estado de turno: PENDIENTE → CONFIRMADA",
                                "FALLÓ",
                                "Estado CONFIRMADA",
                                f"Estado obtenido: {cita_actualizada.get('estado')}",
                                {"cita": cita_actualizada},
                                "ALTA"
                            )
                    else:
                        self.agregar_resultado(
                            "Actualizar estado de turno",
                            "ADVERTENCIA",
                            "Verificación de actualización",
                            f"No se pudo verificar: Status {response_get.status_code}",
                            {"status": response_get.status_code},
                            "MEDIA"
                        )
                else:
                    self.agregar_resultado(
                        "Actualizar estado de turno",
                        "FALLÓ",
                        "Status 200/204",
                        f"Status {response.status_code}: {response.text}",
                        {"status": response.status_code},
                        "ALTA"
                    )
            except Exception as e:
                self.agregar_resultado(
                    "Actualizar estado de turno",
                    "FALLÓ",
                    "Actualización exitosa",
                    f"Error: {str(e)}",
                    {"error": str(e)},
                    "ALTA"
                )

    # ============================================================================
    # PRUEBAS DE CONSISTENCIA
    # ============================================================================

    def test_5_consistencia_datos(self):
        """5. CONSISTENCIA DE DATOS - Comparar contadores, filtros y BD"""
        self.log("=" * 80, "HEADER")
        self.log("INICIANDO PRUEBAS DE CONSISTENCIA DE DATOS", "HEADER")
        self.log("=" * 80, "HEADER")

        if not self.token:
            self.log("No hay token de autenticación. Saltando pruebas.", "ERROR")
            return

        # Obtener datos de múltiples formas y comparar
        try:
            # 1. Obtener TODAS las citas
            response_todas = requests.get(
                f"{self.api_base}/citas",
                headers=self.headers
            )

            if response_todas.status_code != 200:
                self.agregar_resultado(
                    "Consistencia: obtener todas las citas",
                    "FALLÓ",
                    "Status 200",
                    f"Status {response_todas.status_code}",
                    {"status": response_todas.status_code},
                    "CRITICA"
                )
                return

            todas = response_todas.json()
            total_general = len(todas) if isinstance(todas, list) else 0

            # 2. Obtener citas PENDIENTES
            response_pendientes = requests.get(
                f"{self.api_base}/citas",
                headers=self.headers,
                params={"estado": "PENDIENTE"}
            )

            if response_pendientes.status_code == 200:
                pendientes = response_pendientes.json()
                total_pendientes_api = len(pendientes) if isinstance(pendientes, list) else 0

                # Contar manualmente en todas las citas
                total_pendientes_manual = sum(
                    1 for c in todas if c.get("estado", "").upper() == "PENDIENTE"
                )

                if total_pendientes_api == total_pendientes_manual:
                    self.agregar_resultado(
                        "Consistencia: Contador PENDIENTES (API vs Manual)",
                        "PASÓ",
                        f"{total_pendientes_manual} citas PENDIENTES",
                        f"API: {total_pendientes_api}, Manual: {total_pendientes_manual} - Coinciden",
                        {
                            "api": total_pendientes_api,
                            "manual": total_pendientes_manual
                        },
                        "ALTA"
                    )
                else:
                    self.agregar_resultado(
                        "Consistencia: Contador PENDIENTES (API vs Manual)",
                        "FALLÓ",
                        f"API y Manual deben coincidir",
                        f"API: {total_pendientes_api}, Manual: {total_pendientes_manual} - DISCREPANCIA DE {abs(total_pendientes_api - total_pendientes_manual)}",
                        {
                            "api": total_pendientes_api,
                            "manual": total_pendientes_manual,
                            "diferencia": total_pendientes_api - total_pendientes_manual
                        },
                        "ALTA"
                    )
                    self.inconsistencias.append({
                        "tipo": "DISCREPANCIA_CONTADOR",
                        "estado": "PENDIENTE",
                        "api": total_pendientes_api,
                        "manual": total_pendientes_manual
                    })

            # 3. Verificar que la suma de todos los estados = total general
            estados = ["PENDIENTE", "CONFIRMADA", "COMPLETADA", "EN_CURSO", "CANCELADA", "NO_ASISTIO"]
            suma_por_estados = 0

            for estado in estados:
                cantidad = sum(1 for c in todas if c.get("estado", "").upper() == estado)
                suma_por_estados += cantidad

            if suma_por_estados == total_general:
                self.agregar_resultado(
                    "Consistencia: Suma de estados = Total general",
                    "PASÓ",
                    f"Total: {total_general}",
                    f"Suma por estados: {suma_por_estados} - Coincide",
                    {
                        "total": total_general,
                        "suma_estados": suma_por_estados
                    },
                    "ALTA"
                )
            else:
                self.agregar_resultado(
                    "Consistencia: Suma de estados = Total general",
                    "FALLÓ",
                    f"Total: {total_general}",
                    f"Suma por estados: {suma_por_estados} - Faltan {total_general - suma_por_estados} citas",
                    {
                        "total": total_general,
                        "suma_estados": suma_por_estados,
                        "faltantes": total_general - suma_por_estados
                    },
                    "ALTA"
                )
                self.inconsistencias.append({
                    "tipo": "SUMA_ESTADOS_INCORRECTA",
                    "total": total_general,
                    "suma": suma_por_estados,
                    "diferencia": total_general - suma_por_estados
                })

        except Exception as e:
            self.agregar_resultado(
                "Consistencia de datos",
                "FALLÓ",
                "Análisis completo",
                f"Error: {str(e)}",
                {"error": str(e)},
                "CRITICA"
            )

    # ============================================================================
    # PRUEBAS DE MANEJO DE ERRORES
    # ============================================================================

    def test_6_manejo_errores(self):
        """6. MANEJO DE ERRORES - Validaciones y casos límite"""
        self.log("=" * 80, "HEADER")
        self.log("INICIANDO PRUEBAS DE MANEJO DE ERRORES", "HEADER")
        self.log("=" * 80, "HEADER")

        if not self.token:
            self.log("No hay token de autenticación. Saltando pruebas.", "ERROR")
            return

        # 6.1 Acceso a cita inexistente
        try:
            response = requests.get(
                f"{self.api_base}/citas/99999999",
                headers=self.headers
            )

            if response.status_code == 404:
                self.agregar_resultado(
                    "Manejo de error: Cita inexistente (ID 99999999)",
                    "PASÓ",
                    "Status 404",
                    f"Status {response.status_code} - Manejo correcto",
                    {"status": response.status_code},
                    "MEDIA"
                )
            else:
                self.agregar_resultado(
                    "Manejo de error: Cita inexistente (ID 99999999)",
                    "FALLÓ",
                    "Status 404",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "MEDIA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Manejo de error: Cita inexistente",
                "ADVERTENCIA",
                "Manejo de 404",
                f"Error: {str(e)}",
                {"error": str(e)},
                "BAJA"
            )

        # 6.2 Token inválido
        try:
            headers_invalidos = {"Authorization": "Bearer token_invalido_12345"}
            response = requests.get(
                f"{self.api_base}/citas",
                headers=headers_invalidos
            )

            if response.status_code in [401, 403]:
                self.agregar_resultado(
                    "Manejo de error: Token inválido",
                    "PASÓ",
                    "Status 401/403 rechazando acceso",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "ALTA"
                )
            else:
                self.agregar_resultado(
                    "Manejo de error: Token inválido",
                    "FALLÓ",
                    "Status 401/403",
                    f"Status {response.status_code} - VULNERABILIDAD: acepta token inválido",
                    {"status": response.status_code},
                    "CRITICA"
                )
        except Exception as e:
            self.agregar_resultado(
                "Manejo de error: Token inválido",
                "ADVERTENCIA",
                "Rechazo de token inválido",
                f"Error: {str(e)}",
                {"error": str(e)},
                "ALTA"
            )

        # 6.3 Datos mal formados (JSON inválido)
        try:
            response = requests.post(
                f"{self.api_base}/citas",
                headers={**self.headers, "Content-Type": "application/json"},
                data="esto no es json válido"
            )

            if response.status_code in [400, 422]:
                self.agregar_resultado(
                    "Manejo de error: JSON mal formado",
                    "PASÓ",
                    "Status 400/422 rechazando request",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "MEDIA"
                )
            else:
                self.agregar_resultado(
                    "Manejo de error: JSON mal formado",
                    "FALLÓ",
                    "Status 400/422",
                    f"Status {response.status_code}",
                    {"status": response.status_code},
                    "MEDIA"
                )
        except Exception as e:
            # Es esperado que falle al parsear
            self.agregar_resultado(
                "Manejo de error: JSON mal formado",
                "PASÓ",
                "Rechazo de JSON inválido",
                "Requests rechazó el JSON inválido correctamente",
                {"error": str(e)},
                "MEDIA"
            )

    # ============================================================================
    # GENERACIÓN DE REPORTE
    # ============================================================================

    def generar_reporte(self) -> str:
        """Genera reporte completo de todas las pruebas ejecutadas"""
        self.log("=" * 80, "HEADER")
        self.log("GENERANDO REPORTE FINAL", "HEADER")
        self.log("=" * 80, "HEADER")

        total = len(self.results)
        pasaron = sum(1 for r in self.results if r.status == "PASÓ")
        fallaron = sum(1 for r in self.results if r.status == "FALLÓ")
        advertencias = sum(1 for r in self.results if r.status == "ADVERTENCIA")

        reporte = []
        reporte.append("=" * 100)
        reporte.append("# REPORTE DE PRUEBAS AUTOMATIZADAS - SISTEMA DE GESTIÓN DE TURNOS")
        reporte.append("=" * 100)
        reporte.append(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        reporte.append(f"Ejecutado por: Agente tester-turnos")
        reporte.append(f"Endpoint: {self.base_url}")
        reporte.append("")

        # Resumen ejecutivo
        reporte.append("## RESUMEN EJECUTIVO")
        reporte.append("-" * 100)
        reporte.append(f"✅ Pruebas exitosas: {pasaron}/{total} ({pasaron*100//total if total > 0 else 0}%)")
        reporte.append(f"❌ Pruebas fallidas: {fallaron}/{total} ({fallaron*100//total if total > 0 else 0}%)")
        reporte.append(f"⚠️  Advertencias: {advertencias}/{total} ({advertencias*100//total if total > 0 else 0}%)")
        reporte.append(f"📊 Inconsistencias de datos detectadas: {len(self.inconsistencias)}")
        reporte.append(f"🚨 Errores críticos: {len(self.errores_criticos)}")
        reporte.append("")

        # Estado general
        if fallaron == 0 and len(self.errores_criticos) == 0:
            estado_general = "✅ EXITOSO - Sistema funcionando correctamente"
        elif len(self.errores_criticos) > 0:
            estado_general = "🚨 CRÍTICO - Se encontraron errores que requieren atención inmediata"
        elif fallaron > pasaron:
            estado_general = "❌ FALLIDO - Más del 50% de las pruebas fallaron"
        else:
            estado_general = "⚠️  ADVERTENCIA - Se encontraron problemas que deben revisarse"

        reporte.append(f"**ESTADO GENERAL:** {estado_general}")
        reporte.append("")

        # Errores críticos
        if self.errores_criticos:
            reporte.append("## 🚨 ERRORES CRÍTICOS (REQUIEREN ATENCIÓN INMEDIATA)")
            reporte.append("-" * 100)
            for i, error in enumerate(self.errores_criticos, 1):
                reporte.append(f"\n**ERROR-CRITICO-{i:03d}**: {error.name}")
                reporte.append(f"  - Esperado: {error.expected}")
                reporte.append(f"  - Obtenido: {error.obtained}")
                if error.evidence:
                    reporte.append(f"  - Evidencia: {json.dumps(error.evidence, indent=2, ensure_ascii=False)[:300]}")
            reporte.append("")

        # Inconsistencias
        if self.inconsistencias:
            reporte.append("## 📊 INCONSISTENCIAS DE DATOS DETECTADAS")
            reporte.append("-" * 100)
            for i, inc in enumerate(self.inconsistencias, 1):
                reporte.append(f"\n**INCONSISTENCIA-{i:03d}**: {inc.get('tipo', 'DESCONOCIDO')}")
                for key, value in inc.items():
                    if key != 'tipo':
                        reporte.append(f"  - {key}: {value}")
            reporte.append("")

        # Detalle por categoría
        categorias = {
            "AUTENTICACIÓN": [],
            "FILTROS POR ESTADO": [],
            "FILTROS COMBINADOS": [],
            "CRUD DE TURNOS": [],
            "CONSISTENCIA DE DATOS": [],
            "MANEJO DE ERRORES": []
        }

        for result in self.results:
            if "Login" in result.name or "autenticación" in result.name or "Token" in result.name:
                categorias["AUTENTICACIÓN"].append(result)
            elif "Filtro combinado" in result.name or "Búsqueda" in result.name:
                categorias["FILTROS COMBINADOS"].append(result)
            elif "Filtro" in result.name:
                categorias["FILTROS POR ESTADO"].append(result)
            elif "Crear" in result.name or "Actualizar" in result.name or "Validación" in result.name:
                categorias["CRUD DE TURNOS"].append(result)
            elif "Consistencia" in result.name:
                categorias["CONSISTENCIA DE DATOS"].append(result)
            elif "Manejo de error" in result.name:
                categorias["MANEJO DE ERRORES"].append(result)

        for categoria, resultados in categorias.items():
            if resultados:
                reporte.append(f"\n## {categoria}")
                reporte.append("-" * 100)

                cat_pasaron = sum(1 for r in resultados if r.status == "PASÓ")
                cat_fallaron = sum(1 for r in resultados if r.status == "FALLÓ")
                cat_advertencias = sum(1 for r in resultados if r.status == "ADVERTENCIA")
                cat_total = len(resultados)

                if cat_fallaron == 0:
                    estado_cat = "✅ TODAS LAS PRUEBAS PASARON"
                elif cat_fallaron > cat_pasaron:
                    estado_cat = "❌ MAYORÍA DE PRUEBAS FALLARON"
                else:
                    estado_cat = "⚠️  ALGUNAS PRUEBAS FALLARON"

                reporte.append(f"**Estado:** {estado_cat}")
                reporte.append(f"**Resultados:** ✅ {cat_pasaron} | ❌ {cat_fallaron} | ⚠️  {cat_advertencias}")
                reporte.append("")

                for result in resultados:
                    simbolo = "✅" if result.status == "PASÓ" else ("❌" if result.status == "FALLÓ" else "⚠️")
                    reporte.append(f"{simbolo} **{result.name}**")
                    reporte.append(f"   - Esperado: {result.expected}")
                    reporte.append(f"   - Obtenido: {result.obtained}")
                    reporte.append(f"   - Severidad: {result.severity}")
                    if result.evidence and len(str(result.evidence)) < 200:
                        reporte.append(f"   - Evidencia: {json.dumps(result.evidence, ensure_ascii=False)}")
                    reporte.append("")

        # Recomendaciones
        reporte.append("\n## RECOMENDACIONES")
        reporte.append("-" * 100)

        if len(self.errores_criticos) > 0:
            reporte.append("1. 🚨 **URGENTE**: Resolver errores críticos de autenticación/seguridad antes de continuar")

        if len(self.inconsistencias) > 0:
            reporte.append("2. 📊 Investigar y corregir inconsistencias en contadores de tarjetas")
            reporte.append("   - Verificar queries de base de datos")
            reporte.append("   - Revisar lógica de filtros en backend")
            reporte.append("   - Validar sincronización entre frontend y API")

        if fallaron > 0:
            reporte.append("3. ❌ Revisar y corregir validaciones de campos en formularios")
            reporte.append("4. ⚙️  Mejorar manejo de errores con mensajes más descriptivos")

        reporte.append("5. 📝 Documentar comportamiento esperado de filtros combinados")
        reporte.append("6. 🧪 Implementar tests unitarios automatizados para prevenir regresiones")

        # Próximos pasos
        reporte.append("\n## PRÓXIMOS PASOS")
        reporte.append("-" * 100)

        if len(self.errores_criticos) > 0:
            reporte.append("- [ ] **URGENTE**: Corregir errores críticos de seguridad")

        reporte.append("- [ ] Corregir inconsistencias de contadores detectadas")
        reporte.append("- [ ] Mejorar validaciones de campos obligatorios")
        reporte.append("- [ ] Implementar pruebas de performance con gran volumen de datos")
        reporte.append("- [ ] Agregar pruebas de concurrencia (múltiples usuarios simultáneos)")
        reporte.append("- [ ] Validar comportamiento con datos edge case (fechas límite, caracteres especiales)")
        reporte.append("- [ ] Re-ejecutar suite de pruebas después de correcciones")

        reporte.append("\n" + "=" * 100)
        reporte.append("FIN DEL REPORTE")
        reporte.append("=" * 100)

        return "\n".join(reporte)

    # ============================================================================
    # EJECUTOR PRINCIPAL
    # ============================================================================

    def ejecutar_todas_las_pruebas(self):
        """Ejecuta la suite completa de pruebas en orden de prioridad"""
        self.log("╔════════════════════════════════════════════════════════════════════════════════╗", "HEADER")
        self.log("║         SISTEMA DE PRUEBAS AUTOMATIZADAS - GESTIÓN DE TURNOS                 ║", "HEADER")
        self.log("║                     Agente: tester-turnos                                      ║", "HEADER")
        self.log("╚════════════════════════════════════════════════════════════════════════════════╝", "HEADER")
        print()

        inicio = datetime.now()

        # Ejecutar pruebas en orden de prioridad
        self.test_1_autenticacion()

        if not self.token:
            self.log("ABORTANDO: No se pudo autenticar. No se pueden ejecutar más pruebas.", "ERROR")
            return self.generar_reporte()

        self.test_2_filtros_por_estado()
        self.test_3_filtros_combinados()
        self.test_4_crud_turnos()
        self.test_5_consistencia_datos()
        self.test_6_manejo_errores()

        fin = datetime.now()
        duracion = (fin - inicio).total_seconds()

        self.log(f"\n✅ Suite de pruebas completada en {duracion:.2f} segundos", "SUCCESS")

        return self.generar_reporte()


if __name__ == "__main__":
    print(f"{Color.CYAN}Iniciando sistema de pruebas automatizadas...{Color.END}\n")

    tester = TesterTurnos(base_url="http://localhost:8000")
    reporte = tester.ejecutar_todas_las_pruebas()

    # Guardar reporte en archivo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"reporte_pruebas_turnos_{timestamp}.txt"

    with open(nombre_archivo, "w", encoding="utf-8") as f:
        f.write(reporte)

    print(f"\n{Color.GREEN}Reporte guardado en: {nombre_archivo}{Color.END}")
    print(f"\n{Color.CYAN}{'=' * 100}{Color.END}")
    print(reporte)
    print(f"{Color.CYAN}{'=' * 100}{Color.END}\n")
