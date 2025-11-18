"""
Script de prueba para verificar la configuración del proyecto.
"""
from config import config
from services import db_service


def test_config():
    """Prueba la configuración del proyecto."""
    print("=" * 50)
    print("PRUEBA DE CONFIGURACIÓN")
    print("=" * 50)
    
    print(f"\n✓ Ambiente: {config.ENVIRONMENT}")
    print(f"✓ Database Host: {config.DB_CONFIG['host']}")
    print(f"✓ Database Port: {config.DB_CONFIG['port']}")
    print(f"✓ Database Name: {config.DB_CONFIG['database']}")
    print(f"✓ Database User: {config.DB_CONFIG['user']}")
    print(f"✓ Scraping Delay: {config.SCRAPING_CONFIG['delay']}s")
    print(f"✓ Max Retries: {config.SCRAPING_CONFIG['max_retries']}")
    
    # Validar configuración
    if config.validate_config():
        print("\n✓ Configuración válida")
    else:
        print("\n✗ Configuración incompleta")
        return False
    
    return True


def test_database():
    """Prueba la conexión a la base de datos."""
    print("\n" + "=" * 50)
    print("PRUEBA DE CONEXIÓN A BASE DE DATOS")
    print("=" * 50)
    
    try:
        if db_service.test_connection():
            print("\n✓ Conexión exitosa a PostgreSQL")
            
            # Probar una query simple
            result = db_service.execute_query("SELECT version()")
            if result:
                print(f"✓ Versión PostgreSQL: {result[0]['version'][:50]}...")
            
            return True
        else:
            print("\n✗ No se pudo conectar a la base de datos")
            return False
            
    except Exception as e:
        print(f"\n✗ Error en la conexión: {e}")
        return False


def main():
    """Ejecuta todas las pruebas."""
    print("\n🔍 Verificando configuración del proyecto Lead...\n")
    
    config_ok = test_config()
    db_ok = test_database()
    
    print("\n" + "=" * 50)
    print("RESULTADO FINAL")
    print("=" * 50)
    
    if config_ok and db_ok:
        print("\n✓ ¡Todas las pruebas pasaron exitosamente!")
        print("✓ El proyecto está listo para usar")
    else:
        print("\n✗ Algunas pruebas fallaron")
        print("✗ Revisa tu configuración en el archivo .env")
        print("✗ Asegúrate de que PostgreSQL esté corriendo")
    
    print()


if __name__ == "__main__":
    main()
