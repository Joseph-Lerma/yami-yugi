# interfazj.py - LANZADOR OFICIAL (Consola o GUI)

import argparse

def main():
    parser = argparse.ArgumentParser(description="YAMI-YUGI FM - Proyecto IA Univalle")
    parser.add_argument("--consola", action="store_true", help="Usar versión por consola")
    args = parser.parse_args()

    if args.consola:
        print("=== MODO CONSOLA ACTIVADO ===")
        # Importar desde main.py que contiene el juego en consola
        from main import jugar_partida_fm
        jugar_partida_fm()
    else:
        print("=== INICIANDO GUI ===")
        # Importar la GUI moderna que te generé (gui.py)
        from gui import main as gui_main
        gui_main()

if __name__ == "__main__":
    main()
