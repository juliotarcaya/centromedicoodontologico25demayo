#!/bin/bash
# Guía Rápida - API de Historias Clínicas Odontológicas
# Ejemplos de uso con curl

BASE_URL="http://localhost:8000"

# Colores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "========================================="
echo " API HISTORIAS CLÍNICAS - GUÍA RÁPIDA"
echo "========================================="
echo ""

# ============================================
# 1. LOGIN
# ============================================
echo -e "${BLUE}1. LOGIN${NC}"
echo "curl -X POST $BASE_URL/api/auth/login \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{"
echo "    \"email\": \"admin@clinica.com\","
echo "    \"password\": \"admin123\""
echo "  }'"
echo ""

read -p "Presiona ENTER para ejecutar..."

RESPONSE=$(curl -s -X POST $BASE_URL/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@clinica.com",
    "password": "admin123"
  }')

echo "$RESPONSE" | python -m json.tool 2>/dev/null || echo "$RESPONSE"

# Extraer token
TOKEN=$(echo $RESPONSE | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}ERROR: No se pudo obtener el token${NC}"
    exit 1
fi

echo -e "${GREEN}Token obtenido exitosamente${NC}"
echo ""
sleep 2

# ============================================
# 2. OBTENER CATÁLOGOS
# ============================================
echo -e "${BLUE}2. OBTENER CATÁLOGO DE PIEZAS DENTALES${NC}"
echo "curl -X GET $BASE_URL/api/historias-clinicas/catalogos/piezas \\"
echo "  -H \"Authorization: Bearer \$TOKEN\""
echo ""

read -p "Presiona ENTER para ejecutar..."

curl -s -X GET $BASE_URL/api/historias-clinicas/catalogos/piezas \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool | head -20

echo "... (mostrando primeras 20 líneas)"
echo ""
sleep 2

# ============================================
# 3. OBTENER HISTORIA CLÍNICA
# ============================================
echo -e "${BLUE}3. OBTENER HISTORIA CLÍNICA DEL PACIENTE 1${NC}"
echo "curl -X GET $BASE_URL/api/historias-clinicas/paciente/1 \\"
echo "  -H \"Authorization: Bearer \$TOKEN\""
echo ""

read -p "Presiona ENTER para ejecutar..."

curl -s -X GET $BASE_URL/api/historias-clinicas/paciente/1 \
  -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo ""
sleep 2

# ============================================
# 4. CREAR EVALUACIÓN
# ============================================
echo -e "${BLUE}4. CREAR EVALUACIÓN CLÍNICA${NC}"
echo "curl -X POST $BASE_URL/api/historias-clinicas/evaluaciones \\"
echo "  -H \"Authorization: Bearer \$TOKEN\" \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '...'"
echo ""

read -p "Ingresa el episodio_id (o ENTER para saltar): "
if [ ! -z "$REPLY" ]; then
    EPISODIO_ID=$REPLY

    curl -s -X POST $BASE_URL/api/historias-clinicas/evaluaciones \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d "{
        \"episodio_id\": $EPISODIO_ID,
        \"anamnesis\": {
          \"motivo_consulta\": \"Control periódico\",
          \"antecedentes_medicos\": [\"Hipertensión\"],
          \"alergias\": [\"Penicilina\"],
          \"medicacion_actual\": [\"Enalapril\"],
          \"habitos\": {
            \"fumador\": false,
            \"bruxismo\": true,
            \"higiene_oral\": \"buena\"
          }
        },
        \"examen_clinico\": {
          \"extraoral\": {\"simetria_facial\": \"normal\"},
          \"intraoral\": {\"mucosa\": \"normal\"},
          \"tejidos_blandos\": {\"encias\": \"inflamación leve\"}
        },
        \"signos_vitales\": {
          \"presion_arterial\": \"120/80\",
          \"frecuencia_cardiaca\": 72,
          \"temperatura\": 36.5
        },
        \"notas\": \"Paciente presenta buena higiene oral.\"
      }" | python -m json.tool

    echo ""
fi

# ============================================
# 5. CREAR ODONTOGRAMA
# ============================================
echo -e "${BLUE}5. CREAR ODONTOGRAMA${NC}"
echo "curl -X POST $BASE_URL/api/historias-clinicas/odontogramas \\"
echo "  -H \"Authorization: Bearer \$TOKEN\" \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '...'"
echo ""

read -p "Ingresa el evaluacion_id (o ENTER para saltar): "
if [ ! -z "$REPLY" ]; then
    EVALUACION_ID=$REPLY

    curl -s -X POST $BASE_URL/api/historias-clinicas/odontogramas \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d "{
        \"evaluacion_id\": $EVALUACION_ID,
        \"esquema\": \"FDI\",
        \"notas\": \"Odontograma inicial\",
        \"piezas\": [
          {
            \"pieza_codigo\": \"11\",
            \"estado\": \"sano\",
            \"caras\": null,
            \"observaciones\": null
          },
          {
            \"pieza_codigo\": \"16\",
            \"estado\": \"cariado\",
            \"caras\": \"{\\\"oclusal\\\": \\\"caries\\\"}\",
            \"observaciones\": \"Caries profunda\"
          },
          {
            \"pieza_codigo\": \"26\",
            \"estado\": \"obturado\",
            \"caras\": \"{\\\"oclusal\\\": \\\"obturacion\\\"}\",
            \"observaciones\": \"Obturación en buen estado\"
          }
        ]
      }" | python -m json.tool

    echo ""
fi

# ============================================
# 6. CREAR DIAGNÓSTICO
# ============================================
echo -e "${BLUE}6. CREAR DIAGNÓSTICO${NC}"
echo "curl -X POST $BASE_URL/api/historias-clinicas/diagnosticos \\"
echo "  -H \"Authorization: Bearer \$TOKEN\" \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '...'"
echo ""

read -p "Ingresa el episodio_id (o ENTER para saltar): "
if [ ! -z "$REPLY" ]; then
    EPISODIO_ID=$REPLY

    curl -s -X POST $BASE_URL/api/historias-clinicas/diagnosticos \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d "{
        \"episodio_id\": $EPISODIO_ID,
        \"diagnostico_codigo\": \"K02.1\",
        \"pieza_codigo\": \"16\",
        \"severidad\": \"moderada\",
        \"notas\": \"Caries de dentina en pieza 16\"
      }" | python -m json.tool

    echo ""
fi

# ============================================
# 7. CREAR PROCEDIMIENTO
# ============================================
echo -e "${BLUE}7. CREAR PROCEDIMIENTO${NC}"
echo "curl -X POST $BASE_URL/api/historias-clinicas/procedimientos \\"
echo "  -H \"Authorization: Bearer \$TOKEN\" \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '...'"
echo ""

read -p "Ingresa el episodio_id (o ENTER para saltar): "
if [ ! -z "$REPLY" ]; then
    EPISODIO_ID=$REPLY

    curl -s -X POST $BASE_URL/api/historias-clinicas/procedimientos \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d "{
        \"episodio_id\": $EPISODIO_ID,
        \"procedimiento_codigo\": \"OBTU002\",
        \"pieza_codigo\": \"16\",
        \"cantidad\": 1,
        \"estado\": \"pendiente\",
        \"precio\": 4500.00,
        \"notas\": \"Obturación con resina composite\"
      }" | python -m json.tool

    echo ""
fi

echo "========================================="
echo " GUÍA COMPLETADA"
echo "========================================="
echo ""
echo "Para más información, consulta:"
echo "  - MODULO_HISTORIAS_CLINICAS.md"
echo "  - Documentación API: http://localhost:8000/docs"
echo ""
