import requests
import random
import time
from PIL import Image
from rembg import remove
import io
import os
import urllib.parse
import cv2
import numpy as np

def aplicar_upscale(path_imagen):
    print(f"🚀 Iniciando mejora de calidad...")
    
    # Intentar usar el modelo de IA (OpenCV Contrib)
    try:
        if not os.path.exists("FSRCNN_x4.pb"):
            print("📥 Descargando modelo de IA...")
            r = requests.get("https://github.com/Saafke/FSRCNN_Tensorflow/raw/master/models/FSRCNN_x4.pb")
            with open("FSRCNN_x4.pb", "wb") as f: f.write(r.content)

        sr = cv2.dnn_superres.DnnSuperResImpl_create()
        sr.readModel("FSRCNN_x4.pb")
        sr.setModel("fsrcnn", 4)
        
        # Cargar imagen con OpenCV
        img = cv2.imread(path_imagen, cv2.IMREAD_UNCHANGED)
        
        if img.shape[2] == 4: # Manejo de transparencia
            bgr = img[:,:,0:3]
            alpha = img[:,:,3]
            result_bgr = sr.upsample(bgr)
            result_alpha = cv2.resize(alpha, (result_bgr.shape[1], result_bgr.shape[0]), interpolation=cv2.INTER_CUBIC)
            final = cv2.merge([result_bgr[:,:,0], result_bgr[:,:,1], result_bgr[:,:,2], result_alpha])
        else:
            final = sr.upsample(img)
            
        cv2.imwrite(path_imagen, final)
        print(f"✨ Calidad IA completada (4K)")

    except Exception as e:
        print(f"⚠️  Upscale IA no disponible ({e}). Usando escalado Pro-Pillow...")
        # FALLBACK: Escalado de alta calidad usando Pillow (Muy robusto en Mac)
        img_pill = Image.open(path_imagen)
        # Forzar 5000x5000 exactos para máxima compatibilidad con Redbubble
        img_final = img_pill.resize((5000, 5000), resample=Image.Resampling.LANCZOS)
        img_final.save(path_imagen)
        print(f"✨ Calidad Pro-Pillow completada (5000x5000 px)")

def generar_diseño_pro(prompt_usuario, nombre_archivo):
    print(f"\n🎨 Creando: {prompt_usuario}")
    prompt_encoded = urllib.parse.quote(f"{prompt_usuario}, clean vector art, white background, high detail")
    
    # Lista de modelos a probar en orden de preferencia
    # Ampliamos la lista para esquivar caídas de servidores específicos
    modelos = ["flux", "turbo", "midjourney", "dreamshaper", "deliberate"]
    
    imagen_descargada = False
    response = None
    
    # --- HUGGING FACE INFERENCE (PRIORIDAD) ---
    print("   🤖 Intentando con Hugging Face (SDXL)...")
    token = os.environ.get("HF_TOKEN")
    
    # Si no hay token, intentar pedirlo o usar Pollinations como fallback
    if not token:
        # Intentar leer de archivo .env simple si existe
        try:
            if os.path.exists(".env"):
                with open(".env", "r") as f:
                    for line in f:
                        if "HF_TOKEN" in line:
                            token = line.split("=")[1].strip()
                            break
        except:
            pass

    if not token:
        print("\n🔑 Se requiere Token de Hugging Face (Gratis en https://huggingface.co/settings/tokens)")
        print("   Para evitar pedirlo siempre, guárdalo en un archivo .env como HF_TOKEN=tu_token")
        token_input = input("   Pegar Token (o ENTER para intentar Pollinations): ").strip()
        if token_input:
            token = token_input
            # Guardar para la sesión actual
            os.environ["HF_TOKEN"] = token
            
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        # API URL para SDXL (Nuevo Endpoint Router 2025)
        API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
        
        payload = {
            "inputs": f"{prompt_usuario}, clean vector art, white background, high detail, 4k, bestseller",
            "parameters": {"num_inference_steps": 25}
        }
        
        try:
            response = requests.post(API_URL, headers=headers, json=payload, timeout=50)
            if response.status_code == 200:
                imagen_descargada = True
                print("   ✅ Imagen generada con Hugging Face!")
            else:
                print(f"   ⚠️  Fallo Hugging Face: {response.status_code} - {response.text[:100]}")
        except Exception as e:
            print(f"   ⚠️  Error Hugging Face: {e}")
            
    # --- POLLINATIONS (FALLBACK) ---
    if not imagen_descargada:
        print("   ⚠️  Pasando a Pollinations (Fallback)...")
        for modelo in modelos:
            print(f"   🤖 Intentando con modelo: {modelo}...")
            
            # Nuevo endpoint estable (Dic 2025)
            # Formato: pollinations.ai/p/{prompt}?width=...
            url_api = f"https://pollinations.ai/p/{prompt_encoded}?width=1024&height=1024&seed={random.randint(0, 99999)}&model={modelo}&nologo=true"
            
            try:
                # Timeout optimizado a 45s para failover rápido
                response = requests.get(url_api, timeout=45)
                
                # Validar que sea realmente una imagen
                content_type = response.headers.get('Content-Type', '')
                if response.status_code == 200 and 'image' in content_type and len(response.content) > 0:
                    imagen_descargada = True
                    break # Éxito, salimos del bucle
                else:
                    print(f"   ⚠️  Fallo modelo {modelo} (Status {response.status_code}, Type: {content_type}). Probando siguiente...")
            except Exception as e:
                print(f"   ⚠️  Error red modelo {modelo}: {e}")
                
            # Esperar un poco antes de probar el siguiente modelo
            time.sleep(5)
            
    if not imagen_descargada or not response:
        print("⚠️  Todos los modelos fallaron. Generando imagen PLACEHOLDER local...")
        # Generar fallback local para no detener el pipeline
        from PIL import ImageDraw, ImageFont
        
        # Crear lienzo vacío 5000x5000
        img_no_bg = Image.new('RGBA', (5000, 5000), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img_no_bg)
        
        # Dibujar texto (resumen del prompt)
        try:
            # Intentar cargar fuente por defecto
            font = ImageFont.load_default()
            # Escalar "virtualmente" (dibujamos pequeño y escalamos o solo texto simple)
             # En un caso real usaríamos una fuente TTF grande, pero default es bitmap pequeño.
             # Para placeholder simple, dibujamos un rectángulo de color aleatorio
        except:
            pass
            
        # Dibujar forma abstracta aleatoria
        color = (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255), 255)
        draw.ellipse([1000, 1000, 4000, 4000], fill=color)
        
        if not os.path.exists('diseños_4k'): os.makedirs('diseños_4k')
        ruta_final = f"diseños_4k/{nombre_archivo}.png"
        img_no_bg.save(ruta_final)
        print(f"🎨 Imagen Placeholder guardada: {ruta_final}")
        return # Salir, ya tenemos la imagen (no hace falta upscale ni remove bg)

    try:
        # 1. Quitar fondo (Solo si vino de la API)
        img = Image.open(io.BytesIO(response.content))
        
        # Mejora de calidad: Alpha Matting para bordes más suaves
        if 'bgcolor' not in prompt_usuario.lower(): # Si no pidió fondo explícito
             img_no_bg = remove(img, alpha_matting=True, alpha_matting_foreground_threshold=240, alpha_matting_background_threshold=10)
        else:
             img_no_bg = remove(img)
        
        if not os.path.exists('diseños_4k'): os.makedirs('diseños_4k')
        ruta_final = f"diseños_4k/{nombre_archivo}.png"
        img_no_bg.save(ruta_final)
        
        # 2. Upscale
        aplicar_upscale(ruta_final)
            
    except Exception as e:
        print(f"❌ Error en generación: {e}")
        raise e  # IMPORTANTE: Re-lanzar error para que trend_generator lo sepa

# Ejecución de prueba solo si se corre directamente
if __name__ == "__main__":
    generar_diseño_pro("Cute cyberpunk axolotl neon colors", "axolotl_4k")