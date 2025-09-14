import discord
from discord.ext import commands
from discord import app_commands
import aiosqlite
import asyncio
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import json
from typing import Optional
from config import *

load_dotenv()

class ModerationBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        intents.messages = True
        
        super().__init__(
            command_prefix=BOT_PREFIX,
            intents=intents,
            application_id=APPLICATION_ID
        )
        
        self.db_path = DATABASE_PATH
        self.auto_responses = DEFAULT_AUTO_RESPONSES.copy()

    async def setup_hook(self):
        # Sincronizar comandos slash
        await self.tree.sync()
        print(SYSTEM_MESSAGES["commands_synced"])
        
        # Inicializar base de datos
        await self.init_db()
        print(SYSTEM_MESSAGES["database_initialized"])
        
        # Iniciar tarea background para verificar mutes
        self.loop.create_task(check_mutes())

    async def init_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS warnings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    moderator_id INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    guild_id INTEGER NOT NULL
                )
            ''')
            
            await db.execute('''
                CREATE TABLE IF NOT EXISTS muted_users (
                    user_id INTEGER PRIMARY KEY,
                    guild_id INTEGER NOT NULL,
                    end_time TIMESTAMP NOT NULL,
                    role_id INTEGER NOT NULL
                )
            ''')
            
            await db.execute('''
                CREATE TABLE IF NOT EXISTS auto_responses (
                    trigger TEXT PRIMARY KEY,
                    response TEXT NOT NULL,
                    guild_id INTEGER NOT NULL
                )
            ''')
            
            await db.commit()

    async def add_warning(self, user_id: int, moderator_id: int, reason: str, guild_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'INSERT INTO warnings (user_id, moderator_id, reason, guild_id) VALUES (?, ?, ?, ?)',
                (user_id, moderator_id, reason, guild_id)
            )
            await db.commit()

    async def get_warnings(self, user_id: int, guild_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'SELECT * FROM warnings WHERE user_id = ? AND guild_id = ?',
                (user_id, guild_id)
            )
            warnings = await cursor.fetchall()
            return warnings

    async def clear_warnings(self, user_id: int, guild_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'DELETE FROM warnings WHERE user_id = ? AND guild_id = ?',
                (user_id, guild_id)
            )
            await db.commit()

# Crear instancia del bot
bot = ModerationBot()

# Eventos
@bot.event
async def on_ready():
    print(f'{bot.user} ha iniciado sesión!')
    print(f'Conectado a {len(bot.guilds)} servidores')
    print(SYSTEM_MESSAGES["bot_ready"])

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    # Respuestas automáticas
    content_lower = message.content.lower()
    for trigger, response in bot.auto_responses.items():
        if trigger in content_lower:
            await message.channel.send(response)
            break
    
    await bot.process_commands(message)

# Comandos de moderación
@bot.tree.command(name="warn", description="Advertir a un usuario")
@app_commands.describe(user="Usuario a advertir", reason="Razón de la advertencia")
async def warn(interaction: discord.Interaction, user: discord.Member, reason: str):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ No tienes permisos para usar este comando.", ephemeral=True)
        return
    
    await bot.add_warning(user.id, interaction.user.id, reason, interaction.guild.id)
    warnings = await bot.get_warnings(user.id, interaction.guild.id)
    
    embed = discord.Embed(
        title="⚠️ Advertencia",
        description=f"Usuario: {user.mention}\nModerador: {interaction.user.mention}\nRazón: {reason}",
        color=discord.Color.orange()
    )
    embed.set_footer(text=f"Advertencia #{len(warnings)}")
    
    await interaction.response.send_message(embed=embed)
    
    # Enviar DM al usuario
    try:
        dm_embed = discord.Embed(
            title="⚠️ Has recibido una advertencia",
            description=f"**Servidor:** {interaction.guild.name}\n**Razón:** {reason}",
            color=discord.Color.orange()
        )
        await user.send(embed=dm_embed)
    except:
        pass

@bot.tree.command(name="warnings", description="Ver advertencias de un usuario")
@app_commands.describe(user="Usuario a consultar")
async def warnings(interaction: discord.Interaction, user: discord.Member):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ No tienes permisos para usar este comando.", ephemeral=True)
        return
    
    warnings = await bot.get_warnings(user.id, interaction.guild.id)
    
    if not warnings:
        await interaction.response.send_message(f"✅ {user.mention} no tiene advertencias.", ephemeral=True)
        return
    
    embed = discord.Embed(
        title=f"⚠️ Advertencias de {user}",
        color=discord.Color.orange()
    )
    
    for i, warning in enumerate(warnings, 1):
        mod = interaction.guild.get_member(warning[2])
        mod_name = mod.mention if mod else "Usuario no encontrado"
        embed.add_field(
            name=f"Advertencia #{i}",
            value=f"Moderador: {mod_name}\nRazón: {warning[3]}\nFecha: {warning[4]}",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="clearwarnings", description="Limpiar advertencias de un usuario")
@app_commands.describe(user="Usuario a limpiar")
async def clearwarnings(interaction: discord.Interaction, user: discord.Member):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ No tienes permisos para usar este comando.", ephemeral=True)
        return
    
    await bot.clear_warnings(user.id, interaction.guild.id)
    await interaction.response.send_message(f"✅ Advertencias de {user.mention} eliminadas.")

@bot.tree.command(name="kick", description="Expulsar a un usuario")
@app_commands.describe(user="Usuario a expulsar", reason="Razón de la expulsión")
async def kick(interaction: discord.Interaction, user: discord.Member, reason: str = "Sin razón especificada"):
    if not interaction.user.guild_permissions.kick_members:
        await interaction.response.send_message("❌ No tienes permisos para expulsar miembros.", ephemeral=True)
        return
    
    if user.top_role >= interaction.user.top_role:
        await interaction.response.send_message("❌ No puedes expulsar a alguien con un rol igual o superior al tuyo.", ephemeral=True)
        return
    
    try:
        await user.kick(reason=reason)
        embed = discord.Embed(
            title="👢 Usuario expulsado",
            description=f"Usuario: {user.mention}\nModerador: {interaction.user.mention}\nRazón: {reason}",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error al expulsar: {e}", ephemeral=True)

@bot.tree.command(name="ban", description="Banear a un usuario")
@app_commands.describe(user="Usuario a banear", reason="Razón del baneo")
async def ban(interaction: discord.Interaction, user: discord.Member, reason: str = "Sin razón especificada"):
    if not interaction.user.guild_permissions.ban_members:
        await interaction.response.send_message("❌ No tienes permisos para banear miembros.", ephemeral=True)
        return
    
    if user.top_role >= interaction.user.top_role:
        await interaction.response.send_message("❌ No puedes banear a alguien con un rol igual o superior al tuyo.", ephemeral=True)
        return
    
    try:
        await user.ban(reason=reason, delete_message_days=0)
        embed = discord.Embed(
            title="🔨 Usuario baneado",
            description=f"Usuario: {user.mention}\nModerador: {interaction.user.mention}\nRazón: {reason}",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error al banear: {e}", ephemeral=True)

@bot.tree.command(name="clear", description="Limpiar mensajes")
@app_commands.describe(amount="Cantidad de mensajes a eliminar (1-100)")
async def clear(interaction: discord.Interaction, amount: int = 10):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ No tienes permisos para gestionar mensajes.", ephemeral=True)
        return
    
    if amount < 1 or amount > 100:
        await interaction.response.send_message("❌ La cantidad debe estar entre 1 y 100.", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    
    embed = discord.Embed(
        title="🧹 Mensajes eliminados",
        description=f"Se eliminaron {len(deleted)} mensajes.",
        color=discord.Color.green()
    )
    await interaction.followup.send(embed=embed, ephemeral=True)

@bot.tree.command(name="mute", description="Silenciar a un usuario")
@app_commands.describe(user="Usuario a silenciar", minutes="Duración en minutos", reason="Razón del silencio")
async def mute(interaction: discord.Interaction, user: discord.Member, minutes: int, reason: str = "Sin razón especificada"):
    if not interaction.user.guild_permissions.manage_roles:
        await interaction.response.send_message("❌ No tienes permisos para gestionar roles.", ephemeral=True)
        return
    
    # Buscar o crear rol de mute
    mute_role = discord.utils.get(interaction.guild.roles, name="Muted")
    if not mute_role:
        try:
            mute_role = await interaction.guild.create_role(name="Muted")
            for channel in interaction.guild.channels:
                await channel.set_permissions(mute_role, send_messages=False, speak=False)
        except Exception as e:
            await interaction.response.send_message(f"❌ Error al crear rol de mute: {e}", ephemeral=True)
            return
    
    try:
        await user.add_roles(mute_role, reason=reason)
        end_time = datetime.now() + timedelta(minutes=minutes)
        
        async with aiosqlite.connect(bot.db_path) as db:
            await db.execute(
                'INSERT OR REPLACE INTO muted_users (user_id, guild_id, end_time, role_id) VALUES (?, ?, ?, ?)',
                (user.id, interaction.guild.id, end_time.isoformat(), mute_role.id)
            )
            await db.commit()
        
        embed = discord.Embed(
            title="🔇 Usuario silenciado",
            description=f"Usuario: {user.mention}\nDuración: {minutes} minutos\nRazón: {reason}",
            color=discord.Color.orange()
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Error al silenciar: {e}", ephemeral=True)

@bot.tree.command(name="unmute", description="Quitar silencio a un usuario")
@app_commands.describe(user="Usuario a desilenciar")
async def unmute(interaction: discord.Interaction, user: discord.Member):
    if not interaction.user.guild_permissions.manage_roles:
        await interaction.response.send_message("❌ No tienes permisos para gestionar roles.", ephemeral=True)
        return
    
    mute_role = discord.utils.get(interaction.guild.roles, name="Muted")
    if not mute_role:
        await interaction.response.send_message("❌ No existe el rol de mute en este servidor.", ephemeral=True)
        return
    
    try:
        await user.remove_roles(mute_role)
        
        async with aiosqlite.connect(bot.db_path) as db:
            await db.execute(
                'DELETE FROM muted_users WHERE user_id = ? AND guild_id = ?',
                (user.id, interaction.guild.id)
            )
            await db.commit()
        
        await interaction.response.send_message(f"✅ {user.mention} ha sido desilenciado.")
    except Exception as e:
        await interaction.response.send_message(f"❌ Error al desilenciar: {e}", ephemeral=True)

# Tarea background para check mutes
async def check_mutes():
    await bot.wait_until_ready()
    
    while not bot.is_closed():
        try:
            async with aiosqlite.connect(bot.db_path) as db:
                cursor = await db.execute(
                    'SELECT user_id, guild_id, end_time, role_id FROM muted_users'
                )
                muted_users = await cursor.fetchall()
                
                for user_id, guild_id, end_time_str, role_id in muted_users:
                    end_time = datetime.fromisoformat(end_time_str)
                    if datetime.now() >= end_time:
                        guild = bot.get_guild(guild_id)
                        if guild:
                            user = guild.get_member(user_id)
                            mute_role = guild.get_role(role_id)
                            
                            if user and mute_role:
                                await user.remove_roles(mute_role)
                            
                            await db.execute(
                                'DELETE FROM muted_users WHERE user_id = ? AND guild_id = ?',
                                (user_id, guild_id)
                            )
                await db.commit()
        
        except Exception as e:
            print(f"Error en check_mutes: {e}")
        
        await asyncio.sleep(MUTE_CHECK_INTERVAL)  # Check cada minuto

# Comando personalizado para agregar respuestas automáticas
@bot.tree.command(name="addresponse", description="Agregar una respuesta automática")
@app_commands.describe(trigger="Palabra trigger", response="Respuesta automática")
async def addresponse(interaction: discord.Interaction, trigger: str, response: str):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ No tienes permisos para usar este comando.", ephemeral=True)
        return
    
    bot.auto_responses[trigger.lower()] = response
    await interaction.response.send_message(f"✅ Respuesta automática agregada para: `{trigger}`")

# Comando para ver información del servidor
@bot.tree.command(name="serverinfo", description="Ver información del servidor")
async def serverinfo(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(
        title=f"📊 Información de {guild.name}",
        color=discord.Color.blue()
    )
    
    embed.add_field(name="👑 Propietario", value=guild.owner.mention, inline=True)
    embed.add_field(name="👥 Miembros", value=guild.member_count, inline=True)
    embed.add_field(name="📅 Creado", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="🔢 ID", value=guild.id, inline=True)
    embed.add_field(name="📝 Canales", value=len(guild.channels), inline=True)
    embed.add_field(name="🎭 Roles", value=len(guild.roles), inline=True)
    
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    await interaction.response.send_message(embed=embed)

# Comando para ver información de un usuario
@bot.tree.command(name="userinfo", description="Ver información de un usuario")
@app_commands.describe(user="Usuario a consultar")
async def userinfo(interaction: discord.Interaction, user: discord.Member = None):
    if user is None:
        user = interaction.user
    
    embed = discord.Embed(
        title=f"👤 Información de {user}",
        color=user.color if user.color != discord.Color.default() else discord.Color.blue()
    )
    
    embed.add_field(name="🆔 ID", value=user.id, inline=True)
    embed.add_field(name="📅 Cuenta creada", value=user.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="📅 Se unió al servidor", value=user.joined_at.strftime("%d/%m/%Y"), inline=True)
    
    roles = [role.mention for role in user.roles[1:]]  # Excluir @everyone
    if roles:
        embed.add_field(name="🎭 Roles", value=" ".join(roles[:10]), inline=False)
    
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    
    await interaction.response.send_message(embed=embed)

# Comando para crear un embed personalizado
@bot.tree.command(name="embed", description="Crear un embed personalizado")
@app_commands.describe(title="Título del embed", description="Descripción del embed", color="Color (hex)")
async def embed(interaction: discord.Interaction, title: str, description: str, color: str = None):
    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ No tienes permisos para usar este comando.", ephemeral=True)
        return
    
    embed_color = discord.Color.blue()
    if color:
        try:
            embed_color = discord.Color(int(color.replace("#", ""), 16))
        except:
            pass
    
    embed = discord.Embed(
        title=title,
        description=description,
        color=embed_color
    )
    embed.set_footer(text=f"Enviado por {interaction.user}", icon_url=interaction.user.avatar.url if interaction.user.avatar else None)
    
    await interaction.response.send_message(embed=embed)

# Comando para ver el ping del bot
@bot.tree.command(name="ping", description="Ver la latencia del bot")
async def ping(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Latencia: {round(bot.latency * 1000)}ms",
        color=discord.Color.green()
    )
    await interaction.response.send_message(embed=embed)

# Comando para ver todos los comandos
@bot.tree.command(name="help", description="Ver todos los comandos disponibles")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🤖 Comandos del Bot de Moderación",
        description="Lista de todos los comandos disponibles",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="🛡️ Moderación",
        value="`/warn` - Advertir usuario\n`/kick` - Expulsar usuario\n`/ban` - Banear usuario\n`/mute` - Silenciar usuario\n`/unmute` - Desilenciar usuario\n`/clear` - Limpiar mensajes",
        inline=False
    )
    
    embed.add_field(
        name="📊 Información",
        value="`/serverinfo` - Info del servidor\n`/userinfo` - Info de usuario\n`/warnings` - Ver advertencias\n`/ping` - Latencia del bot",
        inline=False
    )
    
    embed.add_field(
        name="⚙️ Configuración",
        value="`/addresponse` - Agregar respuesta automática\n`/embed` - Crear embed personalizado",
        inline=False
    )
    
    await interaction.response.send_message(embed=embed)

# Iniciar el bot
if __name__ == "__main__":
    # Ejecutar el bot
    if not BOT_TOKEN:
        print("Error: DISCORD_TOKEN no encontrado en las variables de entorno")
    else:
        bot.run(BOT_TOKEN)