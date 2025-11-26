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
        cursor.execute("DESCRIBE anexos")
        columns = cursor.fetchall()
        print("Columnas en tabla anexos:")
        for col in columns:
            print(f"  - {col[0]} ({col[1]})")
finally:
    conn.close()
