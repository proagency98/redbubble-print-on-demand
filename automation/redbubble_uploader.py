"""
🤖 AutoPOD Redbubble Uploader
Automatización de login y subida masiva usando Playwright
"""
from playwright.sync_api import sync_playwright
import os
import time
import json
from pathlib import Path

class RedbubbleUploader:
    """Automatizador de subidas a Redbubble con login persistente"""
    
    def __init__(self, headless=False):
        self.headless = headless
        self.session_file = "redbubble_session.json"
        self.base_url = "https://www.redbubble.com"
        
    def guardar_sesion(self, context):
        """Guarda cookies y storage state para login persistente"""
        context.storage_state(path=self.session_file)
        print("✅ Sesión guardada en", self.session_file)
    
    def cargar_sesion(self, context):
        """Carga sesión guardada si existe"""
        if os.path.exists(self.session_file):
            # La sesión se carga al crear el contexto
            return True
        return False
    
    def login_interactivo(self, page):
        """
        Login manual - el usuario hace login y luego presiona ENTER
        """
        print("\n" + "="*70)
        print("🔐 LOGIN MANUAL REQUERIDO")
        print("="*70)
        print("\n📋 INSTRUCCIONES:")
        print("1. Se abrirá el navegador en la página de login de Redbubble")
        print("2. Haz login manualmente con tus credenciales")
        print("3. Una vez dentro, vuelve a esta terminal")
        print("4. Presiona ENTER para continuar...")
        print("\n" + "="*70)
        
        page.goto(f"{self.base_url}/auth/login")
        
        # Esperar que el usuario haga login
        input("\n⏸️  Presiona ENTER cuando hayas hecho login... ")
        
        # Verificar que estamos logueados buscando elementos clave
        # URLs de éxito pueden variar, mejor buscar el avatar o menú de usuario
        print("🔍 Verificando estado del login...")
        
        # Esperar un momento por si hay redirecciones
        page.wait_for_timeout(3000)
        
        # Selectores que indican que el usuario está logueado
        selectores_login_exitoso = [
            "#user-menu-button",           # Botón de menú de usuario
            "a[href*='/portfolio']",       # Enlace al portfolio
            "img[alt*='avatar']",          # Avatar de usuario
            ".user-avatar",                # Clase común de avatar
            "[data-testid='user-menu']"    # Test ID de menú
        ]
        
        is_logged_in = False
        for selector in selectores_login_exitoso:
            if page.query_selector(selector):
                is_logged_in = True
                break
        
        # Si sigue fallando, permitimos continuar bajo responsabilidad del usuario
        if not is_logged_in:
            if "login" in page.url.lower():
                print("⚠️  La URL todavía indica 'login', pero intentaremos continuar.")
                # Opción de reintentar manual
                confirm = input("¿Estás seguro de que ya iniciaste sesión? (s/n): ").lower()
                if confirm != 's':
                    print("❌ Login cancelado por el usuario.")
                    return False
            else:
                print("⚠️  No detecté el avatar, pero la URL parece correcta. Continuando...")
        
        print("✅ Login detectado/confirmado!")
        return True
    
    def upload_design(self, page, imagen_path, titulo, descripcion, tags):
        """
        Sube un diseño a Redbubble
        
        Args:
            page: Página de Playwright
            imagen_path: Ruta absoluta a la imagen
            titulo: Título del diseño
            descripcion: Descripción del producto
            tags: Lista de tags (strings)
        """
        print(f"\n📤 Subiendo: {titulo}")
        print(f"   Imagen: {os.path.basename(imagen_path)}")
        
        try:
            # Ir a la página de upload
            page.goto(f"{self.base_url}/portfolio/images/new")
            page.wait_for_load_state("networkidle")
            
            # Esperar el input de archivo
            print("   ⏳ Esperando selector de archivo...")
            file_input = page.wait_for_selector('input[type="file"]', timeout=10000)
            
            # Subir archivo
            print("   📁 Subiendo imagen...")
            file_input.set_input_files(imagen_path)
            
            # Esperar a que la imagen se procese
            print("   ⚙️  Procesando imagen...")
            time.sleep(5)  # Dar tiempo a que se suba
            
            # Rellenar título
            print("   ✏️  Rellenando información...")
            titulo_input = page.wait_for_selector('[name="title"], [placeholder*="title" i]', timeout=5000)
            titulo_input.fill(titulo)
            
            # Rellenar descripción
            desc_selector = '[name="description"], textarea[placeholder*="description" i]'
            if page.query_selector(desc_selector):
                page.fill(desc_selector, descripcion)
            
            # Agregar tags
            tags_input_selector = '[placeholder*="tag" i], [name*="tag"]'
            if page.query_selector(tags_input_selector):
                for tag in tags:
                    page.fill(tags_input_selector, tag)
                    page.keyboard.press("Enter")
                    time.sleep(0.5)
            
            # Esperar un poco antes de continuar
            time.sleep(2)
            
            # Buscar y clickear botón de submit/publish
            # Las siguientes son opciones comunes en Redbubble
            posibles_botones = [
                'button:has-text("Publish")',
                'button:has-text("Save")',
                'button:has-text("Upload")',
                'button[type="submit"]'
            ]
            
            boton_encontrado = False
            for selector in posibles_botones:
                if page.query_selector(selector):
                    print(f"   🖱️  Publicando diseño...")
                    page.click(selector)
                    boton_encontrado = True
                    break
            
            if not boton_encontrado:
                print("   ⚠️  No se encontró botón de publicar - revisa manualmente")
                input("   Presiona ENTER cuando hayas publicado...")
            
            # Esperar confirmación
            time.sleep(3)
            print("   ✅ Diseño subido!")
            return True
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False
    
    def subir_batch(self, carpeta_diseños, generar_metadata=True):
        """
        Sube todos los diseños de una carpeta
        
        Args:
            carpeta_diseños: Ruta a la carpeta con los diseños
            generar_metadata: Si True, genera títulos/descripciones automáticas
        """
        with sync_playwright() as p:
            # Lanzar navegador
            print("\n🌐 Iniciando navegador...")
            browser = p.chromium.launch(headless=self.headless)
            
            # Crear contexto con sesión guardada si existe
            context_options = {}
            if os.path.exists(self.session_file):
                context_options["storage_state"] = self.session_file
                print("📂 Cargando sesión guardada...")
            
            context = browser.new_context(**context_options)
            page = context.new_page()
            
            # Login si es necesario
            page.goto(self.base_url)
            time.sleep(2)
            
            if "login" in page.url.lower() or not os.path.exists(self.session_file):
                if not self.login_interactivo(page):
                    print("❌ Login fallido. Abortando.")
                    browser.close()
                    return
                
                # Guardar sesión después del login
                self.guardar_sesion(context)
            else:
                print("✅ Sesión activa encontrada")
            
            # Obtener lista de imágenes
            carpeta = Path(carpeta_diseños)
            imagenes = list(carpeta.glob("*.png")) + list(carpeta.glob("*.jpg"))
            
            print(f"\n📊 Encontradas {len(imagenes)} imágenes para subir")
            
            if len(imagenes) == 0:
                print("❌ No se encontraron imágenes en la carpeta")
                browser.close()
                return
            
            # Subir cada imagen
            exitosos = 0
            fallidos = 0
            
            for i, imagen_path in enumerate(imagenes, 1):
                nombre = imagen_path.stem.replace("_", " ").title()
                
                # Buscar archivo JSON de metadata asociado
                json_path = imagen_path.with_suffix('.json')
                
                if json_path.exists():
                    try:
                        with open(json_path, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                            print(f"\n📄 Metadata encontrada para: {nombre}")
                            titulo = metadata.get('title', nombre)
                            descripcion = metadata.get('description', f"Design: {nombre}")
                            tags = metadata.get('tags', [])
                    except Exception as e:
                        print(f"⚠️  Error leyendo JSON: {e}, usando default")
                        metadata = None
                else:
                    metadata = None

                # Si no hay JSON, usar lógica anterior
                if not metadata:
                    if generar_metadata:
                        titulo = f"{nombre} - Premium Design"
                        descripcion = f"Original {nombre} design. Perfect for t-shirts, stickers, and more!"
                        tags = ["art", "design", "trending", "unique", "cool"]
                    else:
                        # Para versión manual
                        print(f"\n📝 Diseño {i}/{len(imagenes)}: {nombre}")
                        titulo = input("   Título: ") or nombre
                        descripcion = input("   Descripción: ") or f"Design: {nombre}"
                        tags_input = input("   Tags (separados por coma): ")
                        tags = [t.strip() for t in tags_input.split(",")] if tags_input else []
                
                # Subir
                if self.upload_design(page, str(imagen_path.absolute()), titulo, descripcion, tags):
                    exitosos += 1
                else:
                    fallidos += 1
                
                # Delay entre uploads
                if i < len(imagenes):
                    delay = 10
                    print(f"   ⏳ Esperando {delay}s antes del siguiente...")
                    time.sleep(delay)
            
            # Resumen
            print(f"\n{'='*70}")
            print(f"🎉 PROCESO COMPLETADO")
            print(f"{'='*70}")
            print(f"✅ Exitosos: {exitosos}/{len(imagenes)}")
            print(f"❌ Fallidos: {fallidos}/{len(imagenes)}")
            print(f"{'='*70}\n")
            
            browser.close()

# --- USO ---
if __name__ == "__main__":
    print("🤖 AutoPOD Redbubble Uploader v1.1\n")
    
    # IMPORTANTE: headless=False para ver el proceso y hacer login
    uploader = RedbubbleUploader(headless=False)
    
    # Ruta relativa correcta desde la carpeta 'automation' hacia 'image-generator/diseños_4k'
    ruta_base = Path(__file__).parent.parent 
    CARPETA_DISEÑOS = ruta_base / "image-generator" / "diseños_4k"
    
    AUTO_METADATA = True 
    
    print(f"📂 Carpeta objetivo: {CARPETA_DISEÑOS}")
    
    if not CARPETA_DISEÑOS.exists():
        print(f"❌ Error: La carpeta no existe. Genera diseños primero.")
    else:
        uploader.subir_batch(str(CARPETA_DISEÑOS), generar_metadata=AUTO_METADATA)
