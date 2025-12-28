# 🚀 AutoPOD Spain - Sistema de Print on Demand Automatizado

Sistema completamente automatizado de **0€ de inversión** para generar y vender diseños en plataformas POD como Redbubble.

## 📋 Características

✅ **Detección de Tendencias**: Captura trending searches de Google Trends España en tiempo real  
✅ **Protección Anti-Copyright**: Transforma automáticamente términos peligrosos en conceptos artísticos seguros  
✅ **Generación IA**: Crea arte digital con Pollinations.ai (modelo Flux)  
✅ **Fondo Transparente**: Eliminación automática de fondos con rembg  
✅ **Upscaling 4K**: Escalado a 4096px con Pillow LANCZOS (300 DPI para impresión)  
✅ **Subida Automatizada**: Script de Playwright para upload masivo a Redbubble con login persistente

---

## 🛠️ Instalación

### 1. Requisitos del Sistema
- **macOS** (Apple Silicon recomendado)
- **Python 3.13**
- Conexión a internet

### 2. Instalar Dependencias

```bash
# Opción A: Usar requirements.txt
pip3 install -r requirements.txt

# Opción B: Instalación manual
pip3 install playwright pytrends requests Pillow rembg opencv-python-headless numpy pandas
```

### 3. Instalar Navegadores de Playwright

```bash
python3 -m playwright install chromium
```

---

## 📂 Estructura del Proyecto

```
redbubble-print-on-demand/
├── image-generator/
│   ├── generator.py              # Motor de generación de imágenes
│   ├── trend_generator.py        # Captura de tendencias + generación
│   └── prompt_transformer.py     # Protección anti-copyright
├── automation/
│   └── redbubble_uploader.py     # Automatización de subida a Redbubble
├── diseños_4k/                   # Carpeta de salida (se crea automáticamente)
├── requirements.txt
└── README.md
```

---

## 🎯 Uso

### **Opción 1: Generación Manual (Conceptos Personalizados)**

```bash
cd image-generator
python3 generator.py
```

Edita `generator.py` para cambiar los conceptos:

```python
# Dentro de generator.py al final:
generar_diseño_pro("Cute cyberpunk cat neon", "cat_neon_4k")
```

---

### **Opción 2: Generación Automática con Tendencias (RECOMENDADO)**

```bash
cd image-generator
python3 trend_generator.py
```

**Configuración** (edita `trend_generator.py`):

```python
NUMERO_DE_DISEÑOS = 5        # Cantidad de diseños a generar
USAR_GOOGLE_TRENDS = True    # True = tendencias reales | False = manual
```

**¿Qué hace?**
1. Consulta Google Trends España
2. Aplica protección anti-copyright automáticamente
3. Genera prompts artísticos seguros
4. Crea imágenes 4K con fondo transparente
5. Guarda en `diseños_4k/`

---

### **Opción 3: Subida Automática a Redbubble**

```bash
cd automation
python3 redbubble_uploader.py
```

**Primera vez:**
1. Se abrirá un navegador
2. Haz login manualmente en Redbubble
3. Vuelve a la terminal y presiona ENTER
4. La sesión se guardará para futuras ejecuciones

**Siguientes veces:**
- El script cargará la sesión guardada automáticamente
- No necesitas hacer login de nuevo (hasta que expire)

**Configuración**:

```python
CARPETA_DISEÑOS = "../diseños_4k"
AUTO_METADATA = True  # True = títulos/descripciones automáticas
```

---

## 🛡️ Sistema Anti-Copyright

El `PromptTransformer` detecta y transforma automáticamente:

| Input Peligroso | Output Seguro |
|----------------|---------------|
| "iPhone 15 Pro" | sleek modern phone technology |
| "Shakira nueva canción" | music notes melody waves |
| "Real Madrid" | soccer ball dynamic action |
| "Netflix serie" | cozy movie night vibes |

**Categorías protegidas:**
- Marcas registradas (Nike, Apple, Netflix...)
- Nombres de celebrities
- Equipos deportivos
- Logos corporativos

---

## ⚙️ Configuración Avanzada

### Ajustar Calidad de Upscaling

En `generator.py`:

```python
# Cambiar el factor de escalado
img_final = img_pill.resize((ancho * 4, alto * 4), ...)  # x4 = 4K
# Para 8K: (ancho * 8, alto * 8)
```

### Cambiar Modelo de IA

```python
url_api = f"https://image.pollinations.ai/prompt/{prompt}?model=flux"
# Otros modelos disponibles: "turbo", "flux-pro", "flux-realism"
```

### Personalizar Estilos Artísticos

Edita `prompt_transformer.py`:

```python
ESTILOS_VISUALES = [
    "tu estilo personalizado",
    "otro estilo",
    # ...
]
```

---

## 🐛 Troubleshooting

### Error: "module 'cv2' has no attribute 'dnn_superres'"

**Solución**: Este error es esperado en Mac con Python 3.13. El script usará automáticamente el fallback de Pillow (funciona perfectamente).

### Error: "Retry.__init__() got an unexpected keyword argument 'method_whitelist'"

**Solución**:
```bash
pip3 install --upgrade pytrends requests urllib3
```

### Error: "No se encontraron tendencias"

**Causas posibles:**
1. Google Trends bloqueó temporalmente tu IP (usa VPN o espera 10min)
2. Sin conexión a internet

**Solución**: El script usará automáticamente tendencias evergreen como fallback.

### Las imágenes no tienen fondo transparente

Verifica que `rembg` esté instalado:
```bash
pip3 install rembg
```

---

## 📊 Workflow Completo Recomendado

```bash
# 1. Generar diseños con tendencias
cd image-generator
python3 trend_generator.py

# 2. Revisar diseños generados
open diseños_4k/

# 3. (Opcional) Editar manualmente en Photoshop/GIMP

# 4. Subir a Redbubble
cd ../automation
python3 redbubble_uploader.py
```

---

## 🎨 Mejores Prácticas

### Para Máximas Ventas:

1. **Nichos Específicos** > Genéricos
   - ❌ "Nature design"
   - ✅ "Axolotl astronaut cyberpunk neon"

2. **Actualiza Regularmente**
   - Ejecuta `trend_generator.py` diariamente
   - Las tendencias cambian constantemente

3. **Diversifica Estilos**
   - Minimalista, retro, kawaii, cyberpunk...
   - No uses siempre el mismo estilo

4. **Tags Descriptivos en Redbubble**
   - Usa los tags automáticos como base
   - Agrega tags específicos de nicho

5. **Prueba A/B**
   - Genera varias versiones del mismo concepto
   - Diferentes colores/estilos

---

## 📈 Roadmap

- [ ] Integración con más marketplaces (TeePublic, Society6)
- [ ] Sistema de análisis de ventas
- [ ] Auto-publicación en redes sociales
- [ ] Dashboard web para monitoreo
- [ ] Generación de mockups automáticos

---

## ⚖️ Consideraciones Legales

- ✅ Este sistema está diseñado para evitar infracciones de copyright
- ⚠️ Revisa siempre los ToS de cada plataforma
- 🚫 No uses imágenes de terceros
- ✅ Todo el arte es generado por IA (permitido en la mayoría de PODs)

---

## 🤝 Contribuciones

Este es un proyecto personal, pero acepto sugerencias:
- Abre un Issue para reportar bugs
- Propón mejoras vía Pull Request

---

## 📝 Licencia

MIT License - Usa este código como quieras, bajo tu propio riesgo.

---

## 💡 Tips de Emprendedor

1. **Consistencia > Perfección**: Mejor 10 diseños simples a la semana que 1 perfecto al mes
2. **Validación Rápida**: Sube, analiza datos, itera
3. **0€ de Inversión**: No gastes en ads hasta validar el modelo
4. **Automatiza Todo**: Este sistema te ahorra 90% del tiempo manual

---

**¿Preguntas?** Abre un Issue en el repo.

**¡Buena suerte con tu negocio POD! 🚀**
