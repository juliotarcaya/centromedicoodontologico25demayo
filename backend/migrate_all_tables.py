"""
Script para agregar columnas creado_en y actualizado_en a TODAS las tablas
"""
import pymysql

# Conexión a AWS RDS
connection = pymysql.connect(
    host='historiaclinica.c94a8ui2g9iq.us-east-2.rds.amazonaws.com',
    user='jctodontol',
    password='pericO2610',
    database='odontologia_hc',
    port=3306
)

# Tablas que necesitan las columnas
tables = [
    'episodio_procedimiento',
    'episodio_diagnostico',
    'anexos',
    'evaluaciones',
    'odontogramas',
    'odontograma_pieza'
]

try:
    with connection.cursor() as cursor:
        print("Conectado a AWS RDS exitosamente\n")

        for table in tables:
            print(f"Procesando tabla: {table}...")
            try:
                cursor.execute(f"""
                    ALTER TABLE {table}
                    ADD COLUMN creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    ADD COLUMN actualizado_en DATETIME NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP
                """)
                print(f"   OK - Columnas agregadas a {table}")
            except pymysql.err.OperationalError as e:
                if "Duplicate column name" in str(e):
                    print(f"   SKIP - {table} ya tiene las columnas")
                else:
                    print(f"   ERROR - {table}: {e}")

        # Commit
        connection.commit()
        print("\nMigracion completada")

except Exception as e:
    print(f"\nError: {e}")
    connection.rollback()
finally:
    connection.close()
    print("Conexion cerrada")
