#!/usr/bin/env python3
"""
Suite de Testing Completo - Sistema de Historias Clínicas
Ejecutado por el Orquestador de Sistemas Clínicos
"""

import requests
import json
from datetime import datetime
from typing import Dict, List, Any

BASE_URL = "http://localhost:8000"

class TestRunner:
    def __init__(self):
        self.results = []
        self.token = None
        self.paciente_id = None
        self.profesional_id = None
        self.cita_id = None

    def login(self):
        """Obtener token de autenticación"""
        print("\n🔐 OBTENIENDO TOKEN DE AUTENTICACIÓN...")
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            data={"username": "admin@clinica.com", "password": "admin123"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        if response.status_code == 200:
            self.token = response.json()["access_token"]
            print(f"✅ Token obtenido exitosamente")
            print(f"   Expira en: {response.json()['expires_in']} segundos")
            return True
        else:
            print(f"❌ Error al obtener token: {response.status_code}")
            return False

    def run_test(self, name: str, method: str, endpoint: str, **kwargs):
        """Ejecutar un test y registrar resultado"""
        print(f"\n🧪 {name}")

        headers = kwargs.get('headers', {})
        if self.token and 'Authorization' not in headers:
            headers['Authorization'] = f"Bearer {self.token}"
        kwargs['headers'] = headers

        try:
            response = getattr(requests, method.lower())(f"{BASE_URL}{endpoint}", **kwargs)

            result = {
                "test": name,
                "status_code": response.status_code,
                "passed": False,
                "response": None,
                "error": None
            }

            try:
                result["response"] = response.json()
            except:
                result["response"] = response.text[:200]

            # Determinar si pasó
            expected_code = kwargs.get('expected_code', 200)
            result["passed"] = response.status_code == expected_code

            if result["passed"]:
                print(f"   ✅ PASÓ (HTTP {response.status_code})")
            else:
                print(f"   ❌ FALLÓ (HTTP {response.status_code}, esperado: {expected_code})")

            self.results.append(result)
            return response

        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            self.results.append({
                "test": name,
                "passed": False,
                "error": str(e)
            })
            return None

    def run_all_tests(self):
        """Ejecutar todos los tests"""
        print("="*80)
        print("🚀 INICIANDO SUITE COMPLETA DE TESTING")
        print("="*80)

        # Login
        if not self.login():
            print("❌ No se pudo autenticar. Abortando tests.")
            return

        # ========== FASE 1: AUTENTICACIÓN ==========
        print("\n" + "="*80)
        print("📍 FASE 1: TESTS DE AUTENTICACIÓN")
        print("="*80)

        # Test 1.1: Login exitoso (ya hecho arriba)
        self.results.append({"test": "1.1 Login exitoso", "passed": True, "status_code": 200})

        # Test 1.2: Login con password incorrecta
        response = self.run_test(
            "1.2 Login con password incorrecta",
            "POST",
            "/api/auth/login",
            data={"username": "admin@clinica.com", "password": "wrongpassword"},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            expected_code=401
        )

        # Test 1.3: Acceso sin token
        temp_token = self.token
        self.token = None
        self.run_test(
            "1.3 Acceso sin token",
            "GET",
            "/api/pacientes",
            expected_code=401
        )
        self.token = temp_token

        # Test 1.4: Token inválido
        self.run_test(
            "1.4 Token inválido",
            "GET",
            "/api/pacientes",
            headers={"Authorization": "Bearer token_invalido_xyz"},
            expected_code=401
        )

        # Test 1.5: GET /api/auth/me
        self.run_test(
            "1.5 Obtener información de usuario autenticado",
            "GET",
            "/api/auth/me"
        )

        # ========== FASE 2: MÓDULO DE PACIENTES ==========
        print("\n" + "="*80)
        print("📍 FASE 2: TESTS DE MÓDULO DE PACIENTES")
        print("="*80)

        # Test 2.1: Listar pacientes
        response = self.run_test(
            "2.1 Listar pacientes",
            "GET",
            "/api/pacientes?skip=0&limit=10"
        )

        # Test 2.2: Crear paciente válido
        response = self.run_test(
            "2.2 Crear paciente válido",
            "POST",
            "/api/pacientes",
            json={
                "tipo_documento": "DNI",
                "documento": "33445566",
                "nombre": "Orquestador",
                "apellido": "Testing",
                "fecha_nacimiento": "1985-05-15",
                "sexo": "Femenino",
                "email": "orquestador.testing@test.com",
                "telefono": "+54 11 9999-7777"
            },
            expected_code=201
        )

        if response and response.status_code == 201:
            self.paciente_id = response.json().get("id")
            print(f"   💾 Paciente creado con ID: {self.paciente_id}")

        # Test 2.3: Crear paciente con email inválido
        self.run_test(
            "2.3 Crear paciente con email inválido",
            "POST",
            "/api/pacientes",
            json={
                "tipo_documento": "DNI",
                "documento": "99887766",
                "nombre": "Invalid",
                "apellido": "Email",
                "fecha_nacimiento": "1990-01-01",
                "sexo": "Masculino",
                "email": "not-an-email",
                "telefono": "+54 11 1234-5678"
            },
            expected_code=422
        )

        # Test 2.4: Crear paciente duplicado
        self.run_test(
            "2.4 Crear paciente duplicado (mismo documento)",
            "POST",
            "/api/pacientes",
            json={
                "tipo_documento": "DNI",
                "documento": "33445566",  # Mismo que el anterior
                "nombre": "Duplicado",
                "apellido": "Test",
                "fecha_nacimiento": "1990-01-01",
                "sexo": "Masculino",
                "email": "duplicate@test.com",
                "telefono": "+54 11 1234-5678"
            },
            expected_code=400
        )

        # Test 2.5: Obtener paciente por ID
        if self.paciente_id:
            self.run_test(
                "2.5 Obtener paciente por ID",
                "GET",
                f"/api/pacientes/{self.paciente_id}"
            )

        # Test 2.6: Actualizar paciente
        if self.paciente_id:
            self.run_test(
                "2.6 Actualizar datos de paciente",
                "PUT",
                f"/api/pacientes/{self.paciente_id}",
                json={
                    "telefono": "+54 11 8888-6666",
                    "email": "updated.orquestador@test.com"
                }
            )

        # Test 2.7: Buscar pacientes
        self.run_test(
            "2.7 Buscar pacientes por nombre",
            "GET",
            "/api/pacientes?buscar=Orquestador"
        )

        # ========== FASE 3: MÓDULO DE PROFESIONALES ==========
        print("\n" + "="*80)
        print("📍 FASE 3: TESTS DE MÓDULO DE PROFESIONALES")
        print("="*80)

        # Test 3.1: Listar profesionales
        response = self.run_test(
            "3.1 Listar profesionales",
            "GET",
            "/api/profesionales?skip=0&limit=10"
        )

        if response and response.status_code == 200:
            try:
                profesionales = response.json()
                if profesionales and len(profesionales) > 0:
                    self.profesional_id = profesionales[0].get("id")
                    print(f"   💾 Usando profesional existente ID: {self.profesional_id}")
            except:
                pass

        # Test 3.2: Filtrar profesionales habilitados
        self.run_test(
            "3.2 Filtrar profesionales habilitados",
            "GET",
            "/api/profesionales?habilitado=true"
        )

        # ========== FASE 4: MÓDULO DE CITAS ==========
        print("\n" + "="*80)
        print("📍 FASE 4: TESTS DE MÓDULO DE CITAS")
        print("="*80)

        # Test 4.1: Listar citas
        self.run_test(
            "4.1 Listar citas",
            "GET",
            "/api/citas"
        )

        # Test 4.2: Crear cita válida
        if self.paciente_id and self.profesional_id:
            response = self.run_test(
                "4.2 Crear cita válida",
                "POST",
                "/api/citas",
                json={
                    "paciente_id": self.paciente_id,
                    "profesional_id": self.profesional_id,
                    "fecha_hora": "2025-12-20T15:00:00",
                    "duracion_minutos": 30,
                    "motivo": "Control de testing automatizado",
                    "notas": "Cita creada por orquestador"
                },
                expected_code=201
            )

            if response and response.status_code == 201:
                self.cita_id = response.json().get("id")
                print(f"   💾 Cita creada con ID: {self.cita_id}")

        # Test 4.3: Crear cita en fecha pasada
        if self.paciente_id and self.profesional_id:
            self.run_test(
                "4.3 Crear cita en fecha pasada (debe fallar)",
                "POST",
                "/api/citas",
                json={
                    "paciente_id": self.paciente_id,
                    "profesional_id": self.profesional_id,
                    "fecha_hora": "2020-01-01T10:00:00",
                    "duracion_minutos": 30,
                    "motivo": "Cita en el pasado"
                },
                expected_code=400
            )

        # Test 4.4: Filtrar citas por paciente
        if self.paciente_id:
            self.run_test(
                "4.4 Filtrar citas por paciente",
                "GET",
                f"/api/citas?paciente_id={self.paciente_id}"
            )

        # ========== FASE 5: TESTS DE SEGURIDAD ==========
        print("\n" + "="*80)
        print("📍 FASE 5: TESTS DE SEGURIDAD")
        print("="*80)

        # Test 5.1: SQL Injection en búsqueda
        self.run_test(
            "5.1 SQL Injection en búsqueda (debe estar sanitizado)",
            "GET",
            "/api/pacientes?buscar=' OR '1'='1"
        )

        # Test 5.2: XSS en campos de texto
        response = self.run_test(
            "5.2 XSS en campos de texto (debe escapar script)",
            "POST",
            "/api/pacientes",
            json={
                "tipo_documento": "DNI",
                "documento": "11223344",
                "nombre": "<script>alert('XSS')</script>",
                "apellido": "Test",
                "fecha_nacimiento": "1990-01-01",
                "sexo": "Masculino",
                "email": "xss@test.com",
                "telefono": "+54 11 1234-5678"
            },
            expected_code=201
        )

        # Verificar que el script fue escapado
        if response and response.status_code == 201:
            nombre = response.json().get("nombre")
            if "<script>" in nombre:
                print(f"   ⚠️  ADVERTENCIA: Script no fue escapado correctamente!")
            else:
                print(f"   ✅ Script fue sanitizado/escapado correctamente")

        # Test 5.3: Límite de paginación
        self.run_test(
            "5.3 Límite de paginación excesivo",
            "GET",
            "/api/pacientes?limit=1000000"
        )

        # Test 5.4: Campos requeridos faltantes
        self.run_test(
            "5.4 Crear paciente sin campos requeridos",
            "POST",
            "/api/pacientes",
            json={
                "nombre": "Incompleto"
            },
            expected_code=422
        )

    def generate_report(self):
        """Generar reporte final"""
        print("\n" + "="*80)
        print("📊 RESUMEN DE TESTING")
        print("="*80)

        total = len(self.results)
        passed = sum(1 for r in self.results if r.get("passed"))
        failed = total - passed
        success_rate = (passed / total * 100) if total > 0 else 0

        print(f"\n📈 ESTADÍSTICAS:")
        print(f"   Total de tests: {total}")
        print(f"   ✅ Exitosos: {passed} ({success_rate:.1f}%)")
        print(f"   ❌ Fallidos: {failed} ({100-success_rate:.1f}%)")

        if failed > 0:
            print(f"\n❌ TESTS FALLIDOS:")
            for r in self.results:
                if not r.get("passed"):
                    print(f"   - {r['test']}")
                    if 'status_code' in r:
                        print(f"     Código HTTP: {r['status_code']}")
                    if 'error' in r and r['error']:
                        print(f"     Error: {r['error']}")

        # Guardar reporte JSON
        report_file = f"REPORTE_TESTING_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "summary": {
                    "total": total,
                    "passed": passed,
                    "failed": failed,
                    "success_rate": success_rate
                },
                "results": self.results
            }, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Reporte guardado en: {report_file}")

        return success_rate >= 80  # 80% mínimo para considerar exitoso

if __name__ == "__main__":
    runner = TestRunner()
    runner.run_all_tests()
    success = runner.generate_report()

    print("\n" + "="*80)
    if success:
        print("🎉 TESTING COMPLETADO EXITOSAMENTE")
    else:
        print("⚠️  TESTING COMPLETADO CON ADVERTENCIAS")
    print("="*80)
