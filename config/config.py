"""
Módulo de configuración central del proyecto.
Carga las variables de entorno y proporciona acceso a la configuración.
"""
import json
import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


class Config:
    """Clase de configuración principal del proyecto."""
    
    # Configuración de Base de Datos
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 5432)),
        'database': os.getenv('DB_NAME', 'leads_db'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

    #CONFIGURACION CAPTCHA
    KEY_CAPTCHA=os.getenv('KEY_CAPTCHA','')
    
    # Configuración de Scraping
    SCRAPING_CONFIG = {
        'delay': int(os.getenv('SCRAPING_DELAY', 2)),
        'max_retries': int(os.getenv('MAX_RETRIES', 3))
    }
    
    # Apollo.io Credentials
    APOLLO_EMAIL = os.getenv('APOLLO_EMAIL', '')
    APOLLO_PASSWORD = os.getenv('APOLLO_PASSWORD', '')
    
    # Ambiente
    ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')

    # Configuración del navegador y proxy
    BROWSER_PATH = os.getenv('BROWSER_PATH', None)
    BROWSER_HEADLESS = os.getenv('BROWSER_HEADLESS', 'True').lower() in ('true', '1', 't')
    PROXYS = json.loads(os.getenv("PROXYS", "{}"))
    PROXY_REQUERIDO = os.getenv('PROXY_REQUERIDO', 'True').lower() in ('true', '1', 't')
    
    @classmethod
    def get_db_connection_string(cls) -> str:
        """Retorna la cadena de conexión PostgreSQL."""
        return (
            f"postgresql://{cls.DB_CONFIG['user']}:{cls.DB_CONFIG['password']}"
            f"@{cls.DB_CONFIG['host']}:{cls.DB_CONFIG['port']}/{cls.DB_CONFIG['database']}"
        )
    
    @classmethod
    def validate_config(cls) -> bool:
        """Valida que las configuraciones requeridas estén presentes."""
        required = ['host', 'port', 'database', 'user']
        return all(cls.DB_CONFIG.get(key) for key in required)


# Instancia global de configuración
config = Config()
