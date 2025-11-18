# 📦 Guía de Instalación - Lead Scraping System

Esta guía te ayudará a clonar y configurar el proyecto Lead Scraping System en tu máquina local.

---

## 📋 **Pre-requisitos**

Antes de comenzar, asegúrate de tener instalado:

- ✅ **Python 3.8+** - [Descargar aquí](https://www.python.org/downloads/)
- ✅ **PostgreSQL 12+** - [Descargar aquí](https://www.postgresql.org/download/)
- ✅ **Git** - [Descargar aquí](https://git-scm.com/downloads/)
- ✅ **pip** (incluido con Python)

---

## 🚀 **Instalación Paso a Paso**

### **1. Clonar el Repositorio**

Abre tu terminal (PowerShell en Windows, Terminal en Mac/Linux) y ejecuta:

```bash
git clone https://github.com/pipelucho/Lead.git
cd Lead
```

---

### **2. Crear y Activar Entorno Virtual**

#### **Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### **Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Nota:** Si aparece un error de permisos en Windows, ejecuta:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

### **3. Instalar Dependencias**

```bash
pip install -r requirements.txt
```

**Para usar el bot de Apollo (Playwright):**
```bash
pip install playwright
playwright install chromium
```

---

### **4. Configurar PostgreSQL**

#### **a) Crear la Base de Datos**

Abre **pgAdmin** o la terminal de PostgreSQL (`psql`):

```sql
CREATE DATABASE "Lead";
```

#### **b) Crear las Tablas**

Desde la terminal del proyecto:

**Windows:**
```powershell
psql -U postgres -d Lead -f schema.sql
```

**Mac/Linux:**
```bash
psql -U postgres -d Lead -f schema.sql
```

Te pedirá el password de PostgreSQL.

---

### **5. Configurar Variables de Entorno (.env)**

#### **a) Copiar el archivo de ejemplo**

```bash
cp .env.example .env
```

Si no existe `.env.example`, crea el archivo `.env` manualmente:

```bash
# Windows
New-Item .env -ItemType File

# Mac/Linux
touch .env
```

#### **b) Editar el archivo `.env`**

Abre `.env` con tu editor favorito y configura:

```env
# Configuración de Base de Datos PostgreSQL
DB_HOST=localhost
DB_PORT=5432
DB_NAME=Lead
DB_USER=postgres
DB_PASSWORD=TU_PASSWORD_POSTGRESQL_AQUI

# Apollo.io Credentials (opcional, solo si usarás el bot)
APOLLO_EMAIL=tu_email@apollo.io
APOLLO_PASSWORD=tu_password

# OpenAI API (para uso futuro)
OPENAI_API_KEY=your_openai_api_key_here

# Configuración de Scraping
SCRAPING_DELAY=2
MAX_RETRIES=3

# Ambiente
ENVIRONMENT=development
```

**⚠️ IMPORTANTE:** 
- Cambia `DB_PASSWORD` por tu password real de PostgreSQL
- Si no tienes cuenta en Apollo.io, puedes omitir esas credenciales

---

### **6. Verificar la Instalación**

Ejecuta el script de verificación:

```bash
python verify_db.py
```

**Deberías ver:**
```
✅ Configuración válida
✅ Conexión exitosa a PostgreSQL
✅ Todas las tablas existen
✅ ORM funcionando correctamente
```

---

## 🎯 **Ejecutar el Proyecto**

### **Opción 1: API REST**

```bash
python run_api.py
```

Abre tu navegador en:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### **Opción 2: Bot de Apollo.io**

```bash
python run_apollo_bot.py
```

### **Opción 3: Ejemplos ORM**

```bash
python examples_orm.py
```

---

## 📁 **Estructura del Proyecto**

```
Lead/
├── api/                    # API REST con FastAPI
├── bots/                   # Bots de scraping
├── config/                 # Configuración centralizada
├── models/                 # Modelos ORM (SQLAlchemy)
├── services/               # Servicios (DB, etc.)
├── .env                    # Variables de entorno (NO en Git)
├── requirements.txt        # Dependencias
├── schema.sql             # Estructura de la base de datos
└── README.md              # Documentación principal
```

---

## 🐛 **Solución de Problemas**

### **Error: "psycopg2 not found"**
```bash
pip install psycopg2-binary
```

### **Error: "playwright not found"**
```bash
pip install playwright
playwright install
```

### **Error: "Permission denied" en PostgreSQL**
Asegúrate de que el usuario `postgres` tenga permisos en la base de datos `Lead`.

### **Error: "Database Lead does not exist"**
Crea la base de datos manualmente:
```sql
CREATE DATABASE "Lead";
```

### **Error: "Module not found"**
Asegúrate de tener el entorno virtual activado:
```bash
# Windows
.\venv\Scripts\Activate.ps1

# Mac/Linux
source venv/bin/activate
```

### **Error: "no password supplied" al conectar a PostgreSQL**
Verifica que el archivo `.env` tenga configurado correctamente `DB_PASSWORD`.

### **Error de permisos en PowerShell**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 📞 **Soporte**

Si tienes problemas:
1. Revisa la sección de **Solución de Problemas**
2. Verifica que todas las dependencias estén instaladas
3. Asegúrate de que PostgreSQL esté corriendo
4. Revisa los logs en la terminal

---

## 🔐 **Seguridad**

**⚠️ NUNCA subas el archivo `.env` a Git**

El archivo `.gitignore` ya está configurado para excluirlo, pero siempre verifica antes de hacer commit.

---

## 📚 **Próximos Pasos**

1. Lee el [`README.md`](README.md) para entender el proyecto
2. Explora [`ORM_GUIDE.md`](ORM_GUIDE.md) para aprender sobre los modelos
3. Revisa [`examples_orm.py`](examples_orm.py) para ver ejemplos de código
4. Consulta [`APOLLO_SETUP.md`](APOLLO_SETUP.md) si usarás el bot de Apollo

---

## ✅ **Checklist de Instalación**

- [ ] Python 3.8+ instalado
- [ ] PostgreSQL instalado y corriendo
- [ ] Git instalado
- [ ] Repositorio clonado
- [ ] Entorno virtual creado y activado
- [ ] Dependencias instaladas (`requirements.txt`)
- [ ] Playwright instalado (si usarás bots)
- [ ] Base de datos `Lead` creada
- [ ] Tablas creadas (`schema.sql`)
- [ ] Archivo `.env` configurado
- [ ] `verify_db.py` ejecutado exitosamente
- [ ] API corriendo en http://localhost:8000

---

**¡Listo! Ahora tienes el proyecto Lead Scraping System funcionando en tu máquina.** 🚀
