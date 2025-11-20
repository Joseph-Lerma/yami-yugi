# acciones.py - SISTEMA FM SIMPLIFICADO

from cartas import fusionar, CARTAS_POR_NOMBRE

class Accion:
    def __init__(self, tipo, **params):
        self.tipo = tipo  # "jugar", "fusionar", "cambiar_modo", "atacar", "pasar"
        self.params = params

def acciones_posibles(estado):
    """
    ✅ ACCIONES POSIBLES POR TURNO según FM:
    - Solo 1 acción principal por turno
    - Puedes jugar, fusionar, cambiar modo, atacar o pasar
    """
    acciones = []
    turno = estado.turno
    
    if turno == "jugador":
        mano = estado.mano_jugador
        campo = estado.campo_jugador
    else:
        mano = estado.mano_ia
        campo = estado.campo_ia

    # 1. JUGAR CARTA (solo si el campo está vacío)
    if campo is None:
        for carta in mano:
            acciones.append(Accion("jugar", carta=carta))

    # 2. FUSIONAR (siempre disponible desde la mano)
    for i in range(len(mano)):
        for j in range(i + 1, len(mano)):
            c1, c2 = mano[i], mano[j]
            if fusionar(c1, c2, CARTAS_POR_NOMBRE):
                acciones.append(Accion("fusionar", c1=c1, c2=c2))

    # 3. CAMBIAR MODO (solo si hay monstruo en campo)
    if campo is not None:
        acciones.append(Accion("cambiar_modo"))

    # 4. ATACAR (solo si hay monstruo y no ha atacado este turno)
    if campo is not None and not estado.monstruo_ya_ataco:
        acciones.append(Accion("atacar"))

    # 5. PASAR TURNO (siempre disponible)
    acciones.append(Accion("pasar"))

    return acciones

def aplicar_accion(estado, accion):
    """Aplicar 1 acción y terminar turno"""
    nuevo = estado.clonar()
    resultado = ""
    
    if accion.tipo == "jugar":
        carta = accion.params["carta"]
        resultado = nuevo.jugar_carta(carta)
        
    elif accion.tipo == "fusionar":
        c1, c2 = accion.params["c1"], accion.params["c2"]
        resultado = nuevo.fusionar_cartas(c1, c2)
        
    elif accion.tipo == "cambiar_modo":
        resultado = nuevo.cambiar_modo()
        
    elif accion.tipo == "atacar":
        resultado = nuevo.atacar()
        
    elif accion.tipo == "pasar":
        resultado = nuevo.pasar_turno()
    
    # Mostrar resultado
    if resultado:
        print(f"📢 {resultado}")
    
    # ✅ Terminar turno (incluye robo automático)
    nuevo.terminar_turno()
    
    return nuevo

def aplicar_accion_silenciosa(estado, accion):
    """Versión silenciosa para Minimax"""
    nuevo = estado.clonar()
    
    if accion.tipo == "jugar":
        carta = accion.params["carta"]
        nuevo.jugar_carta(carta)
        
    elif accion.tipo == "fusionar":
        c1, c2 = accion.params["c1"], accion.params["c2"]
        nuevo.fusionar_cartas(c1, c2)
        
    elif accion.tipo == "cambiar_modo":
        nuevo.cambiar_modo()
        
    elif accion.tipo == "atacar":
        nuevo.atacar()
        
    elif accion.tipo == "pasar":
        nuevo.pasar_turno()
    
    nuevo.terminar_turno()
    return nuevo