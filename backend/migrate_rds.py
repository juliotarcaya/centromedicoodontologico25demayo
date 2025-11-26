"""
Script para ejecutar migración SQL en AWS RDS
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

try:
    with connection.cursor() as cursor:
        print("Conectado a AWS RDS exitosamente")

        # Migración 1: episodio_procedimiento
        print("\n1. Agregando columnas a episodio_procedimiento...")
        try:
            cursor.execute("""
                ALTER TABLE episodio_procedimiento
                ADD COLUMN creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP AFTER notas,
                ADD COLUMN actualizado_en DATETIME NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP AFTER creado_en
            """)
            print("   ✓ Columnas agregadas a episodio_procedimiento")
        except pymysql.err.OperationalError as e:
            if "Duplicate column name" in str(e):
                print("   ⚠ Las columnas ya existen en episodio_procedimiento")
            else:
                raise

        # Migración 2: episodio_diagnostico
        print("\n2. Agregando columnas a episodio_diagnostico...")
        try:
            cursor.execute("""
                ALTER TABLE episodio_diagnostico
                ADD COLUMN creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP AFTER notas,
                ADD COLUMN actualizado_en DATETIME NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP AFTER creado_en
            """)
            print("   ✓ Columnas agregadas a episodio_diagnostico")
        except pymysql.err.OperationalError as e:
            if "Duplicate column name" in str(e):
                print("   ⚠ Las columnas ya existen en episodio_diagnostico")
            else:
                raise

        # Commit
        connection.commit()
        print("\n✅ Migración completada exitosamente")

        # Verificar
        print("\n3. Verificando estructura de tablas...")
        cursor.execute("DESCRIBE episodio_procedimiento")
        columns_proc = [row[0] for row in cursor.fetchall()]
        print(f"   episodio_procedimiento: {columns_proc}")

        cursor.execute("DESCRIBE episodio_diagnostico")
        columns_diag = [row[0] for row in cursor.fetchall()]
        print(f"   episodio_diagnostico: {columns_diag}")

except Exception as e:
    print(f"\n❌ Error: {e}")
    connection.rollback()
finally:
    connection.close()
    print("\n Conexión cerrada")
