# algoritmo_minimax.py - Minimax (alfabeta) integrado con acciones/estado corregidos

from math import inf
from acciones import acciones_posibles, aplicar_accion_simulada
# opcional: importar configuraciones si quieres un valor por defecto de profundidad
# from configuraciones import PROFUNDIDAD_MINIMAX

# ------------------ Evaluación (heurística) ------------------
def evaluar_estado_fm(estado):
    """
    Heurística general:
      - diferencia de LP (fuerte)
      - valor de monstruos en campo (ATK o DEF según modo)
      - control de zonas ocupadas
      - tamaño de mano
      - potencial de fusión (conteo simple)
    Diseñada para tolerar distintos tipos/representaciones de cartas en 'mano' y 'campo'.
    """
    score = 0.0

    # 1) diferencia de LP: IA positivo
    score += (estado.lp_ia - estado.lp_jugador) * 1.0

    # helper para extraer stats de un "slot" que puede ser distintos tipos
    def slot_attack_value(slot):
        if slot is None:
            return 0
        # slot puede ser MonstruoEnCampo (base + modo) o CartaEnJuego
        try:
            modo = getattr(slot, "modo", None) or getattr(slot, "base", None) and getattr(slot.base, "modo", None)
        except Exception:
            modo = None
        try:
            atk = getattr(slot.base, "ataque", None) or getattr(slot, "ataque", 0)
            defe = getattr(slot.base, "defensa", None) or getattr(slot, "defensa", 0)
        except Exception:
            # fallback
            atk = getattr(slot, "ataque", 0)
            defe = getattr(slot, "defensa", 0)

        if modo == "defensa":
            return defe * 0.9
        return atk

    # 2) sumar monstruos en campo (IA positivo, jugador negativo)
    campo_ia = getattr(estado, "campo_ia", [])
    campo_j = getattr(estado, "campo_jugador", [])

    suma_ia = sum(slot_attack_value(s) for s in campo_ia if s)
    suma_j  = sum(slot_attack_value(s) for s in campo_j if s)
    score += (suma_ia - suma_j) * 1.2

    # 3) control de zonas
    ocup_ia = sum(1 for s in campo_ia if s)
    ocup_j  = sum(1 for s in campo_j if s)
    score += (ocup_ia - ocup_j) * 120

    # 4) cartas en mano (potencial)
    mano_ia = getattr(estado, "mano_ia", [])
    mano_j  = getattr(estado, "mano_jugador", [])
    score += len(mano_ia) * 40
    score -= len(mano_j) * 40

    # 5) potencial de fusión (heurística simple: cuántos pares posibles)
    score += contar_fusiones_posibles(mano_ia) * 120
    score -= contar_fusiones_posibles(mano_j) * 120

    return score

def contar_fusiones_posibles(mano):
    """
    Intentamos contar pares que aparentan ser fusionables.
    Para evitar dependencia fuerte con 'cartas.py', simplemente contamos
    pares donde ambos objetos tengan 'base' (o atributos compatibles).
    """
    total = 0
    n = len(mano)
    for i in range(n):
        for j in range(i+1, n):
            a, b = mano[i], mano[j]
            # heurística: si ambos tienen atributo 'tipo' o 'base' con 'tipo', consideramos
            try:
                tipo_a = getattr(getattr(a, "base", a), "tipo", None)
                tipo_b = getattr(getattr(b, "base", b), "tipo", None)
                if tipo_a and tipo_b and tipo_a == tipo_b:
                    # posible fusión (relajada) — no garantizada
                    total += 1
            except Exception:
                continue
    return total

# ------------------ Ordenamiento simple de acciones ------------------
def score_accion_para_orden(accion, estado):
    """
    Score heurístico simple para priorizar acciones en expansión:
      - atacar directo > atacar a monstruo que se destruye > jugar carta alta ATK
      - fusiones > cambiar modo > pasar al final
    """
    t = accion.tipo
    p = accion.params or {}
    if t == "atacar":
        za = p.get("zona_atacante")
        zo = p.get("zona_objetivo")
        # ataque directo muy valioso
        if zo is None:
            return 10000
        # estimación: diferencia ATK - DEF
        try:
            atacante = (estado.campo_ia if estado.turno == "ia" else estado.campo_jugador)[za]
            defensor  = (estado.campo_jugador if estado.turno == "ia" else estado.campo_ia)[zo]
            atk = getattr(atacante.base if hasattr(atacante, "base") else atacante, "ataque", 0)
            defv = getattr(defensor.base if hasattr(defensor, "base") else defensor, "defensa", None)
            if defv is None:
                defv = getattr(defensor.base if hasattr(defensor, "base") else defensor, "ataque", 0)
            return 800 + (atk - defv)
        except Exception:
            return 800
    if t == "jugar":
        carta = p.get("carta")
        try:
            atk = getattr(carta.base if hasattr(carta, "base") else carta, "ataque", 0)
            return 500 + atk
        except Exception:
            return 500
    if t == "fusionar":
        return 300
    if t == "cambiar_modo":
        return 100
    if t == "pasar":
        return -1000
    return 0

# ------------------ Minimax con alfa-beta ------------------
def minimax_fm(estado, profundidad, alfa, beta, maximizando):
    """
    Minimax con poda alfa-beta. Se usa aplicar_accion_simulada para no producir efectos reales.
    """
    # Terminal o profundidad alcanzada
    if profundidad == 0 or estado.esta_terminado():
        return evaluar_estado_fm(estado), None

    acciones = acciones_posibles(estado)
    if not acciones:
        return evaluar_estado_fm(estado), None

    # ordenar acciones por heurística para mejorar poda
    acciones = sorted(acciones, key=lambda a: score_accion_para_orden(a, estado), reverse=True)

    if maximizando:
        mejor_val = -inf
        mejor_acc = None
        for acc in acciones:
            estado_sim = aplicar_accion_simulada(estado, acc)
            val, _ = minimax_fm(estado_sim, profundidad - 1, alfa, beta, False)
            if val > mejor_val:
                mejor_val = val
                mejor_acc = acc
            alfa = max(alfa, val)
            if beta <= alfa:
                break
        return mejor_val, mejor_acc
    else:
        peor_val = inf
        peor_acc = None
        for acc in acciones:
            estado_sim = aplicar_accion_simulada(estado, acc)
            val, _ = minimax_fm(estado_sim, profundidad - 1, alfa, beta, True)
            if val < peor_val:
                peor_val = val
                peor_acc = acc
            beta = min(beta, val)
            if beta <= alfa:
                break
        return peor_val, peor_acc

# ------------------ Interfaz pública ------------------
def elegir_mejor_accion(estado, profundidad=2):
    """
    Devuelve la mejor acción para el estado dado.
    Detecta si el turno actual corresponde a la IA (maximizamos)
    o al jugador (minimizamos). Por convención la IA debe llamar a esta
    función cuando sea su turno.
    """
    maximizando = True if estado.turno == "ia" else False
    _, accion = minimax_fm(estado, profundidad, -inf, inf, maximizando)
    return accion
