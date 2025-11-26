"""
Script de inicialización de la base de datos
Crea datos de prueba para desarrollo
"""
from sqlalchemy.orm import Session
from config.database import engine, SessionLocal, init_db
from app.models import Usuario, Rol, Permiso, Paciente, HistoriaClinica, Consultorio
from app.auth import hash_password
from datetime import date, datetime

def crear_roles_y_permisos(db: Session):
    """Crea roles y permisos básicos"""
    print("Creando roles y permisos...")

    # Verificar si ya existen
    if db.query(Rol).count() > 0:
        print("  [AVISO] Roles ya existen, saltando...")
        return

    # Crear roles
    roles = [
        Rol(nombre="ADMIN", descripcion="Administrador del sistema con acceso completo"),
        Rol(nombre="ODONTOLOGO", descripcion="Profesional odontólogo"),
        Rol(nombre="SECRETARIA", descripcion="Personal administrativo"),
        Rol(nombre="RECEPCIONISTA", descripcion="Personal de recepción"),
    ]

    for rol in roles:
        db.add(rol)

    db.commit()
    print("  [OK] Roles creados")

    # Crear permisos
    permisos = [
        Permiso(clave="pacientes.ver", descripcion="Ver información de pacientes"),
        Permiso(clave="pacientes.crear", descripcion="Crear nuevos pacientes"),
        Permiso(clave="pacientes.editar", descripcion="Editar información de pacientes"),
        Permiso(clave="pacientes.eliminar", descripcion="Eliminar pacientes"),
        Permiso(clave="historias.ver", descripcion="Ver historias clínicas"),
        Permiso(clave="historias.crear", descripcion="Crear historias clínicas"),
        Permiso(clave="historias.editar", descripcion="Editar historias clínicas"),
        Permiso(clave="turnos.ver", descripcion="Ver turnos"),
        Permiso(clave="turnos.crear", descripcion="Crear turnos"),
        Permiso(clave="turnos.editar", descripcion="Editar turnos"),
        Permiso(clave="turnos.eliminar", descripcion="Eliminar turnos"),
        Permiso(clave="facturas.ver", descripcion="Ver facturas"),
        Permiso(clave="facturas.crear", descripcion="Crear facturas"),
        Permiso(clave="facturas.editar", descripcion="Editar facturas"),
        Permiso(clave="reportes.ver", descripcion="Ver reportes"),
        Permiso(clave="usuarios.administrar", descripcion="Administrar usuarios del sistema"),
        Permiso(clave="configuracion.sistema", descripcion="Configurar el sistema"),
    ]

    for permiso in permisos:
        db.add(permiso)

    db.commit()
    print("  [OK] Permisos creados")

    # Asignar todos los permisos al rol ADMIN
    admin_rol = db.query(Rol).filter(Rol.nombre == "ADMIN").first()
    todos_permisos = db.query(Permiso).all()
    admin_rol.permisos = todos_permisos
    db.commit()
    print("  [OK] Permisos asignados a ADMIN")


def crear_usuarios_prueba(db: Session):
    """Crea usuarios de prueba"""
    print("\nCreando usuarios de prueba...")

    # Verificar si ya existen
    if db.query(Usuario).count() > 0:
        print("  [AVISO] Usuarios ya existen, saltando...")
        return

    # Obtener roles
    rol_admin = db.query(Rol).filter(Rol.nombre == "ADMIN").first()
    rol_odontologo = db.query(Rol).filter(Rol.nombre == "ODONTOLOGO").first()
    rol_secretaria = db.query(Rol).filter(Rol.nombre == "SECRETARIA").first()

    usuarios = [
        {
            "email": "admin@clinica.com",
            "nombre": "Admin",
            "apellido": "Sistema",
            "password": "admin123",
            "roles": [rol_admin]
        },
        {
            "email": "doctor@clinica.com",
            "nombre": "Juan",
            "apellido": "Pérez",
            "password": "doctor123",
            "roles": [rol_odontologo]
        },
        {
            "email": "secretaria@clinica.com",
            "nombre": "María",
            "apellido": "López",
            "password": "secretaria123",
            "roles": [rol_secretaria]
        }
    ]

    for user_data in usuarios:
        usuario = Usuario(
            email=user_data["email"],
            nombre=user_data["nombre"],
            apellido=user_data["apellido"],
            hash_password=hash_password(user_data["password"]),
            activo=True,
        )
        usuario.roles = user_data["roles"]
        db.add(usuario)
        print(f"  [OK] Usuario creado: {user_data['email']} (password: {user_data['password']})")

    db.commit()


def crear_consultorios(db: Session):
    """Crea consultorios de prueba"""
    print("\nCreando consultorios...")

    if db.query(Consultorio).count() > 0:
        print("  [AVISO] Consultorios ya existen, saltando...")
        return

    consultorios = [
        Consultorio(
            nombre="Consultorio 1",
            direccion="Av. Corrientes 1234, CABA",
            telefono="+54 11 4567-8901",
            activo=True
        ),
        Consultorio(
            nombre="Consultorio 2",
            direccion="Av. Santa Fe 5678, CABA",
            telefono="+54 11 4567-8902",
            activo=True
        ),
    ]

    for consultorio in consultorios:
        db.add(consultorio)
        print(f"  [OK] Consultorio creado: {consultorio.nombre}")

    db.commit()


def crear_pacientes_prueba(db: Session):
    """Crea pacientes de prueba"""
    print("\nCreando pacientes de prueba...")

    if db.query(Paciente).count() > 0:
        print("  [AVISO] Pacientes ya existen, saltando...")
        return

    pacientes = [
        {
            "tipo_documento": "DNI",
            "documento": "12345678",
            "nombre": "Carlos",
            "apellido": "González",
            "fecha_nacimiento": date(1985, 3, 15),
            "sexo": "Masculino",
            "grupo_sanguineo": "O+",
            "email": "carlos.gonzalez@email.com",
            "telefono": "+54 11 1234-5678",
            "direccion": "Calle Falsa 123",
            "ciudad": "Buenos Aires",
            "provincia": "CABA",
            "codigo_postal": "1043"
        },
        {
            "tipo_documento": "DNI",
            "documento": "23456789",
            "nombre": "Ana",
            "apellido": "Martínez",
            "fecha_nacimiento": date(1990, 7, 22),
            "sexo": "Femenino",
            "grupo_sanguineo": "A+",
            "email": "ana.martinez@email.com",
            "telefono": "+54 11 2345-6789",
            "direccion": "Av. Rivadavia 4567",
            "ciudad": "Buenos Aires",
            "provincia": "CABA",
            "codigo_postal": "1204"
        },
        {
            "tipo_documento": "DNI",
            "documento": "34567890",
            "nombre": "Luis",
            "apellido": "Rodríguez",
            "fecha_nacimiento": date(1978, 11, 10),
            "sexo": "Masculino",
            "grupo_sanguineo": "B+",
            "email": "luis.rodriguez@email.com",
            "telefono": "+54 11 3456-7890",
            "direccion": "Av. Córdoba 890",
            "ciudad": "Buenos Aires",
            "provincia": "CABA",
            "codigo_postal": "1414"
        },
        {
            "tipo_documento": "DNI",
            "documento": "45678901",
            "nombre": "Laura",
            "apellido": "Fernández",
            "fecha_nacimiento": date(1995, 5, 30),
            "sexo": "Femenino",
            "grupo_sanguineo": "AB+",
            "email": "laura.fernandez@email.com",
            "telefono": "+54 11 4567-8901",
            "direccion": "Calle Corrientes 2345",
            "ciudad": "Buenos Aires",
            "provincia": "CABA",
            "codigo_postal": "1000"
        },
    ]

    for paciente_data in pacientes:
        paciente = Paciente(**paciente_data)
        db.add(paciente)
        db.flush()  # Para obtener el ID

        # Crear historia clínica automáticamente
        historia = HistoriaClinica(
            paciente_id=paciente.id,
            notas="Historia clínica inicial"
        )
        db.add(historia)

        print(f"  [OK] Paciente creado: {paciente.nombre_completo} ({paciente.documento})")

    db.commit()


def main():
    """Función principal"""
    print("=" * 60)
    print("INICIALIZACION DE BASE DE DATOS")
    print("=" * 60)

    # Inicializar base de datos (crear tablas)
    # NOTA: Las tablas ya existen en AWS RDS, por lo que omitimos init_db()
    print("\nNOTA: Las tablas ya existen en AWS RDS, omitiendo creacion...\n")

    # Crear sesión
    db = SessionLocal()

    try:
        # Crear datos de prueba
        crear_roles_y_permisos(db)
        crear_usuarios_prueba(db)
        crear_consultorios(db)
        crear_pacientes_prueba(db)

        print("\n" + "=" * 60)
        print("[OK] INICIALIZACION COMPLETADA EXITOSAMENTE")
        print("=" * 60)
        print("\nCREDENCIALES DE PRUEBA:")
        print("-" * 60)
        print("Admin:       admin@clinica.com      / admin123")
        print("Doctor:      doctor@clinica.com     / doctor123")
        print("Secretaria:  secretaria@clinica.com / secretaria123")
        print("-" * 60)
        print("\nPuedes iniciar la aplicacion con:")
        print("   python main.py")
        print("\nDocumentacion de la API:")
        print("   http://localhost:8000/docs\n")

    except Exception as e:
        print(f"\n[ERROR] Error durante la inicializacion: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
