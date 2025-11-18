"""
Ejemplos de uso de los modelos ORM.
Demuestra cómo trabajar con la base de datos usando SQLAlchemy.
"""
from models import PersonaNatural, Empresa, PersonaEmpresa, Post, get_session
from services import db_service


def ejemplo_crear_persona():
    """Ejemplo: Crear una persona natural."""
    print("\n=== CREAR PERSONA ===")
    
    persona = PersonaNatural(
        nombre="Juan Pérez",
        telefono="555-1234",
        correo="juan.perez@example.com",
        identificacion="1234567890"
    )
    
    persona = db_service.add_and_commit(persona)
    print(f"✓ Persona creada con ID: {persona.id}")
    print(f"  Nombre: {persona.nombre}")
    print(f"  Email: {persona.correo}")
    return persona


def ejemplo_buscar_persona(identificacion):
    """Ejemplo: Buscar una persona por identificación."""
    print(f"\n=== BUSCAR PERSONA (ID: {identificacion}) ===")
    
    persona = db_service.find_one_by(PersonaNatural, identificacion=identificacion)
    
    if persona:
        print(f"✓ Persona encontrada:")
        print(f"  ID: {persona.id}")
        print(f"  Nombre: {persona.nombre}")
        print(f"  Email: {persona.correo}")
        print(f"  Teléfono: {persona.telefono}")
        return persona
    else:
        print("✗ Persona no encontrada")
        return None


def ejemplo_actualizar_persona(persona_id):
    """Ejemplo: Actualizar una persona."""
    print(f"\n=== ACTUALIZAR PERSONA (ID: {persona_id}) ===")
    
    with db_service.get_orm_session() as session:
        persona = session.get(PersonaNatural, persona_id)
        
        if persona:
            persona.telefono = "555-9999"
            persona.correo = "juan.actualizado@example.com"
            print(f"✓ Persona actualizada:")
            print(f"  Nuevo teléfono: {persona.telefono}")
            print(f"  Nuevo email: {persona.correo}")
        else:
            print("✗ Persona no encontrada")


def ejemplo_upsert_persona():
    """Ejemplo: Insert o Update (upsert) de una persona."""
    print("\n=== UPSERT PERSONA ===")
    
    # Primera vez - INSERT
    data = {
        'nombre': 'María García',
        'telefono': '555-5555',
        'correo': 'maria@example.com',
        'identificacion': '0987654321'
    }
    
    persona1 = db_service.upsert_persona_natural(data)
    print(f"✓ Primera vez (INSERT): ID={persona1.id}, Nombre={persona1.nombre}")
    
    # Segunda vez con misma identificación - UPDATE
    data['nombre'] = 'María García López'
    data['telefono'] = '555-6666'
    
    persona2 = db_service.upsert_persona_natural(data)
    print(f"✓ Segunda vez (UPDATE): ID={persona2.id}, Nombre={persona2.nombre}, Tel={persona2.telefono}")


def ejemplo_crear_empresa():
    """Ejemplo: Crear una empresa."""
    print("\n=== CREAR EMPRESA ===")
    
    # Primero necesitamos una persona como responsable
    responsable = db_service.find_one_by(PersonaNatural, nombre="Juan Pérez")
    
    if not responsable:
        print("✗ Necesitas crear una persona primero")
        return
    
    empresa = Empresa(
        correo="contacto@empresa.com",
        telefono="555-7777",
        identificacion="EMP-001",
        id_responsable=responsable.id
    )
    
    empresa = db_service.add_and_commit(empresa)
    print(f"✓ Empresa creada con ID: {empresa.id}")
    print(f"  Email: {empresa.correo}")
    print(f"  Responsable: {responsable.nombre}")
    return empresa


def ejemplo_relaciones():
    """Ejemplo: Trabajar con relaciones entre modelos."""
    print("\n=== TRABAJAR CON RELACIONES ===")
    
    with db_service.get_orm_session() as session:
        # Obtener una persona con sus empresas
        persona = session.query(PersonaNatural).filter_by(nombre="Juan Pérez").first()
        
        if persona:
            print(f"Persona: {persona.nombre}")
            print(f"  Empresas como responsable: {len(persona.empresas_responsable)}")
            
            for empresa in persona.empresas_responsable:
                print(f"    - {empresa.correo} (ID: {empresa.id})")
            
            print(f"  Posts creados: {len(persona.posts)}")
            for post in persona.posts:
                caption = post.caption[:50] + "..." if post.caption and len(post.caption) > 50 else post.caption
                print(f"    - {caption}")


def ejemplo_crear_post():
    """Ejemplo: Crear un post."""
    print("\n=== CREAR POST ===")
    
    # Buscar una persona como creador
    creador = db_service.find_one_by(PersonaNatural, nombre="Juan Pérez")
    
    if not creador:
        print("✗ Necesitas crear una persona primero")
        return
    
    post = Post(
        caption="Este es un ejemplo de post creado desde Python con SQLAlchemy ORM",
        id_creador=creador.id
    )
    
    post = db_service.add_and_commit(post)
    print(f"✓ Post creado con ID: {post.id}")
    print(f"  Caption: {post.caption}")
    print(f"  Creador: {creador.nombre}")


def ejemplo_listar_todos():
    """Ejemplo: Listar todos los registros."""
    print("\n=== LISTAR TODAS LAS PERSONAS ===")
    
    personas = db_service.get_all(PersonaNatural, limit=10)
    print(f"Total de personas (máx 10): {len(personas)}")
    
    for persona in personas:
        print(f"  • {persona.nombre} - {persona.correo}")


def ejemplo_busqueda_avanzada():
    """Ejemplo: Búsqueda con filtros múltiples."""
    print("\n=== BÚSQUEDA AVANZADA ===")
    
    with db_service.get_orm_session() as session:
        # Buscar personas con email que contenga "example.com"
        personas = session.query(PersonaNatural).filter(
            PersonaNatural.correo.like('%example.com%')
        ).all()
        
        print(f"Personas con email @example.com: {len(personas)}")
        for persona in personas:
            print(f"  • {persona.nombre} - {persona.correo}")


def ejemplo_to_dict():
    """Ejemplo: Convertir modelos a diccionarios."""
    print("\n=== CONVERTIR A DICCIONARIO ===")
    
    persona = db_service.find_one_by(PersonaNatural, nombre="Juan Pérez")
    
    if persona:
        persona_dict = persona.to_dict()
        print("Persona como diccionario:")
        for key, value in persona_dict.items():
            print(f"  {key}: {value}")


def ejemplo_transaccion():
    """Ejemplo: Usar transacciones manualmente."""
    print("\n=== TRANSACCIÓN MANUAL ===")
    
    try:
        with db_service.get_orm_session() as session:
            # Crear múltiples objetos en una transacción
            persona1 = PersonaNatural(
                nombre="Carlos Rodríguez",
                correo="carlos@example.com",
                identificacion="CARLOS-001"
            )
            
            persona2 = PersonaNatural(
                nombre="Ana Martínez",
                correo="ana@example.com",
                identificacion="ANA-001"
            )
            
            session.add(persona1)
            session.add(persona2)
            
            # El commit se hace automáticamente al salir del context manager
            print("✓ Transacción completada exitosamente")
            print(f"  Persona 1: {persona1.nombre} (ID: {persona1.id})")
            print(f"  Persona 2: {persona2.nombre} (ID: {persona2.id})")
            
    except Exception as e:
        print(f"✗ Error en la transacción: {e}")


def main():
    """Ejecuta todos los ejemplos."""
    print("="*60)
    print("   EJEMPLOS DE USO DE MODELOS ORM - SQLAlchemy")
    print("="*60)
    
    # Verificar conexión
    if not db_service.test_connection():
        print("✗ No se pudo conectar a la base de datos")
        return
    
    print("✓ Conexión exitosa a la base de datos\n")
    
    # Ejecutar ejemplos
    try:
        # Crear
        persona = ejemplo_crear_persona()
        
        # Buscar
        if persona:
            ejemplo_buscar_persona(persona.identificacion)
        
        # Actualizar
        if persona:
            ejemplo_actualizar_persona(persona.id)
        
        # Upsert
        ejemplo_upsert_persona()
        
        # Empresa
        ejemplo_crear_empresa()
        
        # Post
        ejemplo_crear_post()
        
        # Relaciones
        ejemplo_relaciones()
        
        # Listar
        ejemplo_listar_todos()
        
        # Búsqueda avanzada
        ejemplo_busqueda_avanzada()
        
        # To dict
        ejemplo_to_dict()
        
        # Transacción
        ejemplo_transaccion()
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
    
    print("\n" + "="*60)
    print("Ejemplos completados")
    print("="*60)


if __name__ == "__main__":
    main()
