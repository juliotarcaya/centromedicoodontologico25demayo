# Guía de Migración - Mejoras al Modelo de Datos

## Descripción

Este script implementa **mejoras críticas e importantes** al modelo de datos del sistema de historias clínicas odontológicas. Las mejoras están enfocadas en:

- ✅ Completar información de pacientes
- ✅ Mejorar la seguridad del sistema
- ✅ Implementar auditoría completa
- ✅ Optimizar facturación y cumplimiento fiscal
- ✅ Gestión de alergias y antecedentes médicos
- ✅ Sistema de notificaciones

---

## ⚠️ ANTES DE EJECUTAR

### 1. Backup Obligatorio
```bash
# Crear backup completo de la base de datos
mysqldump -u usuario -p odontologia_hc > backup_odontologia_$(date +%Y%m%d_%H%M%S).sql
```

### 2. Probar en Ambiente de Desarrollo
**NUNCA ejecutes este script directamente en producción sin probarlo antes.**

### 3. Verificar Versión de MySQL
Este script requiere MySQL 5.7+ o MariaDB 10.2+

---

## 📋 Cambios Implementados

### 🔴 CRÍTICOS - Alta Prioridad

#### 1. **Mejoras en Tabla `pacientes`**
- ✅ `tipo_documento`: DNI, PASAPORTE, LC, LE, CI
- ✅ `direccion`, `ciudad`, `provincia`, `codigo_postal`: Dirección completa
- ✅ `grupo_sanguineo`: A+, A-, B+, B-, AB+, AB-, O+, O-
- ✅ `estado_civil`: Soltero, Casado, Divorciado, Viudo
- ✅ `ocupacion`: Profesión del paciente
- ✅ `cuit_cuil`: Para facturación electrónica

**Impacto**: Información más completa del paciente para atención integral.

---

#### 2. **Nueva Tabla: `paciente_obra_social`**
Relación **muchos a muchos** entre pacientes y obras sociales.

**Campos principales:**
- `nro_afiliado`: Número de afiliación
- `plan_id`: Plan específico de cobertura
- `vigente_desde/hasta`: Período de vigencia
- `activo`: Obra social actualmente activa

**Beneficios:**
- Un paciente puede tener múltiples obras sociales
- Historial de cambios de cobertura
- Validación de vigencia

---

#### 3. **Nueva Tabla: `alergias`**
Registro estructurado de alergias del paciente.

**Campos:**
- `tipo`: medicamento, alimento, ambiental, latex, otros
- `descripcion`: Descripción detallada
- `severidad`: leve, moderada, grave, anafilaxia
- `fecha_deteccion`: Cuándo se detectó
- `sintomas`: Síntomas presentados

**Beneficios:**
- Alertas automáticas antes de procedimientos
- Prevención de reacciones adversas
- Historial completo de alergias

---

#### 4. **Nueva Tabla: `antecedentes_medicos`**
Historial médico estructurado.

**Tipos de antecedentes:**
- Patológico (enfermedades previas)
- Quirúrgico (cirugías realizadas)
- Familiar (historial familiar)
- Traumático (accidentes/traumas)

**Beneficios:**
- Evaluación de riesgos pre-operatorios
- Decisiones clínicas más informadas

---

#### 5. **Nueva Tabla: `medicacion_actual`**
Medicamentos que el paciente toma actualmente.

**Campos:**
- `nombre_medicamento`: Nombre comercial o genérico
- `dosis`: Ej: 500mg, 1 comprimido
- `frecuencia`: cada 8 horas, 2 veces al día
- `via_administracion`: oral, IV, tópica
- `motivo`: Por qué toma el medicamento

**Beneficios:**
- Evitar interacciones medicamentosas
- Ajustar tratamientos odontológicos según medicación

---

#### 6. **Mejoras en Seguridad - Tabla `usuarios`**

**Nuevos campos:**
- `intentos_login`: Contador de intentos fallidos
- `bloqueado_hasta`: Bloqueo temporal por seguridad
- `debe_cambiar_password`: Forzar cambio de contraseña
- `password_cambiado_en`: Fecha último cambio
- `ultimo_ip`: IP de última conexión

**Beneficios:**
- Prevención de ataques de fuerza bruta
- Auditoría de accesos
- Políticas de rotación de contraseñas

---

#### 7. **Nueva Tabla: `recuperacion_password`**
Sistema seguro de recuperación de contraseñas.

**Campos:**
- `token`: Token único de recuperación
- `expira_en`: Validez temporal del token
- `usado`: Control de uso único
- `ip_solicitud`: Auditoría de origen

**Beneficios:**
- Recuperación segura de cuentas
- Tokens con expiración automática
- Auditoría completa

---

### 🟡 IMPORTANTES - Media Prioridad

#### 8. **Auditoría en Tablas Críticas**
Se agregaron campos de auditoría en:
- `episodios`: actualizado_en, actualizado_por
- `evaluaciones`: creado_en, actualizado_en, creado_por
- `consentimientos`: creado_en, creado_por

**Beneficios:**
- Trazabilidad completa de cambios
- Cumplimiento legal
- Investigación de incidentes

---

#### 9. **Mejoras en Facturación**

**Nuevos campos:**
- `numero_factura`: Número legal único
- `tipo_factura`: A, B, C (según tipo de responsable)
- `cae`: Código de Autorización Electrónico (AFIP)
- `vencimiento_cae`: Validez del CAE
- `punto_venta`: Punto de venta emisor

**Beneficios:**
- Cumplimiento fiscal (Argentina)
- Facturación electrónica AFIP
- Mejor control contable

---

#### 10. **Nueva Tabla: `contactos_emergencia`**
Contactos para emergencias médicas.

**Campos:**
- `nombre_completo`: Nombre del contacto
- `relacion`: padre, madre, hijo, cónyuge, amigo
- `telefono_principal/alternativo`: Múltiples teléfonos
- `principal`: Marcar contacto prioritario

**Beneficios:**
- Respuesta rápida en emergencias
- Múltiples contactos de respaldo

---

#### 11. **Nueva Tabla: `notificaciones`**
Sistema general de notificaciones.

**Canales soportados:**
- Sistema (in-app)
- Email
- SMS
- WhatsApp

**Tipos de notificación:**
- Recordatorios de turnos
- Facturas pendientes
- Resultados de estudios
- Alertas del sistema

---

#### 12. **Nueva Tabla: `archivos`**
Gestión centralizada de archivos con versionado.

**Características:**
- Control de versiones automático
- Checksum SHA256 para integridad
- Metadata completa (tamaño, tipo MIME)
- Auditoría de subidas

**Beneficios:**
- Historial de cambios en documentos
- Verificación de integridad
- Mejor organización

---

#### 13. **Mejoras en Turnos**

**Nuevos campos:**
- `duracion_minutos`: Duración estimada (default: 30)
- `color`: Color hex para calendario
- `motivo_cancelacion`: Registro de cancelaciones

**Beneficios:**
- Mejor gestión de agenda
- Visualización calendario mejorada
- Análisis de cancelaciones

---

## 🚀 Cómo Ejecutar la Migración

### Paso 1: Verificar conexión a la base de datos
```bash
mysql -u usuario -p
```

### Paso 2: Ejecutar el script
```bash
mysql -u usuario -p odontologia_hc < migracion_mejoras.sql
```

### Paso 3: Verificar ejecución
```bash
mysql -u usuario -p odontologia_hc -e "SHOW TABLES;"
```

Deberías ver las nuevas tablas:
- ✅ alergias
- ✅ antecedentes_medicos
- ✅ medicacion_actual
- ✅ paciente_obra_social
- ✅ recuperacion_password
- ✅ contactos_emergencia
- ✅ notificaciones
- ✅ archivos

---

## 📊 Verificación Post-Migración

### 1. Verificar nuevas tablas
```sql
SELECT COUNT(*) AS total_tablas FROM information_schema.tables
WHERE table_schema = 'odontologia_hc';
```

### 2. Verificar nuevos campos en pacientes
```sql
DESCRIBE pacientes;
```

### 3. Verificar roles y permisos
```sql
SELECT * FROM roles;
SELECT * FROM permisos;
```

---

## 🔄 Pasos Siguientes Recomendados

### 1. **Actualizar la Aplicación**
- Modificar formularios de registro de pacientes
- Agregar secciones de alergias y antecedentes
- Implementar validaciones de campos nuevos

### 2. **Migrar Datos Existentes**
Si tienes datos en producción:

```sql
-- Ejemplo: Migrar teléfonos de pacientes a contacto de emergencia
INSERT INTO contactos_emergencia (paciente_id, nombre_completo, telefono_principal, relacion, principal)
SELECT id, CONCAT(nombre, ' ', apellido, ' - Contacto'), telefono, 'Propio', 1
FROM pacientes
WHERE telefono IS NOT NULL AND telefono != '';
```

### 3. **Configurar Roles y Permisos**
```sql
-- Ejemplo: Asignar permisos al rol ADMIN
INSERT INTO rol_permiso (rol_id, permiso_id)
SELECT r.id, p.id
FROM roles r
CROSS JOIN permisos p
WHERE r.nombre = 'ADMIN';
```

### 4. **Poblar Catálogos**
```sql
-- Piezas dentales (sistema FDI)
INSERT INTO piezas_catalogo (codigo, descripcion) VALUES
('11', 'Incisivo central superior derecho'),
('12', 'Incisivo lateral superior derecho'),
-- ... resto de piezas
('48', 'Tercer molar inferior izquierdo');

-- Procedimientos comunes
INSERT INTO procedimientos_catalogo (codigo, nombre, descripcion, duracion_min, precio_base) VALUES
('EXAMEN', 'Examen Clínico', 'Evaluación oral completa', 30, 2000.00),
('LIMPIEZA', 'Limpieza Dental', 'Profilaxis y limpieza', 45, 3500.00),
('EXTRACCION', 'Extracción Simple', 'Extracción de pieza dental', 30, 4000.00);
```

---

## ⚠️ Consideraciones Importantes

### 1. **Seguridad**
- Los tokens de recuperación de password deben generarse con algoritmos seguros
- Los archivos subidos deben validarse (tipo, tamaño, contenido)
- Implementar rate limiting en endpoints de login

### 2. **Privacidad (Ley de Protección de Datos)**
- Los datos médicos son sensibles
- Implementar encriptación en campos críticos
- Logs de acceso a historias clínicas
- Derecho al olvido (soft delete)

### 3. **Performance**
- Los índices agregados mejoran las búsquedas
- Considerar particionamiento para tablas grandes (auditoria, notificaciones)
- Implementar caché para catálogos

### 4. **Integridad de Datos**
- Validar formatos de CUIT/CUIL (XX-XXXXXXXX-X)
- Validar números de factura según legislación
- Validar fechas de vigencia en obras sociales

---

## 📞 Soporte y Próximos Pasos

Una vez ejecutada la migración, podemos:

1. **Desarrollar las vistas/formularios** para las nuevas funcionalidades
2. **Crear procedimientos almacenados** para operaciones comunes
3. **Implementar triggers** para auditoría automática
4. **Desarrollar API REST** sobre este modelo
5. **Crear reportes** y dashboards

---

## 📝 Changelog

### Versión 1.0 (2025-11-20)
- ✅ Mejoras críticas en pacientes
- ✅ Sistema de alergias y antecedentes
- ✅ Mejoras de seguridad en usuarios
- ✅ Sistema de notificaciones
- ✅ Facturación electrónica (AFIP)
- ✅ Gestión centralizada de archivos
- ✅ Auditoría completa

---

## ❓ Preguntas Frecuentes

**P: ¿Puedo ejecutar el script múltiples veces?**
R: Sí, usa `IF NOT EXISTS` para ser idempotente.

**P: ¿Afecta a los datos existentes?**
R: No, solo agrega campos y tablas nuevas. Los datos actuales se mantienen.

**P: ¿Necesito modificar mi código de aplicación?**
R: Sí, deberás actualizar formularios y lógica de negocio para usar las nuevas tablas.

**P: ¿Funciona en MariaDB?**
R: Sí, compatible con MariaDB 10.2+

---

**¿Listo para ejecutar la migración?** 🚀
