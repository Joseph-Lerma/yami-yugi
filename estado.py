# estado.py - VERSIÓN COMPLETA CORREGIDA

from copy import deepcopy
from cartas import CartaEnJuego, fusionar, CARTAS_POR_NOMBRE, GUARDIAN_STARS
from configuraciones import LP_INICIAL, MANO_INICIAL, MAZO_TOTAL

class GameState:
    """
    SISTEMA EXACTO SEGÚN TUS ESPECIFICACIONES:
    - Humano empieza primero
    - Mazos configurables (15, 20, etc)
    - 5 cartas iniciales + 1 por turno
    - VISIBILIDAD COMPLETA de mazos futuros
    - Solo batallas (sin mágicas/trampas)
    """
    
    def __init__(self):
        self.turno = "jugador"  # ✅ Humano empieza primero
        self.lp_jugador = LP_INICIAL
        self.lp_ia = LP_INICIAL
        
        # ✅ Mazos COMPLETAMENTE VISIBLES para ambos
        self.mano_jugador = []
        self.mano_ia = []
        self.deck_jugador = []  # VISIBLE - ambos ven el orden exacto
        self.deck_ia = []       # VISIBLE - ambos ven el orden exacto
        
        self.campo_jugador = None
        self.campo_ia = None
        self.cementerio_jugador = []
        self.cementerio_ia = []
        
        # Control de turno
        self.monstruo_ya_ataco = False

    def inicializar(self):
        """✅ INICIALIZACIÓN EXACTA: 5 cartas iniciales"""
        if len(self.deck_jugador) != MAZO_TOTAL:
            raise ValueError(f"Deck jugador debe tener {MAZO_TOTAL} cartas")
        if len(self.deck_ia) != MAZO_TOTAL:
            raise ValueError(f"Deck IA debe tener {MAZO_TOTAL} cartas")

        # ✅ 5 cartas iniciales para cada uno
        for _ in range(MANO_INICIAL):
            if self.deck_jugador:
                carta = self.deck_jugador.pop(0)
                self.mano_jugador.append(CartaEnJuego(carta))
            if self.deck_ia:
                carta = self.deck_ia.pop(0)
                self.mano_ia.append(CartaEnJuego(carta))

    def robar_carta_turno(self):
        """✅ 1 carta por turno - Roba al INICIO del turno"""
        if self.turno == "jugador" and self.deck_jugador:
            carta = self.deck_jugador.pop(0)
            self.mano_jugador.append(CartaEnJuego(carta))
        elif self.turno == "ia" and self.deck_ia:
            carta = self.deck_ia.pop(0)
            self.mano_ia.append(CartaEnJuego(carta))

    def terminar_turno(self):
        """✅ Cambiar turno y robar para el siguiente"""
        self.turno = "ia" if self.turno == "jugador" else "jugador"
        self.monstruo_ya_ataco = False  # Resetear ataque
        self.robar_carta_turno()  # ✅ Roba al inicio del siguiente turno

    # ==================== ACCIONES FM SIMPLIFICADAS ====================
    
    def jugar_carta(self, carta_en_mano):
        """Jugar 1 carta al campo (SOLO si el campo está vacío)"""
        if self.turno == "jugador":
            if self.campo_jugador is not None:
                return "Error: Ya tienes un monstruo en campo"
            
            # Buscar y colocar carta
            for c in self.mano_jugador:
                if c.id == carta_en_mano.id:
                    self.campo_jugador = c
                    self.mano_jugador.remove(c)
                    return f"Monstruo invocado: {c.base.nombre}"
        
        else:  # IA
            if self.campo_ia is not None:
                return "Error: Ya tienes un monstruo en campo"
            
            for c in self.mano_ia:
                if c.id == carta_en_mano.id:
                    self.campo_ia = c
                    self.mano_ia.remove(c)
                    return f"IA invoca: {c.base.nombre}"
        
        return "Error: Carta no encontrada"

    def fusionar_cartas(self, c1, c2):
        """Fusionar 2 cartas de la mano"""
        if self.turno == "jugador":
            mano = self.mano_jugador
        else:
            mano = self.mano_ia

        # Verificar cartas en mano
        carta1 = carta2 = None
        for c in mano:
            if c.id == c1.id:
                carta1 = c
            elif c.id == c2.id:
                carta2 = c

        if not carta1 or not carta2:
            return "Error: Cartas no encontradas"

        # Realizar fusión
        resultado = fusionar(carta1, carta2, CARTAS_POR_NOMBRE)
        if not resultado:
            return "Error: Fusión no posible"

        # Reemplazar cartas
        mano.remove(carta1)
        mano.remove(carta2)
        mano.append(resultado)
        
        return f"Fusión exitosa: {resultado.base.nombre}"

    def cambiar_modo(self):
        """Cambiar entre ataque/defensa"""
        if self.turno == "jugador" and self.campo_jugador:
            if self.campo_jugador.modo == "ataque":
                self.campo_jugador.modo = "defensa"
            else:
                self.campo_jugador.modo = "ataque"
            return f"Modo cambiado a: {self.campo_jugador.modo}"
        
        elif self.turno == "ia" and self.campo_ia:
            if self.campo_ia.modo == "ataque":
                self.campo_ia.modo = "defensa"
            else:
                self.campo_ia.modo = "ataque"
            return f"IA cambia modo a: {self.campo_ia.modo}"
        
        return "Error: No hay monstruo en campo"

    def atacar(self):
        """Realizar ataque (1 vez por turno)"""
        if self.monstruo_ya_ataco:
            return "Error: Ya atacaste este turno"

        if self.turno == "jugador":
            if not self.campo_jugador:
                return "Error: No tienes monstruo para atacar"
            resultado = self._resolver_batalla(self.campo_jugador, self.campo_ia)
        
        else:  # IA
            if not self.campo_ia:
                return "Error: IA no tiene monstruo para atacar"
            resultado = self._resolver_batalla(self.campo_ia, self.campo_jugador)

        self.monstruo_ya_ataco = True
        return resultado

    def _resolver_batalla(self, atacante, defensor):
        """Batalla FM con Guardian Stars"""
        if not defensor:
            # ATAQUE DIRECTO
            if self.turno == "jugador":
                self.lp_ia -= atacante.base.ataque
                return f"Ataque directo! {atacante.base.ataque} LP a IA"
            else:
                self.lp_jugador -= atacante.base.ataque
                return f"Ataque directo IA! {atacante.base.ataque} LP a ti"
        
        # BATALLA CON GUARDIAN STARS
        atk_atacante = atacante.base.ataque
        atk_defensor = defensor.base.defensa if defensor.modo == "defensa" else defensor.base.ataque
        
        # ✅ BONUS GUARDIAN STAR
        bonus = 0
        if GUARDIAN_STARS.get(atacante.base.guardian_star) == defensor.base.guardian_star:
            bonus = 500
        elif GUARDIAN_STARS.get(defensor.base.guardian_star) == atacante.base.guardian_star:
            bonus = -500
        
        atk_atacante += bonus
        
        # Resolver batalla
        if defensor.modo == "ataque":
            if atk_atacante > atk_defensor:
                # Atacante gana
                if self.turno == "jugador":
                    self.cementerio_ia.append(defensor)
                    self.campo_ia = None
                    self.lp_ia -= (atk_atacante - atk_defensor)
                    return f"Ganas! {atacante.base.nombre} vs {defensor.base.nombre} (+{bonus} bonus)"
                else:
                    self.cementerio_jugador.append(defensor)
                    self.campo_jugador = None
                    self.lp_jugador -= (atk_atacante - atk_defensor)
                    return f"IA gana! {atacante.base.nombre} vs {defensor.base.nombre} (+{bonus} bonus)"
            
            elif atk_atacante < atk_defensor:
                # Defensor gana
                if self.turno == "jugador":
                    self.cementerio_jugador.append(atacante)
                    self.campo_jugador = None
                    self.lp_jugador -= (atk_defensor - atk_atacante)
                    return f"Pierdes! {defensor.base.nombre} vs {atacante.base.nombre} ({bonus} bonus)"
                else:
                    self.cementerio_ia.append(atacante)
                    self.campo_ia = None
                    self.lp_ia -= (atk_defensor - atk_atacante)
                    return f"IA pierde! {defensor.base.nombre} vs {atacante.base.nombre} ({bonus} bonus)"
            
            else:
                # Empate
                if self.turno == "jugador":
                    self.cementerio_jugador.append(atacante)
                    self.cementerio_ia.append(defensor)
                    self.campo_jugador = None
                    self.campo_ia = None
                else:
                    self.cementerio_ia.append(atacante)
                    self.cementerio_jugador.append(defensor)
                    self.campo_ia = None
                    self.campo_jugador = None
                return f"Empate! Ambos destruidos ({bonus} bonus)"
        
        else:  # Defensor en defensa
            if atk_atacante > atk_defensor:
                # Rompe defensa
                if self.turno == "jugador":
                    self.cementerio_ia.append(defensor)
                    self.campo_ia = None
                    return f"Rompes defensa! {atacante.base.nombre} vs {defensor.base.nombre} (+{bonus} bonus)"
                else:
                    self.cementerio_jugador.append(defensor)
                    self.campo_jugador = None
                    return f"IA rompe defensa! {atacante.base.nombre} vs {defensor.base.nombre} (+{bonus} bonus)"
            else:
                # Defensa resiste
                if self.turno == "jugador":
                    self.lp_jugador -= (atk_defensor - atk_atacante)
                    return f"Defensa resiste! Recibes {atk_defensor - atk_atacante} daño ({bonus} bonus)"
                else:
                    self.lp_ia -= (atk_defensor - atk_atacante)
                    return f"Defensa resiste! IA recibe {atk_defensor - atk_atacante} daño ({bonus} bonus)"

    def pasar_turno(self):
        """Pasar turno sin hacer nada"""
        return "Turno pasado"

    def esta_terminado(self):
        return self.lp_jugador <= 0 or self.lp_ia <= 0

    def obtener_ganador(self):
        if self.lp_jugador <= 0: return "ia"
        if self.lp_ia <= 0: return "jugador"
        return None

    def clonar(self):
        return deepcopy(self)

    # ==================== MÉTODOS DE VISIBILIDAD ====================
    
    def obtener_proxima_carta_jugador(self):
        """✅ Próxima carta que robará el jugador (VISIBLE)"""
        return self.deck_jugador[0] if self.deck_jugador else None

    def obtener_proxima_carta_ia(self):
        """✅ Próxima carta que robará la IA (VISIBLE)"""
        return self.deck_ia[0] if self.deck_ia else None

    def obtener_deck_jugador_visible(self):
        """✅ Deck completo del jugador (VISIBLE para ambos)"""
        return self.deck_jugador

    def obtener_deck_ia_visible(self):
        """✅ Deck completo de la IA (VISIBLE para ambos)"""
        return self.deck_ia