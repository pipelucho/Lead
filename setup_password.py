"""
Script para configurar el password de PostgreSQL en .env
"""
import os
from pathlib import Path

def setup_db_password():
    """Configura el password de PostgreSQL en .env"""
    print("\n" + "="*60)
    print("   CONFIGURACIÓN DE PASSWORD DE POSTGRESQL")
    print("="*60)
    
    env_file = Path(__file__).parent / '.env'
    
    print("\n📋 Tu configuración actual:")
    print("  Host: localhost")
    print("  Puerto: 5432")
    print("  Base de datos: Lead")
    print("  Usuario: postgres")
    
    print("\n🔐 Ingresa el password de tu usuario 'postgres':")
    print("   (Si no tiene password, presiona Enter)")
    
    password = input("\nPassword: ")
    
    # Leer el archivo .env actual
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Reemplazar la línea del password
        if 'DB_PASSWORD=' in content:
            lines = content.split('\n')
            new_lines = []
            for line in lines:
                if line.startswith('DB_PASSWORD='):
                    new_lines.append(f'DB_PASSWORD={password}')
                else:
                    new_lines.append(line)
            content = '\n'.join(new_lines)
        
        # Guardar el archivo
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("\n✅ Password configurado exitosamente en .env")
        print("\n🔍 Ahora ejecuta: python verify_db.py")
    else:
        print("\n❌ Error: Archivo .env no encontrado")

if __name__ == "__main__":
    setup_db_password()
