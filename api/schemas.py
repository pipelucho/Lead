"""
Modelos Pydantic para validación de requests y responses.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TipoEntidad(str, Enum):
    """Enum para tipo de entidad."""
    persona = "persona"
    empresa = "empresa"


class PersonaResponse(BaseModel):
    """Respuesta con datos de persona."""
    id: int
    nombre: str
    telefono: Optional[str] = None
    correo: Optional[str] = None
    identificacion: Optional[str] = None
    fecha_creacion: datetime
    
    class Config:
        from_attributes = True


class EmpresaResponse(BaseModel):
    """Respuesta con datos de empresa."""
    id: int
    correo: Optional[str] = None
    telefono: Optional[str] = None
    identificacion: Optional[str] = None
    fecha_creacion: datetime
    
    class Config:
        from_attributes = True


class ListaEntidadItem(BaseModel):
    """Item de lista con id y nombre."""
    id: int
    nombre: str


class ListaEntidadesResponse(BaseModel):
    """Respuesta con lista de entidades."""
    tipo: TipoEntidad
    total: int
    datos: List[ListaEntidadItem]


class MensajePostResponse(BaseModel):
    """Respuesta con mensaje personalizado sobre el último post."""
    mensaje: str
    tipo: TipoEntidad
    entidad_id: int
    entidad_nombre: str
    post_id: Optional[int] = None
    post_caption: Optional[str] = None
    tiene_post: bool


class ErrorResponse(BaseModel):
    """Respuesta de error."""
    error: str
    detail: Optional[str] = None
