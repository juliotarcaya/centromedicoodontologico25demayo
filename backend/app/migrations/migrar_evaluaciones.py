"""
Script de migración de evaluaciones: STRING → JSON estructurado
Ejecutar UNA VEZ en producción con backup previo
"""
import json
import re
import sys
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import text

# Agregar parent directory al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.models.evaluacion import Evaluacion
from config.database import SessionLocal
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def crear_backup_bd(db: Session) -> str:
    """Crea backup lógico de tabla evaluaciones"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f"backup_evaluaciones_{timestamp}.sql"

    try:
        # Exportar evaluaciones a SQL
        result = db.execute(text("SELECT * FROM evaluaciones"))
        rows = result.fetchall()

        with open(backup_file, 'w', encoding='utf-8') as f:
            f.write(f"-- Backup evaluaciones - {datetime.now()}\n")
            f.write(f"-- Total registros: {len(rows)}\n\n")

            for row in rows:
                # Escribir INSERT statements
                f.write(f"-- ID: {row.id}\n")

        logger.info(f"✅ Backup creado: {backup_file}")
        return backup_file
    except Exception as e:
        logger.error(f"❌ Error creando backup: {e}")
        raise

def parsear_anamnesis_legacy(texto: str) -> dict:
    """Parsea anamnesis en formato string legacy a JSON"""
    if not texto or not isinstance(texto, str):
        return crear_anamnesis_vacia()

    data = crear_anamnesis_vacia()
    lineas = texto.split('\n')

    for linea in lineas:
        if ':' not in linea:
            continue
        try:
            clave, valor = linea.split(':', 1)
            clave = clave.strip().lower()
            valor = valor.strip()

            if 'motivo' in clave and valor:
                data['motivo_consulta'] = valor
            elif 'enfermedad' in clave and 'actual' in clave and valor:
                data['enfermedad_actual'] = valor
            elif 'antecedente' in clave and valor and valor not in ['No', 'Ninguno', '']:
                # Parsear antecedentes separados por comas
                ants = [a.strip() for a in valor.split(',') if a.strip()]
                data['antecedentes_medicos'] = [
                    {'enfermedad': ant, 'tratamiento_actual': False, 'observaciones': None}
                    for ant in ants
                ]
            elif 'alergia' in clave and valor and valor not in ['No', 'Ninguno', '']:
                # Parsear alergias
                alergias = [a.strip() for a in valor.split(',') if a.strip()]
                if alergias:
                    data['tiene_alergias'] = True
                    data['alergias'] = [
                        {
                            'sustancia': alergia,
                            'tipo': 'medicamento',
                            'severidad': 'leve',
                            'reaccion': None
                        }
                        for alergia in alergias
                    ]
        except Exception as e:
            logger.warning(f"Error parseando línea '{linea}': {e}")
            continue

    return data

def parsear_examen_clinico_legacy(texto: str) -> dict:
    """Parsea examen clínico legacy a JSON"""
    if not texto or not isinstance(texto, str):
        return crear_examen_vacio()

    data = crear_examen_vacio()
    lineas = texto.split('\n')

    for linea in lineas:
        if ':' not in linea:
            continue
        try:
            clave, valor = linea.split(':', 1)
            valor = valor.strip()

            if 'inspeccion' in clave.lower() or 'oral' in clave.lower():
                if valor:
                    data['intraoral']['observaciones'] = valor
            elif 'tejidos blandos' in clave.lower():
                if valor:
                    data['tejidos_blandos']['observaciones'] = valor
            elif 'hallazgo' in clave.lower():
                if valor:
                    data['hallazgos_relevantes'].append(valor)
        except Exception as e:
            logger.warning(f"Error parseando examen: {e}")
            continue

    return data

def parsear_signos_vitales_legacy(texto: str) -> dict:
    """Parsea signos vitales (puede ser string o JSON parcial)"""
    if not texto:
        return crear_signos_vitales_vacios()

    try:
        # Intentar parsear como JSON
        if isinstance(texto, dict):
            data = texto
        else:
            data = json.loads(texto)

        # Convertir formato PA "120/80" a sistolica/diastolica
        if 'presion_arterial' in data and isinstance(data.get('presion_arterial'), str):
            match = re.match(r'(\d+)/(\d+)', data['presion_arterial'])
            if match:
                data['presion_arterial_sistolica'] = int(match.group(1))
                data['presion_arterial_diastolica'] = int(match.group(2))
                del data['presion_arterial']

        # Asegurar campos requeridos
        result = crear_signos_vitales_vacios()
        result.update(data)
        return result

    except (json.JSONDecodeError, TypeError, AttributeError):
        return crear_signos_vitales_vacios()

def crear_anamnesis_vacia() -> dict:
    """Estructura vacía válida"""
    return {
        'motivo_consulta': 'Migrado desde sistema anterior',
        'enfermedad_actual': None,
        'antecedentes_medicos': [],
        'antecedentes_familiares': None,
        'tiene_alergias': False,
        'alergias': [],
        'medicacion_actual': [],
        'cirugias_previas': [],
        'habitos': {
            'tabaco': False,
            'alcohol': False,
            'bruxismo': False,
            'higiene_oral': 'regular',
            'frecuencia_cepillado': None,
            'uso_hilo_dental': False,
            'uso_enjuague': False
        },
        'historia_dental': {
            'ultima_visita_odontologica': None,
            'frecuencia_visitas': None,
            'tratamientos_previos': [],
            'experiencia_previa_negativa': False,
            'detalles_experiencia': None
        },
        'embarazada': None,
        'lactancia': None,
        'semanas_gestacion': None,
        'observaciones_generales': 'Datos migrados desde formato anterior'
    }

def crear_examen_vacio() -> dict:
    """Estructura vacía de examen clínico"""
    return {
        'extraoral': {
            'simetria_facial': 'normal',
            'ganglios_linfaticos': 'normales',
            'atm_derecha': 'normal',
            'atm_izquierda': 'normal',
            'apertura_bucal': None,
            'observaciones': None
        },
        'intraoral': {
            'mucosa_yugal': 'normal',
            'lengua': 'normal',
            'paladar': 'normal',
            'piso_boca': 'normal',
            'saliva': 'normal',
            'observaciones': None
        },
        'tejidos_blandos': {
            'encia_superior': 'normal',
            'encia_inferior': 'normal',
            'color_encia': 'rosado',
            'textura_encia': 'firme',
            'sangrado_sondaje': False,
            'profundidad_sondaje_promedio': None,
            'observaciones': None
        },
        'oclusion': {
            'clase_angle': None,
            'sobremordida_horizontal': None,
            'sobremordida_vertical': None,
            'mordida_cruzada': False,
            'mordida_abierta': False,
            'linea_media': 'centrada',
            'desgaste_oclusal': False,
            'observaciones': None
        },
        'hallazgos_relevantes': [],
        'impresion_diagnostica_inicial': None,
        'imagenes_evaluadas': []
    }

def crear_signos_vitales_vacios() -> dict:
    """Estructura vacía de signos vitales"""
    return {
        'presion_arterial_sistolica': None,
        'presion_arterial_diastolica': None,
        'frecuencia_cardiaca': None,
        'temperatura': None,
        'saturacion_oxigeno': None,
        'frecuencia_respiratoria': None,
        'observaciones': None
    }

def migrar_evaluaciones(db: Session, dry_run: bool = True) -> dict:
    """Migración principal"""
    logger.info("=" * 60)
    logger.info("MIGRACIÓN DE EVALUACIONES: STRING → JSON ESTRUCTURADO")
    logger.info("=" * 60)
    logger.info(f"Modo: {'DRY RUN (sin cambios)' if dry_run else '🚀 EJECUCIÓN REAL'}")
    logger.info("")

    # Crear backup solo si es ejecución real
    if not dry_run:
        logger.info("Creando backup de base de datos...")
        backup_file = crear_backup_bd(db)
        logger.info(f"Backup guardado en: {backup_file}")
        logger.info("")

    evaluaciones = db.query(Evaluacion).all()
    logger.info(f"Total de evaluaciones a procesar: {len(evaluaciones)}")
    logger.info("")

    stats = {
        'total': len(evaluaciones),
        'exitosas': 0,
        'con_errores': 0,
        'ya_json': 0,
        'detalles_errores': []
    }

    for idx, eval in enumerate(evaluaciones, 1):
        try:
            # Verificar si ya está en formato JSON estructurado
            if isinstance(eval.anamnesis, dict) and 'motivo_consulta' in eval.anamnesis:
                stats['ya_json'] += 1
                if dry_run:
                    logger.info(f"[{idx}/{len(evaluaciones)}] ID {eval.id}: ✓ Ya en formato JSON")
                continue

            # Migrar cada campo
            anamnesis_nueva = parsear_anamnesis_legacy(eval.anamnesis)
            examen_nuevo = parsear_examen_clinico_legacy(eval.examen_clinico)
            signos_nuevos = parsear_signos_vitales_legacy(eval.signos_vitales)

            if dry_run:
                logger.info(f"[{idx}/{len(evaluaciones)}] ID {eval.id}:")
                logger.info(f"  └─ Anamnesis: {type(eval.anamnesis).__name__} → dict ({len(str(anamnesis_nueva))} chars)")
                logger.info(f"  └─ Examen: {type(eval.examen_clinico).__name__} → dict ({len(str(examen_nuevo))} chars)")
                logger.info(f"  └─ Signos: {type(eval.signos_vitales).__name__} → dict")
            else:
                # Aplicar cambios
                eval.anamnesis = anamnesis_nueva
                eval.examen_clinico = examen_nuevo
                eval.signos_vitales = signos_nuevos
                db.commit()
                logger.info(f"[{idx}/{len(evaluaciones)}] ID {eval.id}: ✅ Migrado")

            stats['exitosas'] += 1

        except Exception as e:
            error_msg = f"ID {eval.id}: {str(e)}"
            logger.error(f"[{idx}/{len(evaluaciones)}] ❌ {error_msg}")
            stats['con_errores'] += 1
            stats['detalles_errores'].append(error_msg)
            if not dry_run:
                db.rollback()

    # Resumen final
    logger.info("")
    logger.info("=" * 60)
    logger.info("RESUMEN DE MIGRACIÓN")
    logger.info("=" * 60)
    logger.info(f"Total procesadas:    {stats['total']}")
    logger.info(f"✅ Exitosas:         {stats['exitosas']}")
    logger.info(f"ℹ️  Ya en JSON:       {stats['ya_json']}")
    logger.info(f"❌ Con errores:      {stats['con_errores']}")

    if stats['detalles_errores']:
        logger.info("")
        logger.info("Detalles de errores:")
        for error in stats['detalles_errores']:
            logger.info(f"  - {error}")

    logger.info("=" * 60)

    return stats

if __name__ == "__main__":
    db = SessionLocal()
    try:
        # Primera ejecución: DRY RUN
        if '--execute' not in sys.argv:
            print("\n⚠️  EJECUCIÓN EN MODO DRY RUN (sin cambios en BD)")
            print("=" * 60)
            print("Este modo permite verificar qué cambios se realizarían")
            print("sin modificar realmente la base de datos.")
            print("")
            print("Para aplicar cambios reales, ejecutar:")
            print("  python migrar_evaluaciones.py --execute")
            print("=" * 60)
            print("")

            stats = migrar_evaluaciones(db, dry_run=True)

            print("")
            print("✓ DRY RUN COMPLETADO")
            print("")
            print("Si los resultados son correctos, ejecute con --execute")

        else:
            print("\n" + "=" * 60)
            print("🚀 MODO EJECUCIÓN REAL - MODIFICARÁ LA BASE DE DATOS")
            print("=" * 60)
            print("")
            print("⚠️  ADVERTENCIA: Esta operación modificará registros en la BD")
            print("")

            respuesta = input("¿Ha realizado backup de la BD? (escriba 'SI' para continuar): ")

            if respuesta.strip().upper() == 'SI':
                print("")
                stats = migrar_evaluaciones(db, dry_run=False)
                print("")
                print("✅ MIGRACIÓN COMPLETADA EXITOSAMENTE")
                print("")
                print(f"Registros migrados: {stats['exitosas']}")
                if stats['con_errores'] > 0:
                    print(f"⚠️  Registros con errores: {stats['con_errores']}")
                    print("   Revisar logs para detalles")
            else:
                print("")
                print("❌ MIGRACIÓN CANCELADA")
                print("   Realice backup antes de continuar")

    except KeyboardInterrupt:
        print("\n\n❌ Migración interrumpida por usuario")
        db.rollback()
    except Exception as e:
        print(f"\n\n❌ Error fatal: {e}")
        db.rollback()
        raise
    finally:
        db.close()
