"""
Utilidades para el bot de Discord
"""
import discord
from datetime import datetime
from config import EMBED_COLORS, SYSTEM_MESSAGES

def create_embed(title: str, description: str = "", color: str = "default", **kwargs) -> discord.Embed:
    """
    Crear un embed con configuración predefinida
    
    Args:
        title: Título del embed
        description: Descripción del embed
        color: Color del embed (success, error, warning, info, default)
        **kwargs: Argumentos adicionales para el embed
    
    Returns:
        discord.Embed: Embed configurado
    """
    embed = discord.Embed(
        title=title,
        description=description,
        color=EMBED_COLORS.get(color, EMBED_COLORS["default"]),
        timestamp=datetime.utcnow()
    )
    
    # Agregar campos adicionales si se proporcionan
    if "fields" in kwargs:
        for field in kwargs["fields"]:
            embed.add_field(
                name=field.get("name", ""),
                value=field.get("value", ""),
                inline=field.get("inline", False)
            )
    
    if "footer" in kwargs:
        embed.set_footer(text=kwargs["footer"])
    
    if "thumbnail" in kwargs:
        embed.set_thumbnail(url=kwargs["thumbnail"])
    
    if "image" in kwargs:
        embed.set_image(url=kwargs["image"])
    
    return embed

def format_time(timestamp: datetime) -> str:
    """
    Formatear timestamp a string legible
    
    Args:
        timestamp: Timestamp a formatear
    
    Returns:
        str: Timestamp formateado
    """
    return timestamp.strftime("%d/%m/%Y %H:%M:%S")

def format_duration(minutes: int) -> str:
    """
    Formatear duración en minutos a string legible
    
    Args:
        minutes: Duración en minutos
    
    Returns:
        str: Duración formateada
    """
    if minutes < 60:
        return f"{minutes} minutos"
    elif minutes < 1440:  # 24 horas
        hours = minutes // 60
        remaining_minutes = minutes % 60
        if remaining_minutes == 0:
            return f"{hours} horas"
        return f"{hours} horas y {remaining_minutes} minutos"
    else:
        days = minutes // 1440
        remaining_hours = (minutes % 1440) // 60
        if remaining_hours == 0:
            return f"{days} días"
        return f"{days} días y {remaining_hours} horas"

def has_permission(member: discord.Member, permission: str) -> bool:
    """
    Verificar si un miembro tiene un permiso específico
    
    Args:
        member: Miembro a verificar
        permission: Permiso a verificar
    
    Returns:
        bool: True si tiene el permiso, False si no
    """
    return getattr(member.guild_permissions, permission, False)

def get_user_mention(user_id: int, guild: discord.Guild) -> str:
    """
    Obtener mención de usuario o fallback a ID
    
    Args:
        user_id: ID del usuario
        guild: Servidor donde buscar
    
    Returns:
        str: Mención del usuario o ID si no se encuentra
    """
    user = guild.get_member(user_id)
    return user.mention if user else f"<@{user_id}>"

def truncate_text(text: str, max_length: int = 1024) -> str:
    """
    Truncar texto si excede la longitud máxima
    
    Args:
        text: Texto a truncar
        max_length: Longitud máxima
    
    Returns:
        str: Texto truncado si es necesario
    """
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def create_error_embed(error_message: str) -> discord.Embed:
    """
    Crear embed de error estándar
    
    Args:
        error_message: Mensaje de error
    
    Returns:
        discord.Embed: Embed de error
    """
    return create_embed(
        title="❌ Error",
        description=error_message,
        color="error"
    )

def create_success_embed(success_message: str) -> discord.Embed:
    """
    Crear embed de éxito estándar
    
    Args:
        success_message: Mensaje de éxito
    
    Returns:
        discord.Embed: Embed de éxito
    """
    return create_embed(
        title="✅ Éxito",
        description=success_message,
        color="success"
    )

def create_warning_embed(warning_message: str) -> discord.Embed:
    """
    Crear embed de advertencia estándar
    
    Args:
        warning_message: Mensaje de advertencia
    
    Returns:
        discord.Embed: Embed de advertencia
    """
    return create_embed(
        title="⚠️ Advertencia",
        description=warning_message,
        color="warning"
    )

def create_info_embed(info_message: str) -> discord.Embed:
    """
    Crear embed de información estándar
    
    Args:
        info_message: Mensaje de información
    
    Returns:
        discord.Embed: Embed de información
    """
    return create_embed(
        title="ℹ️ Información",
        description=info_message,
        color="info"
    )
