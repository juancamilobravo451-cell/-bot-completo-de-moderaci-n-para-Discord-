#!/bin/bash

echo "🤖 Iniciando Bot de Discord..."
echo

# Verificar si existe el archivo .env
if [ ! -f .env ]; then
    echo "❌ Archivo .env no encontrado"
    echo "💡 Ejecuta: python setup.py"
    exit 1
fi

# Verificar si existe el archivo de dependencias
if [ ! -f requirements.txt ]; then
    echo "❌ Archivo requirements.txt no encontrado"
    exit 1
fi

# Instalar dependencias si es necesario
echo "📦 Verificando dependencias..."
pip install -r requirements.txt

# Iniciar el bot
echo "🚀 Iniciando bot..."
python main.py
