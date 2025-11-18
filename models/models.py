"""
Modelos ORM para las tablas de la base de datos.
Corresponde al esquema definido en schema.sql
"""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column

from models.database import Base


class PersonaNatural(Base):
    """Modelo para la tabla persona_natural."""
    
    __tablename__ = 'persona_natural'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    telefono: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    correo: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    identificacion: Mapped[Optional[str]] = mapped_column(String(50), unique=True, nullable=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    fecha_actualizacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relaciones
    empresas_responsable: Mapped[List["Empresa"]] = relationship(
        "Empresa", 
        back_populates="responsable",
        foreign_keys="[Empresa.id_responsable]"
    )
    
    empresas: Mapped[List["Empresa"]] = relationship(
        "Empresa",
        secondary="persona_empresa",
        back_populates="personas"
    )
    
    posts: Mapped[List["Post"]] = relationship(
        "Post",
        back_populates="creador"
    )
    
    def __repr__(self) -> str:
        return f"<PersonaNatural(id={self.id}, nombre='{self.nombre}', correo='{self.correo}')>"
    
    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario."""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'telefono': self.telefono,
            'correo': self.correo,
            'identificacion': self.identificacion,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }


class Empresa(Base):
    """Modelo para la tabla empresa."""
    
    __tablename__ = 'empresa'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    correo: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    telefono: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    id_responsable: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('persona_natural.id'), nullable=True)
    identificacion: Mapped[Optional[str]] = mapped_column(String(50), unique=True, nullable=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    fecha_actualizacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relaciones
    responsable: Mapped[Optional["PersonaNatural"]] = relationship(
        "PersonaNatural",
        back_populates="empresas_responsable",
        foreign_keys=[id_responsable]
    )
    
    personas: Mapped[List["PersonaNatural"]] = relationship(
        "PersonaNatural",
        secondary="persona_empresa",
        back_populates="empresas"
    )
    
    def __repr__(self) -> str:
        return f"<Empresa(id={self.id}, correo='{self.correo}', identificacion='{self.identificacion}')>"
    
    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario."""
        return {
            'id': self.id,
            'correo': self.correo,
            'telefono': self.telefono,
            'id_responsable': self.id_responsable,
            'identificacion': self.identificacion,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }


class PersonaEmpresa(Base):
    """Modelo para la tabla intermedia persona_empresa."""
    
    __tablename__ = 'persona_empresa'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_persona: Mapped[int] = mapped_column(Integer, ForeignKey('persona_natural.id', ondelete='CASCADE'), nullable=False)
    id_empresa: Mapped[int] = mapped_column(Integer, ForeignKey('empresa.id', ondelete='CASCADE'), nullable=False)
    
    __table_args__ = (
        UniqueConstraint('id_persona', 'id_empresa', name='uq_persona_empresa'),
    )
    
    def __repr__(self) -> str:
        return f"<PersonaEmpresa(id_persona={self.id_persona}, id_empresa={self.id_empresa})>"
    
    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario."""
        return {
            'id': self.id,
            'id_persona': self.id_persona,
            'id_empresa': self.id_empresa
        }


class Post(Base):
    """Modelo para la tabla post."""
    
    __tablename__ = 'post'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    caption: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    fecha_actualizacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
    id_creador: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('persona_natural.id'), nullable=True)
    
    # Relaciones
    creador: Mapped[Optional["PersonaNatural"]] = relationship(
        "PersonaNatural",
        back_populates="posts"
    )
    
    def __repr__(self) -> str:
        caption_preview = self.caption[:50] + "..." if self.caption and len(self.caption) > 50 else self.caption
        return f"<Post(id={self.id}, caption='{caption_preview}')>"
    
    def to_dict(self) -> dict:
        """Convierte el modelo a diccionario."""
        return {
            'id': self.id,
            'caption': self.caption,
            'id_creador': self.id_creador,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }
