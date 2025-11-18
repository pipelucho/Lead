# Guía de Instalación y Uso de ApolloBot

## 📦 Instalación de Dependencias

### 1. Instalar paquetes Python
```powershell
pip install -r requirements.txt
```

### 2. Instalar navegadores de Playwright
Playwright requiere descargar los navegadores que utilizará:

```powershell
playwright install chromium
```

O instalar todos los navegadores:
```powershell
playwright install
```

## ⚙️ Configuración

### 1. Configurar variables de entorno
Edita el archivo `.env` y agrega tus credenciales de Apollo.io:

```env
# Apollo.io Credentials
APOLLO_EMAIL=tatiana@lizitrentals.com
APOLLO_PASSWORD=1017523Yt.
```

### 2. Verificar configuración de base de datos
Asegúrate de que las tablas estén creadas en PostgreSQL:

```powershell
psql -U postgres -d leads_db -f schema.sql
```

## 🚀 Uso del ApolloBot

### Opción 1: Ejecutar con script interactivo (Recomendado)
```powershell
python run_apollo_bot.py
```

El script te preguntará:
- Cuántas páginas quieres scrapear
- Si quieres ejecutar en modo headless (sin ventana)

### Opción 2: Ejecutar directamente desde el código
```python
from bots.apollo_bot import ApolloBot

# Crear bot
bot = ApolloBot(
    max_pages=2,      # Número de páginas a scrapear
    headless=False    # False = ver el navegador, True = invisible
)

# Ejecutar
stats = bot.run()
print(f"Extraídos: {stats['records_scraped']}")
print(f"Guardados: {stats['records_saved']}")
```

### Opción 3: Solo scraping sin guardar en DB
```python
from bots.apollo_bot import ApolloBot

bot = ApolloBot(max_pages=1, headless=False)
personas = bot.scrape()

# Procesar las personas como quieras
for persona in personas:
    print(f"Nombre: {persona['nombre']}")
    print(f"Email: {persona['correo']}")
    print(f"Teléfono: {persona['telefono']}")
    print("-" * 40)
```

## 🎯 Características del ApolloBot

### ✅ Lo que hace el bot:
1. **Autenticación automática** en Apollo.io
2. **Aplica filtros preconfigurados**:
   - Ubicación: United States
   - Seniority: owner, founder, c_suite, partner, vp, head, director
   - Email status: verified
   - Industria: ID específico
3. **Extrae información**:
   - Nombre completo
   - Email (verificado)
   - Teléfono (si está disponible)
4. **Guarda en base de datos** automáticamente
5. **Manejo de duplicados** (usa email como identificación única)
6. **Navegación entre páginas** automática

### ⚙️ Parámetros configurables:
- `max_pages`: Número de páginas a scrapear (default: 1)
- `headless`: Ejecutar sin ventana (default: False)

### 📊 Estructura de datos extraídos:
```python
{
    'nombre': 'John Doe',
    'correo': 'john@company.com',
    'telefono': '+1234567890',  # Opcional
    'identificacion': 'john@company.com'  # Usa email como ID único
}
```

## 🔍 Debugging y Desarrollo

### Ver el navegador durante el scraping:
```python
bot = ApolloBot(max_pages=1, headless=False)
```

### Ejecutar en modo invisible (producción):
```python
bot = ApolloBot(max_pages=5, headless=True)
```

### Ver logs detallados:
Los logs se guardan automáticamente en archivos con formato:
`apollo_bot_YYYYMMDD_HHMMSS.log`

## ⚠️ Solución de Problemas

### Error: "playwright not found"
```powershell
pip install playwright
playwright install chromium
```

### Error: "Credenciales no configuradas"
Verifica que `.env` tenga:
```env
APOLLO_EMAIL=tu_email@example.com
APOLLO_PASSWORD=tu_password
```

### Error: "No se encontraron filas de personas"
- Apollo.io puede haber cambiado su estructura HTML
- Ejecuta con `headless=False` para ver qué está pasando
- Los selectores CSS en `_scrape_page` pueden necesitar actualización

### El bot no encuentra elementos
Apollo.io usa clases CSS dinámicas. Si los selectores fallan:
1. Inspecciona la página con Chrome DevTools
2. Actualiza los selectores en `apollo_bot.py`:
   - `name_selectors`
   - `email_selectors`
   - `phone_selectors`

### Login fallido
- Verifica que las credenciales sean correctas
- Apollo puede requerir verificación de email o 2FA
- Intenta iniciar sesión manualmente primero

## 📝 Notas Importantes

1. **Rate Limiting**: Apollo.io puede limitar requests. Ajusta `SCRAPING_DELAY` en `.env`

2. **Selectores Dinámicos**: Las clases CSS de Apollo cambian. El bot incluye múltiples selectores como fallback.

3. **Verificación de Email**: El bot solo extrae contactos con emails verificados (según filtros).

4. **Identificación Única**: Se usa el email como identificación. Si un email ya existe en la DB, se actualiza.

5. **Modo Headless**: Para producción usa `headless=True`, para desarrollo usa `False`.

## 🔄 Actualizar Filtros de Apollo

Para cambiar los filtros de búsqueda, modifica la URL en `apollo_bot.py`:

```python
APOLLO_URL = (
    "https://app.apollo.io/#/people?"
    "sortAscending=false&sortByField=recommendations_score"
    # Agrega o modifica parámetros aquí
)
```

O configura los filtros manualmente en Apollo.io y copia la URL completa.

## 📈 Escalabilidad

Para scrapear grandes cantidades:

1. **Usar base de datos como cola**: Guarda estado de páginas scrapeadas
2. **Ejecutar en horarios específicos**: Usa cron o Task Scheduler
3. **Múltiples cuentas**: Distribuir carga entre varias cuentas Apollo
4. **Proxy rotation**: Para evitar bloqueos de IP

## 🎓 Ejemplos de Uso

### Ejemplo 1: Scrapear 10 páginas en background
```python
bot = ApolloBot(max_pages=10, headless=True)
stats = bot.run()
```

### Ejemplo 2: Solo obtener datos sin guardar
```python
bot = ApolloBot(max_pages=1, headless=False)
data = bot.scrape()
# Procesar data como quieras
```

### Ejemplo 3: Integrar con otros bots
```python
from bots.apollo_bot import ApolloBot
from main import main

# Ejecuta todos los bots incluyendo Apollo
main()
```
