# estado.py – versión completamente corregida
import copy
from dataclasses import dataclass

# ---------------------------------------------------
# CLASE WRAPPER DE MONSTRUO EN CAMPO
# ---------------------------------------------------
@dataclass
class MonstruoEnCampo:
    carta: object        # referencia a CartaEnJuego (NO CartaBase)
    modo: str = "ataque"

    @property
    def id(self):
        return self.carta.id
    
    @property 
    def base(self):
        # Para compatibilidad con código existente
        return self.carta

# ---------------------------------------------------
# ESTADO COMPLETO DEL DUELO
# ---------------------------------------------------
class GameState:
    ZONA_CENTRAL = 2

    def __init__(self):
        # Decks
        self.deck_jugador = []
        self.deck_ia = []

        # Mano
        self.mano_jugador = []
        self.mano_ia = []

        # Campo (5 zonas)
        self.campo_jugador = [None] * 5
        self.campo_ia = [None] * 5

        # Cementerio
        self.cementerio_jugador = []
        self.cementerio_ia = []

        # LP
        self.lp_jugador = 8000
        self.lp_ia = 8000

        # Turno
        self.turno = "jugador"

        # Control ataques
        self.monstruos_ya_atacaron = set()

        # Bandera finalización
        self.game_over = False

    def inicializar(self):
        for _ in range(5):
            if self.deck_jugador:
                self.mano_jugador.append(self.deck_jugador.pop())
            if self.deck_ia:
                self.mano_ia.append(self.deck_ia.pop())
        self.turno = "jugador"
        self.monstruos_ya_atacaron.clear()

    def clonar(self):
        nuevo = GameState()
        nuevo.deck_jugador = list(self.deck_jugador)
        nuevo.deck_ia = list(self.deck_ia)
        nuevo.mano_jugador = list(self.mano_jugador)
        nuevo.mano_ia = list(self.mano_ia)
        nuevo.campo_jugador = [
            MonstruoEnCampo(z.carta, z.modo) if z else None
            for z in self.campo_jugador
        ]
        nuevo.campo_ia = [
            MonstruoEnCampo(z.carta, z.modo) if z else None
            for z in self.campo_ia
        ]
        nuevo.cementerio_jugador = list(self.cementerio_jugador)
        nuevo.cementerio_ia = list(self.cementerio_ia)
        nuevo.lp_jugador = self.lp_jugador
        nuevo.lp_ia = self.lp_ia
        nuevo.turno = self.turno
        nuevo.game_over = self.game_over
        nuevo.monstruos_ya_atacaron = set(self.monstruos_ya_atacaron)
        return nuevo

    def jugar_carta(self, carta, zona):
        campo = self.campo_ia if self.turno == "ia" else self.campo_jugador
        mano = self.mano_ia if self.turno == "ia" else self.mano_jugador

        if campo[zona] is not None or carta not in mano:
            return

        mano.remove(carta)
        campo[zona] = MonstruoEnCampo(carta)

    def es_fusion_valida(self, c1, c2):
        if not hasattr(c1.base, "fusiona_con"):
            return False
        return c2.base.id in c1.base.fusiona_con

    def fusionar_cartas(self, c1, c2):
        mano = self.mano_ia if self.turno == "ia" else self.mano_jugador
        campo = self.campo_ia if self.turno == "ia" else self.campo_jugador
        cementerio = self.cementerio_ia if self.turno == "ia" else self.cementerio_jugador

        if c1 not in mano or c2 not in mano:
            return

        if not self.es_fusion_valida(c1, c2):
            return

        fusion_id = c1.base.fusiona_con[c2.base.id]
        from cartas import TODAS_LAS_CARTAS, CartaEnJuego
        fusion_base = next((c for c in TODAS_LAS_CARTAS if c.id == fusion_id), None)
        
        if not fusion_base:
            return

        fusion_card = CartaEnJuego(fusion_base)
        mano.remove(c1)
        mano.remove(c2)
        cementerio.append(c1.base)
        cementerio.append(c2.base)

        for i in range(5):
            if campo[i] is None:
                campo[i] = MonstruoEnCampo(fusion_card)
                break

    def cambiar_modo(self, zona):
        campo = self.campo_ia if self.turno == "ia" else self.campo_jugador
        m = campo[zona]
        if m:
            m.modo = "defensa" if m.modo == "ataque" else "ataque"

    def atacar(self, zona_atacante, zona_objetivo=None):
        if self.turno == "ia":
            atacante = self.campo_ia[zona_atacante]
        else:
            atacante = self.campo_jugador[zona_atacante]

        if atacante is None or atacante.id in self.monstruos_ya_atacaron:
            return

        campo_aliado = self.campo_ia if self.turno == "ia" else self.campo_jugador
        campo_enemigo = self.campo_jugador if self.turno == "ia" else self.campo_ia

        # Ataque directo
        if zona_objetivo is None:
            puntos = atacante.carta.base.ataque
            if self.turno == "ia":
                self.lp_jugador -= puntos
            else:
                self.lp_ia -= puntos
            self.monstruos_ya_atacaron.add(atacante.id)
            return

        # Ataque a monstruo
        defensor = campo_enemigo[zona_objetivo]
        if defensor is None:
            return

        atk = atacante.carta.base.ataque
        def_val = defensor.carta.base.defensa if defensor.modo == "defensa" else defensor.carta.base.ataque
        diferencia = atk - def_val

        if diferencia > 0:
            cementerio = self.cementerio_jugador if self.turno == "ia" else self.cementerio_ia
            campo_enemigo[zona_objetivo] = None
            cementerio.append(defensor.carta.base)
            if defensor.modo == "ataque":
                if self.turno == "ia":
                    self.lp_jugador -= diferencia
                else:
                    self.lp_ia -= diferencia
        elif diferencia < 0:
            cementerio = self.cementerio_ia if self.turno == "ia" else self.cementerio_jugador
            campo_aliado[zona_atacante] = None
            cementerio.append(atacante.carta.base)
            if defensor.modo == "ataque":
                if self.turno == "ia":
                    self.lp_ia -= -diferencia
                else:
                    self.lp_jugador -= -diferencia

        self.monstruos_ya_atacaron.add(atacante.id)

    def pasar_turno(self):
        self.turno = "jugador" if self.turno == "ia" else "ia"
        self.monstruos_ya_atacaron.clear()

    def terminar_turno(self):
        deck = self.deck_jugador if self.turno == "jugador" else self.deck_ia
        mano = self.mano_jugador if self.turno == "jugador" else self.mano_ia
        if deck:
            mano.append(deck.pop())
        self.turno = "jugador" if self.turno == "ia" else "ia"
        self.monstruos_ya_atacaron.clear()

    def esta_terminado(self):
        return self.lp_jugador <= 0 or self.lp_ia <= 0

    def obtener_ganador(self):
        if self.lp_jugador <= 0 and self.lp_ia <= 0:
            return "Empate"
        if self.lp_jugador <= 0:
            return "IA"
        if self.lp_ia <= 0:
            return "Jugador"
        return None