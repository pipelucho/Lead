# API de Lead Generation - Guía de Uso

## 🚀 Inicio Rápido

### 1. Instalar dependencias
```powershell
pip install -r requirements.txt
```

### 2. Iniciar el servidor
```powershell
python run_api.py
```

### 3. Acceder a la documentación interactiva
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## 📋 Endpoints Disponibles

### **1. Listar Personas o Empresas**

**GET** `/api/v1/leads/lista`

Retorna una lista con IDs y nombres de personas o empresas.

**Parámetros:**
- `tipo` (required): "persona" o "empresa"
- `limit` (optional): Número máximo de resultados (1-1000)

**Ejemplo Request:**
```bash
# Listar todas las personas
curl "http://localhost:8000/api/v1/leads/lista?tipo=persona"

# Listar primeras 10 empresas
curl "http://localhost:8000/api/v1/leads/lista?tipo=empresa&limit=10"
```

**Ejemplo Response:**
```json
{
  "tipo": "persona",
  "total": 5,
  "datos": [
    {
      "id": 1,
      "nombre": "Juan Pérez"
    },
    {
      "id": 2,
      "nombre": "María García"
    }
  ]
}
```

---

### **2. Mensaje Personalizado sobre Último Post**

**GET** `/api/v1/leads/mensaje-post/{id}`

Genera un mensaje personalizado basado en el último post de una persona o empresa.

**Parámetros:**
- `id` (path, required): ID de la persona o empresa
- `tipo` (query, required): "persona" o "empresa"

**Formato del mensaje:**
```
"Hola, buena tarde [nombre], nos gustó tu post sobre [último post], queremos contactarte."
```

**Ejemplo Request:**
```bash
# Mensaje para persona con ID 1
curl "http://localhost:8000/api/v1/leads/mensaje-post/1?tipo=persona"

# Mensaje para empresa con ID 2
curl "http://localhost:8000/api/v1/leads/mensaje-post/2?tipo=empresa"
```

**Ejemplo Response (con post):**
```json
{
  "mensaje": "Hola, buena tarde Juan Pérez, nos gustó tu post sobre \"Este es un ejemplo de post...\", queremos contactarte.",
  "tipo": "persona",
  "entidad_id": 1,
  "entidad_nombre": "Juan Pérez",
  "post_id": 5,
  "post_caption": "Este es un ejemplo de post creado desde Python",
  "tiene_post": true
}
```

**Ejemplo Response (sin post):**
```json
{
  "mensaje": "Hola, buena tarde Juan Pérez, nos gustaría contactarte para conocer más sobre ti.",
  "tipo": "persona",
  "entidad_id": 1,
  "entidad_nombre": "Juan Pérez",
  "post_id": null,
  "post_caption": null,
  "tiene_post": false
}
```

---

### **3. Obtener Detalles de Persona**

**GET** `/api/v1/leads/persona/{id}`

Retorna toda la información de una persona.

**Ejemplo Request:**
```bash
curl "http://localhost:8000/api/v1/leads/persona/1"
```

**Ejemplo Response:**
```json
{
  "id": 1,
  "nombre": "Juan Pérez",
  "telefono": "555-1234",
  "correo": "juan@example.com",
  "identificacion": "1234567890",
  "fecha_creacion": "2025-11-17T10:30:00",
  "fecha_actualizacion": "2025-11-17T10:30:00"
}
```

---

### **4. Obtener Detalles de Empresa**

**GET** `/api/v1/leads/empresa/{id}`

Retorna toda la información de una empresa.

**Ejemplo Request:**
```bash
curl "http://localhost:8000/api/v1/leads/empresa/1"
```

**Ejemplo Response:**
```json
{
  "id": 1,
  "correo": "contacto@empresa.com",
  "telefono": "555-7777",
  "identificacion": "EMP-001",
  "id_responsable": 1,
  "fecha_creacion": "2025-11-17T10:30:00",
  "fecha_actualizacion": "2025-11-17T10:30:00"
}
```

---

## 🔍 Health Check

**GET** `/health`

Verifica el estado de la API y la conexión a la base de datos.

```bash
curl "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "ok",
  "database": "ok",
  "environment": "development"
}
```

---

## 🧪 Probar con Swagger UI

1. Abre http://localhost:8000/docs
2. Verás todos los endpoints con documentación interactiva
3. Click en "Try it out" para probar cada endpoint
4. Completa los parámetros y ejecuta

---

## 💻 Ejemplos en Python

### Usando `requests`:

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Listar personas
response = requests.get(f"{BASE_URL}/leads/lista?tipo=persona")
print(response.json())

# 2. Obtener mensaje personalizado
response = requests.get(f"{BASE_URL}/leads/mensaje-post/1?tipo=persona")
print(response.json()["mensaje"])

# 3. Obtener detalles de persona
response = requests.get(f"{BASE_URL}/leads/persona/1")
print(response.json())
```

### Usando `httpx` (async):

```python
import httpx
import asyncio

async def test_api():
    async with httpx.AsyncClient() as client:
        # Listar empresas
        response = await client.get(
            "http://localhost:8000/api/v1/leads/lista",
            params={"tipo": "empresa", "limit": 5}
        )
        print(response.json())

asyncio.run(test_api())
```

---

## 📁 Estructura del Código API

```
api/
├── __init__.py
├── main.py              # Aplicación FastAPI principal
├── schemas.py           # Modelos Pydantic (validación)
└── routes/
    ├── __init__.py
    └── leads_routes.py  # Rutas de leads
```

---

## ➕ Agregar Nuevos Endpoints

### 1. Crear nueva ruta en `api/routes/leads_routes.py`:

```python
@router.get("/leads/nuevo-endpoint")
async def nuevo_endpoint():
    """Descripción del endpoint."""
    # Tu lógica aquí
    return {"mensaje": "Hola desde nuevo endpoint"}
```

### 2. O crear nuevo archivo de rutas:

```python
# api/routes/analytics_routes.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/analytics/stats")
async def obtener_estadisticas():
    return {"total_personas": 100}
```

### 3. Registrar en `api/main.py`:

```python
from api.routes import analytics_routes

app.include_router(
    analytics_routes.router,
    prefix="/api/v1",
    tags=["analytics"]
)
```

---

## 🔒 Configuración

La API usa las mismas credenciales del archivo `.env`:
- Conexión a PostgreSQL
- Variables de entorno

---

## 🐛 Troubleshooting

### Error: "Module not found"
```powershell
pip install fastapi uvicorn pydantic
```

### Error: "Port already in use"
Cambiar el puerto en `run_api.py`:
```python
port = 8001  # Cambiar a otro puerto
```

### Error: "Database connection failed"
Verificar que PostgreSQL esté corriendo y las credenciales en `.env` sean correctas.

---

## 📊 Códigos de Estado HTTP

- **200**: Success
- **404**: Not Found (ID no existe)
- **422**: Validation Error (parámetros inválidos)
- **500**: Internal Server Error

---

## 🎯 Próximos Endpoints Sugeridos

1. **POST** `/api/v1/leads/persona` - Crear nueva persona
2. **PUT** `/api/v1/leads/persona/{id}` - Actualizar persona
3. **DELETE** `/api/v1/leads/persona/{id}` - Eliminar persona
4. **GET** `/api/v1/leads/stats` - Estadísticas generales
5. **GET** `/api/v1/leads/buscar` - Búsqueda avanzada
6. **POST** `/api/v1/leads/importar` - Importar datos masivos

---

## 📝 Notas

- La API usa **FastAPI** por su velocidad y documentación automática
- Todos los endpoints retornan JSON
- La documentación se genera automáticamente desde los docstrings
- CORS está habilitado para permitir requests desde cualquier origen (cambiar en producción)
