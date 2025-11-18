"""
Servicio de conexión a la base de datos PostgreSQL.
Proporciona funcionalidades para conectar y ejecutar operaciones en la base de datos.
Soporta tanto operaciones SQL directas como ORM con SQLAlchemy.
"""
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from typing import Optional, List, Dict, Any
import logging
from contextlib import contextmanager
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from config import config
from models import get_session

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseService:
    """Servicio para manejar conexiones a PostgreSQL con pool de conexiones."""
    
    _instance = None
    _connection_pool = None
    
    def __new__(cls):
        """Implementación del patrón Singleton."""
        if cls._instance is None:
            cls._instance = super(DatabaseService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Inicializa el servicio de base de datos."""
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self._initialize_pool()
    
    def _initialize_pool(self):
        """Inicializa el pool de conexiones."""
        try:
            if not config.validate_config():
                raise ValueError("Configuración de base de datos incompleta")
            
            self._connection_pool = psycopg2.pool.SimpleConnectionPool(
                1,  # Mínimo de conexiones
                10,  # Máximo de conexiones
                **config.DB_CONFIG
            )
            logger.info("Pool de conexiones inicializado correctamente")
        except Exception as e:
            logger.error(f"Error al inicializar el pool de conexiones: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """
        Context manager para obtener una conexión del pool.
        
        Uso:
            with db_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM persona_natural")
        """
        connection = None
        try:
            connection = self._connection_pool.getconn()
            yield connection
        except Exception as e:
            if connection:
                connection.rollback()
            logger.error(f"Error en la conexión: {e}")
            raise
        finally:
            if connection:
                self._connection_pool.putconn(connection)
    
    @contextmanager
    def get_cursor(self, cursor_factory=RealDictCursor):
        """
        Context manager para obtener un cursor.
        
        Args:
            cursor_factory: Tipo de cursor (por defecto RealDictCursor para retornar diccionarios)
        
        Uso:
            with db_service.get_cursor() as cursor:
                cursor.execute("SELECT * FROM persona_natural")
                results = cursor.fetchall()
        """
        with self.get_connection() as connection:
            cursor = connection.cursor(cursor_factory=cursor_factory)
            try:
                yield cursor
                connection.commit()
            except Exception as e:
                connection.rollback()
                logger.error(f"Error en el cursor: {e}")
                raise
            finally:
                cursor.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """
        Ejecuta una consulta SELECT y retorna los resultados.
        
        Args:
            query: Consulta SQL
            params: Parámetros de la consulta
        
        Returns:
            Lista de diccionarios con los resultados
        """
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()
    
    def execute_many(self, query: str, params_list: List[tuple]) -> int:
        """
        Ejecuta múltiples inserts/updates de forma eficiente.
        
        Args:
            query: Consulta SQL con placeholders
            params_list: Lista de tuplas con los parámetros
        
        Returns:
            Número de filas afectadas
        """
        with self.get_cursor(cursor_factory=None) as cursor:
            cursor.executemany(query, params_list)
            return cursor.rowcount
    
    def execute_insert(self, query: str, params: Optional[tuple] = None) -> Optional[int]:
        """
        Ejecuta un INSERT y retorna el ID generado.
        
        Args:
            query: Consulta INSERT con RETURNING id
            params: Parámetros de la consulta
        
        Returns:
            ID del registro insertado
        """
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            result = cursor.fetchone()
            return result['id'] if result else None
    
    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """
        Ejecuta un UPDATE o DELETE y retorna el número de filas afectadas.
        
        Args:
            query: Consulta UPDATE o DELETE
            params: Parámetros de la consulta
        
        Returns:
            Número de filas afectadas
        """
        with self.get_cursor(cursor_factory=None) as cursor:
            cursor.execute(query, params)
            return cursor.rowcount
    
    def test_connection(self) -> bool:
        """
        Prueba la conexión a la base de datos.
        
        Returns:
            True si la conexión es exitosa, False en caso contrario
        """
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT 1")
                logger.info("Conexión a base de datos exitosa")
                return True
        except Exception as e:
            logger.error(f"Error al probar la conexión: {e}")
            return False
    
    def close_all_connections(self):
        """Cierra todas las conexiones del pool."""
        if self._connection_pool:
            self._connection_pool.closeall()
            logger.info("Todas las conexiones cerradas")
    
    # ==================== Métodos ORM con SQLAlchemy ====================
    
    @contextmanager
    def get_orm_session(self) -> Session:
        """
        Context manager para obtener una sesión de SQLAlchemy.
        
        Uso:
            with db_service.get_orm_session() as session:
                persona = session.query(PersonaNatural).filter_by(id=1).first()
                print(persona.nombre)
        
        Yields:
            Session: Sesión de SQLAlchemy
        """
        session = get_session()
        try:
            yield session
            session.commit()
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error en la sesión ORM: {e}")
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"Error inesperado en la sesión ORM: {e}")
            raise
        finally:
            session.close()
    
    def add_and_commit(self, obj: Any) -> Any:
        """
        Agrega un objeto a la base de datos y hace commit.
        
        Args:
            obj: Objeto modelo de SQLAlchemy (PersonaNatural, Empresa, etc.)
        
        Returns:
            El objeto agregado con su ID actualizado
        
        Ejemplo:
            persona = PersonaNatural(nombre="Juan", correo="juan@example.com")
            persona = db_service.add_and_commit(persona)
            print(f"ID: {persona.id}")
        """
        with self.get_orm_session() as session:
            session.add(obj)
            session.flush()  # Para obtener el ID generado
            session.refresh(obj)
            return obj
    
    def add_all_and_commit(self, objects: List[Any]) -> List[Any]:
        """
        Agrega múltiples objetos a la base de datos y hace commit.
        
        Args:
            objects: Lista de objetos modelo de SQLAlchemy
        
        Returns:
            Lista de objetos agregados con sus IDs actualizados
        
        Ejemplo:
            personas = [
                PersonaNatural(nombre="Juan", correo="juan@example.com"),
                PersonaNatural(nombre="María", correo="maria@example.com")
            ]
            personas = db_service.add_all_and_commit(personas)
        """
        with self.get_orm_session() as session:
            session.add_all(objects)
            session.flush()
            for obj in objects:
                session.refresh(obj)
            return objects
    
    def merge_and_commit(self, obj: Any) -> Any:
        """
        Hace merge de un objeto (INSERT o UPDATE según exista).
        
        Args:
            obj: Objeto modelo de SQLAlchemy
        
        Returns:
            El objeto mergeado
        
        Ejemplo:
            persona = PersonaNatural(id=1, nombre="Juan Actualizado")
            persona = db_service.merge_and_commit(persona)
        """
        with self.get_orm_session() as session:
            merged_obj = session.merge(obj)
            session.flush()
            session.refresh(merged_obj)
            return merged_obj
    
    def delete_and_commit(self, obj: Any) -> bool:
        """
        Elimina un objeto de la base de datos.
        
        Args:
            obj: Objeto modelo de SQLAlchemy
        
        Returns:
            True si se eliminó exitosamente
        
        Ejemplo:
            persona = session.query(PersonaNatural).get(1)
            db_service.delete_and_commit(persona)
        """
        with self.get_orm_session() as session:
            session.delete(obj)
            return True
    
    def get_by_id(self, model_class: type, id: int) -> Optional[Any]:
        """
        Obtiene un objeto por su ID.
        
        Args:
            model_class: Clase del modelo (PersonaNatural, Empresa, etc.)
            id: ID del objeto
        
        Returns:
            Objeto encontrado o None
        
        Ejemplo:
            persona = db_service.get_by_id(PersonaNatural, 1)
        """
        with self.get_orm_session() as session:
            return session.get(model_class, id)
    
    def get_all(self, model_class: type, limit: Optional[int] = None) -> List[Any]:
        """
        Obtiene todos los registros de una tabla.
        
        Args:
            model_class: Clase del modelo
            limit: Límite opcional de registros
        
        Returns:
            Lista de objetos
        
        Ejemplo:
            personas = db_service.get_all(PersonaNatural, limit=10)
        """
        with self.get_orm_session() as session:
            query = session.query(model_class)
            if limit:
                query = query.limit(limit)
            return query.all()
    
    def find_by(self, model_class: type, **filters) -> List[Any]:
        """
        Busca registros por filtros.
        
        Args:
            model_class: Clase del modelo
            **filters: Filtros como kwargs (campo=valor)
        
        Returns:
            Lista de objetos que coinciden
        
        Ejemplo:
            personas = db_service.find_by(PersonaNatural, correo="juan@example.com")
        """
        with self.get_orm_session() as session:
            return session.query(model_class).filter_by(**filters).all()
    
    def find_one_by(self, model_class: type, **filters) -> Optional[Any]:
        """
        Busca un único registro por filtros.
        
        Args:
            model_class: Clase del modelo
            **filters: Filtros como kwargs
        
        Returns:
            Objeto encontrado o None
        
        Ejemplo:
            persona = db_service.find_one_by(PersonaNatural, identificacion="123456")
        """
        with self.get_orm_session() as session:
            return session.query(model_class).filter_by(**filters).first()
    
    def upsert_persona_natural(self, data: Dict[str, Any]) -> Any:
        """
        Inserta o actualiza una persona natural basado en identificación.
        
        Args:
            data: Diccionario con los datos de la persona
        
        Returns:
            Objeto PersonaNatural insertado/actualizado
        """
        from models import PersonaNatural
        from datetime import datetime
        
        identificacion = data.get('identificacion')
        
        with self.get_orm_session() as session:
            # Buscar si existe
            persona = None
            if identificacion:
                persona = session.query(PersonaNatural).filter_by(identificacion=identificacion).first()
            
            if persona:
                # Actualizar
                persona.nombre = data.get('nombre', persona.nombre)
                persona.telefono = data.get('telefono', persona.telefono)
                persona.correo = data.get('correo', persona.correo)
                persona.fecha_actualizacion = datetime.now()
                logger.info(f"Actualizando persona: {persona.nombre}")
            else:
                # Insertar nuevo
                persona = PersonaNatural(
                    nombre=data.get('nombre'),
                    telefono=data.get('telefono'),
                    correo=data.get('correo'),
                    identificacion=identificacion
                )
                session.add(persona)
                logger.info(f"Insertando nueva persona: {persona.nombre}")
            
            session.flush()
            session.refresh(persona)
            return persona


# Instancia global del servicio
db_service = DatabaseService()
