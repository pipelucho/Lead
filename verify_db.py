"""
Script para verificar la conexión a la base de datos.
Valida la configuración y muestra información de conexión.
"""
from config import config
from services import db_service
from models import PersonaNatural, Empresa, Post


def test_db_connection():
    """Prueba la conexión básica a PostgreSQL."""
    print("\n" + "="*60)
    print("   VERIFICACIÓN DE CONEXIÓN A BASE DE DATOS")
    print("="*60)
    
    # Mostrar configuración (sin password)
    print("\n📋 Configuración actual:")
    print(f"  Host: {config.DB_CONFIG['host']}")
    print(f"  Puerto: {config.DB_CONFIG['port']}")
    print(f"  Base de datos: {config.DB_CONFIG['database']}")
    print(f"  Usuario: {config.DB_CONFIG['user']}")
    print(f"  Password: {'*' * len(config.DB_CONFIG['password']) if config.DB_CONFIG['password'] else '(vacío)'}")
    
    # Validar configuración
    print("\n🔍 Validando configuración...")
    if not config.validate_config():
        print("  ❌ Configuración incompleta")
        print("\n  Por favor verifica que el archivo .env tenga:")
        print("  - DB_HOST")
        print("  - DB_PORT")
        print("  - DB_NAME")
        print("  - DB_USER")
        print("  - DB_PASSWORD (puede estar vacío si no tienes password)")
        return False
    print("  ✅ Configuración válida")
    
    # Probar conexión
    print("\n🔌 Probando conexión a PostgreSQL...")
    try:
        if db_service.test_connection():
            print("  ✅ Conexión exitosa!")
            
            # Obtener versión de PostgreSQL
            result = db_service.execute_query("SELECT version()")
            if result:
                version = result[0]['version'].split(',')[0]
                print(f"\n📊 Versión PostgreSQL: {version}")
            
            # Probar queries
            print("\n🧪 Probando queries...")
            
            # Contar personas
            personas_count = db_service.execute_query(
                "SELECT COUNT(*) as total FROM persona_natural"
            )
            print(f"  ✅ Personas en DB: {personas_count[0]['total']}")
            
            # Contar empresas
            empresas_count = db_service.execute_query(
                "SELECT COUNT(*) as total FROM empresa"
            )
            print(f"  ✅ Empresas en DB: {empresas_count[0]['total']}")
            
            # Contar posts
            posts_count = db_service.execute_query(
                "SELECT COUNT(*) as total FROM post"
            )
            print(f"  ✅ Posts en DB: {posts_count[0]['total']}")
            
            return True
            
        else:
            print("  ❌ No se pudo conectar a la base de datos")
            print("\n  Posibles causas:")
            print("  1. PostgreSQL no está corriendo")
            print("  2. Credenciales incorrectas en .env")
            print("  3. Base de datos 'Lead' no existe")
            print("  4. Firewall bloqueando la conexión")
            return False
            
    except Exception as e:
        print(f"  ❌ Error de conexión: {e}")
        print("\n  Verifica:")
        print("  1. Que PostgreSQL esté corriendo")
        print("  2. Que el password en .env sea correcto")
        print("  3. Que la base de datos 'Lead' exista")
        return False


def test_orm_connection():
    """Prueba la conexión usando ORM SQLAlchemy."""
    print("\n" + "="*60)
    print("   VERIFICACIÓN DE ORM (SQLAlchemy)")
    print("="*60)
    
    try:
        print("\n🔌 Probando sesión ORM...")
        with db_service.get_orm_session() as session:
            # Contar usando ORM
            personas_count = session.query(PersonaNatural).count()
            empresas_count = session.query(Empresa).count()
            posts_count = session.query(Post).count()
            
            print(f"  ✅ ORM funcionando correctamente")
            print(f"\n📊 Registros (vía ORM):")
            print(f"  - Personas: {personas_count}")
            print(f"  - Empresas: {empresas_count}")
            print(f"  - Posts: {posts_count}")
            
            # Mostrar algunas personas
            if personas_count > 0:
                print("\n👥 Primeras 5 personas:")
                personas = session.query(PersonaNatural).limit(5).all()
                for p in personas:
                    print(f"  {p.id}. {p.nombre} - {p.correo}")
            
            return True
            
    except Exception as e:
        print(f"  ❌ Error en ORM: {e}")
        print("\n  Esto puede indicar:")
        print("  1. Las tablas no existen en la base de datos")
        print("  2. Ejecuta: psql -U postgres -d Lead -f schema.sql")
        return False


def test_tables_exist():
    """Verifica que todas las tablas necesarias existan."""
    print("\n" + "="*60)
    print("   VERIFICACIÓN DE TABLAS")
    print("="*60)
    
    tables = [
        'persona_natural',
        'empresa',
        'persona_empresa',
        'post'
    ]
    
    try:
        print("\n🔍 Verificando que las tablas existan...")
        
        for table in tables:
            query = f"""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = '{table}'
                )
            """
            result = db_service.execute_query(query)
            exists = result[0]['exists']
            
            if exists:
                # Contar registros
                count_query = f"SELECT COUNT(*) as total FROM {table}"
                count_result = db_service.execute_query(count_query)
                total = count_result[0]['total']
                print(f"  ✅ {table}: {total} registros")
            else:
                print(f"  ❌ {table}: NO EXISTE")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error verificando tablas: {e}")
        print("\n  Necesitas crear las tablas:")
        print("  psql -U postgres -d Lead -f schema.sql")
        return False


def show_connection_string():
    """Muestra la cadena de conexión (sin password)."""
    print("\n" + "="*60)
    print("   CADENA DE CONEXIÓN")
    print("="*60)
    
    conn_string = config.get_db_connection_string()
    # Ocultar password en la cadena
    if config.DB_CONFIG['password']:
        safe_string = conn_string.replace(
            config.DB_CONFIG['password'],
            '****'
        )
    else:
        safe_string = conn_string
    
    print(f"\n{safe_string}")
    
    print("\n💡 Para conectarte con psql:")
    print(f"psql -h {config.DB_CONFIG['host']} -p {config.DB_CONFIG['port']} -U {config.DB_CONFIG['user']} -d {config.DB_CONFIG['database']}")


def main():
    """Ejecuta todas las verificaciones."""
    print("\n🚀 Lead Generation System - Verificación de Base de Datos")
    
    # 1. Test de conexión básica
    conn_ok = test_db_connection()
    
    if not conn_ok:
        print("\n" + "="*60)
        print("⚠️  La conexión falló. Verifica tu configuración antes de continuar.")
        print("="*60)
        show_connection_string()
        return
    
    # 2. Verificar tablas
    tables_ok = test_tables_exist()
    
    if not tables_ok:
        print("\n" + "="*60)
        print("⚠️  Las tablas no existen. Ejecuta el script SQL:")
        print("   psql -U postgres -d Lead -f schema.sql")
        print("="*60)
        return
    
    # 3. Test de ORM
    orm_ok = test_orm_connection()
    
    # Resumen final
    print("\n" + "="*60)
    print("   RESUMEN")
    print("="*60)
    
    if conn_ok and tables_ok and orm_ok:
        print("\n✅ ¡TODO FUNCIONA CORRECTAMENTE!")
        print("\n  Puedes ejecutar:")
        print("  • python run_apollo_bot.py  (para scrapear datos)")
        print("  • python run_api.py         (para iniciar la API)")
        print("  • python examples_orm.py    (para ver ejemplos ORM)")
    else:
        print("\n⚠️  Hay problemas que resolver:")
        if not conn_ok:
            print("  ❌ Conexión a base de datos")
        if not tables_ok:
            print("  ❌ Tablas no existen")
        if not orm_ok:
            print("  ❌ ORM no funciona")
    
    print("\n" + "="*60)
    show_connection_string()
    print("="*60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Verificación interrumpida por el usuario")
    except Exception as e:
        print(f"\n\n❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cerrar conexiones
        try:
            db_service.close_all_connections()
        except:
            pass
