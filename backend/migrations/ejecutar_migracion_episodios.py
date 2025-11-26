"""
Script para ejecutar migración: Agregar creado_en a episodios
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import text
from config.database import SessionLocal

def ejecutar_migracion():
    """Ejecuta la migración para agregar creado_en a episodios"""
    db = SessionLocal()

    try:
        print("="*60)
        print("EJECUTANDO MIGRACION: Agregar creado_en a episodios")
        print("="*60)

        # Verificar si la columna ya existe
        print("\n[1/4] Verificando estado actual de la tabla...")
        result = db.execute(text("DESCRIBE episodios"))
        columns = [row[0] for row in result]

        if 'creado_en' in columns:
            print("   ADVERTENCIA: La columna 'creado_en' ya existe en la tabla episodios")
            print("   No es necesario ejecutar la migracion")
            return

        print("   OK - La columna 'creado_en' no existe, procediendo con la migracion...")

        # Agregar columna creado_en
        print("\n[2/4] Agregando columna 'creado_en'...")
        db.execute(text("""
            ALTER TABLE episodios
            ADD COLUMN creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            AFTER id
        """))
        db.commit()
        print("   OK - Columna agregada exitosamente")

        # Actualizar registros existentes
        print("\n[3/4] Actualizando registros existentes...")
        result = db.execute(text("""
            UPDATE episodios
            SET creado_en = COALESCE(fecha, NOW())
            WHERE creado_en IS NULL OR creado_en = '0000-00-00 00:00:00'
        """))
        db.commit()
        print(f"   OK - {result.rowcount} registros actualizados")

        # Verificar resultado
        print("\n[4/4] Verificando resultado...")
        result = db.execute(text("DESCRIBE episodios"))
        print("\n   Estructura actual de la tabla 'episodios':")
        print("   " + "-"*70)
        for row in result:
            print(f"   {row[0]:20} | {row[1]:20} | {row[2]:5} | {row[3]:5}")

        # Mostrar algunos registros
        result = db.execute(text("""
            SELECT id, creado_en, fecha, estado
            FROM episodios
            LIMIT 5
        """))
        registros = result.fetchall()

        if registros:
            print("\n   Ejemplo de registros:")
            print("   " + "-"*70)
            for row in registros:
                print(f"   ID: {row[0]} | Creado: {row[1]} | Fecha: {row[2]} | Estado: {row[3]}")

        print("\n" + "="*60)
        print("MIGRACION COMPLETADA EXITOSAMENTE")
        print("="*60)

    except Exception as e:
        print(f"\nERROR durante la migracion: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    ejecutar_migracion()
