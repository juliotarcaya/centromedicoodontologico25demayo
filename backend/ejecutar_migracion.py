"""
Script para ejecutar la migración de creación de tabla citas
"""
import pymysql
import sys
from pathlib import Path
from config.settings import settings

def ejecutar_migracion():
    try:
        # Conectar a la base de datos
        conn = pymysql.connect(
            host=settings.db_host,
            user=settings.db_user,
            password=settings.db_password,
            database=settings.db_name,
            port=settings.db_port
        )

        print(f'✅ Conectado a la base de datos: {settings.db_name}')

        # Leer el archivo SQL
        with open('migrations/001_create_citas_table.sql', 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Dividir en statements
        statements = []
        current = ''
        in_comment = False

        for line in sql_content.split('\n'):
            stripped = line.strip()

            # Manejar comentarios multilínea
            if '/*' in line:
                in_comment = True
            if '*/' in line:
                in_comment = False
                continue

            # Ignorar líneas de comentarios
            if in_comment or stripped.startswith('--') or not stripped:
                continue

            current += line + '\n'

            if ';' in line:
                statements.append(current)
                current = ''

        cursor = conn.cursor()
        executed = 0

        for statement in statements:
            clean_stmt = statement.strip()
            if clean_stmt:
                try:
                    cursor.execute(clean_stmt)
                    executed += 1
                except Exception as e:
                    # Continuar si la tabla ya existe
                    if 'already exists' in str(e) or 'Duplicate' in str(e):
                        print(f'⚠️  Ignorado (ya existe): {str(e)[:80]}...')
                    else:
                        print(f'❌ Error: {e}')

        conn.commit()
        print(f'\n✅ Migración completada: {executed} statements ejecutados')

        # Verificar que la tabla fue creada
        cursor.execute('SHOW TABLES LIKE "citas"')
        result = cursor.fetchone()

        if result:
            print('✅ Tabla "citas" verificada exitosamente')

            # Mostrar estructura
            cursor.execute('DESCRIBE citas')
            columns = cursor.fetchall()
            print(f'\n📋 Columnas en tabla citas: {len(columns)}')
            for col in columns:
                print(f'   - {col[0]:25} {col[1]:20} {col[2]:5} {col[3]:5}')

            # Mostrar índices
            cursor.execute('SHOW INDEX FROM citas')
            indexes = cursor.fetchall()
            unique_indexes = set([idx[2] for idx in indexes])
            print(f'\n📊 Índices creados: {len(unique_indexes)}')
            for idx_name in unique_indexes:
                print(f'   - {idx_name}')
        else:
            print('❌ Error: Tabla "citas" no encontrada después de la migración')

        cursor.close()
        conn.close()

        return True

    except Exception as e:
        print(f'❌ Error crítico: {e}')
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = ejecutar_migracion()
    sys.exit(0 if success else 1)
