# cartas.py - VERSIÓN COMPLETA FM

try:
    from PIL import Image, ImageTk
except:
    Image = None
    ImageTk = None

# ============================================================
#                NORMALIZACIÓN DE TIPOS DE CARTA
# ============================================================

TIPOS_NORMALIZADOS = {
    "Acuático": "Aqua",
    "Acua": "Aqua", 
    "Bestia-Guerrero": "Guerrero-Bestia",
    "Bestia Alada": "Ave",
    "Lanzador": "Hechicero",
}

def normalizar_tipo(tipo):
    return TIPOS_NORMALIZADOS.get(tipo, tipo)

# ============================================================
#                     GUARDIAN STAR (FM)
# ============================================================

GUARDIAN_STARS = {
    "Sol": "Luna",
    "Luna": "Marte",
    "Marte": "Mercurio", 
    "Mercurio": "Júpiter",
    "Júpiter": "Saturno",
    "Saturno": "Urano",
    "Urano": "Neptuno",
    "Neptuno": "Plutón",
    "Plutón": "Sol"
}

# ============================================================
#                    MODELO DE CARTA BASE
# ============================================================

class Carta:
    """
    Carta base para el catálogo - datos estáticos
    """
    def __init__(self, nombre, ataque, defensa, guardian_star, tipo, nivel, rango, imagen_path):
        self.nombre = nombre
        self.ataque = ataque
        self.defensa = defensa
        self.guardian_star = guardian_star  # 1 Guardian Star como en tu código original
        self.tipo = normalizar_tipo(tipo)
        self.nivel = nivel
        self.rango = rango
        self.imagen_path = imagen_path
        self.imagen = None

    def cargar_imagen(self, ancho=120, alto=180):
        if Image is None:
            return
        try:
            img = Image.open(self.imagen_path)
            img = img.resize((ancho, alto))
            self.imagen = ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"[ERROR] Cargando imagen de {self.nombre}: {e}")

    def __repr__(self):
        return f"<Carta {self.nombre} ATK:{self.ataque}>"

# ============================================================
#                   CARTA EN PARTIDA (INSTANCIA)
# ============================================================

class CartaEnJuego:
    """
    Representa una carta REAL en partida con estado dinámico
    """
    contador_ids = 0

    def __init__(self, carta_base):
        self.base = carta_base
        CartaEnJuego.contador_ids += 1
        self.id = CartaEnJuego.contador_ids
        
        # Estado dinámico
        self.modo = "ataque"  # "ataque" o "defensa"
        self.ya_ataco = False

    def ataque_modificado(self, atributo_rival):
        """
        Aplica bonus/penalización por Guardian Star
        """
        mi_attr = self.base.guardian_star
        if GUARDIAN_STARS.get(mi_attr) == atributo_rival:
            return self.base.ataque + 500
        elif GUARDIAN_STARS.get(atributo_rival) == mi_attr:
            return self.base.ataque - 500
        return self.base.ataque

    def clonar(self):
        """Clonación para simulación en minimax"""
        copia = CartaEnJuego(self.base)
        copia.id = self.id
        copia.modo = self.modo
        copia.ya_ataco = self.ya_ataco
        return copia

    def __repr__(self):
        return f"<{self.base.nombre}#{self.id} modo:{self.modo}>"

# ============================================================
#                        FUSIONES
# ============================================================

FUSIONES = {}  # clave = (tipo1, tipo2), valor = nombre del resultado

def registrar_fusion(tipo1, tipo2, resultado):
    t1 = normalizar_tipo(tipo1)
    t2 = normalizar_tipo(tipo2)
    clave = tuple(sorted([t1, t2]))
    FUSIONES[clave] = resultado

def fusionar(c1, c2, catalogo_por_nombre):
    """
    Fusiona dos cartas - devuelve CartaEnJuego fusionada o None
    """
    tipo_a = c1.base.tipo if isinstance(c1, CartaEnJuego) else normalizar_tipo(c1.tipo)
    tipo_b = c2.base.tipo if isinstance(c2, CartaEnJuego) else normalizar_tipo(c2.tipo)

    clave = tuple(sorted([tipo_a, tipo_b]))

    if clave in FUSIONES:
        nombre_result = FUSIONES[clave]
        if nombre_result in catalogo_por_nombre:
            return CartaEnJuego(catalogo_por_nombre[nombre_result])

    return None

# ============================================================
#                       CATÁLOGO DE CARTAS
# ============================================================

def crear_cartas():
    return [
        # ---- S+ ----
        Carta("Dragón Trueno de Dos Cabezas", 2800, 2100, "Plutón", "Trueno", 8, "S+", "imagenes_cartas/dos_cabezas.png"),
        Carta("Dragón Cráneo Negro", 3200, 2500, "Luna", "Dragón", 9, "S+", "imagenes_cartas/dragon_craneo.png"),
        Carta("Dragón Definitivo de Ojos Azules", 4500, 3800, "Sol", "Dragón", 10, "S+", "imagenes_cartas/ojos_azules_definitivo.png"),
        Carta("Dragón Meteoro Negro", 3500, 2000, "Marte", "Dragón", 8, "S+", "imagenes_cartas/dragon_meteoro.png"),
        Carta("Guardián de la Puerta", 3750, 3400, "Luna", "Guerrero", 11, "S+", "imagenes_cartas/guardian_puerta.png"),
        Carta("Sengenjin", 2750, 2500, "Urano", "Guerrero-Bestia", 8, "S+", "imagenes_cartas/sengenjin.png"),
        Carta("Suijin", 2500, 2400, "Neptuno", "Aqua", 7, "S+", "imagenes_cartas/suijin.png"),
        Carta("Kazejin", 2400, 2200, "Saturno", "Hechicero", 7, "S+", "imagenes_cartas/kazejin.png"),
        Carta("Sanga del Trueno", 2600, 2200, "Plutón", "Trueno", 7, "S+", "imagenes_cartas/sanga_trueno.png"),
        Carta("Juez Supremo", 2200, 1500, "Urano", "Guerrero", 6, "S+", "imagenes_cartas/juez_supremo.png"),

        # ---- S ----
        Carta("Summoned Skull", 2500, 1200, "Luna", "Demonio", 6, "S", "imagenes_cartas/summoned_skull.png"),
        Carta("Blue-Eyes White Dragon", 3000, 2500, "Sol", "Dragón", 8, "S", "imagenes_cartas/blue_eyes.png"),
        Carta("Red-Eyes B. Dragon", 2400, 2000, "Luna", "Dragón", 7, "S", "imagenes_cartas/red_eyes.png"),
        Carta("Dark Magician", 2500, 2100, "Mercurio", "Hechicero", 7, "S", "imagenes_cartas/dark_magician.png"),
        Carta("Meteor Dragon", 1800, 2000, "Urano", "Dragón", 6, "S", "imagenes_cartas/meteor_dragon.png"),
        Carta("Curse of Dragon", 2000, 1500, "Luna", "Dragón", 5, "S", "imagenes_cartas/curse_dragon.png"),
        Carta("Thunder Dragon", 1600, 1500, "Plutón", "Trueno", 5, "S", "imagenes_cartas/thunder_dragon.png"),
        Carta("Magical Ghost", 1300, 1400, "Luna", "Zombi", 4, "S", "imagenes_cartas/magical_ghost.png"),
        Carta("King of Yamimakai", 2000, 1530, "Luna", "Hechicero", 5, "S", "imagenes_cartas/king_yamimakai.png"),
        Carta("La Jinn the Mystical Genie", 1800, 1000, "Luna", "Demonio", 4, "S", "imagenes_cartas/la_jinn.png"),
        Carta("Crab Turtle", 2550, 2500, "Neptuno", "Aqua", 8, "S", "imagenes_cartas/crab_turtle.png"),

        # ---- A ----
        Carta("Skull Knight", 2650, 2250, "Luna", "Demonio", 7, "A", "imagenes_cartas/skull_knight.png"),
        Carta("Punished Eagle", 2100, 1800, "Saturno", "Ave", 6, "A", "imagenes_cartas/punished_eagle.png"),
        Carta("Monster Tamer", 1800, 1600, "Venus", "Hechicero", 5, "A", "imagenes_cartas/monster_tamer.png"),
        Carta("Ushi Oni", 2150, 1950, "Luna", "Demonio", 5, "A", "imagenes_cartas/ushi_oni.png"),
        Carta("The Wicked Worm Beast", 1400, 700, "Júpiter", "Bestia", 3, "A", "imagenes_cartas/worm_beast.png"),
        Carta("Temple of Skulls", 900, 1300, "Luna", "Zombi", 3, "A", "imagenes_cartas/temple_skulls.png"),
        Carta("Mystic Horseman", 1300, 1550, "Júpiter", "Bestia", 4, "A", "imagenes_cartas/mystic_horseman.png"),
        Carta("Mystical Sheep #2", 1200, 1400, "Júpiter", "Bestia", 4, "A", "imagenes_cartas/mystical_sheep2.png"),
        Carta("Fusionist", 900, 700, "Júpiter", "Bestia", 3, "A", "imagenes_cartas/fusionist.png"),
    ]

# ============================================================
#                     INICIALIZACIÓN
# ============================================================

# Catálogo global
TODAS_LAS_CARTAS = crear_cartas()
CARTAS_POR_NOMBRE = {c.nombre: c for c in TODAS_LAS_CARTAS}

# ============================================================
#                     REGISTRO DE FUSIONES
# ============================================================

def registrar_fusiones_basicas():
    # Fusiones reales y distintas del TCG/OCG

    registrar_fusion("Trueno", "Trueno", "Dragón Trueno de Dos Cabezas")  # Thunder Dragon + Thunder Dragon
    registrar_fusion("Dragón", "Dragón", "Dragón Definitivo de Ojos Azules")  # Blue-Eyes x3
    registrar_fusion("Dragón", "Demonio", "Dragón Cráneo Negro")  # Summoned Skull + Red-Eyes
    registrar_fusion("Dragón", "Dragón", "Dragón Meteoro Negro")  # Red-Eyes + Meteor Dragon
    registrar_fusion("Demonio", "Bestia", "Ushi Oni")  # Monster Tamer + Giant Flea
    registrar_fusion("Ave", "Bestia", "Punished Eagle")  # Nekogal #2 + Blue-Winged Crown
    registrar_fusion("Demonio", "Zombi", "Skull Knight")  # Ancient Brain + Tainted Wisdom
    registrar_fusion("Guerrero", "Piro", "Flame Swordsman")  # Masaki + Flame Manipulator
    registrar_fusion("Máquina", "Demonio", "Bickuribox")  # Pendulum Machine + Queen's Double
    registrar_fusion("Guerrero", "Guerrero", "Twin Swords of Flashing Light – Tryce")
    registrar_fusion("Aqua", "Aqua", "Water Dragon Cluster")
    registrar_fusion("Dragón", "Guerrero", "Gaia the Dragon Champion")  # Gaia + Curse of Dragon
    registrar_fusion("Bestia", "Zombi", "Mavelus")  # Flame Manipulator + Wings of Wicked Flame
    registrar_fusion("Guerrero", "Bestia", "Rabid Horseman")  # Battle Ox + Mystic Horseman
    registrar_fusion("Hechicero", "Dragón", "Dark Paladin")  # Buster Blader + Dark Magician

# Registrar fusiones al importar
registrar_fusiones_basicas()
