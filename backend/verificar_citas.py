# verificar_citas.py
from config.database import SessionLocal, engine
from app.models import Paciente, Profesional, Cita, Base  # <-- Asegúrate de importar Base
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Verificar tablas
try:
    if not engine.dialect.has_table(engine, "citas"):
        logger.error("La tabla 'citas' no existe")
        Base.metadata.create_all(engine)  # <-- Usar Base para crear tablas
        logger.info("Tablas creadas")
    else:
        logger.info("La tabla 'citas' existe")
except Exception as e:
    logger.error(f"Error al verificar tablas: {e}")

# Probar relaciones
db = SessionLocal()
try:
    # Verificar pacientes
    pacientes = db.query(Paciente).filter(Paciente.activo == True).all()
    logger.info(f"Se encontraron {len(pacientes)} pacientes activos")
    
    # Verificar profesionales
    profesionales = db.query(Profesional).filter(Profesional.habilitado == True).all()
    logger.info(f"Se encontraron {len(profesionales)} profesionales habilitados")
    
    # Verificar citas
    citas = db.query(Cita).all()
    logger.info(f"Se encontraron {len(citas)} citas")
    
    # Probar crear una cita
    if pacientes and profesionales:
        nueva_cita = Cita(
            paciente_id=pacientes[0].id,
            profesional_id=profesionales[0].id,
            fecha_hora=datetime.now() + timedelta(days=1),
            duracion_minutos=30,
            motivo="Prueba"
        )
        db.add(nueva_cita)
        db.commit()
        logger.info("Cita de prueba creada exitosamente")
        
except Exception as e:
    logger.error(f"Error en la verificación: {e}")
finally:
    db.close()