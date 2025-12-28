"""
🔥 AutoPOD Spain - Generador Automático de Diseños Trending
Versión 3.0: Arquitectura RSS (Cero Bloqueos)
"""
import feedparser
import random
import time
import sys
import os
import requests
from io import BytesIO

# --- CONFIGURACIÓN DE RUTAS ---
directorio_actual = os.path.dirname(os.path.abspath(__file__))
if directorio_actual not in sys.path:
    sys.path.append(directorio_actual)

print("🚀 --- AUTOPOD SPAIN v3.0 (RSS Engine) INICIADO ---\n")

try:
    from generator import generar_diseño_pro
    from prompt_transformer import PromptTransformer
    print("✅ Módulos cargados correctamente.")
except ImportError as e:
    print(f"❌ ERROR CRÍTICO: {e}")
    sys.exit()

# Inicializar el transformador anti-copyright
transformer = PromptTransformer()

def obtener_tendencias_rss():
    """
    Obtiene tendencias de España usando el Feed RSS oficial de Google.
    Este método es mucho más robusto que pytrends y evita errores 404.
    """
    print("\n📡 Conectando con Google Trends RSS (España)...")
    
    # Usar dominio .com que es más estable para RSS
    rss_url = "https://trends.google.com/trends/trendingsearches/daily/rss?geo=ES"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    try:
        # 1. Obtener el XML crudo con requests (para manejar headers)
        response = requests.get(rss_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            raise Exception(f"Status code {response.status_code}")

        # 2. Parsear con feedparser
        feed = feedparser.parse(response.content)
        
        if not feed.entries:
            raise Exception("El feed RSS está vacío o tiene formato incorrecto")

        # 3. Extraer títulos
        tendencias = [entry.title for entry in feed.entries]
        
        print(f"✅ ¡Éxito! {len(tendencias)} tendencias extraídas vía RSS.\n")
        
        print("📊 TOP 5 TENDENCIAS (RSS):")
        for i, t in enumerate(tendencias[:5], 1):
            print(f"   {i}. {t}")
        print()
        
        return tendencias

    except Exception as e:
        print(f"⚠️  Error RSS: {e}")
        return []

def ejecutar_autopod(num_diseños=3, usar_tendencias=True):
    """
    Pipeline completo de generación automática
    """
    print(f"{'='*70}")
    print(f"🏭 AUTOPOD SPAIN - MODELO FLUX 4K")
    print(f"{'='*70}\n")
    
    # Obtener temas
    temas = []
    if usar_tendencias:
        temas = obtener_tendencias_rss()
    
    # Fallback si falla el RSS o modo manual
    if not temas:
        print("💡 Usando lista de respaldo (Evergreen Safe)...")
        temas = [
            "Abstract Macaw (Guacamaya) in flight, vibrant blue yellow and red feathers, splattered ink style, clean white background",
            "Retro 80s synthwave style El Avila mountain skyline, Caracas sunset colors, minimalist geometric lines",
            "Hand-drawn watercolor Turpial bird perched on a blooming Araguaney tree branch, golden yellow flowers, soft aesthetic",
            "Minimalist line art of an Arepa with steam, cozy kitchen vibes, single continuous line style, elegant black and white",
            "Vintage travel poster of Angel Falls (Salto Angel), mid-century modern style, muted earth tones, cinematic lighting",
            "Geometric Orchid (Flor de Mayo) silhouette, stained glass style, purple and gold color palette, high contrast",
            "Cute Capybara (Chigüire) wearing a traditional straw hat, cartoon flat vector style, vibrant tropical background",
            "Modern pop art of a Venezuelan four-string guitar (Cuatro), colorful halftone dots style, Warhol inspired",
            "Stylized Frailejon plant from the Andes mountains, misty paramo background, ethereal oil painting style",
            "Abstract pattern of the Cromointerferencia (Cruz-Diez style) on a heart shape, kinetic art tribute, vibrant stripes"
        ]
    
    # Seleccionar temas aleatorios
    num_a_generar = min(num_diseños, len(temas))
    seleccionados = random.sample(temas, num_a_generar)
    
    print(f"🎯 Generando {num_a_generar} diseños...\n")
    
    exitos = 0
    fallos = 0
    
    for i, tendencia in enumerate(seleccionados, 1):
        print(f"{'─'*70}")
        print(f"📦 DISEÑO {i}/{num_a_generar}")
        print(f"{'─'*70}")
        print(f"🌐 Tendencia: '{tendencia}'")
        
        # TRANSFORMAR PROMPT (Anti-copyright)
        prompt_seguro, es_seguro, razon, estilo = transformer.generar_prompt(tendencia)
        
        if not es_seguro:
            print(f"🛡️  Protección activada: {razon}")
        
        # Nombre de archivo seguro
        nombre_base = tendencia[:30].replace(" ", "_").replace("/", "-")
        nombre_safe = "".join([c if c.isalnum() or c == "_" else "" for c in nombre_base]).lower()
        nombre_archivo = f"spain_trend_{i}_{nombre_safe}"
        
        # Generar metadata automática
        metadata = transformer.generar_metadata(tendencia, estilo)
        
        print(f"📝 Prompt: '{prompt_seguro[:50]}...'")
        print(f"📄 Metadata generada: {metadata['title']}")
        
        # GENERAR DISEÑO
        try:
            generar_diseño_pro(prompt_seguro, nombre_archivo)
            
            # GUARDAR METADATA JSON
            # Guardamos en la misma carpeta que la imagen (generator la crea en 'diseños_4k')
            import json
            ruta_json = os.path.join(directorio_actual, "diseños_4k", f"{nombre_archivo}.json")
            with open(ruta_json, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            print(f"💾 JSON guardado: {nombre_archivo}.json")
            
            exitos += 1
            print(f"\n✅ Diseño {i} completado\n")
        except Exception as e:
            fallos += 1
            print(f"\n❌ Error en diseño {i}: {e}\n")
        
        # Delay inteligente
        if i < num_a_generar:
            print(f"⏳ Enfriando motores (5s)...")
            time.sleep(5)
    
    # RESUMEN FINAL
    print(f"\n{'='*70}")
    print(f"🎉 CICLO FINALIZADO")
    print(f"✅ Exitosos: {exitos}/{num_a_generar}")
    print(f"📁 Salida: image-generator/diseños_4k/")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    NUMERO_DE_DISEÑOS = 3
    ejecutar_autopod(num_diseños=NUMERO_DE_DISEÑOS)