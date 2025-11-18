# 🚀 Lead Scraping System

Sistema completo de **web scraping** para capturar información de leads (personas y empresas) desde diferentes fuentes y almacenarlos en PostgreSQL con una API REST para consumir los datos.

---

## 📊 **¿Qué es este proyecto?**

Lead Scraping System es una plataforma modular que te permite:

- 🤖 **Scraping Automatizado** desde múltiples fuentes (Apollo.io, LinkedIn, etc.)
- 💾 **Almacenamiento Estructurado** en PostgreSQL
- 🔌 **API REST** para consumir los datos
- 🎯 **Sistema Extensible** para agregar nuevos bots fácilmente

---

## ⚡ **Instalación Rápida**

```bash
# 1. Clonar el repositorio
git clone https://github.com/pipelucho/Lead.git
cd Lead

# 2. Crear entorno virtual
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # Mac/Linux

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar .env
cp .env.example .env
# Edita .env con tus credenciales

# 5. Crear base de datos
psql -U postgres -d Lead -f schema.sql

# 6. Verificar instalación
python verify_db.py
```

**📖 Instalación detallada:** Ver [`INSTALLATION.md`](INSTALLATION.md)

---

## 🏗️ **Arquitectura**

```
┌─────────────────┐
│   BOTS          │ → Scraping (Apollo.io, LinkedIn, etc.)
└────────┬────────┘
         │ Diccionarios
         ↓
┌─────────────────┐
│   BaseBot       │ → Lógica común + save_to_db()
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│   ORM Models    │ → SQLAlchemy (PersonaNatural, Empresa)
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  PostgreSQL     │ → Base de datos relacional
└─────────────────┘
         ↑
         │
┌─────────────────┐
│   FastAPI       │ → API REST
└─────────────────┘
```

---

## 🗄️ **Base de Datos**

### **Tablas:**

1. **`persona_natural`** - Individuos/leads
2. **`empresa`** - Compañías
3. **`persona_empresa`** - Relación muchos-a-muchos
4. **`post`** - Publicaciones

**Ver estructura completa:** [`schema.sql`](schema.sql)

---

## 🎯 **API REST**

### **Iniciar API:**
```bash
python run_api.py
```

### **Endpoints:**

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/leads/lista` | Lista de personas o empresas |
| GET | `/api/v1/leads/mensaje-post/{id}` | Mensaje personalizado con último post |
| GET | `/api/v1/leads/persona/{id}` | Detalle completo de persona |
| GET | `/api/v1/leads/empresa/{id}` | Detalle completo de empresa |

**Documentación interactiva:** http://localhost:8000/docs

---

## 🤖 **Bots Disponibles**

### **1. ApolloBot** (Implementado)

Scraping de [Apollo.io](https://app.apollo.io) con filtros configurables.

```bash
python run_apollo_bot.py
```

**Características:**
- Login automático
- Filtros: US, C-Suite, Emails verificados
- Extrae: Nombre, Email, Teléfono
- Navegación multi-página

**Documentación:** [`APOLLO_SETUP.md`](APOLLO_SETUP.md)

### **2. Crear Nuevos Bots**

```python
from bots.base_bot import BaseBot

class MiBot(BaseBot):
    def __init__(self):
        super().__init__(name="MiBot")
    
    def scrape(self):
        # Tu lógica de scraping
        return [
            {
                'nombre': 'Juan Pérez',
                'correo': 'juan@example.com',
                'telefono': '+1234567890',
                'identificacion': 'juan@example.com'
            }
        ]

# Ejecutar
bot = MiBot()
personas = bot.run()
```

---

## 📚 **Documentación**

- 📖 **[INSTALLATION.md](INSTALLATION.md)** - Guía de instalación completa
- 🔧 **[ORM_GUIDE.md](ORM_GUIDE.md)** - Uso de SQLAlchemy
- 🤖 **[APOLLO_SETUP.md](APOLLO_SETUP.md)** - Configuración del bot Apollo
- 💡 **[examples_orm.py](examples_orm.py)** - Ejemplos de código

---

## 🛠️ **Tecnologías Utilizadas**

| Tecnología | Uso |
|------------|-----|
| **Python 3.8+** | Lenguaje principal |
| **PostgreSQL** | Base de datos relacional |
| **SQLAlchemy** | ORM para Python |
| **FastAPI** | API REST moderna |
| **Playwright** | Automatización de navegador |
| **psycopg2** | Driver PostgreSQL |
| **Pydantic** | Validación de datos |

---

## 📁 **Estructura del Proyecto**

```
Lead/
├── 🌐 api/                     # API REST
│   ├── main.py                # Aplicación FastAPI
│   ├── schemas.py             # Modelos Pydantic
│   └── routes/
│       └── leads_routes.py    # Rutas de leads
│
├── 🤖 bots/                    # Bots de scraping
│   ├── base_bot.py            # Clase base
│   ├── apollo_bot.py          # Bot Apollo.io
│   └── persona_natural_bot.py # Bot ejemplo
│
├── 📊 models/                  # ORM SQLAlchemy
│   ├── database.py            # Configuración
│   └── models.py              # Modelos
│
├── 🔧 services/               # Servicios
│   └── database_service.py    # Conexión PostgreSQL
│
├── ⚙️ config/                 # Configuración
│   └── config.py              # Carga .env
│
├── 🔐 .env                    # Variables de entorno
├── 📋 requirements.txt        # Dependencias
├── 🗄️ schema.sql             # Estructura DB
└── 📖 README.md               # Este archivo
```

---

## 🚦 **Ejemplos de Uso**

### **1. API - Listar Personas**

```python
import requests

response = requests.get(
    "http://localhost:8000/api/v1/leads/lista",
    params={"tipo": "persona", "limit": 10}
)

for persona in response.json()["datos"]:
    print(f"{persona['id']}: {persona['nombre']}")
```

### **2. API - Mensaje Personalizado**

```python
response = requests.get(
    "http://localhost:8000/api/v1/leads/mensaje-post/1",
    params={"tipo": "persona"}
)

print(response.json()["mensaje"])
# Output: "Hola, buena tarde Juan Pérez, nos gustó tu post sobre..."
```

### **3. ORM - Crear Persona**

```python
from models import PersonaNatural
from services import db_service

persona = PersonaNatural(
    nombre="María García",
    correo="maria@example.com",
    identificacion="maria@example.com"
)

persona = db_service.add_and_commit(persona)
print(f"Persona creada con ID: {persona.id}")
```

---

## 🐛 **Solución de Problemas**

Ver [`INSTALLATION.md`](INSTALLATION.md) sección "Solución de Problemas"

---

## 🤝 **Contribuir**

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

---

## 📄 **Licencia**

Este proyecto está bajo la Licencia MIT.

---

## 📞 **Contacto**

**GitHub:** [pipelucho](https://github.com/pipelucho)

**Repositorio:** https://github.com/pipelucho/Lead

---

## ✨ **Próximas Características**

- [ ] Bot de LinkedIn
- [ ] Bot de Twitter/X
- [ ] Dashboard web con estadísticas
- [ ] Scheduler para ejecución automática
- [ ] Integración con OpenAI
- [ ] Sistema de notificaciones
- [ ] Exportación a CSV/Excel
- [ ] Validación de emails

---

**⭐ Si te gusta este proyecto, dale una estrella en GitHub!**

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
