"""
Verificar estructura de la tabla episodios
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import text
from config.database import SessionLocal

def verificar_tabla():
    """Verifica la estructura de la tabla episodios"""
    db = SessionLocal()

    try:
        print("="*60)
        print("VERIFICANDO ESTRUCTURA DE TABLA EPISODIOS")
        print("="*60)

        # Describir la tabla
        result = db.execute(text("DESCRIBE episodios"))

        print("\nColumnas actuales en la tabla 'episodios':")
        print("-"*60)

        columnas = []
        for row in result:
            columnas.append(row[0])
            print(f"  {row[0]:20} | {row[1]:20} | Null: {row[2]:5} | Key: {row[3]:5}")

        print("\n" + "="*60)

        if 'creado_en' in columnas:
            print("OK - La columna 'creado_en' EXISTE")
        else:
            print("ERROR - La columna 'creado_en' NO EXISTE")
            print("\nDebe ejecutar la migracion:")
            print("  cd backend")
            print("  python migrations/ejecutar_migracion_episodios.py")

        print("="*60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    verificar_tabla()
