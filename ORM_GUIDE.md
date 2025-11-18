# Guía de Uso de los Modelos ORM

## 📚 Introducción

Los modelos ORM (Object-Relational Mapping) permiten interactuar con la base de datos usando objetos Python en lugar de SQL directo. Este proyecto usa **SQLAlchemy** como ORM.

## 🏗️ Estructura de Modelos

### Modelos Disponibles:

1. **PersonaNatural** - Personas individuales (leads)
2. **Empresa** - Empresas/Organizaciones
3. **PersonaEmpresa** - Relación muchos-a-muchos entre personas y empresas
4. **Post** - Publicaciones relacionadas con personas

## 🚀 Instalación

```powershell
pip install sqlalchemy
```

## 💡 Uso Básico

### 1. Importar modelos

```python
from models import PersonaNatural, Empresa, Post, get_session
from services import db_service
```

### 2. Crear un registro

```python
# Método 1: Usando el servicio
persona = PersonaNatural(
    nombre="Juan Pérez",
    telefono="555-1234",
    correo="juan@example.com",
    identificacion="1234567890"
)
persona = db_service.add_and_commit(persona)
print(f"ID: {persona.id}")

# Método 2: Usando sesión manual
with db_service.get_orm_session() as session:
    persona = PersonaNatural(nombre="María", correo="maria@example.com")
    session.add(persona)
    # El commit es automático al salir del with
```

### 3. Buscar registros

```python
# Por ID
persona = db_service.get_by_id(PersonaNatural, 1)

# Por filtros
persona = db_service.find_one_by(PersonaNatural, correo="juan@example.com")

# Múltiples resultados
personas = db_service.find_by(PersonaNatural, telefono="555-1234")

# Todos los registros
personas = db_service.get_all(PersonaNatural, limit=10)
```

### 4. Actualizar un registro

```python
with db_service.get_orm_session() as session:
    persona = session.get(PersonaNatural, 1)
    persona.telefono = "555-9999"
    # El commit es automático
```

### 5. Upsert (Insert o Update)

```python
data = {
    'nombre': 'Juan Pérez',
    'correo': 'juan@example.com',
    'identificacion': '123456'  # Clave única
}

# Si existe, actualiza. Si no, inserta
persona = db_service.upsert_persona_natural(data)
```

### 6. Eliminar un registro

```python
persona = db_service.get_by_id(PersonaNatural, 1)
db_service.delete_and_commit(persona)
```

## 🔗 Trabajar con Relaciones

### Persona y Empresas

```python
with db_service.get_orm_session() as session:
    persona = session.get(PersonaNatural, 1)
    
    # Ver empresas donde es responsable
    for empresa in persona.empresas_responsable:
        print(f"Responsable de: {empresa.correo}")
    
    # Ver empresas relacionadas (muchos a muchos)
    for empresa in persona.empresas:
        print(f"Trabaja en: {empresa.correo}")
```

### Empresa y Responsable

```python
with db_service.get_orm_session() as session:
    empresa = session.get(Empresa, 1)
    
    # Acceder al responsable
    if empresa.responsable:
        print(f"Responsable: {empresa.responsable.nombre}")
```

### Persona y Posts

```python
with db_service.get_orm_session() as session:
    persona = session.get(PersonaNatural, 1)
    
    # Ver posts creados
    for post in persona.posts:
        print(f"Post: {post.caption}")
```

## 🎯 Uso en Bots

### Los bots ahora usan ORM automáticamente:

```python
from bots.apollo_bot import ApolloBot

bot = ApolloBot(max_pages=1, headless=False)

# El método scrape() retorna diccionarios
personas = bot.scrape()

# El método save_to_db() usa ORM internamente
saved = bot.save_to_db(personas)
```

### Estructura de datos que retornan los bots:

```python
{
    'nombre': 'John Doe',
    'correo': 'john@example.com',
    'telefono': '+1234567890',
    'identificacion': 'john@example.com'
}
```

## 📊 Métodos Útiles del DatabaseService

### Métodos ORM:

| Método | Descripción |
|--------|-------------|
| `get_orm_session()` | Context manager para sesión ORM |
| `add_and_commit(obj)` | Agrega un objeto y hace commit |
| `add_all_and_commit(list)` | Agrega múltiples objetos |
| `merge_and_commit(obj)` | Insert o update según exista |
| `delete_and_commit(obj)` | Elimina un objeto |
| `get_by_id(Model, id)` | Busca por ID |
| `get_all(Model, limit)` | Obtiene todos los registros |
| `find_by(Model, **filters)` | Busca con filtros |
| `find_one_by(Model, **filters)` | Busca uno con filtros |
| `upsert_persona_natural(data)` | Insert o update persona |

### Métodos SQL Directo (aún disponibles):

| Método | Descripción |
|--------|-------------|
| `execute_query(sql, params)` | SELECT queries |
| `execute_insert(sql, params)` | INSERT con RETURNING |
| `execute_update(sql, params)` | UPDATE/DELETE |
| `execute_many(sql, list)` | Múltiples inserts |

## 🔍 Búsquedas Avanzadas

```python
from models import PersonaNatural
from sqlalchemy import or_, and_

with db_service.get_orm_session() as session:
    # Buscar con LIKE
    personas = session.query(PersonaNatural).filter(
        PersonaNatural.correo.like('%@example.com%')
    ).all()
    
    # Buscar con OR
    personas = session.query(PersonaNatural).filter(
        or_(
            PersonaNatural.nombre == 'Juan',
            PersonaNatural.nombre == 'María'
        )
    ).all()
    
    # Buscar con AND
    personas = session.query(PersonaNatural).filter(
        and_(
            PersonaNatural.correo.like('%@example.com%'),
            PersonaNatural.telefono != None
        )
    ).all()
    
    # Ordenar
    personas = session.query(PersonaNatural)\
        .order_by(PersonaNatural.nombre)\
        .limit(10)\
        .all()
```

## 📝 Convertir a Diccionario

```python
persona = db_service.get_by_id(PersonaNatural, 1)
persona_dict = persona.to_dict()

# Resultado:
{
    'id': 1,
    'nombre': 'Juan Pérez',
    'correo': 'juan@example.com',
    'telefono': '555-1234',
    'identificacion': '1234567890',
    'fecha_creacion': '2025-11-17T10:30:00',
    'fecha_actualizacion': '2025-11-17T10:30:00'
}
```

## 🔄 Transacciones

```python
# Transacción automática con context manager
with db_service.get_orm_session() as session:
    persona1 = PersonaNatural(nombre="Juan", correo="juan@example.com")
    persona2 = PersonaNatural(nombre="María", correo="maria@example.com")
    
    session.add(persona1)
    session.add(persona2)
    
    # Commit automático al salir del with
    # Si hay error, rollback automático

# Transacción manual
session = get_session()
try:
    persona = PersonaNatural(nombre="Juan", correo="juan@example.com")
    session.add(persona)
    session.commit()
except Exception as e:
    session.rollback()
    raise
finally:
    session.close()
```

## ⚡ Mejores Prácticas

### 1. Usa context managers

```python
# ✅ CORRECTO
with db_service.get_orm_session() as session:
    persona = session.get(PersonaNatural, 1)
    persona.nombre = "Nuevo nombre"

# ❌ INCORRECTO (sin cerrar sesión)
session = get_session()
persona = session.get(PersonaNatural, 1)
```

### 2. Usa upsert para evitar duplicados

```python
# ✅ CORRECTO
persona = db_service.upsert_persona_natural(data)

# ❌ INCORRECTO (puede fallar si ya existe)
persona = PersonaNatural(**data)
db_service.add_and_commit(persona)
```

### 3. Usa métodos del servicio

```python
# ✅ CORRECTO
persona = db_service.find_one_by(PersonaNatural, correo="juan@example.com")

# ❌ INCORRECTO (más verboso)
with db_service.get_orm_session() as session:
    persona = session.query(PersonaNatural).filter_by(correo="juan@example.com").first()
```

## 🎓 Ejemplos Completos

Ver `examples_orm.py` para ejemplos detallados de:
- Crear registros
- Buscar y filtrar
- Actualizar datos
- Trabajar con relaciones
- Transacciones
- Búsquedas avanzadas

Ejecutar ejemplos:
```powershell
python examples_orm.py
```

## 🔧 Troubleshooting

### Error: "Table doesn't exist"
```powershell
# Crear las tablas
psql -U postgres -d leads_db -f schema.sql
```

### Error: "Import sqlalchemy could not be resolved"
```powershell
pip install sqlalchemy
```

### Ver las queries SQL generadas
```python
# En models/database.py, cambiar:
engine = create_engine(
    config.get_db_connection_string(),
    echo=True  # Muestra las queries SQL
)
```

## 📚 Recursos

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [SQLAlchemy ORM Tutorial](https://docs.sqlalchemy.org/en/20/orm/tutorial.html)
- [Query API](https://docs.sqlalchemy.org/en/20/orm/queryguide.html)
