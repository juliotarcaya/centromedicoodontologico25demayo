@echo off
REM Script de Rollback - Dashboard Backup 2025-11-23
REM Restaura los archivos originales del dashboard

echo ==========================================
echo   ROLLBACK - Dashboard Original
echo   Backup: 2025-11-23 23:08:45
echo ==========================================
echo.

REM Directorio base
set BACKUP_DIR=D:\pj2026\historias_clinicas_3\backend\backups\dashboard_20251123_230845
set BASE_DIR=D:\pj2026\historias_clinicas_3\backend

REM Confirmar con el usuario
set /p CONFIRM="Desea restaurar los archivos originales del dashboard? (S/N): "
if /i not "%CONFIRM%"=="S" (
    echo Operacion cancelada por el usuario.
    exit /b 1
)

echo.
echo [1/3] Restaurando templates\dashboard.html...
if exist "%BACKUP_DIR%\templates\dashboard.html" (
    copy /Y "%BACKUP_DIR%\templates\dashboard.html" "%BASE_DIR%\templates\dashboard.html" > nul
    echo OK dashboard.html restaurado exitosamente
) else (
    echo ERROR: No se encontro el archivo de backup
    exit /b 1
)

echo.
echo [2/3] Restaurando static\css\clinical-design-system.css...
if exist "%BACKUP_DIR%\static\css\clinical-design-system.css" (
    copy /Y "%BACKUP_DIR%\static\css\clinical-design-system.css" "%BASE_DIR%\static\css\clinical-design-system.css" > nul
    echo OK clinical-design-system.css restaurado exitosamente
) else (
    echo ERROR: No se encontro el archivo de backup CSS
    exit /b 1
)

echo.
echo [3/3] Eliminando archivos nuevos (si existen)...
if exist "%BASE_DIR%\static\js\dashboard.js" (
    del "%BASE_DIR%\static\js\dashboard.js"
    echo OK dashboard.js eliminado (archivo nuevo)
) else (
    echo - dashboard.js no existe (nada que eliminar)
)

echo.
echo ==========================================
echo   ROLLBACK COMPLETADO EXITOSAMENTE
echo ==========================================
echo.
echo Archivos restaurados:
echo   OK templates\dashboard.html
echo   OK static\css\clinical-design-system.css
echo.
echo Verifique que el dashboard funcione correctamente.
echo.

pause
