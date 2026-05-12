"""
main.py — Archivo orquestador de Ruta Óptima
Punto de entrada principal del sistema
"""

import sys
import os

# Asegurar que el directorio raíz esté en el path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from Backend.database import crear_tablas


def main():
    """Inicializa el sistema y lanza la interfaz gráfica."""
    print("=" * 50)
    print("  🗺️  RUTA ÓPTIMA — Sistema de Rutas de Entrega")
    print("=" * 50)

    # Paso 1: Inicializar base de datos
    print("\n[1/2] Inicializando base de datos SQLite...")
    try:
        crear_tablas()
        print("      ✅ Base de datos lista.")
    except Exception as e:
        print(f"      ❌ Error en base de datos: {e}")
        sys.exit(1)

    # Paso 2: Lanzar interfaz gráfica
    print("[2/2] Cargando interfaz gráfica Tkinter...\n")
    try:
        from Frontend.interfaz import iniciar
        iniciar()
    except ImportError as e:
        print(f"❌ Error al importar módulos: {e}")
        print("   Asegúrate de tener instaladas las dependencias:")
        print("   pip install pillow openpyxl")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error al iniciar la aplicación: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
