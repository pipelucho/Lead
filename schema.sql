"""
Script SQL para crear las tablas de la base de datos.
Ejecutar este script en PostgreSQL para crear el esquema.
"""

-- Tabla: persona_natural
CREATE TABLE IF NOT EXISTS persona_natural (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    telefono VARCHAR(50),
    correo VARCHAR(255),
    identificacion VARCHAR(50) UNIQUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla: Empresa
CREATE TABLE IF NOT EXISTS empresa (
    id SERIAL PRIMARY KEY,
    correo VARCHAR(255),
    telefono VARCHAR(50),
    id_responsable INTEGER,
    identificacion VARCHAR(50) UNIQUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_responsable) REFERENCES persona_natural(id)
);

-- Tabla: persona_empresa (tabla intermedia)
CREATE TABLE IF NOT EXISTS persona_empresa (
    id SERIAL PRIMARY KEY,
    id_persona INTEGER NOT NULL,
    id_empresa INTEGER NOT NULL,
    FOREIGN KEY (id_persona) REFERENCES persona_natural(id) ON DELETE CASCADE,
    FOREIGN KEY (id_empresa) REFERENCES empresa(id) ON DELETE CASCADE,
    UNIQUE(id_persona, id_empresa)
);

-- Tabla: post
CREATE TABLE IF NOT EXISTS post (
    id SERIAL PRIMARY KEY,
    caption TEXT,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_creador INTEGER,
    FOREIGN KEY (id_creador) REFERENCES persona_natural(id)
);

-- Índices para mejorar el rendimiento
CREATE INDEX IF NOT EXISTS idx_persona_natural_identificacion ON persona_natural(identificacion);
CREATE INDEX IF NOT EXISTS idx_empresa_identificacion ON empresa(identificacion);
CREATE INDEX IF NOT EXISTS idx_persona_empresa_persona ON persona_empresa(id_persona);
CREATE INDEX IF NOT EXISTS idx_persona_empresa_empresa ON persona_empresa(id_empresa);
CREATE INDEX IF NOT EXISTS idx_post_creador ON post(id_creador);

-- Comentarios en las tablas
COMMENT ON TABLE persona_natural IS 'Almacena información de personas naturales (leads individuales)';
COMMENT ON TABLE empresa IS 'Almacena información de empresas';
COMMENT ON TABLE persona_empresa IS 'Relación muchos a muchos entre personas y empresas';
COMMENT ON TABLE post IS 'Posts o publicaciones relacionadas con personas o empresas';
