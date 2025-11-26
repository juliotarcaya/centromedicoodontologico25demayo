-- =====================================================
-- SCRIPT DE MIGRACIÓN - MEJORAS AL MODELO DE DATOS
-- Sistema de Historias Clínicas Odontológicas
-- =====================================================
-- Fecha: 2025-11-20
-- Versión: 1.1 (Corregida para compatibilidad MySQL)
-- Descripción: Implementa mejoras críticas e importantes
--              al modelo de datos existente
-- =====================================================

USE `odontologia_hc`;

-- Configuración inicial
SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- =====================================================
-- PROCEDIMIENTO AUXILIAR PARA AGREGAR COLUMNAS
-- =====================================================
DELIMITER $$

DROP PROCEDURE IF EXISTS agregar_columna$$
CREATE PROCEDURE agregar_columna(
    IN p_tabla VARCHAR(64),
    IN p_columna VARCHAR(64),
    IN p_definicion TEXT
)
BEGIN
    DECLARE columna_existe INT DEFAULT 0;

    SELECT COUNT(*) INTO columna_existe
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = p_tabla
      AND COLUMN_NAME = p_columna;

    IF columna_existe = 0 THEN
        SET @sql = CONCAT('ALTER TABLE `', p_tabla, '` ADD COLUMN `', p_columna, '` ', p_definicion);
        PREPARE stmt FROM @sql;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
    END IF;
END$$

DROP PROCEDURE IF EXISTS agregar_indice$$
CREATE PROCEDURE agregar_indice(
    IN p_tabla VARCHAR(64),
    IN p_indice VARCHAR(64),
    IN p_definicion TEXT
)
BEGIN
    DECLARE indice_existe INT DEFAULT 0;

    SELECT COUNT(*) INTO indice_existe
    FROM information_schema.STATISTICS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = p_tabla
      AND INDEX_NAME = p_indice;

    IF indice_existe = 0 THEN
        SET @sql = CONCAT('ALTER TABLE `', p_tabla, '` ADD ', p_definicion);
        PREPARE stmt FROM @sql;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
    END IF;
END$$

DELIMITER ;

-- =====================================================
-- 1. MEJORAS EN TABLA PACIENTES
-- =====================================================

CALL agregar_columna('pacientes', 'tipo_documento', "VARCHAR(20) DEFAULT 'DNI' COMMENT 'Tipo de documento: DNI, PASAPORTE, LC, LE, CI' AFTER `id`");

CALL agregar_columna('pacientes', 'cuit_cuil', "VARCHAR(13) COMMENT 'CUIT/CUIL del paciente para facturación' AFTER `documento`");

CALL agregar_columna('pacientes', 'direccion', "TEXT COMMENT 'Dirección completa del paciente' AFTER `telefono`");

CALL agregar_columna('pacientes', 'ciudad', "VARCHAR(100) AFTER `direccion`");

CALL agregar_columna('pacientes', 'provincia', "VARCHAR(100) AFTER `ciudad`");

CALL agregar_columna('pacientes', 'codigo_postal', "VARCHAR(10) AFTER `provincia`");

CALL agregar_columna('pacientes', 'grupo_sanguineo', "VARCHAR(5) COMMENT 'Grupo sanguíneo: A+, A-, B+, B-, AB+, AB-, O+, O-' AFTER `sexo`");

CALL agregar_columna('pacientes', 'estado_civil', "VARCHAR(20) COMMENT 'Estado civil: Soltero, Casado, Divorciado, Viudo, Concubinato' AFTER `grupo_sanguineo`");

CALL agregar_columna('pacientes', 'ocupacion', "VARCHAR(100) AFTER `estado_civil`");

-- Agregar índices
CALL agregar_indice('pacientes', 'idx_pacientes_cuit', "INDEX `idx_pacientes_cuit` (`cuit_cuil`)");

CALL agregar_indice('pacientes', 'idx_pacientes_activo_apellido', "INDEX `idx_pacientes_activo_apellido` (`activo`, `apellido`, `nombre`)");


-- =====================================================
-- 2. NUEVA TABLA: PACIENTE_OBRA_SOCIAL
-- =====================================================

CREATE TABLE IF NOT EXISTS `paciente_obra_social` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `obra_social_id` INT NOT NULL,
  `nro_afiliado` VARCHAR(50) NOT NULL COMMENT 'Número de afiliado',
  `plan_id` INT NULL COMMENT 'Plan de cobertura específico',
  `vigente_desde` DATE NULL COMMENT 'Fecha de inicio de vigencia',
  `vigente_hasta` DATE NULL COMMENT 'Fecha de fin de vigencia',
  `activo` TINYINT(1) NOT NULL DEFAULT 1 COMMENT 'Obra social actualmente activa',
  `credencial_url` TEXT NULL COMMENT 'URL de la imagen de la credencial',
  `observaciones` TEXT NULL,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_paciente_os_paciente` (`paciente_id`),
  INDEX `idx_paciente_os_obra` (`obra_social_id`),
  INDEX `idx_paciente_os_activo` (`activo`, `paciente_id`),
  CONSTRAINT `fk_paciente_os_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_paciente_os_obra`
    FOREIGN KEY (`obra_social_id`)
    REFERENCES `obras_sociales` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_paciente_os_plan`
    FOREIGN KEY (`plan_id`)
    REFERENCES `planes_cobertura` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Relación entre pacientes y obras sociales con datos de afiliación';


-- =====================================================
-- 3. NUEVA TABLA: ALERGIAS
-- =====================================================

CREATE TABLE IF NOT EXISTS `alergias` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `tipo` VARCHAR(50) NOT NULL COMMENT 'Tipo: medicamento, alimento, ambiental, latex, otros',
  `descripcion` TEXT NOT NULL COMMENT 'Descripción detallada de la alergia',
  `severidad` VARCHAR(20) NULL COMMENT 'Severidad: leve, moderada, grave, anafilaxia',
  `fecha_deteccion` DATE NULL COMMENT 'Fecha en que se detectó la alergia',
  `sintomas` TEXT NULL COMMENT 'Síntomas que presenta',
  `activo` TINYINT(1) NOT NULL DEFAULT 1 COMMENT 'Si la alergia sigue siendo relevante',
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_alergia_paciente` (`paciente_id`),
  INDEX `idx_alergia_activo` (`activo`),
  CONSTRAINT `fk_alergia_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Alergias de los pacientes';


-- =====================================================
-- 4. NUEVA TABLA: ANTECEDENTES_MEDICOS
-- =====================================================

CREATE TABLE IF NOT EXISTS `antecedentes_medicos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `tipo` VARCHAR(50) NOT NULL COMMENT 'Tipo: patologico, quirurgico, familiar, traumatico',
  `descripcion` TEXT NOT NULL COMMENT 'Descripción del antecedente',
  `fecha` DATE NULL COMMENT 'Fecha del evento/diagnóstico',
  `tratamiento_actual` TEXT NULL COMMENT 'Tratamiento que recibe actualmente',
  `activo` TINYINT(1) NOT NULL DEFAULT 1 COMMENT 'Si el antecedente sigue siendo relevante',
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_antecedente_paciente` (`paciente_id`, `tipo`),
  INDEX `idx_antecedente_activo` (`activo`),
  CONSTRAINT `fk_antecedente_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Antecedentes médicos de los pacientes';


-- =====================================================
-- 5. NUEVA TABLA: MEDICACION_ACTUAL
-- =====================================================

CREATE TABLE IF NOT EXISTS `medicacion_actual` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `nombre_medicamento` VARCHAR(120) NOT NULL,
  `dosis` VARCHAR(50) NULL COMMENT 'Ej: 500mg, 1 comprimido',
  `frecuencia` VARCHAR(50) NULL COMMENT 'Ej: cada 8 horas, 2 veces al día',
  `via_administracion` VARCHAR(30) NULL COMMENT 'oral, intravenosa, topica, etc',
  `fecha_inicio` DATE NULL,
  `fecha_fin` DATE NULL COMMENT 'NULL si es medicación crónica',
  `motivo` TEXT NULL COMMENT 'Motivo por el cual toma la medicación',
  `activo` TINYINT(1) NOT NULL DEFAULT 1,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_medicacion_paciente` (`paciente_id`),
  INDEX `idx_medicacion_activo` (`activo`),
  CONSTRAINT `fk_medicacion_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Medicación actual que toman los pacientes';


-- =====================================================
-- 6. MEJORAS EN SEGURIDAD - TABLA USUARIOS
-- =====================================================

CALL agregar_columna('usuarios', 'intentos_login', "INT NOT NULL DEFAULT 0 COMMENT 'Contador de intentos fallidos de login' AFTER `hash_password`");

CALL agregar_columna('usuarios', 'bloqueado_hasta', "DATETIME NULL COMMENT 'Fecha hasta la cual la cuenta está bloqueada' AFTER `intentos_login`");

CALL agregar_columna('usuarios', 'debe_cambiar_password', "TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Indica si el usuario debe cambiar su password en el próximo login' AFTER `bloqueado_hasta`");

CALL agregar_columna('usuarios', 'password_cambiado_en', "DATETIME NULL COMMENT 'Fecha del último cambio de contraseña' AFTER `debe_cambiar_password`");

CALL agregar_columna('usuarios', 'ultimo_ip', "VARCHAR(45) NULL COMMENT 'Última IP desde la cual se conectó' AFTER `ultimo_login`");


-- =====================================================
-- 7. NUEVA TABLA: RECUPERACION_PASSWORD
-- =====================================================

CREATE TABLE IF NOT EXISTS `recuperacion_password` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario_id` INT NOT NULL,
  `token` VARCHAR(255) NOT NULL COMMENT 'Token único para recuperación',
  `expira_en` DATETIME NOT NULL COMMENT 'Fecha de expiración del token',
  `usado` TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Si el token ya fue utilizado',
  `ip_solicitud` VARCHAR(45) NULL COMMENT 'IP desde donde se solicitó',
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `uq_token` (`token`),
  INDEX `idx_recuperacion_usuario` (`usuario_id`),
  INDEX `idx_recuperacion_token_valido` (`token`, `usado`, `expira_en`),
  CONSTRAINT `fk_recuperacion_usuario`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `usuarios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Tokens para recuperación de contraseña';


-- =====================================================
-- 8. MEJORAS EN AUDITORÍA - CAMPOS EN TABLAS CRÍTICAS
-- =====================================================

CALL agregar_columna('episodios', 'actualizado_en', "DATETIME NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP AFTER `fecha`");

CALL agregar_columna('episodios', 'actualizado_por', "INT NULL COMMENT 'Usuario que realizó la última actualización' AFTER `actualizado_en`");

CALL agregar_indice('episodios', 'idx_episodio_actualizado_por', "INDEX `idx_episodio_actualizado_por` (`actualizado_por`)");

CALL agregar_columna('evaluaciones', 'creado_en', "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP AFTER `notas`");

CALL agregar_columna('evaluaciones', 'actualizado_en', "DATETIME NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP AFTER `creado_en`");

CALL agregar_columna('evaluaciones', 'creado_por', "INT NULL COMMENT 'Usuario que creó la evaluación' AFTER `actualizado_en`");

CALL agregar_columna('consentimientos', 'creado_en', "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP AFTER `variables`");

CALL agregar_columna('consentimientos', 'creado_por', "INT NULL COMMENT 'Usuario que creó el consentimiento' AFTER `creado_en`");


-- =====================================================
-- 9. MEJORAS EN FACTURACIÓN
-- =====================================================

CALL agregar_columna('facturas', 'numero_factura', "VARCHAR(50) NULL COMMENT 'Número de factura legal' AFTER `id`");

CALL agregar_columna('facturas', 'tipo_factura', "CHAR(1) NULL COMMENT 'Tipo de factura: A, B, C' AFTER `numero_factura`");

CALL agregar_columna('facturas', 'cae', "VARCHAR(20) NULL COMMENT 'Código de Autorización Electrónico (AFIP)' AFTER `tipo_factura`");

CALL agregar_columna('facturas', 'vencimiento_cae', "DATE NULL COMMENT 'Fecha de vencimiento del CAE' AFTER `cae`");

CALL agregar_columna('facturas', 'punto_venta', "INT NULL COMMENT 'Punto de venta que emitió la factura' AFTER `vencimiento_cae`");

CALL agregar_indice('facturas', 'uq_numero_factura', "UNIQUE INDEX `uq_numero_factura` (`numero_factura`)");

CALL agregar_indice('facturas', 'idx_facturas_fecha_estado', "INDEX `idx_facturas_fecha_estado` (`fecha`, `estado`)");


-- =====================================================
-- 10. MEJORAS EN OBRAS SOCIALES
-- =====================================================

CALL agregar_columna('obras_sociales', 'cuit', "VARCHAR(13) NULL COMMENT 'CUIT de la obra social' AFTER `codigo`");

CALL agregar_columna('obras_sociales', 'telefono', "VARCHAR(30) NULL AFTER `cuit`");

CALL agregar_columna('obras_sociales', 'email', "VARCHAR(120) NULL AFTER `telefono`");

CALL agregar_columna('obras_sociales', 'direccion', "TEXT NULL AFTER `email`");


-- =====================================================
-- 11. MEJORAS EN TURNOS
-- =====================================================

CALL agregar_columna('turnos', 'duracion_minutos', "INT NULL DEFAULT 30 COMMENT 'Duración estimada del turno en minutos' AFTER `fin`");

CALL agregar_columna('turnos', 'color', "VARCHAR(7) NULL DEFAULT '#3788d8' COMMENT 'Color hex para mostrar en calendario' AFTER `duracion_minutos`");

CALL agregar_columna('turnos', 'motivo_cancelacion', "TEXT NULL COMMENT 'Motivo por el cual se canceló el turno' AFTER `estado`");

CALL agregar_indice('turnos', 'idx_turnos_fecha', "INDEX `idx_turnos_fecha` (`inicio`, `fin`)");


-- =====================================================
-- 12. NUEVA TABLA: CONTACTOS_EMERGENCIA
-- =====================================================

CREATE TABLE IF NOT EXISTS `contactos_emergencia` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `nombre_completo` VARCHAR(200) NOT NULL,
  `relacion` VARCHAR(50) NULL COMMENT 'Relacion con el paciente: padre, madre, hijo, conyuge, amigo',
  `telefono_principal` VARCHAR(30) NOT NULL,
  `telefono_alternativo` VARCHAR(30) NULL,
  `email` VARCHAR(120) NULL,
  `direccion` TEXT NULL,
  `principal` TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Contacto principal de emergencia',
  `activo` TINYINT(1) NOT NULL DEFAULT 1,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_contacto_emergencia_paciente` (`paciente_id`),
  INDEX `idx_contacto_emergencia_principal` (`paciente_id`, `principal`),
  CONSTRAINT `fk_contacto_emergencia_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Contactos de emergencia de los pacientes';


-- =====================================================
-- 13. NUEVA TABLA: NOTIFICACIONES
-- =====================================================

CREATE TABLE IF NOT EXISTS `notificaciones` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario_id` INT NULL COMMENT 'Usuario destinatario (NULL si es para paciente)',
  `paciente_id` INT NULL COMMENT 'Paciente destinatario (NULL si es para usuario)',
  `tipo` VARCHAR(50) NOT NULL COMMENT 'Tipo: turno, factura, resultado, recordatorio, sistema',
  `titulo` VARCHAR(200) NOT NULL,
  `mensaje` TEXT NOT NULL,
  `leido` TINYINT(1) NOT NULL DEFAULT 0,
  `canal` VARCHAR(20) NOT NULL DEFAULT 'sistema' COMMENT 'Canal: sistema, email, sms, whatsapp',
  `url_accion` TEXT NULL COMMENT 'URL a la que redirigir al hacer click',
  `metadata` JSON NULL COMMENT 'Datos adicionales en formato JSON',
  `enviado` TINYINT(1) NOT NULL DEFAULT 0,
  `enviado_en` DATETIME NULL,
  `leido_en` DATETIME NULL,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_notif_usuario` (`usuario_id`, `leido`),
  INDEX `idx_notif_paciente` (`paciente_id`, `leido`),
  INDEX `idx_notif_tipo` (`tipo`),
  INDEX `idx_notif_creado` (`creado_en`),
  CONSTRAINT `fk_notif_usuario`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `usuarios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_notif_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Sistema general de notificaciones';


-- =====================================================
-- 14. NUEVA TABLA: ARCHIVOS (Centralización)
-- =====================================================

CREATE TABLE IF NOT EXISTS `archivos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre_original` VARCHAR(255) NOT NULL,
  `nombre_almacenado` VARCHAR(255) NOT NULL COMMENT 'Nombre único en el sistema de archivos',
  `ruta` TEXT NOT NULL COMMENT 'Ruta completa del archivo',
  `tipo_mime` VARCHAR(100) NULL,
  `tamano_bytes` BIGINT NULL,
  `entidad_tipo` VARCHAR(50) NOT NULL COMMENT 'Tipo de entidad: anexo, consentimiento, autorizacion, credencial',
  `entidad_id` INT NOT NULL COMMENT 'ID de la entidad relacionada',
  `checksum` VARCHAR(64) NULL COMMENT 'Hash SHA256 para verificación de integridad',
  `version` INT NOT NULL DEFAULT 1 COMMENT 'Versión del archivo',
  `version_anterior_id` INT NULL COMMENT 'ID del archivo que reemplazó',
  `subido_por` INT NULL,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_archivo_entidad` (`entidad_tipo`, `entidad_id`),
  INDEX `idx_archivo_checksum` (`checksum`),
  INDEX `idx_archivo_version` (`version_anterior_id`),
  INDEX `idx_archivo_subido_por` (`subido_por`),
  CONSTRAINT `fk_archivo_subido_por`
    FOREIGN KEY (`subido_por`)
    REFERENCES `usuarios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_archivo_version_anterior`
    FOREIGN KEY (`version_anterior_id`)
    REFERENCES `archivos` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE
) ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci
COMMENT = 'Gestión centralizada de archivos con versionado';


-- =====================================================
-- 15. DATOS INICIALES PARA CATÁLOGOS
-- =====================================================

-- Insertar roles básicos si no existen
INSERT IGNORE INTO `roles` (`nombre`, `descripcion`) VALUES
('ADMIN', 'Administrador del sistema con acceso completo'),
('ODONTOLOGO', 'Profesional odontólogo'),
('SECRETARIA', 'Personal administrativo'),
('RECEPCIONISTA', 'Personal de recepción');

-- Insertar permisos básicos si no existen
INSERT IGNORE INTO `permisos` (`clave`, `descripcion`) VALUES
('pacientes.ver', 'Ver información de pacientes'),
('pacientes.crear', 'Crear nuevos pacientes'),
('pacientes.editar', 'Editar información de pacientes'),
('pacientes.eliminar', 'Eliminar pacientes'),
('historias.ver', 'Ver historias clínicas'),
('historias.crear', 'Crear historias clínicas'),
('historias.editar', 'Editar historias clínicas'),
('turnos.ver', 'Ver turnos'),
('turnos.crear', 'Crear turnos'),
('turnos.editar', 'Editar turnos'),
('turnos.eliminar', 'Eliminar turnos'),
('facturas.ver', 'Ver facturas'),
('facturas.crear', 'Crear facturas'),
('facturas.editar', 'Editar facturas'),
('reportes.ver', 'Ver reportes'),
('usuarios.administrar', 'Administrar usuarios del sistema'),
('configuracion.sistema', 'Configurar el sistema');


-- =====================================================
-- LIMPIEZA DE PROCEDIMIENTOS AUXILIARES
-- =====================================================

DROP PROCEDURE IF EXISTS agregar_columna;
DROP PROCEDURE IF EXISTS agregar_indice;


-- =====================================================
-- RESTAURAR CONFIGURACIÓN
-- =====================================================

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;


-- =====================================================
-- FIN DEL SCRIPT DE MIGRACIÓN
-- =====================================================

SELECT 'Migración completada exitosamente!' AS resultado,
       DATABASE() AS base_de_datos,
       NOW() AS fecha_ejecucion;
