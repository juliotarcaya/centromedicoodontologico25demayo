# 🚀 Guía de Despliegue - Sistema de Historias Clínicas Odontológicas

Esta guía te muestra cómo desplegar tu aplicación en producción de 3 formas diferentes.

---

## 📋 Tabla de Contenidos

1. [Requisitos Previos](#requisitos-previos)
2. [Opción 1: Railway.app (Recomendado - Más Fácil)](#opción-1-railwayapp-recomendado)
3. [Opción 2: VPS con Docker (DigitalOcean, Vultr, Linode)](#opción-2-vps-con-docker)
4. [Opción 3: AWS Elastic Beanstalk](#opción-3-aws-elastic-beanstalk)
5. [Configuración de Variables de Entorno](#configuración-de-variables-de-entorno)
6. [Post-Despliegue](#post-despliegue)
7. [Troubleshooting](#troubleshooting)

---

## 📦 Requisitos Previos

### Ya tienes:
- ✅ Base de datos MySQL 8.0 en AWS RDS
- ✅ Aplicación FastAPI funcional
- ✅ Código en repositorio Git

### Debes generar:
```bash
# 1. Clave secreta para JWT (64+ caracteres)
openssl rand -hex 32

# 2. Clave de cifrado Fernet (opcional)
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

## 🎯 Opción 1: Railway.app (Recomendado)

### ¿Por qué Railway?
- ✅ Deploy en 5 minutos
- ✅ SSL automático (HTTPS)
- ✅ $5/mes después de créditos gratis
- ✅ No requiere conocimientos de DevOps
- ✅ Escalado automático

### Pasos:

#### 1. Crear cuenta en Railway
```
🔗 https://railway.app
```
- Regístrate con GitHub
- Obtendrás $5 de créditos gratis

#### 2. Crear nuevo proyecto
```bash
# En Railway Dashboard:
1. Click "New Project"
2. Selecciona "Deploy from GitHub repo"
3. Conecta tu repositorio: juliotarcaya/centromedicoodontologico25demayo
4. Railway detectará automáticamente el Dockerfile
```

#### 3. Configurar variables de entorno

En Railway Dashboard → Variables:

```env
# Base de datos (tu AWS RDS existente)
DATABASE_URL=mysql+pymysql://admin:TU_PASSWORD@historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com:3306/odontologia_hc
DB_HOST=historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com
DB_PORT=3306
DB_USER=admin
DB_PASSWORD=TU_PASSWORD_REAL
DB_NAME=odontologia_hc

# Seguridad (genera con comando openssl de arriba)
SECRET_KEY=CLAVE_GENERADA_64_CARACTERES
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Servidor
DEBUG=false
ENVIRONMENT=production
HOST=0.0.0.0

# CORS (Railway te dará un dominio automático)
CORS_ORIGINS=https://tu-proyecto.up.railway.app

# Logging
LOG_LEVEL=INFO
```

#### 4. Deploy automático
```bash
# Railway automáticamente:
✅ Detecta el Dockerfile
✅ Construye la imagen
✅ Despliega la aplicación
✅ Asigna un dominio: https://tu-proyecto.up.railway.app
✅ Genera certificado SSL
```

#### 5. Verificar despliegue
```bash
# Abre en tu navegador:
https://tu-proyecto.up.railway.app/health

# Deberías ver:
{
  "status": "healthy",
  "app": "Sistema de Historias Clínicas Odontológicas",
  "version": "1.0.0",
  "database": "connected",
  "environment": "production"
}
```

#### 6. (Opcional) Dominio personalizado
```
En Railway Dashboard → Settings → Domains
- Agrega tu dominio: clinica.tudominio.com
- Configura CNAME en tu DNS apuntando a Railway
```

---

## 🖥️ Opción 2: VPS con Docker

### Proveedor recomendado: DigitalOcean
- 💰 Desde $6/mes (Droplet básico)
- 🌍 Alternativas: Vultr, Linode, Contabo, Hetzner

### Pasos:

#### 1. Crear VPS (Droplet)
```bash
# En DigitalOcean:
1. Create Droplet
2. Selecciona:
   - Ubuntu 22.04 LTS
   - Plan: Basic $6/mes (1 CPU, 1GB RAM)
   - Datacenter: New York (más cercano a tu región)
   - Add SSH key (genera con: ssh-keygen)
```

#### 2. Conectar al servidor
```bash
# Desde tu computadora:
ssh root@TU_IP_SERVIDOR
```

#### 3. Instalar Docker
```bash
# Actualizar sistema
apt update && apt upgrade -y

# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Instalar Docker Compose
apt install docker-compose -y

# Verificar instalación
docker --version
docker-compose --version
```

#### 4. Configurar aplicación
```bash
# Crear directorio
mkdir -p /opt/clinica
cd /opt/clinica

# Clonar repositorio
git clone https://github.com/juliotarcaya/centromedicoodontologico25demayo.git .

# Crear archivo .env (IMPORTANTE)
nano .env
```

Pega esta configuración (reemplaza valores):
```env
# Base de datos AWS RDS
DATABASE_URL=mysql+pymysql://admin:PASSWORD@historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com:3306/odontologia_hc
DB_HOST=historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com
DB_PORT=3306
DB_USER=admin
DB_PASSWORD=TU_PASSWORD_REAL
DB_NAME=odontologia_hc

# Seguridad
SECRET_KEY=GENERA_CON_OPENSSL
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Servidor
PORT=8000
DEBUG=false
ENVIRONMENT=production
HOST=0.0.0.0

# CORS (reemplaza con tu IP o dominio)
CORS_ORIGINS=http://TU_IP:8000,https://tudominio.com

# Logging
LOG_LEVEL=INFO
```

Guardar: `Ctrl+X`, `Y`, `Enter`

#### 5. Desplegar con Docker Compose
```bash
# Construir y levantar contenedores
docker-compose up -d --build

# Ver logs
docker-compose logs -f app

# Verificar que esté corriendo
docker-compose ps
```

#### 6. Configurar Nginx (opcional pero recomendado)
```bash
# Si quieres usar puerto 80 en lugar de 8000
docker-compose --profile production up -d nginx

# Ahora tu app estará disponible en:
http://TU_IP
```

#### 7. Configurar SSL con Let's Encrypt (HTTPS)
```bash
# Instalar Certbot
apt install certbot python3-certbot-nginx -y

# Obtener certificado (reemplaza tudominio.com)
certbot --nginx -d clinica.tudominio.com

# Renovación automática (ya está configurada)
certbot renew --dry-run
```

#### 8. Configurar Firewall
```bash
# Permitir solo puertos necesarios
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable

# Verificar
ufw status
```

#### 9. Automatizar actualizaciones
```bash
# Crear script de deploy
nano /opt/clinica/deploy.sh
```

Pega esto:
```bash
#!/bin/bash
cd /opt/clinica
git pull origin main
docker-compose down
docker-compose up -d --build
docker-compose logs -f app
```

```bash
# Hacer ejecutable
chmod +x /opt/clinica/deploy.sh

# Para actualizar en el futuro:
/opt/clinica/deploy.sh
```

---

## ☁️ Opción 3: AWS Elastic Beanstalk

### Ventajas:
- ✅ Ya usas AWS RDS
- ✅ Auto-scaling
- ✅ Load balancing
- ✅ Monitoring integrado

### Pasos:

#### 1. Instalar AWS CLI y EB CLI
```bash
# Instalar AWS CLI
pip install awscli

# Configurar credenciales
aws configure

# Instalar EB CLI
pip install awsebcli
```

#### 2. Inicializar proyecto EB
```bash
cd /home/user/centromedicoodontologico25demayo

# Inicializar
eb init -p docker clinica-app --region us-east-1

# Crear entorno
eb create clinica-prod --instance-type t3.micro
```

#### 3. Configurar variables de entorno
```bash
# Desde EB Console o CLI:
eb setenv \
  DATABASE_URL=mysql+pymysql://admin:PASS@historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com:3306/odontologia_hc \
  SECRET_KEY=TU_SECRET_KEY \
  DEBUG=false \
  ENVIRONMENT=production \
  LOG_LEVEL=INFO
```

#### 4. Desplegar
```bash
# Deploy
eb deploy

# Ver status
eb status

# Ver logs
eb logs

# Abrir app en navegador
eb open
```

#### 5. Configurar dominio
```bash
# En AWS Console → Route 53:
1. Crear Hosted Zone para tu dominio
2. Agregar registro CNAME apuntando a Elastic Beanstalk URL
```

---

## 🔐 Configuración de Variables de Entorno

### Variables críticas (OBLIGATORIAS):

```env
# 1. Base de datos
DATABASE_URL=mysql+pymysql://usuario:password@host:puerto/database
DB_HOST=historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com
DB_PORT=3306
DB_USER=admin
DB_PASSWORD=<PASSWORD_REAL>
DB_NAME=odontologia_hc

# 2. Seguridad
SECRET_KEY=<GENERAR_CON_OPENSSL>  # CRÍTICO - 64+ caracteres
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 3. Servidor
DEBUG=false  # SIEMPRE false en producción
ENVIRONMENT=production
HOST=0.0.0.0
PORT=8000

# 4. CORS (tu dominio real)
CORS_ORIGINS=https://tudominio.com,https://www.tudominio.com
```

### Cómo generar SECRET_KEY:
```bash
# Linux/Mac:
openssl rand -hex 32

# Python:
python3 -c "import secrets; print(secrets.token_urlsafe(64))"

# Online (último recurso):
# https://randomkeygen.com/
```

---

## ✅ Post-Despliegue

### 1. Verificar health check
```bash
curl https://tudominio.com/health

# Respuesta esperada:
{
  "status": "healthy",
  "database": "connected",
  "environment": "production"
}
```

### 2. Crear usuario administrador
```bash
# Conectarte a la base de datos y ejecutar:
INSERT INTO usuarios (email, nombre, apellido, password_hash, activo)
VALUES (
  'admin@clinica.com',
  'Admin',
  'Sistema',
  '$2b$12$...tu_hash_bcrypt...',
  true
);

# Para generar hash de password:
python3 -c "from passlib.hash import bcrypt; print(bcrypt.hash('tu_password_aqui'))"
```

### 3. Probar endpoints principales
```bash
# Login
curl -X POST https://tudominio.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@clinica.com","password":"tu_password"}'

# Obtener pacientes (con token)
curl https://tudominio.com/api/pacientes \
  -H "Authorization: Bearer TU_TOKEN_JWT"
```

### 4. Configurar backups de base de datos
```bash
# Para AWS RDS (recomendado):
# En RDS Console → Automated Backups → Configure:
- Backup retention: 7 days
- Backup window: 03:00-04:00 UTC

# Para MySQL local:
crontab -e
# Agregar:
0 2 * * * mysqldump -u root -p odontologia_hc > /backups/db_$(date +\%Y\%m\%d).sql
```

### 5. Configurar monitoreo (opcional)
```bash
# Opción 1: Sentry (errores)
pip install sentry-sdk[fastapi]

# En main.py:
import sentry_sdk
sentry_sdk.init(dsn="tu_sentry_dsn")

# Opción 2: UptimeRobot (disponibilidad)
# https://uptimerobot.com - Gratis hasta 50 monitores
```

---

## 🔧 Troubleshooting

### Error: "Can't connect to MySQL server"
```bash
# 1. Verificar que RDS permite conexiones desde tu IP
# En AWS RDS Console → Security Groups:
- Agregar regla Inbound: Type=MySQL/Aurora, Source=0.0.0.0/0 (o tu IP específica)

# 2. Verificar credenciales
echo $DATABASE_URL

# 3. Test conexión manual
mysql -h historias-clinicas-db.cfou2uw4s56l.us-east-1.rds.amazonaws.com \
      -u admin -p odontologia_hc
```

### Error: "502 Bad Gateway" en Nginx
```bash
# Ver logs de la app
docker-compose logs app

# Verificar que app está corriendo
docker-compose ps

# Reiniciar servicios
docker-compose restart
```

### Error: "Module not found"
```bash
# Reconstruir imagen Docker
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### App lenta o crashea
```bash
# Ver uso de recursos
docker stats

# Ver logs de errores
docker-compose logs app | grep ERROR

# Aumentar recursos (en docker-compose.yml):
services:
  app:
    deploy:
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 512M
```

### Variables de entorno no se cargan
```bash
# Verificar que .env existe
ls -la .env

# Ver variables cargadas en contenedor
docker-compose exec app env | grep DB_

# Forzar recreación de contenedor
docker-compose up -d --force-recreate
```

---

## 📊 Checklist Pre-Producción

Antes de lanzar, verifica:

- [ ] `DEBUG=false` en producción
- [ ] `SECRET_KEY` generada con 64+ caracteres
- [ ] CORS configurado solo con dominios reales
- [ ] HTTPS habilitado (SSL/TLS)
- [ ] Backups de BD configurados
- [ ] Logs rotando (no llenan disco)
- [ ] Health check respondiendo
- [ ] Firewall configurado (solo puertos necesarios)
- [ ] RDS Security Groups permiten conexión desde app
- [ ] Usuario admin creado en BD
- [ ] Passwords seguros (12+ caracteres)
- [ ] Monitoreo configurado (opcional)

---

## 🆘 Soporte

### Recursos:
- **Railway Docs**: https://docs.railway.app
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Docker Docs**: https://docs.docker.com

### Comandos útiles:

```bash
# Ver logs en tiempo real
docker-compose logs -f

# Reiniciar aplicación
docker-compose restart app

# Ver uso de recursos
docker stats

# Ejecutar comando en contenedor
docker-compose exec app bash

# Actualizar código y redesplegar
git pull && docker-compose up -d --build
```

---

## 🎉 ¡Listo!

Tu aplicación debería estar disponible en:

- **Railway**: `https://tu-proyecto.up.railway.app`
- **VPS**: `http://TU_IP:8000` o `https://tudominio.com`
- **AWS EB**: `http://clinica-prod.elasticbeanstalk.com`

### Próximos pasos:
1. Configurar dominio personalizado
2. Implementar monitoreo
3. Configurar backups automáticos
4. Documentar procesos para tu equipo
5. Planificar estrategia de actualizaciones

---

**¿Problemas?** Revisa la sección Troubleshooting o contacta soporte de tu plataforma.
