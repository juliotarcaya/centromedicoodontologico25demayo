-- ============================================================
-- Migración: Agregar columnas creado_en y actualizado_en
-- a tablas de episodios que no las tienen
-- Fecha: 2025-11-25
-- ============================================================

USE historias_clinicas;

-- Agregar timestamps a episodio_procedimiento
ALTER TABLE episodio_procedimiento
ADD COLUMN creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP AFTER notas,
ADD COLUMN actualizado_en DATETIME NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP AFTER creado_en;

-- Agregar timestamps a episodio_diagnostico
ALTER TABLE episodio_diagnostico
ADD COLUMN creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP AFTER notas,
ADD COLUMN actualizado_en DATETIME NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP AFTER creado_en;

-- Verificar las columnas agregadas
DESCRIBE episodio_procedimiento;
DESCRIBE episodio_diagnostico;
