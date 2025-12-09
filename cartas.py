# cartas.py — versión corregida 2025 compatible con estado/acciones/minimax/gui

# ============================================================
#                    NORMALIZACIÓN DE TIPOS
# ============================================================

TIPOS_NORMALIZADOS = {
    "Acuático": "Aqua",
    "Acua": "Aqua",
    "Bestia-Guerrero": "Guerrero-Bestia",
    "Bestia Alada": "Ave",
    "Lanzador": "Hechicero",
}

def normalizar_tipo(tipo: str) -> str:
    tipo = tipo.strip()
    return TIPOS_NORMALIZADOS.get(tipo, tipo)


# ============================================================
#                    GUARDIAN STARS (FM)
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
#                        CARTA BASE
# ============================================================

class CartaBase:
    next_id = 1

    def __init__(self, nombre, ataque, defensa, guardian_star, tipo, nivel, rango):
        self.id = CartaBase.next_id
        CartaBase.next_id += 1

        self.nombre = nombre
        self.ataque = int(ataque)
        self.defensa = int(defensa)
        self.guardian_star = guardian_star
        self.tipo = normalizar_tipo(tipo)
        self.nivel = int(nivel)
        self.rango = rango  # opcional (S+, A, etc.)

        # Cada carta base sabrá con qué otras cartas se fusiona:
        # mapa: id_otro -> id_resultado
        self.fusiona_con = {}

    def __repr__(self):
        return f"<CartaBase {self.nombre} ATK:{self.ataque}>"


# ============================================================
#                     CARTA EN JUEGO (INSTANCIA)
# ============================================================

class CartaEnJuego:
    """
    Instancia dinámica en campo/mano que apunta a una CartaBase.
    """
    contador_ids_unicos = 1

    def __init__(self, base: CartaBase):
        self.base = base
        # ID de instancia única
        self.id = CartaEnJuego.contador_ids_unicos
        CartaEnJuego.contador_ids_unicos += 1

        self.modo = "ataque"

    def clonar(self):
        copia = CartaEnJuego(self.base)
        copia.id = self.id
        copia.modo = self.modo
        return copia

    def __repr__(self):
        return f"<{self.base.nombre}#{self.id} modo:{self.modo}>"


# ============================================================
#                     FUSIONES (FM REAL)
# ============================================================

# diccionario global: (tipo1, tipo2) -> nombre_resultado
FUSIONES_TIPOS = {}

def registrar_fusion(tipo1, tipo2, nombre_resultado):
    t1 = normalizar_tipo(tipo1)
    t2 = normalizar_tipo(tipo2)
    clave = tuple(sorted([t1, t2]))
    FUSIONES_TIPOS[clave] = nombre_resultado


def vincular_fusiones(catalogo):
    """
    Conecta FUSIONES_TIPOS con la estructura interna:
      cartaA.base.fusiona_con[cartaB.id] = id_resultado
    """
    por_nombre = {c.nombre: c for c in catalogo}

    for c1 in catalogo:
        for c2 in catalogo:
            clave = tuple(sorted([c1.tipo, c2.tipo]))
            if clave in FUSIONES_TIPOS:
                nombre_res = FUSIONES_TIPOS[clave]
                if nombre_res in por_nombre:
                    resultado = por_nombre[nombre_res]
                    c1.fusiona_con[c2.id] = resultado.id
                    c2.fusiona_con[c1.id] = resultado.id


# ============================================================
#                CATÁLOGO COMPLETO (TU LISTA FM)
# ============================================================

def crear_cartas():
    data = [
        ("Dragon Trueno de Dos Cabezas", 2800, 2100, "Plutón", "Trueno", 8, "S+"),
        ("Dragon Craneo Negro", 3200, 2500, "Luna", "Dragón", 9, "S+"),
        ("Dragón Definitivo de Ojos Azules", 4500, 3800, "Sol", "Dragón", 10, "S+"),
        ("Dragón Meteoro Negro", 3500, 2000, "Marte", "Dragón", 8, "S+"),
        ("Guardian de la Puerta", 3750, 3400, "Luna", "Guerrero", 11, "S+"),
        ("Sengenjin", 2750, 2500, "Urano", "Guerrero-Bestia", 8, "S+"),
        ("Suijin", 2500, 2400, "Neptuno", "Aqua", 7, "S+"),
        ("Kazejin", 2400, 2200, "Saturno", "Hechicero", 7, "S+"),
        ("Sanga del Trueno", 2600, 2200, "Plutón", "Trueno", 7, "S+"),
        ("Juez Supremo", 2200, 1500, "Urano", "Guerrero", 6, "S+"),
        ("Summoned Skull", 2500, 1200, "Luna", "Demonio", 6, "S"),
        ("Blue-Eyes White Dragon", 3000, 2500, "Sol", "Dragón", 8, "S"),
        ("Red-Eyes B. Dragon", 2400, 2000, "Luna", "Dragón", 7, "S"),
        ("Dark Magician", 2500, 2100, "Mercurio", "Hechicero", 7, "S"),
        ("Meteor Dragon", 1800, 2000, "Urano", "Dragón", 6, "S"),
        ("Curse of Dragon", 2000, 1500, "Luna", "Dragón", 5, "S"),
        ("Thunder Dragon", 1600, 1500, "Plutón", "Trueno", 5, "S"),
        ("Magical Ghost", 1300, 1400, "Luna", "Zombi", 4, "S"),
        ("King of Yamimakai", 2000, 1530, "Luna", "Hechicero", 5, "S"),
        ("La Jinn the Mystical Genie", 1800, 1000, "Luna", "Demonio", 4, "S"),
        ("Crab Turtle", 2550, 2500, "Neptuno", "Aqua", 8, "S"),
        ("Skull Knight", 2650, 2250, "Luna", "Demonio", 7, "A"),
        ("Punished Eagle", 2100, 1800, "Saturno", "Ave", 6, "A"),
        ("Monster Tamer", 1800, 1600, "Venus", "Hechicero", 5, "A"),
        ("Ushi Oni", 2150, 1950, "Luna", "Demonio", 5, "A"),
        ("The Wicked Worm Beast", 1400, 700, "Júpiter", "Bestia", 3, "A"),
        ("Temple of Skulls", 900, 1300, "Luna", "Zombi", 3, "A"),
        ("Mystic Horseman", 1300, 1550, "Júpiter", "Bestia", 4, "A"),
        ("Mystical Sheep #2", 1200, 1400, "Júpiter", "Bestia", 4, "A"),
        ("Fusionist", 900, 700, "Júpiter", "Bestia", 3, "A"),
        ("Rabid Horseman", 2000, 1700, "Júpiter", "Guerrero-Bestia", 6, "A"),
        # --- 50 cartas nuevas añadidas ---
        ("Serpiente Aqua", 1050, 900, "Neptuno", "Aqua", 4, "B"),
        ("Soldado gigante de piedra", 1300, 2000, "Mercurio", "Bestia", 7, "A"),
        ("Gaia_el_caballero_feroz", 2300, 2100, "Saturno", "Ave", 4, "B"),
        ("Hechicero Errante", 1500, 1600, "Mercurio", "Hechicero", 5, "B"),
        ("Demonio Susurrante", 1900, 1300, "Luna", "Demonio", 5, "B"),
        ("Zombi Callejero", 800, 900, "Luna", "Zombi", 2, "C"),
        ("Guardia Elemental de Fuego", 1200, 1000, "Sol", "Trueno", 3, "B"),
        ("Dragón Esmeralda", 2600, 2100, "Júpiter", "Dragón", 8, "A+"),
        ("Centinela Lunar", 1600, 2000, "Luna", "Guerrero", 6, "A"),
        ("Sirena de la Bahía", 1400, 1700, "Neptuno", "Aqua", 4, "B"),
        ("Alma Errante", 1000, 1500, "Marte", "Zombi", 3, "B"),
        ("Lobo Feroz", 1900, 1200, "Plutón", "Bestia", 4, "B"),
        ("Arquero Nocturno", 1300, 1100, "Urano", "Guerrero", 3, "C"),
        ("Gárgola de Piedra", 1700, 2100, "Saturno", "Bestia", 5, "B"),
        ("Magus del Eclipse", 2400, 2000, "Mercurio", "Hechicero", 7, "A"),
        ("Caballo de Guerra", 1600, 1400, "Venus", "Guerrero-Bestia", 5, "B"),
        ("Hada Purificadora", 900, 1200, "Sol", "Hechicero", 3, "C"),
        ("Forzudo de Hierro", 2100, 1800, "Júpiter", "Guerrero", 6, "A"),
        ("Vigilante de la Cripta", 800, 2200, "Luna", "Zombi", 4, "A"),
        ("Águila Real", 2000, 1500, "Saturno", "Ave", 5, "A"),
        ("Mago del Rayo", 2300, 1000, "Plutón", "Hechicero", 6, "A"),
        ("Guardián de Lava", 2500, 1900, "Marte", "Bestia", 7, "A+"),
        ("Dragón de Bruma", 2100, 2200, "Neptuno", "Dragón", 7, "A"),
        ("Bestia del Pantano", 1600, 1400, "Júpiter", "Bestia", 4, "B"),
        ("Heraldo de la Tormenta", 1800, 1500, "Plutón", "Trueno", 5, "B"),
        ("Espectro Silencioso", 1200, 1200, "Luna", "Zombi", 3, "C"),
        ("Templario Carmesí", 2600, 2400, "Sol", "Guerrero", 8, "S"),
        ("Mística de las Nieblas", 1500, 2300, "Urano", "Hechicero", 6, "A"),
        ("Cazador Sombrío", 1700, 1000, "Mercurio", "Guerrero", 4, "B"),
        ("Rocinante Salvaje", 1900, 1700, "Venus", "Guerrero-Bestia", 5, "B"),
        ("Colmillo de Hielo", 2000, 1600, "Neptuno", "Bestia", 6, "A"),
        ("Dragón Carmesí", 3000, 2500, "Sol", "Dragón", 9, "S+"),
        ("Banshee Antigua", 1100, 900, "Luna", "Zombi", 3, "C"),
        ("Forjador de Runas", 1000, 2100, "Marte", "Hechicero", 5, "B"),
        ("Raptor Plateado", 1600, 1400, "Saturno", "Ave", 4, "B"),
        ("Coloso del Abismo", 2800, 2600, "Plutón", "Bestia", 9, "S"),
        ("Custodio de la Biblioteca", 900, 2000, "Mercurio", "Hechicero", 4, "B"),
        ("Sombra Errante", 1400, 1300, "Luna", "Demonio", 4, "B"),
        ("Jinete Espectral", 1700, 1900, "Júpiter", "Guerrero", 6, "A"),
        ("Alma del Bosque", 1200, 2200, "Venus", "Bestia", 5, "A"),
        ("Fénix Renacido", 2400, 2000, "Sol", "Ave", 7, "A+"),
        ("Lanza del Vacío", 2100, 1000, "Urano", "Guerrero", 6, "A"),
        ("Señor de las Mareas", 2600, 2300, "Neptuno", "Aqua", 8, "S+"),
        ("Nexus Arcano", 1500, 1500, "Mercurio", "Hechicero", 5, "B"),
        ("Oso de Hierro", 1800, 2000, "Júpiter", "Bestia", 6, "A"),
        ("Cazador de Relámpagos", 2000, 1200, "Plutón", "Trueno", 6, "A"),
        ("Señor del Cementerio", 2200, 2100, "Luna", "Zombi", 7, "A+"),
        ("Aurora Dragón", 2700, 2100, "Sol", "Dragón", 8, "S"),
        ("hitotsu giant", 1200, 1000, "Marte", "Guerrero-Bestia", 4, "C")
        ("Baby Dragon", 1200, 700, "Urano", "Dragon", 3, "C")
        ("Ryu-kishin", 1000, 500, "Saturno", "Demonio", 3, "C")
        ("Feral Imp", 1300, 1400, "Luna", "Demonio", 4, "C")
        ("Winged Dragon #1", 1400, 1200, "Saturno", "Dragon", 4, "C")
        ("Mushroom Man", 800, 600, "Jupiter", "Planta", 2, "C")
        ("Shadow Specter", 500, 200, "Luna", "Zombi", 1, "C")
        ("Blackland Fire", 1500, 800, "Mercurio", "Dragon", 4, "B")
        ("Sword Arm of Dragon", 1750, 2030, "Urano", "Dinosaurio", 6, "B")
        ("Swamp Battleguard", 1800, 1500, "Mercurio", "Guerrero", 5, "A")
        ("Tyhone", 1200, 1400, "Saturno", "Ave", 4, "C")
        ("Battle Steer", 1800, 1300, "Luna", "Guerrero-Bestia", 5, "A")
        ("Flame Swordsman", 1800, 1600, "Marte", "Guerrero", 5, "A")
        ("Time Wizard", 500, 400, "Venus", "Hechicero", 2, "C")
        ("Right Leg of the Forbidden One", 200, 300, "Mercurio", "Hechicero", 1, "C")
        ("Left Leg of the Forbidden One", 200, 300, "Mercurio", "Hechicero", 1, "C")
        ("Right Arm of the Forbidden One", 200, 300, "Mercurio", "Hechicero", 1, "C")
        ("Left Arm of the Forbidden One", 200, 300, "Mercurio", "Hechicero", 1, "C")
    ]

    return [CartaBase(*c) for c in data]


# Inicialización
TODAS_LAS_CARTAS = crear_cartas()
CARTAS_POR_NOMBRE = {c.nombre: c for c in TODAS_LAS_CARTAS}


# ============================================================
#                 REGISTRO REAL DE FUSIONES
# ============================================================

def registrar_fusiones_fm():
    # Thunder Dragon + Thunder Dragon
    registrar_fusion("Trueno", "Trueno", "Dragón Trueno de Dos Cabezas")

    # Blue-Eyes x Dragón → Dragón Definitivo
    registrar_fusion("Dragón", "Dragón", "Dragón Definitivo de Ojos Azules")

    # Summoned Skull + Red-Eyes
    registrar_fusion("Demonio", "Dragón", "Dragón Cráneo Negro")

    # Red Eyes + Meteor
    registrar_fusion("Dragón", "Dragón", "Dragón Meteoro Negro")

    # Ave + Bestia
    registrar_fusion("Ave", "Bestia", "Punished Eagle")

    # Demonio + Zombi
    registrar_fusion("Demonio", "Zombi", "Skull Knight")

    # Guerrero + Bestia
    registrar_fusion("Guerrero", "Bestia", "Rabid Horseman")


registrar_fusiones_fm()
vincular_fusiones(TODAS_LAS_CARTAS)
