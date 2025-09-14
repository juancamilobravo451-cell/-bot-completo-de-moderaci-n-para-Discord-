@echo off
echo 🤖 Iniciando Bot de Discord...
echo.

REM Verificar si existe el archivo .env
if not exist .env (
    echo ❌ Archivo .env no encontrado
    echo 💡 Ejecuta: python setup.py
    pause
    exit /b 1
)

REM Verificar si existe el archivo de dependencias
if not exist requirements.txt (
    echo ❌ Archivo requirements.txt no encontrado
    pause
    exit /b 1
)

REM Instalar dependencias si es necesario
echo 📦 Verificando dependencias...
pip install -r requirements.txt

REM Iniciar el bot
echo 🚀 Iniciando bot...
python main.py

pause
