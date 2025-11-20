# algoritmo_minimax.py - IA PARA SISTEMA FM

from acciones import acciones_posibles, aplicar_accion_silenciosa
from math import inf

def evaluar_estado_fm(estado):
    """
    ✅ EVALUACIÓN MEJORADA para sistema FM:
    - Considera LP, monstruos en campo, y potencial de fusión
    - Tiene en cuenta Guardian Stars
    """
    score = 0

    # 1. DIFERENCIA DE LP (muy importante)
    score += (estado.lp_ia - estado.lp_jugador) * 1.0

    # 2. MONSTRUOS EN CAMPO (con bonus por Guardian Stars)
    if estado.campo_ia:
        # Bonus si el monstruo tiene ventaja de Guardian Star
        bonus_guardian = 0
        if estado.campo_jugador:
            from cartas import GUARDIAN_STARS
            if GUARDIAN_STARS.get(estado.campo_ia.base.guardian_star) == estado.campo_jugador.base.guardian_star:
                bonus_guardian = 200
        
        if estado.campo_ia.modo == "ataque":
            score += (estado.campo_ia.base.ataque + bonus_guardian) * 1.5
        else:
            score += estado.campo_ia.base.defensa * 1.2

    if estado.campo_jugador:
        bonus_guardian = 0
        if estado.campo_ia:
            from cartas import GUARDIAN_STARS
            if GUARDIAN_STARS.get(estado.campo_jugador.base.guardian_star) == estado.campo_ia.base.guardian_star:
                bonus_guardian = 200
        
        if estado.campo_jugador.modo == "ataque":
            score -= (estado.campo_jugador.base.ataque + bonus_guardian) * 1.5
        else:
            score -= estado.campo_jugador.base.defensa * 1.2

    # 3. CARTAS EN MANO (potencial de fusión)
    score += len(estado.mano_ia) * 50
    score -= len(estado.mano_jugador) * 50

    # 4. POTENCIAL DE FUSIÓN
    score += contar_fusiones_posibles(estado.mano_ia) * 150
    score -= contar_fusiones_posibles(estado.mano_jugador) * 150

    return score

def contar_fusiones_posibles(mano):
    """Cuenta cuántas fusiones son posibles en la mano"""
    from cartas import fusionar, CARTAS_POR_NOMBRE
    total = 0
    for i in range(len(mano)):
        for j in range(i + 1, len(mano)):
            if fusionar(mano[i], mano[j], CARTAS_POR_NOMBRE):
                total += 1
    return total

def minimax_fm(estado, profundidad, alfa, beta, maximizando):
    """Minimax adaptado al sistema FM"""
    # Condición de terminación
    if profundidad == 0 or estado.esta_terminado():
        return evaluar_estado_fm(estado), None

    # Obtener acciones posibles
    acciones = acciones_posibles(estado)
    if not acciones:
        return evaluar_estado_fm(estado), None

    if maximizando:  # IA
        mejor_score = -inf
        mejor_accion = None
        
        for accion in acciones:
            # Usar versión silenciosa para no mostrar output
            nuevo = aplicar_accion_silenciosa(estado, accion)
            score, _ = minimax_fm(nuevo, profundidad - 1, alfa, beta, False)
            
            if score > mejor_score:
                mejor_score = score
                mejor_accion = accion
            
            alfa = max(alfa, score)
            if beta <= alfa:
                break
        
        return mejor_score, mejor_accion
    
    else:  # Jugador
        peor_score = inf
        peor_accion = None
        
        for accion in acciones:
            nuevo = aplicar_accion_silenciosa(estado, accion)
            score, _ = minimax_fm(nuevo, profundidad - 1, alfa, beta, True)
            
            if score < peor_score:
                peor_score = score
                peor_accion = accion
            
            beta = min(beta, score)
            if beta <= alfa:
                break
        
        return peor_score, peor_accion

def elegir_mejor_accion(estado, profundidad=2):
    """Interfaz para que la IA elija acción"""
    _, accion = minimax_fm(estado, profundidad, -inf, inf, True)
    return accion