"""
Rutas para la gestión de leads (personas y empresas).
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from api.schemas import (
    TipoEntidad,
    ListaEntidadesResponse,
    ListaEntidadItem,
    MensajePostResponse,
    ErrorResponse
)
from models import PersonaNatural, Empresa, Post
from services import db_service

router = APIRouter()


@router.get(
    "/leads/lista",
    response_model=ListaEntidadesResponse,
    summary="Listar personas o empresas",
    description="Retorna una lista con los IDs y nombres de personas o empresas"
)
async def listar_entidades(
    tipo: TipoEntidad = Query(..., description="Tipo de entidad: 'persona' o 'empresa'"),
    limit: Optional[int] = Query(None, ge=1, le=1000, description="Límite de resultados (máx 1000)")
):
    """
    Obtiene una lista de personas o empresas.
    
    **Parámetros:**
    - **tipo**: 'persona' o 'empresa'
    - **limit**: Número máximo de resultados (opcional)
    
    **Retorna:**
    - Lista con id y nombre de cada entidad
    """
    try:
        if tipo == TipoEntidad.persona:
            # Obtener personas
            with db_service.get_orm_session() as session:
                query = session.query(PersonaNatural.id, PersonaNatural.nombre)
                
                if limit:
                    query = query.limit(limit)
                
                resultados = query.all()
                
                datos = [
                    ListaEntidadItem(id=r.id, nombre=r.nombre)
                    for r in resultados
                ]
                
                return ListaEntidadesResponse(
                    tipo=tipo,
                    total=len(datos),
                    datos=datos
                )
        
        else:  # empresa
            # Obtener empresas con el correo como "nombre"
            with db_service.get_orm_session() as session:
                query = session.query(Empresa.id, Empresa.correo)
                
                if limit:
                    query = query.limit(limit)
                
                resultados = query.all()
                
                datos = [
                    ListaEntidadItem(
                        id=r.id,
                        nombre=r.correo or f"Empresa ID {r.id}"
                    )
                    for r in resultados
                ]
                
                return ListaEntidadesResponse(
                    tipo=tipo,
                    total=len(datos),
                    datos=datos
                )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener la lista: {str(e)}"
        )


@router.get(
    "/leads/mensaje-post/{id}",
    response_model=MensajePostResponse,
    summary="Obtener mensaje personalizado sobre último post",
    description="Genera un mensaje personalizado basado en el último post de una persona o empresa"
)
async def obtener_mensaje_post(
    id: int,
    tipo: TipoEntidad = Query(..., description="Tipo de entidad: 'persona' o 'empresa'")
):
    """
    Genera un mensaje personalizado sobre el último post de una persona o empresa.
    
    **Parámetros:**
    - **id**: ID de la persona o empresa
    - **tipo**: 'persona' o 'empresa'
    
    **Retorna:**
    - Mensaje personalizado en formato:
      "Hola, buena tarde [nombre], nos gustó tu post sobre [último post], queremos contactarte."
    
    **Nota:** Si no tiene posts, genera un mensaje genérico.
    """
    try:
        with db_service.get_orm_session() as session:
            # Obtener la entidad según el tipo
            if tipo == TipoEntidad.persona:
                entidad = session.get(PersonaNatural, id)
                
                if not entidad:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Persona con ID {id} no encontrada"
                    )
                
                entidad_nombre = entidad.nombre
                
                # Buscar el último post de esta persona
                ultimo_post = session.query(Post)\
                    .filter(Post.id_creador == id)\
                    .order_by(Post.fecha_creacion.desc())\
                    .first()
            
            else:  # empresa
                entidad = session.get(Empresa, id)
                
                if not entidad:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Empresa con ID {id} no encontrada"
                    )
                
                entidad_nombre = entidad.correo or f"Empresa {id}"
                
                # Para empresas, buscar posts de personas asociadas a la empresa
                # O posts donde el creador sea el responsable de la empresa
                ultimo_post = None
                if entidad.id_responsable:
                    ultimo_post = session.query(Post)\
                        .filter(Post.id_creador == entidad.id_responsable)\
                        .order_by(Post.fecha_creacion.desc())\
                        .first()
            
            # Generar el mensaje
            if ultimo_post and ultimo_post.caption:
                # Truncar caption si es muy largo
                caption_preview = ultimo_post.caption
                if len(caption_preview) > 100:
                    caption_preview = caption_preview[:100] + "..."
                
                mensaje = (
                    f"Hola, buena tarde {entidad_nombre}, "
                    f"nos gustó tu post sobre \"{caption_preview}\", "
                    f"queremos contactarte."
                )
                
                return MensajePostResponse(
                    mensaje=mensaje,
                    tipo=tipo,
                    entidad_id=id,
                    entidad_nombre=entidad_nombre,
                    post_id=ultimo_post.id,
                    post_caption=ultimo_post.caption,
                    tiene_post=True
                )
            else:
                # No tiene posts
                mensaje = (
                    f"Hola, buena tarde {entidad_nombre}, "
                    f"nos gustaría contactarte para conocer más sobre ti."
                )
                
                return MensajePostResponse(
                    mensaje=mensaje,
                    tipo=tipo,
                    entidad_id=id,
                    entidad_nombre=entidad_nombre,
                    post_id=None,
                    post_caption=None,
                    tiene_post=False
                )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al generar el mensaje: {str(e)}"
        )


@router.get(
    "/leads/persona/{id}",
    summary="Obtener detalles de una persona",
    description="Retorna toda la información de una persona por su ID"
)
async def obtener_persona(id: int):
    """Obtiene los detalles completos de una persona."""
    persona = db_service.get_by_id(PersonaNatural, id)
    
    if not persona:
        raise HTTPException(
            status_code=404,
            detail=f"Persona con ID {id} no encontrada"
        )
    
    return persona.to_dict()


@router.get(
    "/leads/empresa/{id}",
    summary="Obtener detalles de una empresa",
    description="Retorna toda la información de una empresa por su ID"
)
async def obtener_empresa(id: int):
    """Obtiene los detalles completos de una empresa."""
    empresa = db_service.get_by_id(Empresa, id)
    
    if not empresa:
        raise HTTPException(
            status_code=404,
            detail=f"Empresa con ID {id} no encontrada"
        )
    
    return empresa.to_dict()
