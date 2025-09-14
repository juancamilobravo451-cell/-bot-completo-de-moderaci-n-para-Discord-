"""
Script de configuración inicial para el bot de Discord
"""
import os
import sys

def create_env_file():
    """Crear archivo .env si no existe"""
    if not os.path.exists('.env'):
        print("🔧 Creando archivo .env...")
        
        token = input("Ingresa tu token de Discord: ").strip()
        app_id = input("Ingresa tu Application ID: ").strip()
        prefix = input("Prefijo del bot (por defecto: !): ").strip() or "!"
        
        env_content = f"""# Token del bot de Discord
DISCORD_TOKEN={token}

# ID de la aplicación de Discord (para comandos slash)
APPLICATION_ID={app_id}

# Configuración opcional
BOT_PREFIX={prefix}
LOG_LEVEL=INFO
"""
        
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        print("✅ Archivo .env creado exitosamente!")
    else:
        print("ℹ️ El archivo .env ya existe.")

def check_dependencies():
    """Verificar que las dependencias estén instaladas"""
    print("📦 Verificando dependencias...")
    
    try:
        import discord
        import aiosqlite
        import dotenv
        print("✅ Todas las dependencias están instaladas.")
        return True
    except ImportError as e:
        print(f"❌ Dependencia faltante: {e}")
        print("💡 Ejecuta: pip install -r requirements.txt")
        return False

def main():
    """Función principal de configuración"""
    print("🤖 Configuración del Bot de Discord")
    print("=" * 40)
    
    # Verificar dependencias
    if not check_dependencies():
        sys.exit(1)
    
    # Crear archivo .env
    create_env_file()
    
    print("\n🎉 ¡Configuración completada!")
    print("💡 Para ejecutar el bot, usa: python main.py")
    print("📖 Lee el README.md para más información")

if __name__ == "__main__":
    main()
