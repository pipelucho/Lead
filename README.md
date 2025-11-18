# Proyecto de Scraping de Leads

Sistema de scraping automatizado para recolectar información de leads y almacenarla en PostgreSQL.

## 📁 Estructura del Proyecto

```
Lead/
├── bots/                      # Bots de scraping
│   ├── __init__.py
│   ├── base_bot.py           # Clase base para todos los bots
│   └── persona_natural_bot.py # Bot ejemplo para personas naturales
├── config/                    # Configuración del proyecto
│   ├── __init__.py
│   └── config.py             # Configuración central y variables de entorno
├── services/                  # Servicios del proyecto
│   ├── __init__.py
│   └── database_service.py   # Servicio de conexión a PostgreSQL
├── models/                    # Modelos de datos (para desarrollo futuro)
├── utils/                     # Utilidades compartidas
├── .env                       # Variables de entorno (NO subir a git)
├── .env.example              # Ejemplo de variables de entorno
├── .gitignore                # Archivos ignorados por git
├── requirements.txt          # Dependencias del proyecto
└── README.md                 # Este archivo
```

## 🚀 Instalación

### 1. Clonar el repositorio
```bash
git clone <tu-repositorio>
cd Lead
```

### 2. Crear entorno virtual
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias
```powershell
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Copiar `.env.example` a `.env` y configurar tus credenciales:

```bash
copy .env.example .env
```

Editar `.env` con tus valores reales:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=leads_db
DB_USER=postgres
DB_PASSWORD=tu_password_real
```

## 📊 Base de Datos

El proyecto usa PostgreSQL con el siguiente esquema:

- **persona_natural**: Información de personas naturales
- **Empresa**: Información de empresas
- **persona_empresa**: Relación entre personas y empresas
- **post**: Posts relacionados con las entidades

Ver `diagrama_relacional_leads.drawio.xml` para el diagrama completo.

## 💻 Uso

### Probar conexión a base de datos
```python
from services import db_service

# Probar conexión
if db_service.test_connection():
    print("Conexión exitosa!")
```

### Crear un nuevo bot

1. Crear archivo en `bots/` (ejemplo: `mi_bot.py`)
2. Heredar de `BaseBot`
3. Implementar métodos `scrape()` y `save_to_db()`

```python
from bots.base_bot import BaseBot
from typing import List, Dict, Any

class MiBot(BaseBot):
    def __init__(self):
        super().__init__("MiBot")
    
    def scrape(self) -> List[Dict[str, Any]]:
        # Tu lógica de scraping aquí
        data = []
        return data
    
    def save_to_db(self, data: List[Dict[str, Any]]) -> int:
        # Tu lógica para guardar en DB aquí
        return len(data)
```

### Ejecutar un bot
```python
from bots.persona_natural_bot import PersonaNaturalBot

bot = PersonaNaturalBot()
stats = bot.run()
print(f"Registros extraídos: {stats['records_scraped']}")
print(f"Registros guardados: {stats['records_saved']}")
```

## 🔧 Configuración

### config/config.py
Configuración central del proyecto. Carga variables de entorno y proporciona acceso a:
- Configuración de base de datos
- API keys (OpenAI, etc.)
- Configuración de scraping (delay, retries)

### services/database_service.py
Servicio para interactuar con PostgreSQL:
- Pool de conexiones
- Context managers para conexiones y cursores
- Métodos para queries, inserts, updates

## 📝 Ejemplos de Uso del Database Service

```python
from services import db_service

# Ejecutar query SELECT
results = db_service.execute_query(
    "SELECT * FROM persona_natural WHERE nombre ILIKE %s",
    ('%Juan%',)
)

# Insertar registro
persona_id = db_service.execute_insert(
    "INSERT INTO persona_natural (nombre, correo) VALUES (%s, %s) RETURNING id",
    ('Juan Pérez', 'juan@example.com')
)

# Update
rows_updated = db_service.execute_update(
    "UPDATE persona_natural SET telefono = %s WHERE id = %s",
    ('123456789', persona_id)
)
```

## 🤖 Crear Nuevos Bots

Para cada fuente de datos que quieras scrapear:

1. Crea un nuevo archivo en `bots/`
2. Hereda de `BaseBot`
3. Implementa la lógica de scraping específica
4. Define cómo guardar los datos en tu tabla correspondiente

La clase base maneja:
- Logging automático
- Manejo de errores
- Reintentos
- Delays entre requests
- Estadísticas de ejecución

## 🔐 Seguridad

- ⚠️ **NUNCA** subas el archivo `.env` a git
- Usa `.env.example` como plantilla
- Mantén tus credenciales seguras
- Usa variables de entorno en producción

## 📦 Dependencias Principales

- **psycopg2-binary**: Conexión a PostgreSQL
- **python-dotenv**: Manejo de variables de entorno
- **requests**: Hacer HTTP requests
- **beautifulsoup4**: Parsear HTML
- **selenium**: Scraping con navegador (si es necesario)
- **openai**: API de OpenAI (para uso futuro)

## 🛠️ Desarrollo Futuro

- [ ] Implementar modelos ORM en `models/`
- [ ] Crear bots para empresas y posts
- [ ] Agregar scheduler para ejecución automática
- [ ] Implementar API REST
- [ ] Dashboard para visualizar datos
- [ ] Tests unitarios

## 📄 Licencia

[Tu licencia aquí]

## 👥 Autor

[Tu nombre]
