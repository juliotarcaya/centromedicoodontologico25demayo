-- ============================================
-- MIGRACIÓN: Actualizar estados de episodios
-- Fecha: 2025-11-26
-- Descripción: Cambiar estado "abierto" a "activo"
-- ============================================

-- Verificar episodios con estado "abierto"
SELECT
    id,
    historia_id,
    fecha,
    estado,
    motivo
FROM episodios
WHERE estado = 'abierto';

-- Si hay registros con estado "abierto", actualizarlos a "activo"
UPDATE episodios
SET estado = 'activo',
    actualizado_en = CURRENT_TIMESTAMP
WHERE estado = 'abierto';

-- Verificar que la migración se realizó correctamente
SELECT
    estado,
    COUNT(*) as cantidad
FROM episodios
GROUP BY estado
ORDER BY estado;

-- Resultado esperado:
-- estado      | cantidad
-- ------------|----------
-- activo      | N
-- completado  | M
-- cancelado   | P
-- (NO debe aparecer "abierto")
