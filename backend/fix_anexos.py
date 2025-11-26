import pymysql

conn = pymysql.connect(
    host='historiaclinica.c94a8ui2g9iq.us-east-2.rds.amazonaws.com',
    user='jctodontol',
    password='pericO2610',
    database='odontologia_hc',
    port=3306
)

try:
    with conn.cursor() as cursor:
        cursor.execute("""
            ALTER TABLE anexos
            ADD COLUMN actualizado_en DATETIME NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP
        """)
        conn.commit()
        print("Columna actualizado_en agregada exitosamente a tabla anexos")
except Exception as e:
    print(f"Error: {e}")
    conn.rollback()
finally:
    conn.close()
