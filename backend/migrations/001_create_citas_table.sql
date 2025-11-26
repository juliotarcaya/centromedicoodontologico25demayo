-- ============================================================================
-- MIGRACIÓN: Crear tabla de Citas/Turnos
-- Fecha: 2025-11-22
-- Descripción: Tabla para gestión de citas médicas odontológicas
-- ============================================================================

-- Crear tabla de citas
CREATE TABLE IF NOT EXISTS citas (
    -- Clave primaria
    id INT AUTO_INCREMENT PRIMARY KEY,

    -- Relaciones con otras tablas
    paciente_id INT NOT NULL,
    profesional_id INT NOT NULL,

    -- Información de la cita
    fecha_hora DATETIME NOT NULL,
    duracion_minutos INT NOT NULL DEFAULT 30,
    motivo VARCHAR(255) NULL,
    notas TEXT NULL,

    -- Estado de la cita
    estado ENUM(
        'pendiente',
        'confirmada',
        'en_curso',
        'completada',
        'cancelada',
        'no_asistio'
    ) NOT NULL DEFAULT 'pendiente',

    -- Sistema de recordatorios
    recordatorio_enviado BOOLEAN NOT NULL DEFAULT FALSE,
    fecha_recordatorio DATETIME NULL,

    -- Información de cancelación
    motivo_cancelacion VARCHAR(255) NULL,
    cancelado_por_id INT NULL,
    fecha_cancelacion DATETIME NULL,

    -- Timestamps automáticos
    creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en DATETIME NULL ON UPDATE CURRENT_TIMESTAMP,

    -- Índices para optimizar consultas
    INDEX idx_paciente (paciente_id),
    INDEX idx_profesional (profesional_id),
    INDEX idx_fecha_hora (fecha_hora),
    INDEX idx_estado (estado),
    INDEX idx_fecha_paciente (fecha_hora, paciente_id),
    INDEX idx_fecha_profesional (fecha_hora, profesional_id),

    -- Claves foráneas con integridad referencial
    CONSTRAINT fk_cita_paciente
        FOREIGN KEY (paciente_id)
        REFERENCES pacientes(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_cita_profesional
        FOREIGN KEY (profesional_id)
        REFERENCES profesionales(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_cita_cancelado_por
        FOREIGN KEY (cancelado_por_id)
        REFERENCES usuarios(id)
        ON DELETE SET NULL,

    -- Constraints de validación
    CONSTRAINT chk_duracion_minutos
        CHECK (duracion_minutos >= 15 AND duracion_minutos <= 240),

    CONSTRAINT chk_fecha_cancelacion
        CHECK (
            (estado = 'cancelada' AND fecha_cancelacion IS NOT NULL) OR
            (estado != 'cancelada')
        )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Comentarios en la tabla y columnas
-- ============================================================================

ALTER TABLE citas COMMENT = 'Gestión de citas y turnos médicos odontológicos';

-- ============================================================================
-- Datos de ejemplo (opcional - descomentar si se necesitan datos de prueba)
-- ============================================================================

/*
-- Insertar citas de ejemplo (requiere que existan pacientes y profesionales)
INSERT INTO citas (paciente_id, profesional_id, fecha_hora, duracion_minutos, motivo, estado) VALUES
(1, 1, '2025-11-25 09:00:00', 30, 'Control odontológico general', 'confirmada'),
(2, 1, '2025-11-25 10:00:00', 60, 'Limpieza dental profunda', 'pendiente'),
(3, 2, '2025-11-25 14:00:00', 45, 'Ortodoncia - Control mensual', 'confirmada'),
(1, 2, '2025-11-26 11:00:00', 30, 'Revisión post-tratamiento', 'pendiente');
*/

-- ============================================================================
-- Índices adicionales de optimización (opcional)
-- ============================================================================

-- Índice compuesto para búsquedas de disponibilidad
CREATE INDEX idx_disponibilidad
ON citas(profesional_id, fecha_hora, estado);

-- Índice para reportes de citas por estado y fecha
CREATE INDEX idx_reportes
ON citas(estado, fecha_hora);

-- ============================================================================
-- Triggers para auditoría (opcional)
-- ============================================================================

/*
-- Trigger para registrar cambios de estado
DELIMITER $$

CREATE TRIGGER before_cita_update
BEFORE UPDATE ON citas
FOR EACH ROW
BEGIN
    -- Validar que no se pueda cambiar paciente o profesional
    IF OLD.paciente_id != NEW.paciente_id OR OLD.profesional_id != NEW.profesional_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'No se puede cambiar el paciente o profesional de una cita existente';
    END IF;

    -- Si se está cancelando, verificar que haya motivo
    IF NEW.estado = 'cancelada' AND NEW.motivo_cancelacion IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Debe proporcionar un motivo de cancelación';
    END IF;
END$$

DELIMITER ;
*/

-- ============================================================================
-- Verificación de la creación
-- ============================================================================

-- Mostrar estructura de la tabla
DESCRIBE citas;

-- Mostrar índices creados
SHOW INDEX FROM citas;

-- ============================================================================
-- Fin de la migración
-- ============================================================================
