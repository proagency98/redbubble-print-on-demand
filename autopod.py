#!/usr/bin/env python3
"""
🎯 AutoPOD Master Script
Pipeline completo: Tendencias → Generación → Upload
"""
from os import mkdir
import os
import sys
import subprocess
from pathlib import Path

def print_header(title):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")

def ejecutar_generacion(num_diseños=3):
    """Ejecuta el generador de tendencias"""
    print_header("📸 FASE 1: GENERACIÓN DE DISEÑOS")
    
    script_path = Path(__file__).parent / "image-generator" / "trend_generator.py"
    
    # Modificar temporalmente el número de diseños
    with open(script_path, 'r') as f:
        content = f.read()
    
    # Backup
    original_content = content
    
    # Modificar
    content = content.replace(
        'NUMERO_DE_DISEÑOS = 3',
        f'NUMERO_DE_DISEÑOS = {num_diseños}'
    )
    
    with open(script_path, 'w') as f:
        f.write(content)
    
    # Ejecutar
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(script_path.parent),
            check=True
        )
        print("\n✅ Generación completada!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error en generación: {e}")
        return False
    finally:
        # Restaurar
        with open(script_path, 'w') as f:
            f.write(original_content)
    
    return True

def ejecutar_upload():
    """Ejecuta el uploader de Redbubble"""
    print_header("📤 FASE 2: SUBIDA A REDBUBBLE")
    
    script_path = Path(__file__).parent / "automation" / "redbubble_uploader.py"
    
    print("⚠️  NOTA: Necesitarás hacer login manualmente la primera vez\n")
    input("Presiona ENTER para continuar o Ctrl+C para cancelar...")
    
    try:
        # Verificar que playwright esté instalado
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"],
                      check=True, capture_output=True)
    except:
        print("⚠️  Instalando Playwright...")
        subprocess.run([sys.executable, "-m", "pip", "install", "playwright"],
                      check=True)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"],
                      check=True)
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(script_path.parent),
            check=True
        )
        print("\n✅ Upload completado!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error en upload: {e}")
        return False
    except KeyboardInterrupt:
        print("\n⚠️  Upload cancelado por el usuario")
        return False
    
    return True

def mostrar_menu():
    """Menú interactivo"""
    print_header("🚀 AutoPOD Spain - Master Control")
    
    print("Selecciona una opción:\n")
    print("  1. Generar diseños (solo generación)")
    print("  2. Subir diseños existentes (solo upload)")
    print("  3. Pipeline completo (generar + subir)")
    print("  4. Ver estadísticas")
    print("  0. Salir\n")
    
    opcion = input("👉 Opción: ").strip()
    return opcion

def ver_estadisticas():
    """Muestra estadísticas de diseños"""
    print_header("📊 ESTADÍSTICAS")
    
    carpeta = Path(__file__).parent / "image-generator" / "diseños_4k"
    
    if not carpeta.exists():
        # Crear carpeta si no existe
        
        mkdir(carpeta)
        print("📁 Carpeta 'diseños_4k' creada")
    
    diseños = list(carpeta.glob("*.png"))
    total_size = sum(d.stat().st_size for d in diseños)
    
    print(f"📁 Carpeta: {carpeta}")
    print(f"🖼️  Total de diseños: {len(diseños)}")
    print(f"💾 Tamaño total: {total_size / 1024 / 1024:.2f} MB")
    print(f"📐 Tamaño promedio: {total_size / len(diseños) / 1024 / 1024:.2f} MB" if diseños else "N/A")
    
    if diseños:
        print(f"\n📋 Últimos 5 diseños:")
        for design in sorted(diseños, key=lambda x: x.stat().st_mtime, reverse=True)[:5]:
            size_mb = design.stat().st_size / 1024 / 1024
            print(f"   • {design.name} ({size_mb:.2f} MB)")

def main():
    """Función principal"""
    while True:
        opcion = mostrar_menu()
        
        if opcion == "1":
            num = input("\n¿Cuántos diseños generar? (default: 3): ").strip()
            num = int(num) if num.isdigit() else 3
            ejecutar_generacion(num)
            input("\nPresiona ENTER para continuar...")
            
        elif opcion == "2":
            ejecutar_upload()
            input("\nPresiona ENTER para continuar...")
            
        elif opcion == "3":
            num = input("\n¿Cuántos diseños generar? (default: 3): ").strip()
            num  = int(num) if num.isdigit() else 3
            
            if ejecutar_generacion(num):
                continuar = input("\n¿Continuar con el upload? (s/N): ").lower()
                if continuar == 's':
                    ejecutar_upload()
            
            input("\nPresiona ENTER para continuar...")
            
        elif opcion == "4":
            ver_estadisticas()
            input("\nPresiona ENTER para continuar...")
            
        elif opcion == "0":
            print("\n👋 ¡Hasta luego!\n")
            break
        else:
            print("\n❌ Opción inválida")
            input("Presiona ENTER para continuar...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Proceso interrumpido. ¡Hasta luego!\n")
        sys.exit(0)
