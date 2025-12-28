#!/bin/bash

echo "🚀 AutoPOD Spain - Instalación Rápida"
echo "====================================="
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado"
    echo "   Instálalo desde: https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2 | cut -d '.' -f 1,2)
echo "✅ Python $PYTHON_VERSION detectado"
echo ""

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "⚠️  Hubo algún problema, pero continúo..."
fi

echo ""
echo "🎭 Instalando navegadores de Playwright..."
python3 -m playwright install chromium

if [ $? -ne 0 ]; then
    echo "⚠️  Playwright no se instaló correctamente"
    echo "   Intenta manualmente: python3 -m playwright install chromium"
fi

echo ""
echo "====================================="
echo "✅ Instalación completada!"
echo "====================================="
echo ""
echo "📋 Próximos pasos:"
echo ""
echo "1. Generar diseños con tendencias:"
echo "   cd image-generator"
echo "   python3 trend_generator.py"
echo ""
echo "2. Subir a Redbubble:"
echo "   cd automation"
echo "   python3 redbubble_uploader.py"
echo ""
echo "📖 Lee el README.md para más información"
echo ""
