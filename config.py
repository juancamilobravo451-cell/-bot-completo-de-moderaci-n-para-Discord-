"""
Configuración del bot de Discord
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Configuración del bot
BOT_TOKEN = os.getenv('DISCORD_TOKEN')
APPLICATION_ID = os.getenv('APPLICATION_ID')
BOT_PREFIX = os.getenv('BOT_PREFIX', '!')

# Configuración de la base de datos
DATABASE_PATH = "moderation.db"

# Configuración de logs
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Respuestas automáticas por defecto
DEFAULT_AUTO_RESPONSES = {
    "reglas": "📜 **Reglas del servidor:**\n1. Sé respetuoso\n2. No spam\n3. No NSFW\n4. Sigue las directrices de Discord",
    "ayuda": "🆘 **Comandos de moderación:**\n!warn @usuario razón\n!kick @usuario razón\n!ban @usuario razón\n!clear cantidad",
    "ip": "🎮 **IP del servidor:** mc.miservidor.com",
    "discord": "✅ **Discord oficial:** https://discord.gg/tu-invite",
    "comandos": "🤖 **Comandos disponibles:**\nUsa `/help` para ver todos los comandos slash disponibles",
    "soporte": "🆘 **Soporte:**\nContacta a un moderador o administrador para ayuda",
    "invite": "🔗 **Invitación del bot:** https://discord.com/api/oauth2/authorize?client_id=TU_BOT_ID&permissions=8&scope=bot%20applications.commands",
    "github": "💻 **Código fuente:** https://github.com/tu-usuario/tu-repositorio",
    "donar": "💖 **Donaciones:** https://ko-fi.com/tu-usuario",
    "status": "🟢 **Estado del bot:** Online y funcionando correctamente"
}

# Configuración de colores para embeds
EMBED_COLORS = {
    "success": 0x00ff00,  # Verde
    "error": 0xff0000,    # Rojo
    "warning": 0xffa500,  # Naranja
    "info": 0x0099ff,     # Azul
    "default": 0x7289da   # Discord blurple
}

# Configuración de límites
MAX_CLEAR_MESSAGES = 100
MIN_CLEAR_MESSAGES = 1
MAX_MUTE_MINUTES = 10080  # 1 semana
MIN_MUTE_MINUTES = 1

# Configuración de verificación de mutes
MUTE_CHECK_INTERVAL = 60  # segundos

# Mensajes del sistema
SYSTEM_MESSAGES = {
    "bot_ready": "🤖 Bot iniciado correctamente",
    "commands_synced": "✅ Comandos slash sincronizados",
    "database_initialized": "🗄️ Base de datos inicializada",
    "mute_check_error": "❌ Error en verificación de mutes",
    "permission_denied": "❌ No tienes permisos para usar este comando",
    "user_not_found": "❌ Usuario no encontrado",
    "invalid_amount": "❌ Cantidad inválida",
    "success": "✅ Operación completada exitosamente"
}
