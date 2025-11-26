-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------
-- -----------------------------------------------------
-- Schema odontologia_hc
-- -----------------------------------------------------

-- -----------------------------------------------------
-- Schema odontologia_hc
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `odontologia_hc` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci ;
USE `odontologia_hc` ;

-- -----------------------------------------------------
-- Table `odontologia_hc`.`consultorios`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`consultorios` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(100) NOT NULL,
  `direccion` TEXT NULL DEFAULT NULL,
  `telefono` VARCHAR(30) NULL DEFAULT NULL,
  `activo` TINYINT(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`))
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`pacientes`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`pacientes` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `documento` VARCHAR(30) NULL DEFAULT NULL,
  `nombre` VARCHAR(100) NOT NULL,
  `apellido` VARCHAR(100) NOT NULL,
  `fecha_nacimiento` DATE NULL DEFAULT NULL,
  `sexo` VARCHAR(20) NULL DEFAULT NULL,
  `email` VARCHAR(120) NULL DEFAULT NULL,
  `telefono` VARCHAR(30) NULL DEFAULT NULL,
  `activo` TINYINT(1) NOT NULL DEFAULT '1',
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `documento` (`documento` ASC) VISIBLE,
  INDEX `idx_pacientes_nombre` (`apellido` ASC, `nombre` ASC) VISIBLE,
  INDEX `idx_pacientes_documento` (`documento` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`historias_clinicas`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`historias_clinicas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `notas` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `paciente_id` (`paciente_id` ASC) VISIBLE,
  CONSTRAINT `fk_hc_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `odontologia_hc`.`pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`usuarios`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`usuarios` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `email` VARCHAR(120) NOT NULL,
  `nombre` VARCHAR(100) NOT NULL,
  `apellido` VARCHAR(100) NOT NULL,
  `hash_password` VARCHAR(255) NOT NULL,
  `activo` TINYINT(1) NOT NULL DEFAULT '1',
  `ultimo_login` DATETIME NULL DEFAULT NULL,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `email` (`email` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`profesionales`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`profesionales` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario_id` INT NULL DEFAULT NULL,
  `matricula` VARCHAR(50) NOT NULL,
  `especialidad` VARCHAR(80) NULL DEFAULT NULL,
  `horario` JSON NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `matricula` (`matricula` ASC) VISIBLE,
  UNIQUE INDEX `usuario_id` (`usuario_id` ASC) VISIBLE,
  CONSTRAINT `fk_profesional_usuario`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `odontologia_hc`.`usuarios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`episodios`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`episodios` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `historia_id` INT NOT NULL,
  `consultorio_id` INT NULL DEFAULT NULL,
  `profesional_id` INT NULL DEFAULT NULL,
  `fecha` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `motivo` TEXT NULL DEFAULT NULL,
  `estado` VARCHAR(30) NOT NULL DEFAULT 'abierto',
  PRIMARY KEY (`id`),
  INDEX `idx_episodios_historia` (`historia_id` ASC) VISIBLE,
  INDEX `idx_episodios_fecha` (`fecha` ASC) VISIBLE,
  INDEX `idx_episodios_profesional` (`profesional_id` ASC, `fecha` ASC) VISIBLE,
  INDEX `fk_ep_consultorio` (`consultorio_id` ASC) VISIBLE,
  CONSTRAINT `fk_ep_consultorio`
    FOREIGN KEY (`consultorio_id`)
    REFERENCES `odontologia_hc`.`consultorios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_ep_historia`
    FOREIGN KEY (`historia_id`)
    REFERENCES `odontologia_hc`.`historias_clinicas` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_ep_profesional`
    FOREIGN KEY (`profesional_id`)
    REFERENCES `odontologia_hc`.`profesionales` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`anexos`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`anexos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `episodio_id` INT NOT NULL,
  `tipo` VARCHAR(40) NOT NULL,
  `archivo_url` TEXT NOT NULL,
  `metadata` JSON NULL DEFAULT NULL,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_anexo_episodio` (`episodio_id` ASC) VISIBLE,
  CONSTRAINT `fk_anexo_episodio`
    FOREIGN KEY (`episodio_id`)
    REFERENCES `odontologia_hc`.`episodios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`auditoria`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`auditoria` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `usuario_id` INT NULL DEFAULT NULL,
  `accion` VARCHAR(120) NOT NULL,
  `entidad` VARCHAR(120) NOT NULL,
  `entidad_id` VARCHAR(60) NOT NULL,
  `detalle` JSON NULL DEFAULT NULL,
  `realizado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `idx_auditoria_entidad` (`entidad` ASC, `entidad_id` ASC) VISIBLE,
  INDEX `idx_auditoria_usuario` (`usuario_id` ASC, `realizado_en` ASC) VISIBLE,
  CONSTRAINT `fk_auditoria_usuario`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `odontologia_hc`.`usuarios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`obras_sociales`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`obras_sociales` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(120) NOT NULL,
  `codigo` VARCHAR(30) NULL DEFAULT NULL,
  `activo` TINYINT(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`),
  UNIQUE INDEX `uq_obras_nombre` (`nombre` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`piezas_catalogo`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`piezas_catalogo` (
  `codigo` VARCHAR(10) NOT NULL,
  `descripcion` VARCHAR(100) NULL DEFAULT NULL,
  PRIMARY KEY (`codigo`))
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`procedimientos_catalogo`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`procedimientos_catalogo` (
  `codigo` VARCHAR(20) NOT NULL,
  `nombre` VARCHAR(120) NOT NULL,
  `descripcion` TEXT NULL DEFAULT NULL,
  `duracion_min` INT NULL DEFAULT NULL,
  `precio_base` DECIMAL(12,2) NULL DEFAULT NULL,
  PRIMARY KEY (`codigo`))
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`autorizaciones`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`autorizaciones` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `obra_social_id` INT NULL DEFAULT NULL,
  `procedimiento_codigo` VARCHAR(20) NOT NULL,
  `pieza_codigo` VARCHAR(10) NULL DEFAULT NULL,
  `numero_autorizacion` VARCHAR(60) NULL DEFAULT NULL,
  `vigente_desde` DATE NULL DEFAULT NULL,
  `vigente_hasta` DATE NULL DEFAULT NULL,
  `archivo_url` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_auto_paciente` (`paciente_id` ASC) VISIBLE,
  INDEX `idx_auto_obra` (`obra_social_id` ASC) VISIBLE,
  INDEX `fk_auto_proc` (`procedimiento_codigo` ASC) VISIBLE,
  INDEX `fk_auto_pieza` (`pieza_codigo` ASC) VISIBLE,
  CONSTRAINT `fk_auto_obra`
    FOREIGN KEY (`obra_social_id`)
    REFERENCES `odontologia_hc`.`obras_sociales` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_auto_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `odontologia_hc`.`pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_auto_pieza`
    FOREIGN KEY (`pieza_codigo`)
    REFERENCES `odontologia_hc`.`piezas_catalogo` (`codigo`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_auto_proc`
    FOREIGN KEY (`procedimiento_codigo`)
    REFERENCES `odontologia_hc`.`procedimientos_catalogo` (`codigo`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`consentimientos_plantilla`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`consentimientos_plantilla` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(120) NOT NULL,
  `contenido` MEDIUMTEXT NOT NULL,
  `version` INT NOT NULL DEFAULT '1',
  `activo` TINYINT(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`))
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`consentimientos`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`consentimientos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `episodio_id` INT NOT NULL,
  `plantilla_id` INT NOT NULL,
  `firmado_por_paciente` TINYINT(1) NOT NULL DEFAULT '0',
  `firmado_por_profesional` TINYINT(1) NOT NULL DEFAULT '0',
  `firmado_en` DATETIME NULL DEFAULT NULL,
  `archivo_url` TEXT NULL DEFAULT NULL,
  `variables` JSON NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_consent_episodio` (`episodio_id` ASC) VISIBLE,
  INDEX `fk_consent_plantilla` (`plantilla_id` ASC) VISIBLE,
  CONSTRAINT `fk_consent_episodio`
    FOREIGN KEY (`episodio_id`)
    REFERENCES `odontologia_hc`.`episodios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_consent_plantilla`
    FOREIGN KEY (`plantilla_id`)
    REFERENCES `odontologia_hc`.`consentimientos_plantilla` (`id`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`diagnosticos_catalogo`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`diagnosticos_catalogo` (
  `codigo` VARCHAR(20) NOT NULL,
  `nombre` VARCHAR(120) NOT NULL,
  `descripcion` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`codigo`))
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`disponibilidad_profesional`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`disponibilidad_profesional` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `profesional_id` INT NOT NULL,
  `dia_semana` TINYINT NOT NULL,
  `hora_inicio` TIME NOT NULL,
  `hora_fin` TIME NOT NULL,
  `consultorio_id` INT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_disp_prof` (`profesional_id` ASC, `dia_semana` ASC) VISIBLE,
  INDEX `fk_disp_consultorio` (`consultorio_id` ASC) VISIBLE,
  CONSTRAINT `fk_disp_consultorio`
    FOREIGN KEY (`consultorio_id`)
    REFERENCES `odontologia_hc`.`consultorios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_disp_profesional`
    FOREIGN KEY (`profesional_id`)
    REFERENCES `odontologia_hc`.`profesionales` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`episodio_diagnostico`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`episodio_diagnostico` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `episodio_id` INT NOT NULL,
  `diagnostico_codigo` VARCHAR(20) NOT NULL,
  `pieza_codigo` VARCHAR(10) NULL DEFAULT NULL,
  `severidad` VARCHAR(20) NULL DEFAULT NULL,
  `notas` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_diag_episodio` (`episodio_id` ASC) VISIBLE,
  INDEX `idx_diag_catalogo` (`diagnostico_codigo` ASC) VISIBLE,
  INDEX `fk_diag_pieza` (`pieza_codigo` ASC) VISIBLE,
  CONSTRAINT `fk_diag_catalogo`
    FOREIGN KEY (`diagnostico_codigo`)
    REFERENCES `odontologia_hc`.`diagnosticos_catalogo` (`codigo`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE,
  CONSTRAINT `fk_diag_episodio`
    FOREIGN KEY (`episodio_id`)
    REFERENCES `odontologia_hc`.`episodios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_diag_pieza`
    FOREIGN KEY (`pieza_codigo`)
    REFERENCES `odontologia_hc`.`piezas_catalogo` (`codigo`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`episodio_procedimiento`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`episodio_procedimiento` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `episodio_id` INT NOT NULL,
  `procedimiento_codigo` VARCHAR(20) NOT NULL,
  `pieza_codigo` VARCHAR(10) NULL DEFAULT NULL,
  `cantidad` INT NOT NULL DEFAULT '1',
  `estado` VARCHAR(20) NOT NULL DEFAULT 'pendiente',
  `precio` DECIMAL(12,2) NULL DEFAULT NULL,
  `notas` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_proc_episodio` (`episodio_id` ASC) VISIBLE,
  INDEX `idx_proc_estado` (`estado` ASC) VISIBLE,
  INDEX `fk_proc_catalogo` (`procedimiento_codigo` ASC) VISIBLE,
  INDEX `fk_proc_pieza` (`pieza_codigo` ASC) VISIBLE,
  CONSTRAINT `fk_proc_catalogo`
    FOREIGN KEY (`procedimiento_codigo`)
    REFERENCES `odontologia_hc`.`procedimientos_catalogo` (`codigo`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE,
  CONSTRAINT `fk_proc_episodio`
    FOREIGN KEY (`episodio_id`)
    REFERENCES `odontologia_hc`.`episodios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_proc_pieza`
    FOREIGN KEY (`pieza_codigo`)
    REFERENCES `odontologia_hc`.`piezas_catalogo` (`codigo`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`evaluaciones`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`evaluaciones` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `episodio_id` INT NOT NULL,
  `anamnesis` JSON NULL DEFAULT NULL,
  `examen_clinico` JSON NULL DEFAULT NULL,
  `signos_vitales` JSON NULL DEFAULT NULL,
  `notas` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_eval_episodio` (`episodio_id` ASC) VISIBLE,
  CONSTRAINT `fk_eval_episodio`
    FOREIGN KEY (`episodio_id`)
    REFERENCES `odontologia_hc`.`episodios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`facturas`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`facturas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NULL DEFAULT NULL,
  `episodio_id` INT NULL DEFAULT NULL,
  `fecha` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `total` DECIMAL(12,2) NOT NULL,
  `moneda` VARCHAR(10) NOT NULL DEFAULT 'ARS',
  `estado` VARCHAR(20) NOT NULL DEFAULT 'emitida',
  `observaciones` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_factura_paciente` (`paciente_id` ASC, `fecha` ASC) VISIBLE,
  INDEX `idx_factura_estado` (`estado` ASC) VISIBLE,
  INDEX `fk_factura_episodio` (`episodio_id` ASC) VISIBLE,
  CONSTRAINT `fk_factura_episodio`
    FOREIGN KEY (`episodio_id`)
    REFERENCES `odontologia_hc`.`episodios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_factura_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `odontologia_hc`.`pacientes` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`factura_items`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`factura_items` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `factura_id` INT NOT NULL,
  `procedimiento_id` INT NULL DEFAULT NULL,
  `descripcion` VARCHAR(200) NOT NULL,
  `cantidad` INT NOT NULL DEFAULT '1',
  `precio_unitario` DECIMAL(12,2) NOT NULL,
  `subtotal` DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_items_factura` (`factura_id` ASC) VISIBLE,
  INDEX `fk_items_procedimiento` (`procedimiento_id` ASC) VISIBLE,
  CONSTRAINT `fk_items_factura`
    FOREIGN KEY (`factura_id`)
    REFERENCES `odontologia_hc`.`facturas` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_items_procedimiento`
    FOREIGN KEY (`procedimiento_id`)
    REFERENCES `odontologia_hc`.`episodio_procedimiento` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`google_tokens`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`google_tokens` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario_id` INT NOT NULL,
  `access_token` TEXT NOT NULL,
  `refresh_token` TEXT NOT NULL,
  `token_type` VARCHAR(20) NULL DEFAULT NULL,
  `expires_in` INT NULL DEFAULT NULL,
  `scope` TEXT NULL DEFAULT NULL,
  `creado_en` DATETIME NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizado_en` DATETIME NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `fk_google_usuario` (`usuario_id` ASC) VISIBLE,
  CONSTRAINT `fk_google_usuario`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `odontologia_hc`.`usuarios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`odontogramas`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`odontogramas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `evaluacion_id` INT NOT NULL,
  `esquema` VARCHAR(20) NOT NULL DEFAULT 'FDI',
  `notas` TEXT NULL DEFAULT NULL,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `evaluacion_id` (`evaluacion_id` ASC) VISIBLE,
  CONSTRAINT `fk_odo_evaluacion`
    FOREIGN KEY (`evaluacion_id`)
    REFERENCES `odontologia_hc`.`evaluaciones` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`odontograma_pieza`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`odontograma_pieza` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `odontograma_id` INT NOT NULL,
  `pieza_codigo` VARCHAR(10) NOT NULL,
  `estado` VARCHAR(40) NOT NULL,
  `caras` JSON NULL DEFAULT NULL,
  `observaciones` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_odo_pieza` (`odontograma_id` ASC, `pieza_codigo` ASC) VISIBLE,
  INDEX `fk_odo_pieza_catalogo` (`pieza_codigo` ASC) VISIBLE,
  CONSTRAINT `fk_odo_pieza_catalogo`
    FOREIGN KEY (`pieza_codigo`)
    REFERENCES `odontologia_hc`.`piezas_catalogo` (`codigo`)
    ON DELETE RESTRICT
    ON UPDATE CASCADE,
  CONSTRAINT `fk_odo_pieza_odontograma`
    FOREIGN KEY (`odontograma_id`)
    REFERENCES `odontologia_hc`.`odontogramas` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`pacientes_contacto`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`pacientes_contacto` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `tipo` VARCHAR(30) NOT NULL,
  `valor` TEXT NOT NULL,
  `principal` TINYINT(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`),
  INDEX `idx_contacto_paciente` (`paciente_id` ASC) VISIBLE,
  CONSTRAINT `fk_contacto_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `odontologia_hc`.`pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`pagos`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`pagos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `factura_id` INT NOT NULL,
  `fecha` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `medio` VARCHAR(30) NOT NULL,
  `monto` DECIMAL(12,2) NOT NULL,
  `referencia` VARCHAR(120) NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_pagos_factura` (`factura_id` ASC) VISIBLE,
  CONSTRAINT `fk_pagos_factura`
    FOREIGN KEY (`factura_id`)
    REFERENCES `odontologia_hc`.`facturas` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`permisos`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`permisos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `clave` VARCHAR(100) NOT NULL,
  `descripcion` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `clave` (`clave` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`planes_cobertura`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`planes_cobertura` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `obra_social_id` INT NOT NULL,
  `nombre` VARCHAR(120) NOT NULL,
  `reglas` JSON NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_plan_obra` (`obra_social_id` ASC) VISIBLE,
  CONSTRAINT `fk_plan_obra`
    FOREIGN KEY (`obra_social_id`)
    REFERENCES `odontologia_hc`.`obras_sociales` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`roles`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`roles` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(50) NOT NULL,
  `descripcion` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `nombre` (`nombre` ASC) VISIBLE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`rol_permiso`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`rol_permiso` (
  `rol_id` INT NOT NULL,
  `permiso_id` INT NOT NULL,
  PRIMARY KEY (`rol_id`, `permiso_id`),
  INDEX `fk_rol_permiso_permiso` (`permiso_id` ASC) VISIBLE,
  CONSTRAINT `fk_rol_permiso_permiso`
    FOREIGN KEY (`permiso_id`)
    REFERENCES `odontologia_hc`.`permisos` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_rol_permiso_rol`
    FOREIGN KEY (`rol_id`)
    REFERENCES `odontologia_hc`.`roles` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`sesiones`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`sesiones` (
  `id` CHAR(36) NOT NULL,
  `usuario_id` INT NOT NULL,
  `iniciado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `expiracion` DATETIME NOT NULL,
  `ip` VARCHAR(45) NULL DEFAULT NULL,
  `ua` TEXT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `fk_sesiones_usuario` (`usuario_id` ASC) VISIBLE,
  CONSTRAINT `fk_sesiones_usuario`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `odontologia_hc`.`usuarios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`turnos`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`turnos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `paciente_id` INT NOT NULL,
  `profesional_id` INT NULL DEFAULT NULL,
  `consultorio_id` INT NULL DEFAULT NULL,
  `inicio` DATETIME NOT NULL,
  `fin` DATETIME NOT NULL,
  `motivo` VARCHAR(160) NULL DEFAULT NULL,
  `estado` VARCHAR(20) NOT NULL DEFAULT 'programado',
  `episodio_id` INT NULL DEFAULT NULL,
  `notas` TEXT NULL DEFAULT NULL,
  `creado_por` INT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_turnos_prof_fecha` (`profesional_id` ASC, `inicio` ASC) VISIBLE,
  INDEX `idx_turnos_paciente_fecha` (`paciente_id` ASC, `inicio` ASC) VISIBLE,
  INDEX `idx_turnos_estado` (`estado` ASC) VISIBLE,
  INDEX `fk_turno_consultorio` (`consultorio_id` ASC) VISIBLE,
  INDEX `fk_turno_episodio` (`episodio_id` ASC) VISIBLE,
  INDEX `fk_turno_creado_por` (`creado_por` ASC) VISIBLE,
  CONSTRAINT `fk_turno_consultorio`
    FOREIGN KEY (`consultorio_id`)
    REFERENCES `odontologia_hc`.`consultorios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_turno_creado_por`
    FOREIGN KEY (`creado_por`)
    REFERENCES `odontologia_hc`.`usuarios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_turno_episodio`
    FOREIGN KEY (`episodio_id`)
    REFERENCES `odontologia_hc`.`episodios` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE,
  CONSTRAINT `fk_turno_paciente`
    FOREIGN KEY (`paciente_id`)
    REFERENCES `odontologia_hc`.`pacientes` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_turno_profesional`
    FOREIGN KEY (`profesional_id`)
    REFERENCES `odontologia_hc`.`profesionales` (`id`)
    ON DELETE SET NULL
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`turno_recordatorio`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`turno_recordatorio` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `turno_id` INT NOT NULL,
  `canal` VARCHAR(20) NOT NULL,
  `enviado_en` DATETIME NULL DEFAULT NULL,
  `estado` VARCHAR(20) NOT NULL DEFAULT 'pendiente',
  `payload` JSON NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_recordatorio_turno` (`turno_id` ASC) VISIBLE,
  CONSTRAINT `fk_recordatorio_turno`
    FOREIGN KEY (`turno_id`)
    REFERENCES `odontologia_hc`.`turnos` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `odontologia_hc`.`usuario_rol`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `odontologia_hc`.`usuario_rol` (
  `usuario_id` INT NOT NULL,
  `rol_id` INT NOT NULL,
  PRIMARY KEY (`usuario_id`, `rol_id`),
  INDEX `fk_usuario_rol_rol` (`rol_id` ASC) VISIBLE,
  CONSTRAINT `fk_usuario_rol_rol`
    FOREIGN KEY (`rol_id`)
    REFERENCES `odontologia_hc`.`roles` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_usuario_rol_usuario`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `odontologia_hc`.`usuarios` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
