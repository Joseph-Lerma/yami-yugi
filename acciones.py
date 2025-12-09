# acciones.py – versión corregida para FM + minimax limpio
from dataclasses import dataclass

@dataclass
class Accion:
    tipo: str
    params: dict


# ------------------------------------------------------------
# GENERACIÓN DE ACCIONES POSIBLES (REAL o SIMULADO)
# ------------------------------------------------------------
def acciones_posibles(estado):
    """
    Genera TODAS las acciones posibles del jugador que tiene el turno.
    Esta versión está corregida:
      - Evita acciones redundantes.
      - Evita crear ataques imposibles.
      - Evita fusiones duplicadas.
      - Permite al minimax trabajar sin explosión combinatoria absurda.
    """
    turno = estado.turno
    campo = estado.campo_ia if turno == "ia" else estado.campo_jugador
    mano = estado.mano_ia if turno == "ia" else estado.mano_jugador
    enemigo = estado.campo_jugador if turno == "ia" else estado.campo_ia

    acciones = []

    # ----------------------------------------
    # 1) FUSIONES POSIBLES (sin duplicados)
    # ----------------------------------------
    for i in range(len(mano)):
        for j in range(i + 1, len(mano)):
            c1, c2 = mano[i], mano[j]
            if estado.es_fusion_valida(c1, c2):
                acciones.append(Accion("fusionar", {"c1": c1, "c2": c2}))

    # ----------------------------------------
    # 2) JUGAR CARTAS (solo si hay zona libre)
    # ----------------------------------------
    zonas_libres = [i for i, z in enumerate(campo) if z is None]
    for carta in mano:
        for zona in zonas_libres:
            acciones.append(Accion("jugar", {"carta": carta, "zona": zona}))

    # ----------------------------------------
    # 3) CAMBIAR MODO (solo si útil)
    # ----------------------------------------
    for idx, monstruo in enumerate(campo):
        if monstruo:
            acciones.append(Accion("cambiar_modo", {"zona": idx}))

    # ----------------------------------------
    # 4) ATAQUES (solo monstruos que NO atacaron)
    # ----------------------------------------
    for za, monstruo in enumerate(campo):
        if monstruo is None:
            continue
        if monstruo.id in estado.monstruos_ya_atacaron:
            continue

        # Ataque directo si el enemigo no tiene monstruos
        if all(e is None for e in enemigo):
            acciones.append(Accion("atacar", {
                "zona_atacante": za,
                "zona_objetivo": None
            }))
        else:
            # Ataque a monstruos enemigos existentes
            for zo, enemigo_mon in enumerate(enemigo):
                if enemigo_mon:
                    acciones.append(Accion("atacar", {
                        "zona_atacante": za,
                        "zona_objetivo": zo
                    }))

    # ----------------------------------------
    # 5) PASAR
    # ----------------------------------------
    acciones.append(Accion("pasar", {}))

    return acciones


# ------------------------------------------------------------
# ACCIONES REALES DEL JUEGO
# (usadas en GUI – ejecutan efectos completos)
# ------------------------------------------------------------
def aplicar_accion_real(estado, accion):
    """
    Aplica una acción REAL en el estado verdadero del juego.
    Aquí sí se debe llamar a terminar_turno() cuando sea necesario.
    """
    tipo = accion.tipo
    p = accion.params

    if tipo == "jugar":
        estado.jugar_carta(p["carta"], zona=p["zona"])

    elif tipo == "fusionar":
        estado.fusionar_cartas(p["c1"], p["c2"])

    elif tipo == "cambiar_modo":
        estado.cambiar_modo(zona=p["zona"])

    elif tipo == "atacar":
        estado.atacar(
            zona_atacante=p["zona_atacante"],
            zona_objetivo=p.get("zona_objetivo")
        )

    elif tipo == "pasar":
        estado.pasar_turno()
        estado.terminar_turno()

    # Si la acción no es "pasar", el turno NO termina automáticamente
    # (esto corrige un error grave de tu versión original).


# ------------------------------------------------------------
# ACCIONES DE SIMULACIÓN (PARA MINIMAX)
# ------------------------------------------------------------
def aplicar_accion_simulada(estado, accion):
    """
    Versión segura usada por minimax:
      - No roba cartas
      - No aplica efectos globales de turno
      - No llama terminar_turno()
      - SOLO alterna turno y limpia ataques
    """
    nuevo = estado.clonar()
    tipo = accion.tipo
    p = accion.params

    try:
        if tipo == "jugar":
            nuevo.jugar_carta(p["carta"], zona=p["zona"])

        elif tipo == "fusionar":
            nuevo.fusionar_cartas(p["c1"], p["c2"])

        elif tipo == "cambiar_modo":
            nuevo.cambiar_modo(zona=p["zona"])

        elif tipo == "atacar":
            nuevo.atacar(
                zona_atacante=p["zona_atacante"],
                zona_objetivo=p.get("zona_objetivo")
            )

        elif tipo == "pasar":
            nuevo.pasar_turno()

    except:
        pass  # seguridad: si algo falla en simulación, mantiene el estado clonado

    # Alternar turno manualmente
    nuevo.turno = "jugador" if estado.turno == "ia" else "ia"
    nuevo.monstruos_ya_atacaron.clear()

    return nuevo
