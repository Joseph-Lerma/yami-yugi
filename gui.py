# gui.py - Interfaz gráfica con BOTÓN DE ATACAR añadido
import pygame
import sys
import os
from pygame.locals import *
import random
from cartas import CartaEnJuego, TODAS_LAS_CARTAS, CARTAS_POR_NOMBRE
from estado import GameState
from acciones import aplicar_accion_real, acciones_posibles, Accion
from algoritmo_minimax import elegir_mejor_accion
from configuraciones import *

# Inicializar Pygame
pygame.init()

# Configuración de pantalla
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Yu-Gi-Oh! Forbidden Memories - IA Project")

# Colores (tema Yu-Gi-Oh!)
COLORS = {
    'background': (15, 15, 30),
    'field_ia': (40, 20, 60),
    'field_player': (20, 40, 60),
    'card_back': (80, 20, 20),
    'card_front': (240, 230, 210),
    'attack': (220, 60, 60),
    'defense': (60, 120, 220),
    'text': (240, 220, 180),
    'highlight': (255, 215, 0),
    'button': (180, 50, 50),
    'button_hover': (220, 70, 70),
    'attack_button': (220, 60, 60),
    'attack_button_hover': (255, 100, 100),
    'log': (30, 30, 50),
}

# Fuentes
try:
    title_font = pygame.font.Font(None, 48)
    header_font = pygame.font.Font(None, 36)
    card_font = pygame.font.Font(None, 24)
    small_font = pygame.font.Font(None, 20)
    log_font = pygame.font.Font(None, 22)
except:
    # Fallback a fuentes por defecto
    title_font = pygame.font.SysFont('arial', 48)
    header_font = pygame.font.SysFont('arial', 36)
    card_font = pygame.font.SysFont('arial', 24)
    small_font = pygame.font.SysFont('arial', 20)
    log_font = pygame.font.SysFont('arial', 22)

# Dimensiones de carta
CARD_WIDTH = 120
CARD_HEIGHT = 160
CARD_MARGIN = 10

# Cargar imágenes de cartas
card_images = {}
def load_card_images():
    assets_dir = "imagenes"
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)
        print(f"Directorio '{assets_dir}' creado. Coloca aquí las imágenes de las cartas.")
    
    for carta in TODAS_LAS_CARTAS:
        possible_names = [
            f"{carta.nombre.lower().replace(' ', '_').replace('-', '_')}.jpg",
            f"{carta.nombre.lower().replace(' ', '_').replace('-', '_')}.png",
            f"{carta.nombre.lower().replace(' ', '')}.jpg",
            f"{carta.nombre.lower().replace(' ', '')}.png",
        ]
        
        loaded = False
        for filename in possible_names:
            path = os.path.join(assets_dir, filename)
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path)
                    img = pygame.transform.smoothscale(img, (CARD_WIDTH, CARD_HEIGHT))
                    card_images[carta.nombre] = img
                    loaded = True
                    break
                except:
                    continue
        
        if not loaded:
            card_images[carta.nombre] = create_card_placeholder(carta)

def create_card_placeholder(carta):
    surf = pygame.Surface((CARD_WIDTH, CARD_HEIGHT))
    
    type_colors = {
        'Dragón': (180, 50, 50),
        'Hechicero': (100, 50, 180),
        'Guerrero': (50, 100, 180),
        'Bestia': (180, 140, 50),
        'Aqua': (50, 100, 200),
        'Trueno': (255, 215, 0),
        'Demonio': (100, 20, 100),
        'Zombi': (50, 100, 50),
        'Ave': (200, 150, 50),
        'Guerrero-Bestia': (150, 100, 50),
    }
    
    color = type_colors.get(carta.tipo, (100, 100, 100))
    surf.fill(color)
    pygame.draw.rect(surf, (240, 240, 240), surf.get_rect(), 3)
    
    display_name = carta.nombre[:15] + "..." if len(carta.nombre) > 15 else carta.nombre
    name_surf = small_font.render(display_name, True, (255, 255, 255))
    name_rect = name_surf.get_rect(center=(CARD_WIDTH//2, 30))
    surf.blit(name_surf, name_rect)
    
    stats_text = f"ATK: {carta.ataque} DEF: {carta.defensa}"
    stats_surf = small_font.render(stats_text, True, (255, 255, 255))
    stats_rect = stats_surf.get_rect(center=(CARD_WIDTH//2, CARD_HEIGHT-30))
    surf.blit(stats_surf, stats_rect)
    
    type_surf = small_font.render(carta.tipo[:12], True, (200, 200, 200))
    type_rect = type_surf.get_rect(center=(CARD_WIDTH//2, CARD_HEIGHT-60))
    surf.blit(type_surf, type_rect)
    
    return surf

# Clase para botones
class Button:
    def __init__(self, x, y, width, height, text, action=None, color_scheme="normal"):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.hovered = False
        self.color_scheme = color_scheme  # "normal", "attack", "special"
    
    def draw(self, surface):
        if self.color_scheme == "attack":
            color = COLORS['attack_button_hover'] if self.hovered else COLORS['attack_button']
        else:
            color = COLORS['button_hover'] if self.hovered else COLORS['button']
        
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['highlight'], self.rect, 2, border_radius=8)
        
        text_surf = card_font.render(self.text, True, COLORS['text'])
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        return self.hovered
    
    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.action:
                    return self.action()
        return None

# Clase principal del juego GUI
class YugiohGameGUI:
    def __init__(self):
        self.state = GameState()
        self.selected_card = None          # Carta en mano seleccionada
        self.selected_zone = None          # Zona de tu campo seleccionada
        self.selected_enemy_zone = None    # Zona enemiga seleccionada para atacar
        self.log_messages = []
        self.game_phase = "main"
        self.ia_thinking = False
        self.last_ia_action = None
        
        # Crear mazos iniciales
        self.create_decks()
        self.state.inicializar()
        
        # Cargar imágenes
        load_card_images()
        
        # Botones - ¡AHORA CON BOTÓN DE ATACAR!
        button_y = SCREEN_HEIGHT - 100
        button_width = 140
        button_spacing = 10
        
        self.buttons = [
            Button(50, button_y, button_width, 40, "Terminar Turno", self.end_turn),
            Button(50 + button_width + button_spacing, button_y, button_width, 40, "Pasar", self.pass_turn),
            Button(50 + 2*(button_width + button_spacing), button_y, button_width, 40, "Cambiar Modo", self.change_mode),
            Button(50 + 3*(button_width + button_spacing), button_y, button_width, 40, "Fusionar", self.fuse_selected),
            Button(50 + 4*(button_width + button_spacing), button_y, button_width, 40, "ATACAR", self.attack_selected, color_scheme="attack"),
            Button(SCREEN_WIDTH - 210, button_y, 200, 40, "Reiniciar Juego", self.restart_game),
        ]
        
        self.add_log("¡Comienza el duelo! Turno del Jugador")
    
    def create_decks(self):
        available_cards = TODAS_LAS_CARTAS.copy()
        deck_size = min(MAZO_TOTAL, len(available_cards) * 2)
        
        self.state.deck_jugador = []
        self.state.deck_ia = []
        
        for _ in range(deck_size // 2):
            base_card = random.choice(available_cards)
            self.state.deck_jugador.append(CartaEnJuego(base_card))
            base_card = random.choice(available_cards)
            self.state.deck_ia.append(CartaEnJuego(base_card))
        
        random.shuffle(self.state.deck_jugador)
        random.shuffle(self.state.deck_ia)
    
    def add_log(self, message):
        self.log_messages.append(message)
        if len(self.log_messages) > 10:
            self.log_messages.pop(0)
        print(f"LOG: {message}")
    
    def draw_card(self, carta, x, y, selected=False, is_hand=True, modo="ataque", is_enemy=False):
        if hasattr(carta, 'base') and hasattr(carta.base, 'nombre'):
            carta_base = carta.base
        else:
            carta_base = carta
        
        card_surf = pygame.Surface((CARD_WIDTH, CARD_HEIGHT), pygame.SRCALPHA)
        
        if carta_base.nombre in card_images:
            card_surf.blit(card_images[carta_base.nombre], (0, 0))
        else:
            placeholder = create_card_placeholder(carta_base)
            card_surf.blit(placeholder, (0, 0))
        
        # Resaltar selección (diferente color para enemigo)
        if selected:
            if is_enemy:
                pygame.draw.rect(card_surf, (255, 100, 100), card_surf.get_rect(), 4)  # Rojo para enemigo
            else:
                pygame.draw.rect(card_surf, COLORS['highlight'], card_surf.get_rect(), 4)
        
        # Modo (si está en campo)
        if not is_hand:
            mode_color = COLORS['attack'] if modo == "ataque" else COLORS['defense']
            pygame.draw.rect(card_surf, mode_color, (5, 5, CARD_WIDTH-10, 8))
            
            mode_text = "ATK" if modo == "ataque" else "DEF"
            mode_surf = small_font.render(mode_text, True, mode_color)
            card_surf.blit(mode_surf, (10, 5))
        
        # Stats
        stats_text = f"ATK:{carta_base.ataque} DEF:{carta_base.defensa}"
        stats_surf = small_font.render(stats_text, True, COLORS['text'])
        stats_bg = pygame.Surface((CARD_WIDTH-10, 20), pygame.SRCALPHA)
        stats_bg.fill((0, 0, 0, 180))
        card_surf.blit(stats_bg, (5, CARD_HEIGHT-25))
        card_surf.blit(stats_surf, (10, CARD_HEIGHT-25))
        
        screen.blit(card_surf, (x, y))
        return pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)
    
    def draw_field(self):
        screen.fill(COLORS['background'])
        
        # Título
        title = title_font.render("Yu-Gi-Oh! Forbidden Memories - IA Project", True, COLORS['highlight'])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 10))
        
        # ========== CAMPO IA ==========
        ia_field_rect = pygame.Rect(100, 100, SCREEN_WIDTH-200, 150)
        pygame.draw.rect(screen, COLORS['field_ia'], ia_field_rect, border_radius=10)
        pygame.draw.rect(screen, COLORS['highlight'], ia_field_rect, 3, border_radius=10)
        
        lp_text = header_font.render(f"IA - LP: {self.state.lp_ia}", True, (220, 100, 100))
        screen.blit(lp_text, (150, 120))
        
        # Cartas en campo IA (ENEMIGO)
        for i in range(5):
            x = 150 + i * (CARD_WIDTH + 20)
            y = 180
            zone_rect = pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)
            pygame.draw.rect(screen, (80, 50, 50), zone_rect, 1)  # Rojo oscuro para zona enemiga
            
            if self.state.campo_ia[i]:
                selected = (self.selected_enemy_zone == i)
                self.draw_card(
                    self.state.campo_ia[i].carta, 
                    x, y, 
                    selected=selected, 
                    is_hand=False,
                    modo=self.state.campo_ia[i].modo,
                    is_enemy=True
                )
        
        # ========== CAMPO JUGADOR ==========
        player_field_rect = pygame.Rect(100, 400, SCREEN_WIDTH-200, 150)
        pygame.draw.rect(screen, COLORS['field_player'], player_field_rect, border_radius=10)
        pygame.draw.rect(screen, COLORS['highlight'], player_field_rect, 3, border_radius=10)
        
        lp_text = header_font.render(f"Jugador - LP: {self.state.lp_jugador}", True, (100, 180, 255))
        screen.blit(lp_text, (150, 420))
        
        # Cartas en campo Jugador
        for i in range(5):
            x = 150 + i * (CARD_WIDTH + 20)
            y = 480
            zone_rect = pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)
            pygame.draw.rect(screen, (50, 50, 80), zone_rect, 1)  # Azul para zona aliada
            
            if self.state.campo_jugador[i]:
                selected = (self.selected_zone == i and self.selected_card is None)
                self.draw_card(
                    self.state.campo_jugador[i].carta, 
                    x, y, 
                    selected=selected, 
                    is_hand=False,
                    modo=self.state.campo_jugador[i].modo
                )
        
        # ========== MANO JUGADOR ==========
        hand_y = 650
        hand_label = header_font.render("Tu Mano:", True, COLORS['text'])
        screen.blit(hand_label, (150, hand_y - 30))
        
        hand_width = min(len(self.state.mano_jugador), 7) * (CARD_WIDTH + 10)
        hand_start_x = max(150, (SCREEN_WIDTH - hand_width) // 2)
        
        for i, carta in enumerate(self.state.mano_jugador[:7]):
            x = hand_start_x + i * (CARD_WIDTH + 10)
            selected = (self.selected_card == carta)
            card_rect = self.draw_card(carta, x, hand_y, selected=selected, is_hand=True)
            carta.gui_rect = card_rect
        
        # ========== PANEL DE INFORMACIÓN ==========
        info_panel = pygame.Rect(50, 330, 1100, 60)
        pygame.draw.rect(screen, COLORS['log'], info_panel, border_radius=8)
        pygame.draw.rect(screen, COLORS['highlight'], info_panel, 2, border_radius=8)
        
        turn_color = (100, 180, 255) if self.state.turno == "jugador" else (220, 100, 100)
        turn_text = header_font.render(f"TURNO: {self.state.turno.upper()}", True, turn_color)
        screen.blit(turn_text, (SCREEN_WIDTH//2 - turn_text.get_width()//2, 350))
        
        # ========== LOG DE ACCIONES ==========
        log_panel = pygame.Rect(50, SCREEN_HEIGHT - 200, 1100, 80)
        pygame.draw.rect(screen, COLORS['log'], log_panel, border_radius=8)
        pygame.draw.rect(screen, COLORS['highlight'], log_panel, 2, border_radius=8)
        
        log_label = card_font.render("Log de Acciones:", True, COLORS['highlight'])
        screen.blit(log_label, (70, SCREEN_HEIGHT - 195))
        
        for i, msg in enumerate(self.log_messages[-3:]):
            msg_surf = log_font.render(msg, True, COLORS['text'])
            screen.blit(msg_surf, (70, SCREEN_HEIGHT - 165 + i * 25))
        
        # ========== BOTONES ==========
        for button in self.buttons:
            button.draw(screen)
        
        # ========== INDICADORES DE SELECCIÓN ==========
        if self.selected_card:
            select_text = small_font.render(f"Seleccionado: {self.selected_card.base.nombre}", True, COLORS['highlight'])
            screen.blit(select_text, (150, SCREEN_HEIGHT - 150))
        elif self.selected_zone is not None:
            monster = self.state.campo_jugador[self.selected_zone]
            if monster:
                select_text = small_font.render(f"Monstruo seleccionado: {monster.carta.base.nombre}", True, COLORS['highlight'])
                screen.blit(select_text, (150, SCREEN_HEIGHT - 150))
        
        if self.selected_enemy_zone is not None:
            monster = self.state.campo_ia[self.selected_enemy_zone]
            if monster:
                select_text = small_font.render(f"Objetivo: {monster.carta.base.nombre} (IA)", True, (255, 100, 100))
                screen.blit(select_text, (150, SCREEN_HEIGHT - 130))
        
        # Instrucciones
        if self.state.turno == "jugador" and not self.ia_thinking:
            if self.selected_zone is not None and self.selected_enemy_zone is not None:
                instr = "¡Listo para atacar! Presiona el botón ATACAR"
            elif self.selected_zone is not None:
                instr = "Selecciona un monstruo enemigo como objetivo, luego presiona ATACAR"
            else:
                instr = "Selecciona tu monstruo (campo) o carta (mano), luego selecciona acción"
            
            instr_text = small_font.render(instr, True, (200, 200, 200))
            screen.blit(instr_text, (SCREEN_WIDTH//2 - instr_text.get_width()//2, SCREEN_HEIGHT - 40))
    
    def handle_click(self, pos):
        """Manejar clics del mouse - AHORA CON SELECCIÓN DE ENEMIGOS"""
        if self.state.turno != "jugador" or self.ia_thinking:
            return
        
        # 1. Clic en cartas de la mano
        for carta in self.state.mano_jugador[:7]:
            if hasattr(carta, 'gui_rect') and carta.gui_rect.collidepoint(pos):
                self.selected_card = carta
                self.selected_zone = None
                self.selected_enemy_zone = None
                self.add_log(f"Seleccionada carta: {carta.base.nombre}")
                return
        
        # 2. Clic en monstruos ENEMIGOS (campo IA) - PARA ATACAR
        for i in range(5):
            zone_rect = pygame.Rect(150 + i * (CARD_WIDTH + 20), 180, CARD_WIDTH, CARD_HEIGHT)
            if zone_rect.collidepoint(pos) and self.state.campo_ia[i]:
                if self.selected_zone is not None:
                    # Ya tenemos un monstruo seleccionado, este es el objetivo
                    self.selected_enemy_zone = i
                    enemy = self.state.campo_ia[i]
                    self.add_log(f"Objetivo seleccionado: {enemy.carta.base.nombre}")
                else:
                    # Solo seleccionar para ver
                    self.selected_enemy_zone = i
                    self.selected_card = None
                    self.selected_zone = None
                return
        
        # 3. Clic en monstruos ALIADOS (campo jugador)
        for i in range(5):
            zone_rect = pygame.Rect(150 + i * (CARD_WIDTH + 20), 480, CARD_WIDTH, CARD_HEIGHT)
            if zone_rect.collidepoint(pos):
                if self.selected_card:
                    # Jugar carta seleccionada en esta zona
                    self.play_card_to_zone(i)
                elif self.state.campo_jugador[i]:
                    # Seleccionar monstruo aliado (para atacar o cambiar modo)
                    self.selected_zone = i
                    self.selected_card = None
                    monster = self.state.campo_jugador[i]
                    self.add_log(f"Monstruo seleccionado: {monster.carta.base.nombre}")
                return
        
        # 4. Clic fuera de todo -> deseleccionar
        self.selected_card = None
        self.selected_zone = None
        self.selected_enemy_zone = None
    
    def play_card_to_zone(self, zone):
        if not self.selected_card or self.state.campo_jugador[zone]:
            return
        
        accion = Accion("jugar", {"carta": self.selected_card, "zona": zone})
        aplicar_accion_real(self.state, accion)
        self.add_log(f"Jugado {self.selected_card.base.nombre} en zona {zone}")
        self.selected_card = None
    
    def end_turn(self):
        if self.state.turno != "jugador" or self.ia_thinking:
            return
        
        self.state.terminar_turno()
        self.add_log("Turno terminado. Turno de la IA")
        self.ia_thinking = True
        self.selected_card = None
        self.selected_zone = None
        self.selected_enemy_zone = None
    
    def pass_turn(self):
        if self.state.turno != "jugador" or self.ia_thinking:
            return
        
        accion = Accion("pasar", {})
        aplicar_accion_real(self.state, accion)
        self.add_log("Turno pasado")
        self.selected_card = None
        self.selected_zone = None
        self.selected_enemy_zone = None
    
    def change_mode(self):
        if self.state.turno != "jugador" or self.ia_thinking:
            return
        
        if self.selected_zone is not None and self.state.campo_jugador[self.selected_zone]:
            accion = Accion("cambiar_modo", {"zona": self.selected_zone})
            aplicar_accion_real(self.state, accion)
            monster = self.state.campo_jugador[self.selected_zone]
            new_mode = "defensa" if monster.modo == "ataque" else "ataque"
            self.add_log(f"Cambiado modo de {monster.carta.base.nombre} a {new_mode}")
        else:
            self.add_log("Selecciona un monstruo en campo primero")
    
    def fuse_selected(self):
        if self.state.turno != "jugador" or self.ia_thinking:
            return
        
        if self.selected_card:
            for carta in self.state.mano_jugador:
                if carta != self.selected_card and self.state.es_fusion_valida(self.selected_card, carta):
                    accion = Accion("fusionar", {"c1": self.selected_card, "c2": carta})
                    aplicar_accion_real(self.state, accion)
                    self.add_log(f"Fusionado {self.selected_card.base.nombre} + {carta.base.nombre}")
                    self.selected_card = None
                    return
        
        fusion_found = False
        for i in range(len(self.state.mano_jugador)):
            for j in range(i+1, len(self.state.mano_jugador)):
                c1, c2 = self.state.mano_jugador[i], self.state.mano_jugador[j]
                if self.state.es_fusion_valida(c1, c2):
                    accion = Accion("fusionar", {"c1": c1, "c2": c2})
                    aplicar_accion_real(self.state, accion)
                    self.add_log(f"Fusionado {c1.base.nombre} + {c2.base.nombre}")
                    fusion_found = True
                    break
            if fusion_found:
                break
        
        if not fusion_found:
            self.add_log("No hay fusiones posibles en tu mano")
    
    def attack_selected(self):
        """NUEVO: Atacar con monstruo seleccionado a objetivo enemigo"""
        if self.state.turno != "jugador" or self.ia_thinking:
            return
        
        if self.selected_zone is None:
            self.add_log("Selecciona un monstruo tuyo primero")
            return
        
        if self.selected_enemy_zone is None:
            # Ataque directo (sin monstruos enemigos)
            if all(e is None for e in self.state.campo_ia):
                accion = Accion("atacar", {
                    "zona_atacante": self.selected_zone,
                    "zona_objetivo": None
                })
                aplicar_accion_real(self.state, accion)
                monster = self.state.campo_jugador[self.selected_zone]
                self.add_log(f"{monster.carta.base.nombre} ataca directamente!")
                self.selected_zone = None
                self.selected_enemy_zone = None
                return
            else:
                self.add_log("Selecciona un monstruo enemigo como objetivo")
                return
        
        # Ataque a monstruo enemigo
        accion = Accion("atacar", {
            "zona_atacante": self.selected_zone,
            "zona_objetivo": self.selected_enemy_zone
        })
        aplicar_accion_real(self.state, accion)
        
        atacante = self.state.campo_jugador[self.selected_zone]
        objetivo = self.state.campo_ia[self.selected_enemy_zone]
        
        if atacante and objetivo:
            self.add_log(f"{atacante.carta.base.nombre} ataca a {objetivo.carta.base.nombre}")
        
        # Limpiar selecciones
        self.selected_zone = None
        self.selected_enemy_zone = None
    
    def restart_game(self):
        self.__init__()
        self.add_log("¡Juego reiniciado!")
    
    def ia_turn_completo(self):
        """La IA ejecuta un turno completo con múltiples acciones"""
        if self.state.turno != "ia" or not self.ia_thinking:
            return
        
        print(f"\n=== TURNO COMPLETO IA ===")
        
        acciones_ejecutadas = []
        max_acciones = 5  # Límite para evitar loops
        
        for _ in range(max_acciones):
            try:
                # Obtener acciones posibles
                from acciones import acciones_posibles
                acciones = acciones_posibles(self.state)
                
                if not acciones:
                    print("No hay más acciones posibles")
                    break
                
                # Elegir la mejor acción
                accion = elegir_mejor_accion(self.state, PROFUNDIDAD_MINIMAX)
                
                if not accion:
                    print("Minimax no devolvió acción")
                    break
                
                # Evitar repetir la misma acción
                if accion.tipo == "pasar":
                    print("IA decide pasar")
                    break
                
                # Si ya cambió modo antes, no cambiar de nuevo
                if accion.tipo == "cambiar_modo" and any(a.tipo == "cambiar_modo" for a in acciones_ejecutadas):
                    print("Ya cambió modo, probando otra acción...")
                    # Buscar otra acción que no sea cambiar_modo
                    otras_acciones = [a for a in acciones if a.tipo != "cambiar_modo"]
                    if otras_acciones:
                        accion = elegir_mejor_accion(self.state, 1)  # Profundidad 1 rápido
                    else:
                        break
                
                print(f"IA ejecuta: {accion.tipo}")
                aplicar_accion_real(self.state, accion)
                acciones_ejecutadas.append(accion)
                
                # Registrar
                if accion.tipo == "atacar":
                    self.add_log("IA: Ataca")
                elif accion.tipo == "jugar":
                    self.add_log("IA: Juega carta")
                elif accion.tipo == "fusionar":
                    self.add_log("IA: Fusiona")
                elif accion.tipo == "cambiar_modo":
                    self.add_log("IA: Cambia modo")
                
                # Si es ataque y ya atacaron todos, terminar
                if accion.tipo == "atacar" and self.todos_monstruos_atacaron():
                    print("Todos los monstruos atacaron")
                    break
                
                # Pequeña pausa entre acciones para visualización
                pygame.time.delay(500)
                
            except Exception as e:
                print(f"Error en acción IA: {e}")
                break
        
        # Después de todas las acciones, terminar turno
        print("Terminando turno IA...")
        self.state.terminar_turno()
        self.add_log("IA termina turno")
        
        # Terminar pensamiento IA
        self.ia_thinking = False
        self.game_phase = "main"
        
        print(f"Acciones ejecutadas: {len(acciones_ejecutadas)}")
        print(f"Turno después de IA: {self.state.turno}")
        print("=== FIN TURNO COMPLETO IA ===\n")
    
    def check_game_over(self):
        if self.state.esta_terminado():
            winner = self.state.obtener_ganador()
            self.add_log(f"¡JUEGO TERMINADO! Ganador: {winner}")
            
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))
            
            game_over_font = pygame.font.Font(None, 72)
            game_over_text = game_over_font.render("¡FIN DEL JUEGO!", True, COLORS['highlight'])
            winner_text = header_font.render(f"Ganador: {winner}", True, COLORS['text'])
            
            screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, SCREEN_HEIGHT//2 - 50))
            screen.blit(winner_text, (SCREEN_WIDTH//2 - winner_text.get_width()//2, SCREEN_HEIGHT//2 + 30))
            
            pygame.display.flip()
            pygame.time.wait(3000)
            self.restart_game()
            return True
        return False
    
    def run(self):
        clock = pygame.time.Clock()
        running = True
        
        ia_timer = 0
        IA_THINK_TIME = 1500
        
        print("\n" + "="*60)
        print("YU-GI-OH! FORBIDDEN MEMORIES")
        print("CONTROLES:")
        print("1. Click en carta de mano para seleccionar")
        print("2. Click en zona vacía para jugar carta")
        print("3. Click en tu monstruo para seleccionarlo")
        print("4. Click en monstruo ENEMIGO para seleccionar objetivo")
        print("5. Botón ATACAR para atacar con monstruo seleccionado")
        print("="*60 + "\n")
        
        while running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                
                elif event.type == MOUSEMOTION:
                    for button in self.buttons:
                        button.check_hover(event.pos)
                
                elif event.type == MOUSEBUTTONDOWN:
                    if event.button == 1:
                        button_handled = False
                        for button in self.buttons:
                            result = button.handle_event(event)
                            if result is not None:
                                button_handled = True
                                break
                        
                        if not button_handled:
                            self.handle_click(event.pos)
            
            # Turno IA
            if self.state.turno == "ia" and not self.ia_thinking:
                self.ia_thinking = True
                ia_timer = pygame.time.get_ticks()
            
            if self.ia_thinking:
                current_time = pygame.time.get_ticks()
                if current_time - ia_timer > IA_THINK_TIME:
                     self.ia_turn_completo() 
            
            self.check_game_over()
            self.draw_field()
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    if not os.path.exists("imagenes"):
        os.makedirs("imagenes")
    
    try:
        game = YugiohGameGUI()
        game.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        input("Presiona Enter para salir...")