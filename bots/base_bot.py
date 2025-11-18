"""
Clase base para todos los bots de scraping.
Proporciona funcionalidad común para los bots.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import logging
import time
from datetime import datetime

from services import db_service
from config import config
from models import PersonaNatural, Empresa, Post

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseBot(ABC):
    """Clase base abstracta para todos los bots de scraping."""
    
    def __init__(self, bot_name: str):
        """
        Inicializa el bot.
        
        Args:
            bot_name: Nombre identificador del bot
        """
        self.bot_name = bot_name
        self.delay = config.SCRAPING_CONFIG['delay']
        self.max_retries = config.SCRAPING_CONFIG['max_retries']
        self.logger = logging.getLogger(f"{__name__}.{bot_name}")
    
    @abstractmethod
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Método abstracto para realizar el scraping.
        Debe ser implementado por cada bot específico.
        
        Returns:
            Lista de diccionarios con los datos extraídos.
            Cada diccionario debe contener las claves correspondientes
            a las tablas de la base de datos:
            - Para persona_natural: nombre, telefono, correo, identificacion
            - Para empresa: correo, telefono, identificacion, id_responsable
            - Para post: caption, id_creador
        """
        pass
    
    def save_to_db(self, data: List[Dict[str, Any]]) -> int:
        """
        Método común para guardar datos en la base de datos.
        Determina automáticamente qué tabla usar basado en las claves del diccionario.
        
        Args:
            data: Lista de diccionarios con los datos a guardar
        
        Returns:
            Número de registros guardados
        """
        if not data:
            return 0
        
        saved_count = 0
        
        for record in data:
            try:
                # Determinar el tipo de registro y guardarlo
                if self._is_persona_natural(record):
                    if self._save_persona_natural(record):
                        saved_count += 1
                elif self._is_empresa(record):
                    if self._save_empresa(record):
                        saved_count += 1
                elif self._is_post(record):
                    if self._save_post(record):
                        saved_count += 1
                else:
                    self.logger.warning(f"Tipo de registro desconocido: {record.keys()}")
                    
            except Exception as e:
                self.logger.error(f"Error guardando registro: {e}")
        
        return saved_count
    
    def _is_persona_natural(self, record: Dict[str, Any]) -> bool:
        """Verifica si el registro es una persona natural."""
        required_keys = {'nombre'}
        optional_keys = {'telefono', 'correo', 'identificacion'}
        record_keys = set(record.keys())
        
        # Debe tener 'nombre' y al menos una de las claves opcionales
        return 'nombre' in record_keys and any(k in record_keys for k in optional_keys)
    
    def _is_empresa(self, record: Dict[str, Any]) -> bool:
        """Verifica si el registro es una empresa."""
        empresa_keys = {'empresa_nombre', 'empresa_correo', 'empresa_telefono', 'empresa_identificacion'}
        return any(k in record for k in empresa_keys)
    
    def _is_post(self, record: Dict[str, Any]) -> bool:
        """Verifica si el registro es un post."""
        return 'caption' in record or 'post_caption' in record
    
    def _save_persona_natural(self, record: Dict[str, Any]) -> bool:
        """
        Guarda una persona natural en la base de datos usando ORM.
        
        Args:
            record: Diccionario con los datos de la persona
        
        Returns:
            True si se guardó exitosamente, False en caso contrario
        """
        try:
            persona = db_service.upsert_persona_natural(record)
            if persona and persona.id:
                self.logger.debug(f"Persona guardada: {persona.nombre} (ID: {persona.id})")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error guardando persona {record.get('nombre')}: {e}")
            return False
    
    def _save_empresa(self, record: Dict[str, Any]) -> bool:
        """
        Guarda una empresa en la base de datos usando ORM.
        
        Args:
            record: Diccionario con los datos de la empresa
        
        Returns:
            True si se guardó exitosamente, False en caso contrario
        """
        try:
            identificacion = record.get('empresa_identificacion')
            
            # Buscar si existe
            empresa = None
            if identificacion:
                empresa = db_service.find_one_by(Empresa, identificacion=identificacion)
            
            if empresa:
                # Actualizar
                empresa.correo = record.get('empresa_correo', empresa.correo)
                empresa.telefono = record.get('empresa_telefono', empresa.telefono)
                empresa.id_responsable = record.get('id_responsable', empresa.id_responsable)
                empresa.fecha_actualizacion = datetime.now()
                empresa = db_service.merge_and_commit(empresa)
            else:
                # Insertar nuevo
                empresa = Empresa(
                    correo=record.get('empresa_correo'),
                    telefono=record.get('empresa_telefono'),
                    identificacion=identificacion,
                    id_responsable=record.get('id_responsable')
                )
                empresa = db_service.add_and_commit(empresa)
            
            return empresa is not None and empresa.id is not None
            
        except Exception as e:
            self.logger.error(f"Error guardando empresa: {e}")
            return False
    
    def _save_post(self, record: Dict[str, Any]) -> bool:
        """
        Guarda un post en la base de datos usando ORM.
        
        Args:
            record: Diccionario con los datos del post
        
        Returns:
            True si se guardó exitosamente, False en caso contrario
        """
        try:
            post = Post(
                caption=record.get('caption') or record.get('post_caption'),
                id_creador=record.get('id_creador')
            )
            post = db_service.add_and_commit(post)
            return post is not None and post.id is not None
            
        except Exception as e:
            self.logger.error(f"Error guardando post: {e}")
            return False
    
    def run(self) -> Dict[str, Any]:
        """
        Ejecuta el proceso completo del bot: scraping y guardado.
        
        Returns:
            Diccionario con estadísticas de la ejecución
        """
        start_time = datetime.now()
        self.logger.info(f"Iniciando bot {self.bot_name}")
        
        stats = {
            'bot_name': self.bot_name,
            'start_time': start_time,
            'success': False,
            'records_scraped': 0,
            'records_saved': 0,
            'errors': []
        }
        
        try:
            # Realizar scraping
            self.logger.info(f"Realizando scraping...")
            data = self.scrape()
            stats['records_scraped'] = len(data)
            self.logger.info(f"Se extrajeron {len(data)} registros")
            
            # Guardar en base de datos
            if data:
                self.logger.info(f"Guardando datos en base de datos...")
                saved = self.save_to_db(data)
                stats['records_saved'] = saved
                self.logger.info(f"Se guardaron {saved} registros")
            
            stats['success'] = True
            
        except Exception as e:
            self.logger.error(f"Error en la ejecución del bot: {e}")
            stats['errors'].append(str(e))
        
        finally:
            end_time = datetime.now()
            stats['end_time'] = end_time
            stats['duration'] = (end_time - start_time).total_seconds()
            self.logger.info(f"Bot {self.bot_name} finalizado. Duración: {stats['duration']}s")
        
        return stats
    
    def wait(self):
        """Espera el tiempo configurado entre requests."""
        time.sleep(self.delay)
    
    def retry_operation(self, operation, *args, **kwargs):
        """
        Reintenta una operación en caso de fallo.
        
        Args:
            operation: Función a ejecutar
            *args: Argumentos posicionales para la función
            **kwargs: Argumentos nombrados para la función
        
        Returns:
            Resultado de la operación
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                return operation(*args, **kwargs)
            except Exception as e:
                last_exception = e
                self.logger.warning(f"Intento {attempt + 1}/{self.max_retries} falló: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay * (attempt + 1))
        
        raise last_exception
