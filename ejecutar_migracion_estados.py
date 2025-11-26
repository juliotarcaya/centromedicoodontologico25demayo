"""
Script para ejecutar la migración de estados de episodios
"""
import mysql.connector
from dotenv import load_dotenv
import os

# Cargar variables de entorno
load_dotenv('backend/.env')

# Configuración de la base de datos
db_config = {
    'host': os.getenv('DB_HOST'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'database': os.getenv('DB_NAME')
}

print(">> Iniciando migracion de estados de episodios...")
print(f">> Conectando a: {db_config['host']}/{db_config['database']}")

try:
    # Conectar a la base de datos
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    # 1. Verificar episodios con estado "abierto"
    print("\n>> Verificando episodios con estado 'abierto'...")
    cursor.execute("SELECT id, historia_id, fecha, estado, motivo FROM episodios WHERE estado = 'abierto'")
    episodios_abiertos = cursor.fetchall()

    if episodios_abiertos:
        print(f"[OK] Encontrados {len(episodios_abiertos)} episodios con estado 'abierto':")
        for ep in episodios_abiertos[:5]:  # Mostrar solo los primeros 5
            print(f"   - ID: {ep['id']}, Historia: {ep['historia_id']}, Fecha: {ep['fecha']}")
        if len(episodios_abiertos) > 5:
            print(f"   ... y {len(episodios_abiertos) - 5} mas")
    else:
        print("[INFO] No hay episodios con estado 'abierto'")

    # 2. Actualizar estados
    print("\n>> Actualizando estados de 'abierto' a 'activo'...")
    cursor.execute("""
        UPDATE episodios
        SET estado = 'activo',
            actualizado_en = CURRENT_TIMESTAMP
        WHERE estado = 'abierto'
    """)
    rows_affected = cursor.rowcount
    conn.commit()
    print(f"[OK] {rows_affected} episodios actualizados correctamente")

    # 3. Verificar resultado
    print("\n>> Verificando distribucion de estados...")
    cursor.execute("""
        SELECT estado, COUNT(*) as cantidad
        FROM episodios
        GROUP BY estado
        ORDER BY estado
    """)
    estados = cursor.fetchall()

    print("\n>> Distribucion final de estados:")
    print("=" * 40)
    for estado in estados:
        print(f"   {estado['estado']:15} | {estado['cantidad']:5} episodios")
    print("=" * 40)

    # Verificar que no quede ningún "abierto"
    cursor.execute("SELECT COUNT(*) as count FROM episodios WHERE estado = 'abierto'")
    result = cursor.fetchone()
    if result['count'] == 0:
        print("\n[OK] MIGRACION EXITOSA: No quedan episodios con estado 'abierto'")
    else:
        print(f"\n[WARNING] Aun quedan {result['count']} episodios con estado 'abierto'")

    cursor.close()
    conn.close()

    print("\n[SUCCESS] Migracion completada exitosamente")
    print("\n[INFO] Proximo paso: Reiniciar el servidor backend")

except mysql.connector.Error as err:
    print(f"\n[ERROR] Error al ejecutar migracion: {err}")
    print(f"   Codigo de error: {err.errno}")
    print(f"   Mensaje SQL: {err.msg}")
    exit(1)
except Exception as e:
    print(f"\n[ERROR] Error inesperado: {e}")
    exit(1)
