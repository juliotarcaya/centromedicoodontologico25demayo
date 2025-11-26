"""
Script para poblar catalogos de la base de datos
- Piezas dentales (Sistema FDI)
- Procedimientos odontologicos
- Obras sociales
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return pymysql.connect(
        host=os.getenv('DB_HOST'),
        port=int(os.getenv('DB_PORT', 3306)),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

def poblar_piezas_dentales(connection):
    """Poblar catalogo de piezas dentales - Sistema FDI"""
    print("\n" + "=" * 70)
    print("Poblando catalogo de PIEZAS DENTALES (Sistema FDI)")
    print("=" * 70)

    with connection.cursor() as cursor:
        # Verificar si ya existen datos
        cursor.execute("SELECT COUNT(*) as count FROM piezas_catalogo")
        if cursor.fetchone()['count'] > 0:
            print("  [AVISO] Piezas dentales ya existen, saltando...")
            return

        # Piezas dentales para adultos (denticion permanente)
        piezas = [
            # Cuadrante 1 (Superior Derecho)
            ('11', 'Incisivo central superior derecho'),
            ('12', 'Incisivo lateral superior derecho'),
            ('13', 'Canino superior derecho'),
            ('14', 'Primer premolar superior derecho'),
            ('15', 'Segundo premolar superior derecho'),
            ('16', 'Primer molar superior derecho'),
            ('17', 'Segundo molar superior derecho'),
            ('18', 'Tercer molar superior derecho (muela del juicio)'),

            # Cuadrante 2 (Superior Izquierdo)
            ('21', 'Incisivo central superior izquierdo'),
            ('22', 'Incisivo lateral superior izquierdo'),
            ('23', 'Canino superior izquierdo'),
            ('24', 'Primer premolar superior izquierdo'),
            ('25', 'Segundo premolar superior izquierdo'),
            ('26', 'Primer molar superior izquierdo'),
            ('27', 'Segundo molar superior izquierdo'),
            ('28', 'Tercer molar superior izquierdo (muela del juicio)'),

            # Cuadrante 3 (Inferior Izquierdo)
            ('31', 'Incisivo central inferior izquierdo'),
            ('32', 'Incisivo lateral inferior izquierdo'),
            ('33', 'Canino inferior izquierdo'),
            ('34', 'Primer premolar inferior izquierdo'),
            ('35', 'Segundo premolar inferior izquierdo'),
            ('36', 'Primer molar inferior izquierdo'),
            ('37', 'Segundo molar inferior izquierdo'),
            ('38', 'Tercer molar inferior izquierdo (muela del juicio)'),

            # Cuadrante 4 (Inferior Derecho)
            ('41', 'Incisivo central inferior derecho'),
            ('42', 'Incisivo lateral inferior derecho'),
            ('43', 'Canino inferior derecho'),
            ('44', 'Primer premolar inferior derecho'),
            ('45', 'Segundo premolar inferior derecho'),
            ('46', 'Primer molar inferior derecho'),
            ('47', 'Segundo molar inferior derecho'),
            ('48', 'Tercer molar inferior derecho (muela del juicio)'),
        ]

        # Insertar piezas dentales
        for codigo, descripcion in piezas:
            cursor.execute(
                "INSERT INTO piezas_catalogo (codigo, descripcion) VALUES (%s, %s)",
                (codigo, descripcion)
            )

        connection.commit()
        print(f"  [OK] {len(piezas)} piezas dentales insertadas")

def poblar_procedimientos(connection):
    """Poblar catalogo de procedimientos odontologicos"""
    print("\n" + "=" * 70)
    print("Poblando catalogo de PROCEDIMIENTOS ODONTOLOGICOS")
    print("=" * 70)

    with connection.cursor() as cursor:
        # Verificar si ya existen datos
        cursor.execute("SELECT COUNT(*) as count FROM procedimientos_catalogo")
        if cursor.fetchone()['count'] > 0:
            print("  [AVISO] Procedimientos ya existen, saltando...")
            return

        # Procedimientos odontologicos comunes
        procedimientos = [
            # Consultas y Diagnostico
            ('CONS-01', 'Consulta odontologica', 'Evaluacion clinica inicial del paciente', 30, 5000.00, True),
            ('CONS-02', 'Control odontologico', 'Revision y control periodico', 20, 3000.00, True),
            ('DIAG-01', 'Radiografia periapical', 'Radiografia de una pieza dental', 15, 2500.00, True),
            ('DIAG-02', 'Radiografia panoramica', 'Radiografia completa de ambas arcadas', 20, 4500.00, True),

            # Operatoria Dental
            ('OPER-01', 'Obturacion simple (1 cara)', 'Obturacion con composite o amalgama - 1 cara', 45, 8000.00, True),
            ('OPER-02', 'Obturacion compuesta (2 caras)', 'Obturacion con composite o amalgama - 2 caras', 60, 12000.00, True),
            ('OPER-03', 'Obturacion compleja (3+ caras)', 'Obturacion con composite o amalgama - 3 o mas caras', 90, 18000.00, True),
            ('OPER-04', 'Reconstruccion dental', 'Reconstruccion completa de pieza dental', 90, 20000.00, True),

            # Endodoncia
            ('ENDO-01', 'Endodoncia unirradicular', 'Tratamiento de conducto - 1 conducto', 90, 35000.00, True),
            ('ENDO-02', 'Endodoncia birradicular', 'Tratamiento de conducto - 2 conductos', 120, 45000.00, True),
            ('ENDO-03', 'Endodoncia multirradicular', 'Tratamiento de conducto - 3 o mas conductos', 150, 60000.00, True),
            ('ENDO-04', 'Retratamiento de conducto', 'Retratamiento endodontico', 120, 50000.00, True),

            # Periodoncia
            ('PERIO-01', 'Limpieza dental (profilaxis)', 'Eliminacion de placa y sarro', 45, 8000.00, True),
            ('PERIO-02', 'Raspaje y alisado radicular por cuadrante', 'Tratamiento periodontal basico', 60, 12000.00, True),
            ('PERIO-03', 'Cirugia periodontal', 'Tratamiento quirurgico de enfermedad periodontal', 120, 40000.00, True),
            ('PERIO-04', 'Curetaje periodontal', 'Limpieza profunda de bolsas periodontales', 90, 25000.00, True),

            # Cirugia
            ('CIR-01', 'Extraccion simple', 'Extraccion de pieza dental simple', 30, 8000.00, True),
            ('CIR-02', 'Extraccion compleja', 'Extraccion de pieza dental con osteotomia', 60, 15000.00, True),
            ('CIR-03', 'Extraccion de muela del juicio', 'Extraccion de tercer molar', 90, 25000.00, True),
            ('CIR-04', 'Apicectomia', 'Cirugia del apice radicular', 90, 30000.00, True),

            # Protesis
            ('PROT-01', 'Corona metal-porcelana', 'Corona fija metal-ceramica', 60, 50000.00, True),
            ('PROT-02', 'Corona de porcelana pura', 'Corona libre de metal', 60, 70000.00, True),
            ('PROT-03', 'Protesis removible parcial', 'Protesis removible con ganchos', 120, 80000.00, True),
            ('PROT-04', 'Protesis removible completa', 'Protesis total superior o inferior', 180, 120000.00, True),
            ('PROT-05', 'Puente fijo 3 unidades', 'Puente fijo de 3 piezas', 120, 150000.00, True),

            # Implantologia
            ('IMP-01', 'Implante dental', 'Colocacion de implante oseointegrado', 90, 180000.00, True),
            ('IMP-02', 'Corona sobre implante', 'Corona definitiva sobre implante', 60, 100000.00, True),
            ('IMP-03', 'Elevacion de seno maxilar', 'Injerto oseo para implante superior', 120, 150000.00, True),

            # Odontopediatria
            ('PEDIA-01', 'Sellador de fosas y fisuras', 'Aplicacion de sellante preventivo', 30, 4000.00, True),
            ('PEDIA-02', 'Aplicacion de fluor', 'Aplicacion topica de fluor', 20, 2500.00, True),
            ('PEDIA-03', 'Pulpotomia', 'Tratamiento pulpar en diente temporal', 60, 15000.00, True),

            # Ortodoncia
            ('ORTO-01', 'Aparato ortodontico fijo', 'Colocacion de brackets (por arcada)', 120, 200000.00, True),
            ('ORTO-02', 'Control ortodontico mensual', 'Ajuste y control de aparatologia', 30, 15000.00, True),
            ('ORTO-03', 'Retenedor ortodontico', 'Retenedor post-tratamiento', 60, 25000.00, True),

            # Estetica
            ('ESTET-01', 'Blanqueamiento dental', 'Blanqueamiento en consultorio', 90, 40000.00, True),
            ('ESTET-02', 'Carilla de porcelana', 'Carilla estetica ceramica', 90, 60000.00, True),
            ('ESTET-03', 'Carilla de resina', 'Carilla estetica de composite', 60, 25000.00, True),
        ]

        # Insertar procedimientos
        for codigo, nombre, descripcion, duracion, precio, activo in procedimientos:
            cursor.execute(
                """INSERT INTO procedimientos_catalogo
                   (codigo, nombre, descripcion, duracion_min, precio_base)
                   VALUES (%s, %s, %s, %s, %s)""",
                (codigo, nombre, descripcion, duracion, precio)
            )

        connection.commit()
        print(f"  [OK] {len(procedimientos)} procedimientos insertados")

def poblar_obras_sociales(connection):
    """Poblar catalogo de obras sociales"""
    print("\n" + "=" * 70)
    print("Poblando catalogo de OBRAS SOCIALES")
    print("=" * 70)

    with connection.cursor() as cursor:
        # Verificar si ya existen datos
        cursor.execute("SELECT COUNT(*) as count FROM obras_sociales")
        if cursor.fetchone()['count'] > 0:
            print("  [AVISO] Obras sociales ya existen, saltando...")
            return

        # Obras sociales principales de Argentina
        obras_sociales = [
            # Prepagas principales
            ('OSDE', 'OSDE - Organizacion de Servicios Directos Empresarios', None, '0810-555-6733', 'info@osde.com.ar', None, True),
            ('SWISS', 'Swiss Medical Group', None, '0810-333-8876', 'info@swissmedical.com.ar', None, True),
            ('GALENO', 'Galeno Argentina', None, '0810-555-4253', 'info@galeno.com.ar', None, True),
            ('MEDIFE', 'Medife', None, '0810-122-2200', 'info@medife.com.ar', None, True),
            ('FEDERADA', 'Federada Salud', None, '0810-333-3337', 'info@fedsal.com.ar', None, True),

            # Obras Sociales Nacionales
            ('OSPAT', 'Obra Social del Personal de la Alimentacion', None, '0800-777-6778', 'info@ospat.com.ar', None, True),
            ('OSPE', 'Obra Social del Personal de Edificios', None, '0810-888-6773', 'info@ospe.org.ar', None, True),
            ('OSPRERA', 'Obra Social del Personal Rural y Estibadores', None, '0800-122-7737', 'info@osprera.org.ar', None, True),
            ('UP', 'Union Personal - Obra Social del Personal de Entidades Deportivas', None, '0800-222-2787', 'info@unionpersonal.org.ar', None, True),
            ('OSECAC', 'Obra Social de Empleados de Comercio', None, '0810-444-6732', 'info@osecac.org.ar', None, True),

            # Obras Sociales Provinciales
            ('IOMA', 'Instituto de Obra Medico Asistencial (Buenos Aires)', None, '0221-489-3700', 'info@ioma.gba.gob.ar', None, True),
            ('PAMI', 'Instituto Nacional de Servicios Sociales para Jubilados y Pensionados', None, '138', 'info@pami.org.ar', None, True),
            ('APROSS', 'Administracion Provincial del Seguro de Salud (Cordoba)', None, '0800-777-7677', 'info@apross.gov.ar', None, True),
            ('OSPIA', 'Obra Social del Personal de la Industria del Azucar', None, '0810-444-6774', 'info@ospia.org.ar', None, True),
            ('OSDOP', 'Obra Social de Docentes Particulares', None, '0800-333-6736', 'info@osdop.org.ar', None, True),

            # Sindicales
            ('OSMATA', 'Obra Social del Personal de la Ind. de la Madera', None, '0810-222-6782', 'info@osmata.org.ar', None, True),
            ('OSUTHGRA', 'Obra Social de la Union Trabajadores Gastronomicos', None, '0800-555-6888', 'info@osuthgra.org.ar', None, True),
            ('OSPLYFC', 'Obra Social Luz y Fuerza Capital Federal', None, '0800-222-5933', 'info@osplyfc.org.ar', None, True),

            # Otros
            ('PARTICULAR', 'Paciente Particular (sin obra social)', None, None, None, None, True),
        ]

        # Insertar obras sociales
        for codigo, nombre, cuit, telefono, email, direccion, activo in obras_sociales:
            cursor.execute(
                """INSERT INTO obras_sociales
                   (codigo, nombre, cuit, telefono, email, direccion, activo)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (codigo, nombre, cuit, telefono, email, direccion, activo)
            )

        connection.commit()
        print(f"  [OK] {len(obras_sociales)} obras sociales insertadas")

def main():
    """Funcion principal"""
    print("=" * 70)
    print("POBLANDO CATALOGOS DE LA BASE DE DATOS")
    print("=" * 70)

    connection = get_connection()

    try:
        poblar_piezas_dentales(connection)
        poblar_procedimientos(connection)
        poblar_obras_sociales(connection)

        print("\n" + "=" * 70)
        print("[OK] CATALOGOS POBLADOS EXITOSAMENTE")
        print("=" * 70)
        print("\nResumen:")

        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) as count FROM piezas_catalogo")
            print(f"  - Piezas dentales: {cursor.fetchone()['count']}")

            cursor.execute("SELECT COUNT(*) as count FROM procedimientos_catalogo")
            print(f"  - Procedimientos: {cursor.fetchone()['count']}")

            cursor.execute("SELECT COUNT(*) as count FROM obras_sociales")
            print(f"  - Obras sociales: {cursor.fetchone()['count']}")

        print()

    except Exception as e:
        print(f"\n[ERROR] Error durante la poblacion de catalogos: {e}")
        connection.rollback()
        raise
    finally:
        connection.close()

if __name__ == "__main__":
    main()
