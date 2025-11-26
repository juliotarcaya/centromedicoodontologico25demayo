-- ============================================================
-- Migración: Agregar columna creado_en a tabla episodios
-- Fecha: 2025-11-25
-- Descripción: Sincronizar tabla episodios con BaseModel
-- ============================================================

USE odontologia_hc;

-- Agregar columna creado_en a la tabla episodios
ALTER TABLE episodios
ADD COLUMN creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
AFTER id;

-- Actualizar registros existentes con la fecha de la columna 'fecha' si existe
-- O usar la fecha actual si no hay datos en 'fecha'
UPDATE episodios
SET creado_en = COALESCE(fecha, NOW())
WHERE creado_en IS NULL OR creado_en = '0000-00-00 00:00:00';

-- Verificar que la columna se agregó correctamente
DESCRIBE episodios;

-- Mostrar algunos registros para verificar
SELECT id, creado_en, fecha, estado
FROM episodios
LIMIT 5;

-- ============================================================
-- FIN DE LA MIGRACIÓN
-- ============================================================
