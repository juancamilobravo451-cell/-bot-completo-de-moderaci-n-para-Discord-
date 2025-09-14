# 🤖 Bot de Moderación para Discord

Un bot completo de moderación para Discord con comandos slash, sistema de advertencias, silencios temporales y más.

## ✨ Características

### 🛡️ Moderación
- **Sistema de Advertencias**: Registra y gestiona advertencias de usuarios
- **Kick/Ban**: Expulsar y banear usuarios con razones
- **Mute Temporal**: Silenciar usuarios por tiempo determinado
- **Limpieza de Mensajes**: Eliminar mensajes en masa
- **Verificación de Permisos**: Solo usuarios con permisos pueden usar comandos

### 📊 Información
- **Info del Servidor**: Ver estadísticas del servidor
- **Info de Usuario**: Ver información detallada de usuarios
- **Ping**: Ver latencia del bot
- **Help**: Lista de todos los comandos

### ⚙️ Configuración
- **Respuestas Automáticas**: Configurar respuestas automáticas por palabras clave
- **Embeds Personalizados**: Crear mensajes embebidos personalizados

## 🚀 Instalación

1. **Clona o descarga el proyecto**
2. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configura las variables de entorno:**
   - Copia `env_example.txt` y renómbralo a `.env`
   - Agrega tu token de Discord y Application ID

4. **Ejecuta el bot:**
   ```bash
   python main.py
   ```

## 📋 Comandos Disponibles

### Moderación
- `/warn @usuario razón` - Advertir a un usuario
- `/warnings @usuario` - Ver advertencias de un usuario
- `/clearwarnings @usuario` - Limpiar advertencias
- `/kick @usuario razón` - Expulsar usuario
- `/ban @usuario razón` - Banear usuario
- `/mute @usuario minutos razón` - Silenciar usuario
- `/unmute @usuario` - Quitar silencio
- `/clear cantidad` - Limpiar mensajes (1-100)

### Información
- `/serverinfo` - Información del servidor
- `/userinfo @usuario` - Información de usuario
- `/ping` - Latencia del bot
- `/help` - Lista de comandos

### Configuración
- `/addresponse trigger respuesta` - Agregar respuesta automática
- `/embed título descripción color` - Crear embed personalizado

## 🔧 Configuración

### Variables de Entorno
```env
DISCORD_TOKEN=tu_token_aqui
APPLICATION_ID=tu_application_id_aqui
BOT_PREFIX=!
LOG_LEVEL=INFO
```

### Permisos Requeridos
El bot necesita los siguientes permisos:
- `Send Messages`
- `Manage Messages`
- `Kick Members`
- `Ban Members`
- `Manage Roles`
- `Use Slash Commands`

## 🗄️ Base de Datos

El bot usa SQLite para almacenar:
- **Advertencias**: Historial de advertencias por usuario
- **Usuarios Silenciados**: Mutes temporales con duración
- **Respuestas Automáticas**: Configuración personalizada

## 🎯 Respuestas Automáticas

El bot incluye respuestas automáticas predefinidas:
- `reglas` - Muestra las reglas del servidor
- `ayuda` - Lista comandos de moderación
- `ip` - IP del servidor de Minecraft
- `discord` - Enlace al Discord oficial

## 🔄 Funcionalidades Automáticas

- **Check de Mutes**: Verifica automáticamente cada minuto si algún mute ha expirado
- **Sincronización de Comandos**: Los comandos slash se sincronizan automáticamente
- **Logs**: Registra acciones importantes en consola

## 🛠️ Personalización

Puedes personalizar:
- Respuestas automáticas en `bot.auto_responses`
- Prefijo del bot en `command_prefix`
- Colores de embeds
- Mensajes de error y éxito

## 📝 Notas

- El bot crea automáticamente el rol "Muted" si no existe
- Los mutes se verifican cada minuto
- Las advertencias se almacenan por servidor
- Todos los comandos de moderación requieren permisos apropiados

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Puedes:
- Agregar nuevos comandos
- Mejorar la documentación
- Reportar bugs
- Sugerir nuevas características

## 📄 Licencia

Este proyecto es de código abierto. Úsalo y modifícalo como necesites.
