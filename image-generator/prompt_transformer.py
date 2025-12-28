"""
🛡️ AntiCopyright Prompt Transformer
Convierte tendencias de Google en prompts artísticos seguros para POD
"""
import re
import random

class PromptTransformer:
    """Transforma tendencias potencialmente peligrosas en arte seguro"""
    
    # Listas negras de términos que indican copyright
    MARCAS_CELEBRITIES = [
        'netflix', 'disney', 'marvel', 'apple', 'google', 'nike', 'adidas',
        'ronaldo', 'messi', 'shakira', 'spotify', 'amazon', 'coca cola'
    ]
    
    # Categorías artísticas seguras
    ESTILOS_VISUALES = [
        "Minimalist single line art, continuous black line",
        "Fine liner ink sketch, hand-drawn black ink on white",
        "Bold black stipple art, dotwork shading aesthetic",
        "Geometric sacred geometry, thin black lines, symmetrical",
        "Vintage woodcut engraving style, high contrast black and white",
        "Japanese Sumi-e ink wash style, expressive black brush strokes",
        "Anatomical vintage sketch, detailed black ink lines",
        "Modern tribal aesthetic, bold thick black strokes",
        "Architectural technical drawing style, clean black ink",
        "Celestial constellations style, thin lines and dots"
    ]
    
    TEMAS_POD_SEGUROS = [
        "Abstract hands holding a growing plant (Self-care)",
        "Mystical raven perched on a skull (Dark Academia)",
        "Elegant silhouette of a Greyhound dog (Dog lovers)",
        "Minimalist Monstera Deliciosa leaf with geometric accents",
        "Coffee pour-over setup with steam lines (Coffee lovers)",
        "Ancient Greek statue head with floral crown (Stoicism)",
        "Simple mountain range with a rising sun (Adventure)",
        "Retro floppy disk with glitch line effects (Coding/Tech)",
        "The Moon and Sun hands in tarot style (Mysticism)",
        "Conceptual lightbulb with a brain inside (Idea/Mind)"
    ]
    
    def __init__(self):
        self.prompt_base = "{concepto}, {estilo}, t-shirt design, white background, high detail, 4k"
    
    def es_peligroso(self, tendencia):
        """Detecta si una tendencia puede tener copyright"""
        tendencia_lower = tendencia.lower()
        
        # Check marca/celebrity conocida
        for marca in self.MARCAS_CELEBRITIES:
            if marca in tendencia_lower:
                return True, f"Marca/Celebrity: {marca}"
        
        return False, None
    
    def transformar_concepto_seguro(self, tendencia):
        """
        Extrae el CONCEPTO de una tendencia sin usar nombres propios
        
        Ejemplos:
        - "Shakira nueva canción" → "music notes dancing"
        - "iPhone 15 Pro" → "sleek modern technology"
        - "Real Madrid" → "soccer ball trophy celebration"
        """
        tendencia_lower = tendencia.lower()
        
        # Diccionario de transformaciones conceptuales
        transformaciones = {
            # Deportes
            r'\b(fútbol|football|soccer)\b': 'soccer ball dynamic action',
            r'\b(baloncesto|basketball)\b': 'basketball hoop street style',
            r'\b(tenis|tennis)\b': 'tennis racket victory',
            
            # Tecnología
            r'\b(iphone|móvil|smartphone|teléfono)\b': 'sleek modern phone technology',
            r'\b(ordenador|computer|laptop)\b': 'retro computer coding aesthetic',
            r'\b(consola|playstation|xbox|gaming)\b': 'pixel art gaming controller',
            
            # Música
            r'\b(canción|música|music|concert)\b': 'music notes melody waves',
            r'\b(cantante|singer|artista)\b': 'microphone stage lights',
            
            # Eventos/Festividades
            r'\b(navidad|christmas)\b': 'winter snowflakes cozy vibes',
            r'\b(halloween)\b': 'spooky cute ghost pumpkin',
            r'\b(verano|summer)\b': 'tropical sunset beach vibes',
            
            # Entretenimiento
            r'\b(serie|película|movie|film)\b': 'vintage cinema popcorn aesthetic',
            r'\b(netflix|streaming)\b': 'cozy movie night vibes',
            
            # Comida
            r'\b(restaurante|comida|food)\b': 'delicious food aesthetic illustration',
            r'\b(café|coffee)\b': 'coffee cup cozy morning vibes',
            r'\b(pizza)\b': 'slice of pizza minimal art',
        }
        
        # Aplicar transformaciones
        for patron, concepto in transformaciones.items():
            if re.search(patron, tendencia_lower):
                return concepto
        
        # Si no hay match, usar palabras clave genéricas
        palabras_clave = ['art', 'design', 'aesthetic', 'vibes', 'illustration', 'pattern']
        if any(keyword in tendencia_lower for keyword in palabras_clave):
            return f"artistic {tendencia_lower.split()[0]} aesthetic"
        
        # Último recurso: tema genérico aleatorio
        return random.choice(self.TEMAS_POD_SEGUROS)
    
    def generar_prompt(self, tendencia):
        """
        Genera un prompt 100% seguro para POD
        
        Returns:
            tuple: (prompt_final, es_seguro, razon)
        """
        es_peligroso, razon = self.es_peligroso(tendencia)
        
        if es_peligroso:
            print(f"⚠️  ALERTA COPYRIGHT: '{tendencia}' ({razon})")
            concepto = self.transformar_concepto_seguro(tendencia)
            print(f"   🔄 Transformado a: '{concepto}'")
        else:
            # Tendencia segura, usarla con modificaciones artísticas
            concepto = f"{tendencia} inspired aesthetic"
        
        # Añadir estilo artístico aleatorio
        estilo = random.choice(self.ESTILOS_VISUALES)
        
        # Generar prompt final
        prompt = self.prompt_base.format(concepto=concepto, estilo=estilo)
        
        return prompt, not es_peligroso, razon, estilo  # Devolvemos también el estilo
    
    def generar_metadata(self, tendencia, estilo):
        """
        Genera Título, Tags y Descripción optimizados para SEO
        """
        tendencia_clean = tendencia.replace("_", " ").title()
        
        # 1. Título llamativo
        titulos_templates = [
            f"{tendencia_clean} - {estilo.title()} Art",
            f"{tendencia_clean} Aesthetic Design",
            f"Unique {tendencia_clean} Illustration",
            f"{tendencia_clean} - Premium Quality Art",
            f"Modern {tendencia_clean} Graphic"
        ]
        titulo = random.choice(titulos_templates)
        
        # 2. Descripción con keywords
        desc_templates = [
            f"Enjoy this unique {tendencia_clean} design featuring a {estilo} style. Perfect for those who love {tendencia_clean} and artistic vibes. Original artwork created for print lovers.",
            f"Looking for a {tendencia_clean} design? This {estilo} artwork is perfect for t-shirts, stickers and hoodies. A great gift idea for {tendencia_clean} fans.",
            f"Express yourself with this {tendencia_clean} illustration. High quality {estilo} design that stands out. Available on multiple products."
        ]
        descripcion = random.choice(desc_templates)
        
        # 3. Tags (Etiquetas)
        # Tags base
        tags = [
            tendencia_clean, 
            "digital art", 
            estilo, 
            "aesthetic", 
            "trending", 
            "gift idea", 
            "cool design", 
            "illustration", 
            "vector art",
            "spain trend"
        ]
        
        # Limpiar tags duplicados o muy cortos
        tags = list(set([t.lower() for t in tags if len(t) > 2]))
        
        return {
            "title": titulo,
            "description": descripcion,
            "tags": tags,
            "trend": tendencia,
            "style": estilo
        }
if __name__ == "__main__":
    transformer = PromptTransformer()
    
    print("🧪 TESTS DE SEGURIDAD:\n")
    
    tests = [
        "iPhone 15 Pro",
        "Shakira nueva canción",
        "Real Madrid vs Barcelona",
        "Recetas de pizza",
        "Taylor Swift",
        "Café con leche",
        "Series de Netflix",
        "Programación Python"
    ]
    
    for tendencia in tests:
        prompt, seguro, razon, estilo = transformer.generar_prompt(tendencia)
        estado = "✅ SEGURO" if seguro else "🔒 PROTEGIDO"
        print(f"{estado} | '{tendencia}'")
        print(f"         → {prompt}\n")
