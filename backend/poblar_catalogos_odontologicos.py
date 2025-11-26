"""
Script para poblar catálogos odontológicos
Sistema FDI (Fédération Dentaire Internationale)
"""
import sys
from pathlib import Path

# Agregar el directorio backend al path
backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from config.database import SessionLocal
from app.models import PiezaCatalogo, DiagnosticoCatalogo, ProcedimientoCatalogo


def poblar_piezas_dentales():
    """
    Poblar catálogo de piezas dentales según sistema FDI

    Sistema FDI:
    - Cuadrante 1 (11-18): Superior derecho (permanente)
    - Cuadrante 2 (21-28): Superior izquierdo (permanente)
    - Cuadrante 3 (31-38): Inferior izquierdo (permanente)
    - Cuadrante 4 (41-48): Inferior derecho (permanente)
    - Cuadrante 5 (51-55): Superior derecho (deciduo)
    - Cuadrante 6 (61-65): Superior izquierdo (deciduo)
    - Cuadrante 7 (71-75): Inferior izquierdo (deciduo)
    - Cuadrante 8 (81-85): Inferior derecho (deciduo)
    """
    db = SessionLocal()
    try:
        print("Poblando catalogo de piezas dentales (Sistema FDI)...")

        piezas = []

        # Dientes permanentes
        nombres_permanentes = [
            "Incisivo central",
            "Incisivo lateral",
            "Canino",
            "Primer premolar",
            "Segundo premolar",
            "Primer molar",
            "Segundo molar",
            "Tercer molar (muela del juicio)"
        ]

        # Cuadrantes permanentes (1-4)
        for cuadrante in range(1, 5):
            for posicion in range(1, 9):
                codigo = f"{cuadrante}{posicion}"
                if posicion <= len(nombres_permanentes):
                    descripcion = f"{nombres_permanentes[posicion-1]} - Cuadrante {cuadrante}"
                    piezas.append({"codigo": codigo, "descripcion": descripcion})

        # Dientes deciduos (temporales)
        nombres_deciduos = [
            "Incisivo central deciduo",
            "Incisivo lateral deciduo",
            "Canino deciduo",
            "Primer molar deciduo",
            "Segundo molar deciduo"
        ]

        # Cuadrantes deciduos (5-8)
        for cuadrante in range(5, 9):
            for posicion in range(1, 6):
                codigo = f"{cuadrante}{posicion}"
                if posicion <= len(nombres_deciduos):
                    descripcion = f"{nombres_deciduos[posicion-1]} - Cuadrante {cuadrante}"
                    piezas.append({"codigo": codigo, "descripcion": descripcion})

        # Insertar en base de datos
        count = 0
        for pieza_data in piezas:
            existing = db.query(PiezaCatalogo).filter(
                PiezaCatalogo.codigo == pieza_data["codigo"]
            ).first()
            if not existing:
                pieza = PiezaCatalogo(**pieza_data)
                db.add(pieza)
                count += 1

        db.commit()
        print(f"OK - {count} piezas dentales agregadas al catalogo")

    except Exception as e:
        print(f"ERROR al poblar piezas dentales: {e}")
        db.rollback()
    finally:
        db.close()


def poblar_diagnosticos():
    """Poblar catálogo de diagnósticos odontológicos comunes"""
    db = SessionLocal()
    try:
        print("Poblando catalogo de diagnosticos...")

        diagnosticos = [
            {
                "codigo": "K02.0",
                "nombre": "Caries limitada al esmalte",
                "descripcion": "Caries inicial, lesión de mancha blanca"
            },
            {
                "codigo": "K02.1",
                "nombre": "Caries de dentina",
                "descripcion": "Caries que ha penetrado en la dentina"
            },
            {
                "codigo": "K02.2",
                "nombre": "Caries del cemento",
                "descripcion": "Caries radicular"
            },
            {
                "codigo": "K04.0",
                "nombre": "Pulpitis",
                "descripcion": "Inflamación de la pulpa dental"
            },
            {
                "codigo": "K04.5",
                "nombre": "Periodontitis apical crónica",
                "descripcion": "Infección crónica en el ápice radicular"
            },
            {
                "codigo": "K05.0",
                "nombre": "Gingivitis aguda",
                "descripcion": "Inflamación aguda de las encías"
            },
            {
                "codigo": "K05.1",
                "nombre": "Gingivitis crónica",
                "descripcion": "Inflamación crónica de las encías"
            },
            {
                "codigo": "K05.3",
                "nombre": "Periodontitis crónica",
                "descripcion": "Enfermedad periodontal crónica"
            },
            {
                "codigo": "K08.1",
                "nombre": "Pérdida de dientes por accidente, extracción o enfermedad",
                "descripcion": "Ausencia dental"
            },
            {
                "codigo": "K03.0",
                "nombre": "Atrición dental",
                "descripcion": "Desgaste excesivo de los dientes"
            },
            {
                "codigo": "K10.3",
                "nombre": "Alveolitis del maxilar",
                "descripcion": "Inflamación post-extracción"
            },
        ]

        count = 0
        for diag_data in diagnosticos:
            existing = db.query(DiagnosticoCatalogo).filter(
                DiagnosticoCatalogo.codigo == diag_data["codigo"]
            ).first()
            if not existing:
                diagnostico = DiagnosticoCatalogo(**diag_data)
                db.add(diagnostico)
                count += 1

        db.commit()
        print(f"OK - {count} diagnosticos agregados al catalogo")

    except Exception as e:
        print(f"ERROR al poblar diagnosticos: {e}")
        db.rollback()
    finally:
        db.close()


def poblar_procedimientos():
    """Poblar catálogo de procedimientos odontológicos comunes"""
    db = SessionLocal()
    try:
        print("Poblando catalogo de procedimientos...")

        procedimientos = [
            {
                "codigo": "CONS001",
                "nombre": "Consulta odontológica",
                "descripcion": "Consulta y evaluación general",
                "duracion_min": 30,
                "precio_base": 1500.00
            },
            {
                "codigo": "OBTU001",
                "nombre": "Obturación simple (amalgama)",
                "descripcion": "Obturación con amalgama de plata",
                "duracion_min": 45,
                "precio_base": 3500.00
            },
            {
                "codigo": "OBTU002",
                "nombre": "Obturación simple (resina)",
                "descripcion": "Obturación estética con resina compuesta",
                "duracion_min": 60,
                "precio_base": 4500.00
            },
            {
                "codigo": "ENDO001",
                "nombre": "Endodoncia unirradicular",
                "descripcion": "Tratamiento de conducto de una raíz",
                "duracion_min": 90,
                "precio_base": 12000.00
            },
            {
                "codigo": "ENDO002",
                "nombre": "Endodoncia birradicular",
                "descripcion": "Tratamiento de conducto de dos raíces",
                "duracion_min": 120,
                "precio_base": 15000.00
            },
            {
                "codigo": "ENDO003",
                "nombre": "Endodoncia multirradicular",
                "descripcion": "Tratamiento de conducto de tres o más raíces",
                "duracion_min": 150,
                "precio_base": 18000.00
            },
            {
                "codigo": "EXTR001",
                "nombre": "Extracción simple",
                "descripcion": "Extracción dental sin complicaciones",
                "duracion_min": 30,
                "precio_base": 3000.00
            },
            {
                "codigo": "EXTR002",
                "nombre": "Extracción compleja",
                "descripcion": "Extracción quirúrgica",
                "duracion_min": 60,
                "precio_base": 6000.00
            },
            {
                "codigo": "LIMPZ001",
                "nombre": "Limpieza dental (profilaxis)",
                "descripcion": "Limpieza profesional y pulido",
                "duracion_min": 45,
                "precio_base": 2500.00
            },
            {
                "codigo": "BLAN001",
                "nombre": "Blanqueamiento dental",
                "descripcion": "Blanqueamiento profesional en consultorio",
                "duracion_min": 90,
                "precio_base": 8000.00
            },
            {
                "codigo": "RX001",
                "nombre": "Radiografía periapical",
                "descripcion": "Radiografía de una pieza dental",
                "duracion_min": 10,
                "precio_base": 800.00
            },
            {
                "codigo": "RX002",
                "nombre": "Radiografía panorámica",
                "descripcion": "Radiografía de toda la boca",
                "duracion_min": 15,
                "precio_base": 2000.00
            },
            {
                "codigo": "CORO001",
                "nombre": "Corona de porcelana",
                "descripcion": "Corona cerámica completa",
                "duracion_min": 120,
                "precio_base": 25000.00
            },
            {
                "codigo": "IMPL001",
                "nombre": "Implante dental",
                "descripcion": "Colocación de implante osteointegrado",
                "duracion_min": 90,
                "precio_base": 35000.00
            },
        ]

        count = 0
        for proc_data in procedimientos:
            existing = db.query(ProcedimientoCatalogo).filter(
                ProcedimientoCatalogo.codigo == proc_data["codigo"]
            ).first()
            if not existing:
                procedimiento = ProcedimientoCatalogo(**proc_data)
                db.add(procedimiento)
                count += 1

        db.commit()
        print(f"OK - {count} procedimientos agregados al catalogo")

    except Exception as e:
        print(f"ERROR al poblar procedimientos: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Ejecutar población de todos los catálogos"""
    print("\n" + "="*60)
    print("POBLANDO CATALOGOS ODONTOLOGICOS")
    print("="*60 + "\n")

    poblar_piezas_dentales()
    print()
    poblar_diagnosticos()
    print()
    poblar_procedimientos()

    print("\n" + "="*60)
    print("PROCESO COMPLETADO")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
