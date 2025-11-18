"""
Archivo principal para ejecutar los bots.
Ejemplo de cómo coordinar múltiples bots.
"""
import logging
from datetime import datetime

from config import config
from services import db_service
from bots.persona_natural_bot import PersonaNaturalBot

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Función principal para ejecutar los bots."""
    logger.info("=" * 50)
    logger.info("Iniciando proceso de scraping de leads")
    logger.info(f"Fecha: {datetime.now()}")
    logger.info(f"Ambiente: {config.ENVIRONMENT}")
    logger.info("=" * 50)
    
    # Probar conexión a base de datos
    logger.info("Probando conexión a base de datos...")
    if not db_service.test_connection():
        logger.error("No se pudo conectar a la base de datos. Abortando.")
        return
    
    # Lista de bots a ejecutar
    bots = [
        PersonaNaturalBot(),
        # Aquí puedes agregar más bots:
        # EmpresaBot(),
        # PostBot(),
    ]
    
    # Ejecutar cada bot
    all_stats = []
    for bot in bots:
        logger.info(f"\n{'='*50}")
        stats = bot.run()
        all_stats.append(stats)
    
    # Resumen final
    logger.info(f"\n{'='*50}")
    logger.info("RESUMEN DE EJECUCIÓN")
    logger.info("=" * 50)
    
    total_scraped = sum(s['records_scraped'] for s in all_stats)
    total_saved = sum(s['records_saved'] for s in all_stats)
    successful = sum(1 for s in all_stats if s['success'])
    
    logger.info(f"Bots ejecutados: {len(all_stats)}")
    logger.info(f"Bots exitosos: {successful}")
    logger.info(f"Total registros extraídos: {total_scraped}")
    logger.info(f"Total registros guardados: {total_saved}")
    
    for stats in all_stats:
        status = "✓" if stats['success'] else "✗"
        logger.info(
            f"  {status} {stats['bot_name']}: "
            f"{stats['records_scraped']} extraídos, "
            f"{stats['records_saved']} guardados, "
            f"{stats['duration']:.2f}s"
        )
    
    logger.info("=" * 50)
    logger.info("Proceso finalizado")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\nProceso interrumpido por el usuario")
    except Exception as e:
        logger.error(f"Error fatal: {e}", exc_info=True)
    finally:
        db_service.close_all_connections()
