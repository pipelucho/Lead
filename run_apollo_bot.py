"""
Script para ejecutar el ApolloBot y scrapear personas de Apollo.io.
"""
import sys
import logging
from datetime import datetime

from config import config
from services import db_service
from bots.apollo_bot import ApolloBot

# Configurar logging detallado
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(f'apollo_bot_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Función principal para ejecutar el ApolloBot."""
    print("\n" + "="*60)
    print("        APOLLO.IO SCRAPER - Lead Generation System")
    print("="*60)
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Ambiente: {config.ENVIRONMENT}")
    print("="*60 + "\n")
    
    # Verificar credenciales
    if not config.APOLLO_EMAIL or not config.APOLLO_PASSWORD:
        logger.error("❌ Credenciales de Apollo.io no configuradas")
        logger.error("   Por favor configura APOLLO_EMAIL y APOLLO_PASSWORD en el archivo .env")
        return
    
    logger.info(f"✓ Usuario Apollo: {config.APOLLO_EMAIL}")
    
    # Probar conexión a base de datos
    logger.info("\n🔍 Verificando conexión a base de datos...")
    if not db_service.test_connection():
        logger.error("❌ No se pudo conectar a la base de datos")
        logger.error("   Verifica tu configuración de PostgreSQL en el archivo .env")
        return
    
    logger.info("✓ Conexión a base de datos exitosa\n")
    
    # Configurar parámetros del bot
    print("="*60)
    print("Configuración del Scraping:")
    print("-"*60)
    
    # Preguntar al usuario cuántas páginas quiere scrapear
    try:
        max_pages_input = input("¿Cuántas páginas deseas scrapear? (default: 1): ").strip()
        max_pages = int(max_pages_input) if max_pages_input else 1
    except ValueError:
        logger.warning("Valor inválido, usando 1 página por defecto")
        max_pages = 1
    
    # Preguntar si quiere ejecutar en modo headless
    headless_input = input("¿Ejecutar en modo headless (sin ventana)? (s/N): ").strip().lower()
    headless = headless_input == 's'
    
    print(f"\n  • Páginas a scrapear: {max_pages}")
    print(f"  • Modo headless: {'Sí' if headless else 'No'}")
    print(f"  • Delay entre requests: {config.SCRAPING_CONFIG['delay']}s")
    print("="*60 + "\n")
    
    # Confirmación
    confirm = input("¿Deseas continuar? (S/n): ").strip().lower()
    if confirm == 'n':
        logger.info("Operación cancelada por el usuario")
        return
    
    print("\n" + "="*60)
    print("🚀 Iniciando scraping de Apollo.io...")
    print("="*60 + "\n")
    
    try:
        # Crear y ejecutar el bot
        bot = ApolloBot(max_pages=max_pages, headless=headless)
        stats = bot.run()
        
        # Mostrar resultados
        print("\n" + "="*60)
        print("📊 RESULTADOS DEL SCRAPING")
        print("="*60)
        
        if stats['success']:
            print(f"✅ Estado: EXITOSO")
        else:
            print(f"❌ Estado: CON ERRORES")
        
        print(f"\n📈 Estadísticas:")
        print(f"  • Registros extraídos: {stats['records_scraped']}")
        print(f"  • Registros guardados: {stats['records_saved']}")
        print(f"  • Duración total: {stats['duration']:.2f} segundos")
        print(f"  • Inicio: {stats['start_time'].strftime('%H:%M:%S')}")
        print(f"  • Fin: {stats['end_time'].strftime('%H:%M:%S')}")
        
        if stats['errors']:
            print(f"\n⚠️  Errores encontrados:")
            for error in stats['errors']:
                print(f"  • {error}")
        
        print("\n" + "="*60)
        
        if stats['records_saved'] > 0:
            print(f"✅ Se guardaron exitosamente {stats['records_saved']} personas en la base de datos")
        else:
            print("⚠️  No se guardó ningún registro en la base de datos")
        
        print("="*60 + "\n")
        
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Scraping interrumpido por el usuario")
    except Exception as e:
        logger.error(f"\n\n❌ Error fatal durante el scraping: {e}", exc_info=True)
    finally:
        # Cerrar conexiones
        db_service.close_all_connections()
        logger.info("✓ Conexiones cerradas correctamente")


if __name__ == "__main__":
    main()
