# main.py - INTERFAZ CON VISIBILIDAD COMPLETA

from estado import GameState
from cartas import TODAS_LAS_CARTAS, CARTAS_POR_NOMBRE, fusionar
from algoritmo_minimax import elegir_mejor_accion
from acciones import acciones_posibles, aplicar_accion
from configuraciones import MAZO_TOTAL, MANO_INICIAL
import random

def mostrar_estado_completo(estado):
    """MUESTRA ESTADO COMPLETO CON VISIBILIDAD TOTAL"""
    print("\n" + "="*70)
    print(f"YU-GI-OH! FM - TURNO: {estado.turno.upper()}")
    print("="*70)
    
    # LP
    print(f" LP - Jugador: {estado.lp_jugador} | IA: {estado.lp_ia}")
    
    # MANOS
    print(f"\n TU MANO ({len(estado.mano_jugador)} cartas):")
    for i, carta in enumerate(estado.mano_jugador, 1):
        modo = f" [{carta.modo}]" if estado.campo_jugador and estado.campo_jugador.id == carta.id else ""
        print(f"   {i}. {carta.base.nombre} (ATK:{carta.base.ataque}/DEF:{carta.base.defensa}){modo}")
    
    print(f"\n MANO IA ({len(estado.mano_ia)} cartas):")
    for i, carta in enumerate(estado.mano_ia, 1):
        modo = f" [{carta.modo}]" if estado.campo_ia and estado.campo_ia.id == carta.id else ""
        print(f"   {i}. {carta.base.nombre} (ATK:{carta.base.ataque}/DEF:{carta.base.defensa}){modo}")
    
    # CAMPOS
    campo_j = estado.campo_jugador
    campo_ia = estado.campo_ia
    
    campo_j_texto = f"{campo_j.base.nombre} [{campo_j.modo}]" if campo_j else "Vacío"
    campo_ia_texto = f"{campo_ia.base.nombre} [{campo_ia.modo}]" if campo_ia else "Vacío"
    
    print(f"\n  CAMPOS - Tu monstruo: {campo_j_texto} | IA: {campo_ia_texto}")
    
    # MAZOS VISIBLES (REQUISITO PRINCIPAL)
    print(f"\n TU DECK FUTURO ({len(estado.deck_jugador)} cartas):")
    for i, carta in enumerate(estado.deck_jugador, 1):
        print(f"   {i}. {carta.nombre} (ATK:{carta.ataque}) - Guardian: {carta.guardian_star}")
    
    print(f"\n DECK FUTURO IA ({len(estado.deck_ia)} cartas):")
    for i, carta in enumerate(estado.deck_ia, 1):
        print(f"   {i}. {carta.nombre} (ATK:{carta.ataque}) - Guardian: {carta.guardian_star}")
    
    # PRÓXIMAS CARTAS A ROBAR (VISIBLES)
    prox_j = estado.obtener_proxima_carta_jugador()
    prox_ia = estado.obtener_proxima_carta_ia()
    
    print(f"\n PRÓXIMAS CARTAS A ROBAR:")
    print(f"   Tú: {prox_j.nombre if prox_j else 'FIN'}")
    print(f"   IA: {prox_ia.nombre if prox_ia else 'FIN'}")

def mostrar_acciones_detalladas(acciones):
    """Muestra acciones con detalles"""
    print(f"\n ACCIONES POSIBLES ({len(acciones)}):")
    
    for i, accion in enumerate(acciones, 1):
        if accion.tipo == "jugar":
            carta = accion.params["carta"]
            print(f"   {i}. JUGAR: {carta.base.nombre} (ATK:{carta.base.ataque})")
        
        elif accion.tipo == "fusionar":
            c1 = accion.params["c1"]
            c2 = accion.params["c2"]
            resultado = fusionar(c1, c2, CARTAS_POR_NOMBRE)
            if resultado:
                print(f"   {i}. Fusionar: {c1.base.nombre} + {c2.base.nombre} = {resultado.base.nombre}")
        
        elif accion.tipo == "cambiar_modo":
            print(f"   {i}. Cambiar modo del monstruo")
        
        elif accion.tipo == "atacar":
            print(f"   {i}. Atacar con monstruo")
        
        elif accion.tipo == "pasar":
            print(f"   {i}. Pasar turno")

def jugar_partida_fm():
    #"""JUEGO PRINCIPAL CON VISIBILIDAD COMPLETA"""
    print(" YU-GI-OH! FORBIDDEN MEMORIES - VERSIÓN UNIVALLE")
    print("="*70)
 
    
    # Crear estado
    estado = GameState()
    
    # Preparar mazos de tamaño exacto
    todas_cartas = TODAS_LAS_CARTAS.copy()
    random.shuffle(todas_cartas)
    
    estado.deck_jugador = todas_cartas[:MAZO_TOTAL]
    estado.deck_ia = todas_cartas[MAZO_TOTAL:MAZO_TOTAL*2]
    
    # Inicializar
    estado.inicializar()
    print(f" Partida iniciada - {MANO_INICIAL} cartas iniciales")
    
    # BUCLE PRINCIPAL
    turno_numero = 1
    while not estado.esta_terminado():
        print(f"\n TURNO {turno_numero}")
        mostrar_estado_completo(estado)
        
        if estado.turno == "jugador":
            # TURNO HUMANO
            print(f"\n TU TURNO - Elige 1 acción:")
            acciones = acciones_posibles(estado)
            mostrar_acciones_detalladas(acciones)
            
            try:
                eleccion = int(input("\n Elige acción (número): ")) - 1
                if 0 <= eleccion < len(acciones):
                    estado = aplicar_accion(estado, acciones[eleccion])
                else:
                    print(" Elección inválida")
                    continue
            except ValueError:
                print(" Ingresa un número válido")
                continue
                
        else:
            # TURNO IA
            print(f"\n TURNO IA - Pensando...")
            accion_ia = elegir_mejor_accion(estado, profundidad=2)
            
            if accion_ia:
                # Mostrar qué hace la IA
                if accion_ia.tipo == "jugar":
                    carta = accion_ia.params["carta"]
                    print(f" IA juega: {carta.base.nombre}")
                elif accion_ia.tipo == "fusionar":
                    c1 = accion_ia.params["c1"]
                    c2 = accion_ia.params["c2"]
                    resultado = fusionar(c1, c2, CARTAS_POR_NOMBRE)
                    if resultado:
                        print(f" IA fusiona: {c1.base.nombre} + {c2.base.nombre}")
                elif accion_ia.tipo == "cambiar_modo":
                    print(f" IA cambia modo")
                elif accion_ia.tipo == "atacar":
                    print(f" IA ataca")
                else:
                    print(f" IA pasa turno")
                
                estado = aplicar_accion(estado, accion_ia)
            else:
                print(" IA pasa turno")
                estado = aplicar_accion(estado, accion_ia)
        
        turno_numero += 1
                                  
    # FINAL
    ganador = estado.obtener_ganador()
    print(f"\n ¡JUEGO TERMINADO!")
    print(f" GANADOR: {ganador.upper()}")
    print(f" LP Finales - Tú: {estado.lp_jugador}, IA: {estado.lp_ia}")

if __name__ == "__main__":
    jugar_partida_fm()