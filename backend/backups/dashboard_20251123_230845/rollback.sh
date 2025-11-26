#!/bin/bash

# Script de Rollback - Dashboard Backup 2025-11-23
# Restaura los archivos originales del dashboard

echo "=========================================="
echo "  ROLLBACK - Dashboard Original"
echo "  Backup: 2025-11-23 23:08:45"
echo "=========================================="
echo ""

# Directorio base
BACKUP_DIR="D:/pj2026/historias_clinicas_3/backend/backups/dashboard_20251123_230845"
BASE_DIR="D:/pj2026/historias_clinicas_3/backend"

# Confirmar con el usuario
read -p "¿Desea restaurar los archivos originales del dashboard? (s/n): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Ss]$ ]]
then
    echo "Operación cancelada por el usuario."
    exit 1
fi

echo ""
echo "[1/3] Restaurando templates/dashboard.html..."
if [ -f "$BACKUP_DIR/templates/dashboard.html" ]; then
    cp "$BACKUP_DIR/templates/dashboard.html" "$BASE_DIR/templates/dashboard.html"
    echo "✓ dashboard.html restaurado exitosamente"
else
    echo "✗ ERROR: No se encontró el archivo de backup"
    exit 1
fi

echo ""
echo "[2/3] Restaurando static/css/clinical-design-system.css..."
if [ -f "$BACKUP_DIR/static/css/clinical-design-system.css" ]; then
    cp "$BACKUP_DIR/static/css/clinical-design-system.css" "$BASE_DIR/static/css/clinical-design-system.css"
    echo "✓ clinical-design-system.css restaurado exitosamente"
else
    echo "✗ ERROR: No se encontró el archivo de backup CSS"
    exit 1
fi

echo ""
echo "[3/3] Eliminando archivos nuevos (si existen)..."
if [ -f "$BASE_DIR/static/js/dashboard.js" ]; then
    rm "$BASE_DIR/static/js/dashboard.js"
    echo "✓ dashboard.js eliminado (archivo nuevo)"
else
    echo "- dashboard.js no existe (nada que eliminar)"
fi

echo ""
echo "=========================================="
echo "  ROLLBACK COMPLETADO EXITOSAMENTE"
echo "=========================================="
echo ""
echo "Archivos restaurados:"
echo "  ✓ templates/dashboard.html"
echo "  ✓ static/css/clinical-design-system.css"
echo ""
echo "Verifique que el dashboard funcione correctamente."
echo ""
