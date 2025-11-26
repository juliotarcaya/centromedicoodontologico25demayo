"""
Script para verificar el esquema de las tablas en MySQL
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def check_schema():
    connection = pymysql.connect(
        host=os.getenv('DB_HOST'),
        port=int(os.getenv('DB_PORT', 3306)),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

    try:
        with connection.cursor() as cursor:
            # Verificar tabla roles
            print("=" * 70)
            print("Estructura de la tabla 'roles':")
            print("=" * 70)
            cursor.execute("DESCRIBE roles")
            for row in cursor.fetchall():
                print(f"  {row['Field']}: {row['Type']} - Null: {row['Null']}")

            print("\n" + "=" * 70)
            print("Estructura de la tabla 'permisos':")
            print("=" * 70)
            cursor.execute("DESCRIBE permisos")
            for row in cursor.fetchall():
                print(f"  {row['Field']}: {row['Type']} - Null: {row['Null']}")

            print("\n" + "=" * 70)
            print("Estructura de la tabla 'usuarios':")
            print("=" * 70)
            cursor.execute("DESCRIBE usuarios")
            for row in cursor.fetchall():
                print(f"  {row['Field']}: {row['Type']} - Null: {row['Null']}")

            print("\n" + "=" * 70)
            print("Estructura de la tabla 'procedimientos_catalogo':")
            print("=" * 70)
            cursor.execute("DESCRIBE procedimientos_catalogo")
            for row in cursor.fetchall():
                print(f"  {row['Field']}: {row['Type']} - Null: {row['Null']}")

            print("\n" + "=" * 70)
            print("Estructura de la tabla 'obras_sociales':")
            print("=" * 70)
            cursor.execute("DESCRIBE obras_sociales")
            for row in cursor.fetchall():
                print(f"  {row['Field']}: {row['Type']} - Null: {row['Null']}")

    finally:
        connection.close()

if __name__ == "__main__":
    check_schema()
