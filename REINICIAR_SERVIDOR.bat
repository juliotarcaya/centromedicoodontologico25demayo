@echo off
echo ========================================
echo REINICIANDO SERVIDOR BACKEND
echo ========================================
echo.

echo 1. Deteniendo procesos Python...
taskkill /IM python.exe /F 2>nul
timeout /t 2 /nobreak >nul

echo.
echo 2. Verificando que no quedan procesos...
tasklist | findstr python.exe

echo.
echo 3. Cambiando al directorio backend...
cd /d D:\pj2026\historias_clinicas_3\backend

echo.
echo 4. Iniciando servidor con uvicorn...
echo.
echo ========================================
echo SERVIDOR INICIANDO...
echo ========================================
echo.

python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause
