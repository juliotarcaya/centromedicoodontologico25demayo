#!/bin/bash

echo "=== GET /api/pacientes (como lo hace el formulario) ==="
curl -s "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@clinica.com&password=admin123" | python -m json.tool

echo -e "\n\n=== Login para obtener token ==="
RESPONSE=$(curl -s -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@clinica.com&password=admin123")

TOKEN=$(echo $RESPONSE | python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

echo "Token obtenido: ${TOKEN:0:50}..."

echo -e "\n\n=== GET /api/profesionales (como lo hace el formulario) ==="
curl -s "http://localhost:8000/api/profesionales?habilitado=true&limit=100" \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo -e "\n\n=== Creando cita de prueba ==="
curl -X POST "http://localhost:8000/api/citas" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"paciente_id":2,"profesional_id":1,"fecha_hora":"2025-12-15T10:00:00","duracion_minutos":30,"motivo":"Control odontologico","notas":"Prueba desde script"}' | python -m json.tool
