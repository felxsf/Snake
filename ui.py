import pygame
import time
import random
import sys
from settings import *
from worlds import world_manager

# Inicializar módulo de fuentes por si acaso
pygame.font.init()

# --- Tipografías ---
def get_font(size, bold=False):
    fonts = ['Segoe UI', 'Roboto', 'Helvetica', 'Arial', 'sans-serif']
    for font_name in fonts:
        try:
            return pygame.font.SysFont(font_name, size, bold=bold)
        except:
            continue
    return pygame.font.Font(None, size)

font_score = get_font(20, bold=True)  # Desktop title size/Score
font_title = get_font(20, bold=True)  # Main Titles
font_subtitle = get_font(16, bold=True) # Subtitles
font_msg = get_font(14)               # Body text
font_button = get_font(14, bold=True) # Buttons

# --- Componentes UI ---

# --- Icons Drawing Functions (Outline 2px, 24x24 standard) ---
def draw_icon_play(surface, color, rect):
    # Triangle pointing right
    # Enforce 24x24 centered in rect
    center = rect.center
    # Size 24x24 implies radius ~12
    # Triangle vertices
    # Tip (Right): center_x + 10, center_y
    # Top-Left: center_x - 8, center_y - 10
    # Bottom-Left: center_x - 8, center_y + 10
    
    # Use icon_primary color from settings if available, else passed color
    draw_color = COLORS.get('icon_primary', color)
    if color == COLORS['background']: draw_color = color # Keep contrast if selected
    
    points = [
        (center[0] - 6, center[1] - 10),
        (center[0] - 6, center[1] + 10),
        (center[0] + 10, center[1])
    ]
    pygame.draw.polygon(surface, draw_color, points, width=2)

def draw_icon_settings(surface, color, rect):
    # Gear-ish shape
    center = rect.center
    radius = 10 # 20px diameter circle
    
    draw_color = COLORS.get('icon_primary', color)
    if color == COLORS['background']: draw_color = color
    
    pygame.draw.circle(surface, draw_color, center, radius, width=2)
    # Spokes - vertical and horizontal lines extending a bit
    pygame.draw.line(surface, draw_color, (center[0]-12, center[1]), (center[0]+12, center[1]), 2)
    pygame.draw.line(surface, draw_color, (center[0], center[1]-12), (center[0], center[1]+12), 2)
    # Diagonals for detail
    # pygame.draw.line(surface, draw_color, (center[0]-8, center[1]-8), (center[0]+8, center[1]+8), 2)
    # pygame.draw.line(surface, draw_color, (center[0]-8, center[1]+8), (center[0]+8, center[1]-8), 2)

def draw_icon_quit(surface, color, rect):
    # Power/Exit icon (Circle with line or just X?)
    # Request says "Unificar estilo outline". Let's do a Power icon or X.
    # X is simpler and standard for "Exit" text.
    center = rect.center
    size = 8 # 16px span
    
    draw_color = COLORS.get('icon_primary', color)
    if color == COLORS['background']: draw_color = color
    
    pygame.draw.line(surface, draw_color, (center[0]-size, center[1]-size), (center[0]+size, center[1]+size), 2)
    pygame.draw.line(surface, draw_color, (center[0]-size, center[1]+size), (center[0]+size, center[1]-size), 2)

def draw_icon_back(surface, color, rect):
    # Arrow left
    center = rect.center
    
    draw_color = COLORS.get('icon_primary', color)
    if color == COLORS['background']: draw_color = color
    
    # Arrow head
    points = [
        (center[0] + 4, center[1] - 8),
        (center[0] - 6, center[1]),
        (center[0] + 4, center[1] + 8)
    ]
    pygame.draw.lines(surface, draw_color, False, points, width=2)
    # Arrow line
    pygame.draw.line(surface, draw_color, (center[0] - 6, center[1]), (center[0] + 8, center[1]), 2)

def draw_icon_search(surface, color, rect):
    # Magnifying glass (kept for World search if needed, though search bar removed)
    # Can be used for "Explore" or similar
    center = rect.center
    radius = 8
    
    draw_color = COLORS.get('icon_primary', color)
    if color == COLORS['background']: draw_color = color
    
    pygame.draw.circle(surface, draw_color, (center[0]-2, center[1]-2), radius, width=2)
    start = (center[0] + 4, center[1] + 4)
    end = (center[0] + 10, center[1] + 10)
    pygame.draw.line(surface, draw_color, start, end, 2)

def draw_icon_lock(surface, color, rect):
    # Padlock icon
    center = rect.center
    # Body
    body_w, body_h = 14, 10
    body_rect = pygame.Rect(center[0] - body_w//2, center[1], body_w, body_h)
    pygame.draw.rect(surface, color, body_rect, width=2)
    # Shackle
    shackle_rect = pygame.Rect(center[0] - 5, center[1] - 8, 10, 10)
    pygame.draw.arc(surface, color, shackle_rect, 0, 3.14, 2)
    pygame.draw.line(surface, color, (center[0] - 5, center[1] - 3), (center[0] - 5, center[1]), 2)
    pygame.draw.line(surface, color, (center[0] + 5, center[1] - 3), (center[0] + 5, center[1]), 2)

class Sidebar:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.items = [] # list of buttons
        self.expanded = False
        
    def add_item(self, button):
        # Adjust button size and position to fit sidebar
        # Using 8px Grid: Margin left/right = 8px or 16px?
        # Sidebar width 220. 24px padding horizontal (requested).
        # x = 24. width = 220 - 48 = 172.
        padding_h = 24
        button.rect.x = self.rect.x + padding_h
        button.rect.width = self.rect.width - (padding_h * 2)
        
        # Start items lower to make room for logo/title
        start_y = self.rect.y + 120 
        count = len(self.items)
        # Margin between elements: 16px (related options)
        button.rect.height = 40 # Standard height? Request doesn't specify button height, but implies padding vertical 16px
        # If padding vertical is 16px, content + 32px? 
        # Let's stick to fixed height 48px (multiple of 8)
        button.rect.height = 48
        
        button.rect.y = start_y + (count * (button.rect.height + 16)) 
        button.original_rect = button.rect.copy()
        self.items.append(button)
        
    def draw(self, surface):
        # Background
        pygame.draw.rect(surface, COLORS['background'], self.rect)
        pygame.draw.line(surface, COLORS['border'], (self.rect.right, self.rect.top), (self.rect.right, self.rect.bottom), 2)
        
        # Draw Logo/Title
        title_surf = font_title.render("SNAKE", True, COLORS['snake_head'])
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.rect.y + 50))
        surface.blit(title_surf, title_rect)
        
        for item in self.items:
            item.draw(surface)
            
    def handle_event(self, event):
        for item in self.items:
            res = item.handle_event(event)
            if res: return res
        return None

class Button:
    def __init__(self, text, x, y, width, height, action_value=None, icon_func=None):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.original_rect = self.rect.copy()
        self.action_value = action_value
        self.is_hovered = False
        self.is_selected = False
        self.icon_func = icon_func
        self.scale = 1.0
        self.target_scale = 1.0
        self.hover_progress = 0.0
        
    def draw(self, surface):
        # Animation logic
        # Hover Color Interpolation
        if self.is_hovered:
            self.hover_progress = min(1.0, self.hover_progress + 0.1) # approx 200ms at 60fps (0.1 per frame = 10 frames = 160ms)
        else:
            self.hover_progress = max(0.0, self.hover_progress - 0.1)
            
        # Scale Interpolation
        self.scale += (self.target_scale - self.scale) * 0.2
        
        # Calculate scaled rect for drawing (centered)
        w = self.original_rect.width * self.scale
        h = self.original_rect.height * self.scale
        draw_rect = pygame.Rect(
            self.original_rect.centerx - w/2,
            self.original_rect.centery - h/2,
            w, h
        )

        # Color Interpolation logic
        # Base: button_bg -> Hover: button_hover
        # Active (selected): button_active
        
        if self.is_selected:
             current_bg = COLORS['button_active']
             current_text = COLORS['background']
             border_color = COLORS['focus_outline'] # Active gets focus color border
        else:
             # Lerp between bg and hover
             c1 = COLORS['button_bg']
             c2 = COLORS['button_hover']
             t = self.hover_progress
             current_bg = (
                 int(c1[0] + (c2[0]-c1[0])*t),
                 int(c1[1] + (c2[1]-c1[1])*t),
                 int(c1[2] + (c2[2]-c1[2])*t)
             )
             current_text = COLORS.get('button_text', COLORS['text'])
             border_color = COLORS['border']
             
             if self.is_hovered:
                 border_color = COLORS['focus_outline'] # Focus outline on hover too? Request says "Focus: outline"
            
        pygame.draw.rect(surface, current_bg, draw_rect, border_radius=8)
        pygame.draw.rect(surface, border_color, draw_rect, width=2, border_radius=8)
        
        # Draw Icon if exists
        text_offset_x = 0
        if self.icon_func:
            # Icon size 24x24 standard
            icon_size = 24
            # Vertical center
            icon_y = draw_rect.centery - icon_size/2
            icon_x = draw_rect.left + 16 # Padding horizontal internal?
            
            icon_rect = pygame.Rect(icon_x, icon_y, icon_size, icon_size)
            
            # Icon color
            icon_col = current_text
            if self.is_selected: icon_col = COLORS['background']
            
            self.icon_func(surface, icon_col, icon_rect)
            text_offset_x = 20 # Push text a bit right
            
        text_surf = font_button.render(self.text, True, current_text)
        # Center text in remaining space? Or just center + offset?
        # If icon exists, text should be centered relative to the whole button or just to the right?
        # Usually centered overall looks best if icon is small, or left aligned if list.
        # Sidebar items usually left aligned icon + text.
        
        if self.icon_func:
             # Left align text after icon
             text_rect = text_surf.get_rect(midleft=(draw_rect.left + 50, draw_rect.centery))
        else:
             text_rect = text_surf.get_rect(center=(draw_rect.centerx, draw_rect.centery))
             
        surface.blit(text_surf, text_rect)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
            self.target_scale = 1.05 if self.is_hovered else 1.0
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered:
                # Click animation effect (shrink slightly)
                self.scale = 0.95
                return self.action_value
        return None

class Toggle:
    def __init__(self, x, y, width, height, value=False, label=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.value = value
        self.label = label
        
    def draw(self, surface):
        # Draw Label
        if self.label:
            lbl_surf = font_button.render(self.label, True, COLORS['text'])
            lbl_rect = lbl_surf.get_rect(midright=(self.rect.left - 15, self.rect.centery))
            surface.blit(lbl_surf, lbl_rect)
            
        # Draw Track
        track_color = COLORS['button_active'] if self.value else COLORS['button_bg']
        pygame.draw.rect(surface, track_color, self.rect, border_radius=int(self.rect.height/2))
        pygame.draw.rect(surface, COLORS['border'], self.rect, width=2, border_radius=int(self.rect.height/2))
        
        # Draw Thumb
        thumb_x = self.rect.right - self.rect.height + 2 if self.value else self.rect.x + 2
        thumb_rect = pygame.Rect(thumb_x, self.rect.y + 2, self.rect.height - 4, self.rect.height - 4)
        pygame.draw.ellipse(surface, COLORS['text'], thumb_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.value = not self.value
                return self.value
        return None

# --- Menu System Classes ---

class MenuScreen:
    def __init__(self, title, manager):
        self.title = title
        self.manager = manager
        self.components = []
        self.animation_offset = 0
        
    def add_component(self, component):
        self.components.append(component)
        
    def update(self):
        # Animation entry logic
        self.animation_offset *= 0.8
        
    def draw(self, surface):
        w, h = surface.get_width(), surface.get_height()
        # Draw Title
        title_surf = font_title.render(self.title, True, COLORS['snake_head'])
        title_rect = title_surf.get_rect(center=(w/2, h/6 + self.animation_offset))
        surface.blit(title_surf, title_rect)
        
        for comp in self.components:
            # Adjust component position based on animation if needed
            # For simplicity, we just draw them
            if hasattr(comp, 'draw'):
                comp.draw(surface)

    def handle_event(self, event):
        for comp in self.components:
            if hasattr(comp, 'handle_event'):
                res = comp.handle_event(event)
                if res is not None:
                    return res
        return None

class MenuManager:
    def __init__(self):
        self.screens = {}
        self.current_screen_id = None
        # self.current_screen = None # Removed to avoid confusion
        self.history = []
        
    def add_screen(self, name, screen):
        self.screens[name] = screen
        
    def switch_to(self, screen_id):
        self.current_screen_id = screen_id
        # Reset animation or trigger transition
        if screen_id in self.screens:
            self.screens[screen_id].animation_offset = -WIDTH # Slide in from left
            
    def get_current(self):
        return self.screens.get(self.current_screen_id)

    def go_back(self):
        # Simplistic history or just go main
        if self.current_screen_id != "main":
            self.switch_to("main")

class DashboardLayout:
    def __init__(self, menu_manager):
        self.menu_manager = menu_manager
        # Sidebar width responsive? For now fixed 220px for better look
        sidebar_width = 220
        self.sidebar = Sidebar(0, 0, sidebar_width, HEIGHT)
        self.content_rect = pygame.Rect(sidebar_width, 0, WIDTH-sidebar_width, HEIGHT)
        
        # Init Sidebar Items
        # Group: Navigation
        btn_home = Button("Inicio", 0, 0, 0, 50, "GOTO_MAIN", draw_icon_play)
        btn_worlds = Button("Mundos", 0, 0, 0, 50, "GOTO_WORLDS", draw_icon_search)
        btn_settings = Button("Ajustes", 0, 0, 0, 50, "GOTO_SETTINGS", draw_icon_settings)
        btn_exit = Button("Salir", 0, 0, 0, 50, "EXIT", draw_icon_quit)
        
        self.sidebar.add_item(btn_home)
        self.sidebar.add_item(btn_worlds)
        self.sidebar.add_item(btn_settings)
        self.sidebar.add_item(btn_exit)
        
    def draw(self, surface):
        # Background gradient with animation (moved from main loop logic to here effectively for background)
        draw_background_gradient(surface)
        
        # 1. Draw Sidebar
        self.sidebar.draw(surface)
        
        # 2. Draw Content Area (Current Screen)
        current_screen = self.menu_manager.get_current()
        if current_screen:
            # Clip drawing to content area
            content_surf = surface.subsurface(self.content_rect)
            current_screen.draw(content_surf)
            
    def handle_event(self, event):
        # Sidebar has priority
        res = self.sidebar.handle_event(event)
        if res: return res
            
        # Content
        current_screen = self.menu_manager.get_current()
        if current_screen:
            # We need to shift mouse events for the content area.
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
                # Correct approach: transform event pos.
                local_event = pygame.event.Event(event.type, **event.__dict__)
                if hasattr(local_event, 'pos'):
                    local_event.pos = (local_event.pos[0] - self.content_rect.x, local_event.pos[1])
                return current_screen.handle_event(local_event)
            else:
                return current_screen.handle_event(event)
        return None

class WorldSelectScreen(MenuScreen):
    def __init__(self, manager, width=WIDTH, height=HEIGHT):
        super().__init__("Mundos", manager)
        self.world_ids = list(world_manager.worlds.keys())
        self.current_idx = 0
        self.selected_difficulty = "Medio" # Default
        
        cx, cy = width//2, height//2
        
        # Botones de navegación
        self.btn_prev = Button("<", cx - 250, cy, 50, 50, "PREV_WORLD")
        self.btn_next = Button(">", cx + 200, cy, 50, 50, "NEXT_WORLD")
        self.btn_play = Button("Jugar", cx - 100, cy + 150, 200, 50, "PLAY_WORLD", draw_icon_play)
        
        # Selectores de Dificultad (Botones pequeños dentro de la tarjeta o debajo)
        # Posición se ajustará en draw
        self.btn_easy = Button("Fácil", cx - 120, cy + 80, 70, 30, "DIFF_EASY")
        self.btn_med = Button("Medio", cx - 35, cy + 80, 70, 30, "DIFF_MED")
        self.btn_hard = Button("Difícil", cx + 50, cy + 80, 70, 30, "DIFF_HARD")
        
        self.add_component(self.btn_prev)
        self.add_component(self.btn_next)
        self.add_component(self.btn_play)
        self.add_component(self.btn_easy)
        self.add_component(self.btn_med)
        self.add_component(self.btn_hard)
        
    def update_highscores(self, scores, global_score=0):
        self.world_scores = scores
        self.global_score = global_score

    def draw(self, surface):
        super().draw(surface) # Dibuja título y componentes
        
        w, h = surface.get_width(), surface.get_height()
        
        # Obtener datos del mundo actual
        w_id = self.world_ids[self.current_idx]
        world = world_manager.worlds[w_id]
        
        # --- Tarjeta de Información ---
        card_w, card_h = 380, 300 # Aumentado para acomodar más info
        card_rect = pygame.Rect(w//2 - card_w//2, h//2 - card_h//2, card_w, card_h)
        
        # Usar colores específicos de tarjeta
        c_bg = COLORS.get('card_bg', COLORS['button_bg'])
        c_border = COLORS.get('card_border', COLORS['border'])
        
        pygame.draw.rect(surface, c_bg, card_rect, border_radius=15)
        pygame.draw.rect(surface, c_border, card_rect, width=2, border_radius=15)
        
        # Actualizar posición de botones de dificultad relativos a la tarjeta
        cx, cy = w//2, h//2
        self.btn_easy.rect.topleft = (cx - 120, card_rect.top + 130)
        self.btn_med.rect.topleft = (cx - 35, card_rect.top + 130)
        self.btn_hard.rect.topleft = (cx + 50, card_rect.top + 130)
        
        # Highlight selected difficulty
        self.btn_easy.is_selected = (self.selected_difficulty == "Fácil")
        self.btn_med.is_selected = (self.selected_difficulty == "Medio")
        self.btn_hard.is_selected = (self.selected_difficulty == "Difícil")
        
        # Icono de candado si está bloqueado
        if world.locked:
            lock_center = (card_rect.right - 40, card_rect.top + 40)
            lock_rect = pygame.Rect(lock_center[0]-15, lock_center[1]-15, 30, 30)
            draw_icon_lock(surface, COLORS.get('locked_text', (200,50,50)), lock_rect)
        
        # Nombre
        name_surf = font_button.render(world.name, True, COLORS['snake_head'])
        name_rect = name_surf.get_rect(center=(w//2, card_rect.top + 30))
        surface.blit(name_surf, name_rect)
        
        # Descripción
        desc_lines = world.description.split('. ')
        y_off = 65
        for line in desc_lines:
            if not line: continue
            desc_surf = font_msg.render(line, True, COLORS['text'])
            desc_rect = desc_surf.get_rect(center=(w//2, card_rect.top + y_off))
            surface.blit(desc_surf, desc_rect)
            y_off += 25
            
        # Label Dificultad
        diff_label = font_msg.render("Nivel / Dificultad:", True, COLORS['text'])
        diff_rect = diff_label.get_rect(center=(w//2, card_rect.top + 115))
        surface.blit(diff_label, diff_rect)
        
        # Obtener Stats para dificultad seleccionada
        current_stats = {"last": 0, "max": 0}
        if hasattr(self, 'world_scores') and world.name in self.world_scores:
            world_data = self.world_scores[world.name]
            # Check for new dict format
            if isinstance(world_data, dict):
                if self.selected_difficulty in world_data:
                    entry = world_data[self.selected_difficulty]
                    if isinstance(entry, dict):
                        current_stats = entry
                    else:
                        # Legacy or simple format
                        current_stats["max"] = entry
            else:
                # Legacy format (int) - ignore for specific difficulty view
                pass
        
        # Mostrar Estadísticas
        stats_y = card_rect.top + 180
        
        # Last Score
        last_text = f"Última: {current_stats.get('last', 0)}"
        last_surf = font_msg.render(last_text, True, COLORS.get('text', (200,200,200)))
        last_rect = last_surf.get_rect(center=(w//2 - 80, stats_y))
        surface.blit(last_surf, last_rect)
        
        # Max Score
        max_text = f"Máxima: {current_stats.get('max', 0)}"
        max_surf = font_msg.render(max_text, True, COLORS.get('snake_body', (100, 255, 100)))
        max_rect = max_surf.get_rect(center=(w//2 + 80, stats_y))
        surface.blit(max_surf, max_rect)
        
        # Estado y Progreso de Desbloqueo (Global)
        if world.locked:
            status_text = "BLOQUEADO"
            status_color = COLORS.get('locked_text', (255, 50, 50))
            
            current_progress = getattr(self, 'global_score', 0)
            if world.unlock_score > 0:
                progress = min(1.0, current_progress / world.unlock_score)
                bar_w, bar_h = 200, 10
                bar_x = w//2 - bar_w//2
                bar_y = card_rect.bottom - 70
                
                pygame.draw.rect(surface, COLORS.get('progress_bar_bg', (40,40,60)), (bar_x, bar_y, bar_w, bar_h), border_radius=5)
                fill_w = int(bar_w * progress)
                if fill_w > 0:
                    pygame.draw.rect(surface, COLORS.get('progress_bar_fill', (100,200,255)), (bar_x, bar_y, fill_w, bar_h), border_radius=5)
                
                prog_text = f"{current_progress}/{world.unlock_score} pts (Global)"
                prog_surf = font_msg.render(prog_text, True, COLORS['text'])
                prog_rect = prog_surf.get_rect(center=(w//2, bar_y - 15))
                surface.blit(prog_surf, prog_rect)
            else:
                req_text = f"Requiere {world.unlock_score} pts"
                req_surf = font_button.render(req_text, True, status_color)
                req_rect = req_surf.get_rect(center=(w//2, card_rect.bottom - 60))
                surface.blit(req_surf, req_rect)
            
            self.btn_play.text = "Bloqueado"
            self.btn_play.is_selected = True 
        else:
            status_text = "DESBLOQUEADO"
            status_color = COLORS.get('unlocked_text', (50, 255, 50))
            self.btn_play.text = "Jugar"
            self.btn_play.is_selected = False
            
        status_surf = font_button.render(status_text, True, status_color)
        status_rect = status_surf.get_rect(center=(w//2, card_rect.bottom - 30))
        surface.blit(status_surf, status_rect)
        
    def handle_event(self, event):
        res = super().handle_event(event)
        
        if res == "PREV_WORLD":
            self.current_idx = (self.current_idx - 1) % len(self.world_ids)
            return None
        elif res == "NEXT_WORLD":
            self.current_idx = (self.current_idx + 1) % len(self.world_ids)
            return None
        elif res == "DIFF_EASY":
            self.selected_difficulty = "Fácil"
            return None
        elif res == "DIFF_MED":
            self.selected_difficulty = "Medio"
            return None
        elif res == "DIFF_HARD":
            self.selected_difficulty = "Difícil"
            return None
        elif res == "PLAY_WORLD":
            w_id = self.world_ids[self.current_idx]
            world = world_manager.worlds[w_id]
            if not world.locked:
                world_manager.set_world(w_id)
                # Aplicar tema del mundo
                theme_manager.apply_theme(world.theme_key)
                # Determinar velocidad basada en dificultad seleccionada
                speed = 15
                if self.selected_difficulty == "Fácil": speed = 10
                elif self.selected_difficulty == "Medio": speed = 15
                elif self.selected_difficulty == "Difícil": speed = 25
                return speed # Return int to trigger gameLoop with speed
        
        return res

class Dropdown:
    def __init__(self, x, y, width, height, options, default_index=0):
        self.rect = pygame.Rect(x, y, width, height)
        self.options = options
        self.selected_index = default_index
        self.is_open = False
        self.item_height = height
        self.hovered_index = -1
        
    def draw(self, surface):
        # Colores dinámicos
        bg_color = COLORS['button_bg']
        active_color = COLORS['button_active']
        hover_color = COLORS['button_hover']
        text_color = COLORS['text']
        border_color = COLORS['border']
        
        # 1. Dibujar botón principal (header del dropdown)
        # Si está abierto, usamos un color diferente o mantenemos el hover si el mouse está encima
        header_color = active_color if self.is_open else bg_color
        
        pygame.draw.rect(surface, header_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, border_color, self.rect, width=2, border_radius=8)
        
        # Texto selección actual
        current_text = self.options[self.selected_index]
        text_surf = font_button.render(current_text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
        # Flecha indicadora
        arrow_x = self.rect.right - 20
        arrow_y = self.rect.centery
        if self.is_open:
            points = [(arrow_x-6, arrow_y+2), (arrow_x+6, arrow_y+2), (arrow_x, arrow_y-4)]
        else:
            points = [(arrow_x-6, arrow_y-2), (arrow_x+6, arrow_y-2), (arrow_x, arrow_y+4)]
        pygame.draw.polygon(surface, text_color, points)
        
        # 2. Dibujar lista desplegable (si está abierta)
        if self.is_open:
            # Fondo de la lista
            list_height = len(self.options) * self.item_height
            list_rect = pygame.Rect(self.rect.x, self.rect.bottom + 2, self.rect.width, list_height)
            
            # Dibujar fondo y borde de toda la lista
            pygame.draw.rect(surface, bg_color, list_rect, border_radius=8)
            pygame.draw.rect(surface, border_color, list_rect, width=2, border_radius=8)
            
            for i, option in enumerate(self.options):
                opt_rect = pygame.Rect(self.rect.x, self.rect.bottom + 2 + (i * self.item_height), self.rect.width, self.item_height)
                
                # Highlight hover
                if i == self.hovered_index:
                    pygame.draw.rect(surface, hover_color, opt_rect, border_radius=4)
                
                # Highlight seleccionado
                if i == self.selected_index:
                    # Marcador o texto de color diferente
                    opt_text_color = COLORS.get('snake_head', (0, 255, 255))
                else:
                    opt_text_color = text_color
                    
                opt_surf = font_button.render(option, True, opt_text_color)
                opt_rect_text = opt_surf.get_rect(center=opt_rect.center)
                surface.blit(opt_surf, opt_rect_text)
                
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            # Actualizar hover index si está abierto
            if self.is_open:
                mouse_pos = event.pos
                # Verificar si está dentro de la lista
                list_start_y = self.rect.bottom + 2
                list_total_height = len(self.options) * self.item_height
                
                if (self.rect.x <= mouse_pos[0] <= self.rect.right and 
                    list_start_y <= mouse_pos[1] <= list_start_y + list_total_height):
                    
                    relative_y = mouse_pos[1] - list_start_y
                    self.hovered_index = int(relative_y // self.item_height)
                else:
                    self.hovered_index = -1
            else:
                self.hovered_index = -1

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.is_open = not self.is_open
                return None
            
            if self.is_open:
                # Verificar clic en opciones
                list_start_y = self.rect.bottom + 2
                for i in range(len(self.options)):
                     opt_rect = pygame.Rect(self.rect.x, list_start_y + (i * self.item_height), self.rect.width, self.item_height)
                     if opt_rect.collidepoint(event.pos):
                         self.selected_index = i
                         self.is_open = False
                         return self.options[i]
                
                # Clic fuera cierra el dropdown
                self.is_open = False
                
        return None

# --- Sistema de Partículas y Efectos ---

# Pool de objetos para optimización
class ParticlePool:
    def __init__(self, max_particles=200):
        self.particles = []
        self.max_particles = max_particles

    def add(self, particle):
        if len(self.particles) < self.max_particles:
            self.particles.append(particle)
        else:
            # Reutilizar el más antiguo si está lleno (simple ring buffer logic could be better but this works)
            # Para mejor efecto visual, eliminamos el más viejo
            self.particles.pop(0)
            self.particles.append(particle)
    
    def update_and_draw(self, surface):
        # Filtrar partículas muertas y actualizar vivas
        alive_particles = []
        for p in self.particles:
            p.update()
            if p.life > 0:
                p.draw(surface)
                alive_particles.append(p)
        self.particles = alive_particles
    
    def clear(self):
        self.particles = []

# Instancia global del pool
particle_pool = ParticlePool()

class Particle:
    def __init__(self, x, y, color=None, size=None, velocity=None):
        self.x = x
        self.y = y
        self.vx = velocity[0] if velocity else random.uniform(-2, 2)
        self.vy = velocity[1] if velocity else random.uniform(-2, 2)
        self.life = 255
        self.size = size if size else random.randint(2, 5)
        self.color = color if color else COLORS['particle']
        self.gravity = PHYSICS['gravity'] if 'gravity' in PHYSICS else 0.5

    def update(self):
        self.x += self.vx
        self.y += self.vy
        # Aplicar gravedad simple a partículas tipo "debris"
        if self.color == COLORS.get('dust') or self.color == COLORS.get('spark'):
             self.vy += self.gravity * 0.2 
             
        self.life -= 10
        self.size = max(0, self.size - 0.1)

    def draw(self, surface):
        if self.life > 0:
            color_with_alpha = (*self.color, int(self.life))
            s = pygame.Surface((int(self.size*2)+2, int(self.size*2)+2), pygame.SRCALPHA)
            pygame.draw.circle(s, color_with_alpha, (int(self.size)+1, int(self.size)+1), int(self.size))
            surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))

class PhysicsSegment:
    """Segmento de serpiente que se convierte en objeto físico al morir"""
    def __init__(self, x, y, color, velocity):
        self.x = x
        self.y = y
        self.vx = velocity[0]
        self.vy = velocity[1]
        self.color = color
        self.angle = 0
        self.rot_speed = random.uniform(-10, 10)
        
    def update(self):
        # Física básica
        self.x += self.vx
        self.y += self.vy
        
        # Fricción
        self.vx *= PHYSICS['friction']
        self.vy *= PHYSICS['friction']
        
        # Gravedad (simulada top-down como dispersión o caída si fuera side-scroller, 
        # aquí usaremos dispersión sin gravedad fuerte para mantener la perspectiva, 
        # o leve gravedad para efecto "caída de piezas")
        # Vamos a simular que las piezas se detienen (fricción alta)
        
        self.angle += self.rot_speed

    def draw(self, surface):
        # Dibujar rectángulo rotado
        s = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(s, self.color, (0, 0, BLOCK_SIZE, BLOCK_SIZE), border_radius=4)
        s = pygame.transform.rotate(s, self.angle)
        rect = s.get_rect(center=(self.x + BLOCK_SIZE//2, self.y + BLOCK_SIZE//2))
        surface.blit(s, rect)

def spawn_eat_particles(x, y):
    for _ in range(10):
        particle_pool.add(Particle(x + BLOCK_SIZE//2, y + BLOCK_SIZE//2))

def spawn_impact_particles(x, y, material='metal'):
    # Configurar partículas según material
    props = MATERIALS.get(material, MATERIALS['metal'])
    count = 15
    color = COLORS['spark'] if material == 'metal' else COLORS['dust']
    
    for _ in range(count):
        vx = random.uniform(-5, 5)
        vy = random.uniform(-5, 5)
        particle_pool.add(Particle(x, y, color=color, velocity=(vx, vy)))

def update_and_draw_particles(surface):
    particle_pool.update_and_draw(surface)

# --- Audio Placeholder System ---
class SoundManager:
    def __init__(self):
        # Aquí se cargarían los sonidos reales
        # self.sounds = {
        #    'clang': pygame.mixer.Sound('assets/clang.wav'),
        #    ...
        # }
        self.enabled = True # Placeholder

    def play_collision(self, material, intensity=1.0):
        if not self.enabled: return
        sound_name = MATERIALS.get(material, {}).get('sound', 'thud')
        # print(f"[AUDIO] Playing {sound_name} with volume {intensity}")
        # if sound_name in self.sounds:
        #    self.sounds[sound_name].set_volume(intensity)
        #    self.sounds[sound_name].play()

sound_manager = SoundManager()

# --- Sprite System (Gestor de Gráficos) ---
class SnakeSpriteManager:
    def __init__(self):
        self.sprites = {}
        self.initialized = False
        
    def init_sprites(self):
        if self.initialized: return
        
        # En un caso real, aquí cargaríamos imágenes:
        # self.sprites['head_up'] = pygame.image.load('assets/head_up.png').convert_alpha()
        # ...
        
        # Como fallback, generamos "Assets Procedurales" de alta calidad en memoria
        # Esto simula tener sprites cargados
        self._generate_procedural_sprites()
        self.initialized = True

    def _generate_procedural_sprites(self):
        # Crear superficie base transparente
        size = BLOCK_SIZE
        
        # Helper para crear superficie vacía
        def new_surf():
            return pygame.Surface((size, size), pygame.SRCALPHA)
            
        colors = {
            'skin': COLORS['snake_body'],
            'head': COLORS['snake_head'],
            'pattern': COLORS['scales'],
            'eye': COLORS['eye_white'],
            'pupil': COLORS['eye_pupil']
        }
        
        # --- BODY STRAIGHT ---
        # Vertical
        s = new_surf()
        pygame.draw.rect(s, colors['skin'], (2, 0, size-4, size)) # Cuerpo base
        # Escamas
        pygame.draw.rect(s, colors['pattern'], (8, 4, 4, 4)) 
        pygame.draw.rect(s, colors['pattern'], (8, 12, 4, 4))
        # Highlight (efecto 3D)
        pygame.draw.line(s, (255, 255, 255, 100), (4, 0), (4, size), 2)
        self.sprites['body_ver'] = s
        
        # Horizontal (Rotar vertical)
        self.sprites['body_hor'] = pygame.transform.rotate(s, 90)
        
        # --- CORNERS (Giros) ---
        # Creamos una curva base
        # Corner Down-Right (Viene de abajo, va a la derecha o viceversa)
        # Representa la esquina inferior derecha del bloque
        s = new_surf()
        # Dibujamos un arco o dos rectángulos conectados
        # Centro del giro
        pygame.draw.rect(s, colors['skin'], (2, 2, size, size), border_top_left_radius=15)
        # Highlight curvo
        pygame.draw.arc(s, (255, 255, 255, 100), (4, 4, size*2, size*2), 3.14, 3.14+1.57, 2)
        
        # Mapear rotaciones para las 4 esquinas
        # La base 's' parece ser un giro que conecta ABAJO y DERECHA (Llenando la esquina inferior derecha visualmente?)
        # No, un giro "Down-Right" usualmente significa que la tubería va hacia abajo y dobla a la derecha.
        # Vamos a nombrar por conexiones: "connect_up_right", etc.
        
        # Base: Codo que conecta ARRIBA y DERECHA (Top-Right)
        base_corner = new_surf()
        # Dibujar camino curvo desde Top(centro) a Right(centro)
        # Usamos lineas gruesas para asegurar conexión perfecta
        pygame.draw.circle(base_corner, colors['skin'], (size//2 + 2, size//2 - 2), size//2 + 1) # Parte interna
        # Mejor dibujamos rectángulos superpuestos y un círculo para la esquina interna
        
        # Limpiamos y hacemos de nuevo con mejor técnica para pixel perfect
        base_corner = new_surf()
        # Centro
        c = size // 2
        w = size - 4
        # Tramos rectos desde el centro hacia los bordes
        pygame.draw.rect(base_corner, colors['skin'], (c-w//2, 0, w, c+2)) # Hacia Arriba
        pygame.draw.rect(base_corner, colors['skin'], (c, c-w//2, c, w))   # Hacia Derecha
        # Rellenar el centro para suavizar
        pygame.draw.circle(base_corner, colors['skin'], (c, c), w//2)
        # Escama en el codo
        pygame.draw.rect(base_corner, colors['pattern'], (c-2, c-2, 4, 4))
        
        self.sprites['corner_ur'] = base_corner # Up-Right
        self.sprites['corner_ul'] = pygame.transform.rotate(base_corner, 90) # Up-Left
        self.sprites['corner_dl'] = pygame.transform.rotate(base_corner, 180) # Down-Left
        self.sprites['corner_dr'] = pygame.transform.rotate(base_corner, 270) # Down-Right
        
        # --- HEAD ---
        # Base: Mirando Arriba
        s = new_surf()
        # Forma ovalada
        rect = pygame.Rect(2, 2, size-4, size-2)
        pygame.draw.ellipse(s, colors['head'], rect)
        # Ojos
        pygame.draw.circle(s, colors['eye'], (6, 8), 3)
        pygame.draw.circle(s, colors['eye'], (14, 8), 3)
        pygame.draw.circle(s, colors['pupil'], (6, 7), 1)
        pygame.draw.circle(s, colors['pupil'], (14, 7), 1)
        # Lengua (pequeña)
        pygame.draw.line(s, (255, 50, 50), (10, 2), (10, -2), 1)
        
        self.sprites['head_up'] = s
        self.sprites['head_left'] = pygame.transform.rotate(s, 90)
        self.sprites['head_down'] = pygame.transform.rotate(s, 180)
        self.sprites['head_right'] = pygame.transform.rotate(s, 270)
        
        # --- TAIL ---
        # Base: Apuntando Arriba (La punta es el final, la base conecta abajo)
        s = new_surf()
        # Triangulo o forma cónica
        pts = [(10, 2), (18, 20), (2, 20)] # Punta arriba, base abajo
        pygame.draw.polygon(s, colors['skin'], pts)
        self.sprites['tail_up'] = s # Punta apunta arriba (conecta abajo)
        # Esto es confuso. Definamos por "Hacia donde va la cola desde el cuerpo"
        # Si el cuerpo está abajo, la cola apunta arriba.
        
        self.sprites['tail_left'] = pygame.transform.rotate(s, 90)
        self.sprites['tail_down'] = pygame.transform.rotate(s, 180)
        self.sprites['tail_right'] = pygame.transform.rotate(s, 270)

sprite_manager = SnakeSpriteManager()

# --- Theme Manager ---
class ThemeManager:
    def __init__(self):
        # Guardar colores por defecto (copia profunda no necesaria si son tuplas inmutables, pero copy del dict sí)
        self.default_colors = COLORS.copy()
        self.current_theme_name = 'Classic'
        self.apply_theme('Classic')
        
    def apply_theme(self, theme_name):
        if theme_name not in THEMES: return
        self.current_theme_name = theme_name
        theme = THEMES[theme_name]
        
        # Restaurar defaults primero para evitar contaminación de temas anteriores
        COLORS.clear()
        COLORS.update(self.default_colors)
        
        # Actualizar COLORS con el tema
        COLORS.update(theme)
            
        # Forzar regeneración de sprites si ya se inicializó
        if sprite_manager.initialized:
            sprite_manager.initialized = False
            sprite_manager.init_sprites()

theme_manager = ThemeManager()

# --- Funciones de Dibujo ---

def draw_background_gradient(surface):
    # Gradient animado (Color shift 30s + Wave 15s)
    t = time.time()
    import math
    
    # Base colors
    c_top = list(COLORS['bg_gradient_top'])
    c_bot = list(COLORS['bg_gradient_bottom'])
    
    # Animación de color (Ciclo de 30s)
    shift = math.sin(t * 2 * math.pi / 30.0) * 30 # +/- 30 shift
    
    def clamp(v): return max(0, min(255, int(v)))
    
    c_top = (clamp(c_top[0]+shift), clamp(c_top[1]+shift), clamp(c_top[2]+shift))
    
    # Crear un gradiente vertical
    # Para optimizar, creamos una superficie de 1 pixel de ancho y la escalamos
    gradient_surf = pygame.Surface((1, HEIGHT))
    
    # Rellenar la superficie pixel a pixel (es solo 1xHEIGHT, es rápido)
    for y in range(HEIGHT):
        # Interpolación lineal
        ratio = y / HEIGHT
        r = int(c_top[0] * (1 - ratio) + c_bot[0] * ratio)
        g = int(c_top[1] * (1 - ratio) + c_bot[1] * ratio)
        b = int(c_top[2] * (1 - ratio) + c_bot[2] * ratio)
        gradient_surf.set_at((0, y), (r, g, b))
        
    # Escalar al ancho de la pantalla
    gradient_surf = pygame.transform.scale(gradient_surf, (WIDTH, HEIGHT))
    surface.blit(gradient_surf, (0, 0))
    
    # --- Efecto de Onda Sutil (15s linear) ---
    wave_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    wave_color = (255, 255, 255, 10) # Muy sutil (alpha 10)
    
    phase = (t % 15) / 15.0 * 2 * math.pi
    
    points = [(0, HEIGHT)]
    for x in range(0, WIDTH + 20, 20):
        # Onda en el 20% inferior
        base_y = HEIGHT * 0.85
        y = base_y + math.sin(x * 0.005 + phase) * 30
        points.append((x, int(y)))
    points.append((WIDTH, HEIGHT))
    
    pygame.draw.polygon(wave_surf, wave_color, points)
    surface.blit(wave_surf, (0,0))
    
    # --- Efecto Bokeh (Orbes flotantes) ---
    # Dibujar patrón si no es Retro (Retro es plano)
    if theme_manager.current_theme_name != 'Retro':
        # Usamos el tiempo para mover orbes suavemente
        t_slow = t * 0.5
        
        # 3 Orbes grandes de luz suave
        orbs = [
            (WIDTH * 0.3 + math.sin(t_slow * 0.7) * 50, HEIGHT * 0.3 + math.cos(t_slow * 0.5) * 50, 150, (255, 255, 255, 5)),
            (WIDTH * 0.7 + math.sin(t_slow * 0.6 + 2) * 60, HEIGHT * 0.6 + math.cos(t_slow * 0.4) * 60, 200, (255, 255, 255, 3)),
            (WIDTH * 0.5 + math.sin(t_slow * 0.3 + 4) * 100, HEIGHT * 0.8 + math.cos(t_slow * 0.2) * 40, 180, (255, 255, 255, 4))
        ]
        
        orb_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for ox, oy, rad, col in orbs:
            # Dibujar circulo relleno
            pygame.draw.circle(orb_surf, col, (int(ox), int(oy)), rad)
            
        surface.blit(orb_surf, (0,0))

def draw_ui_header(surface, score, high_score=0):
    # Panel superior semi-transparente
    header_bg = pygame.Surface((WIDTH, UI_HEIGHT), pygame.SRCALPHA)
    header_bg.fill((0, 0, 0, 50)) # Oscurecer un poco
    surface.blit(header_bg, (0, 0))
    
    pygame.draw.line(surface, COLORS['border'], (0, UI_HEIGHT), (WIDTH, UI_HEIGHT), 2)
    
    # Score con diseño mejorado
    score_text = f"SCORE: {score}"
    
    # Sombra del texto
    text_shadow = font_score.render(score_text, True, (0,0,0, 100))
    text_surf = font_score.render(score_text, True, COLORS['text'])
    
    center_x = WIDTH // 2
    center_y = UI_HEIGHT // 2
    
    surface.blit(text_shadow, text_shadow.get_rect(center=(center_x + 2, center_y + 2)))
    surface.blit(text_surf, text_surf.get_rect(center=(center_x, center_y)))
    
    # Icono de comida al lado
    pygame.draw.circle(surface, COLORS['food'], (center_x - 100, center_y), 8)

def draw_walls(surface):
    # En lugar de bloques sólidos, dibujamos un borde brillante sutil
    # que delimita el área de juego.
    
    # Rectángulo del área de juego (borde externo de las paredes actuales)
    # Pero queremos que las paredes sean invisibles o sutiles.
    # Vamos a dibujar una línea "neon" o borde fino donde termina el área jugable.
    
    play_rect = pygame.Rect(PLAY_X_MIN, PLAY_Y_MIN, PLAY_X_MAX - PLAY_X_MIN, PLAY_Y_MAX - PLAY_Y_MIN)
    
    # Borde sutil
    pygame.draw.rect(surface, COLORS['border'], play_rect, width=2, border_radius=4)
    
    # Esquinas redondeadas decorativas
    corner_len = 15
    corner_color = COLORS['snake_head'] # Usar color cyan para acento moderno
    
    # Top-Left
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MIN), (PLAY_X_MIN + corner_len, PLAY_Y_MIN), 3)
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MIN), (PLAY_X_MIN, PLAY_Y_MIN + corner_len), 3)
    
    # Top-Right
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MIN), (PLAY_X_MAX - corner_len, PLAY_Y_MIN), 3)
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MIN), (PLAY_X_MAX, PLAY_Y_MIN + corner_len), 3)
    
    # Bottom-Left
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MAX), (PLAY_X_MIN + corner_len, PLAY_Y_MAX), 3)
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MAX), (PLAY_X_MIN, PLAY_Y_MAX - corner_len), 3)
    
    # Bottom-Right
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MAX), (PLAY_X_MAX - corner_len, PLAY_Y_MAX), 3)
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MAX), (PLAY_X_MAX, PLAY_Y_MAX - corner_len), 3)

def draw_world_elements(surface):
    # Obtener mundo actual
    current_world = world_manager.get_current()
    if not current_world: return
    
    # 1. Dibujar Obstáculos
    for obs in current_world.obstacles:
        # Estilo visual de obstáculo (roca, árbol, bloque)
        # Usamos un rect con textura simple o borde
        
        # Color base según tema (podríamos personalizarlo en World)
        obs_color = COLORS.get('wall', (100, 100, 100))
        
        # Dibujar bloque 3D simple
        pygame.draw.rect(surface, obs_color, obs, border_radius=4)
        # Borde highlight
        pygame.draw.rect(surface, (255, 255, 255, 50), obs, width=2, border_radius=4)
        # Detalle interno (X o patrón)
        pygame.draw.line(surface, (0,0,0,50), obs.topleft, obs.bottomright, 2)
        
    # 2. Dibujar Túneles
    for tunnel in current_world.tunnels:
        rect = tunnel['entry']
        color = tunnel.get('color', (255, 0, 255))
        
        # Efecto de portal giratorio (simulado con círculos concéntricos)
        center = rect.center
        radius = rect.width // 2
        
        # Pulsación
        pulse = (pygame.time.get_ticks() % 1000) / 1000.0
        
        pygame.draw.circle(surface, color, center, int(radius * pulse), width=2)
        pygame.draw.circle(surface, color, center, int(radius * (1-pulse)), width=2)
        
        # Borde fijo
        pygame.draw.rect(surface, color, rect, width=2, border_radius=10)

def draw_grid(surface):
    # Cuadrícula visible pero sutil
    grid_color = COLORS.get('grid', (255, 255, 255, 20))
    # Si el color no tiene alpha en settings (por error), forzamos alpha
    if len(grid_color) == 3: grid_color = (*grid_color, 20)
    
    grid_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    
    for x in range(PLAY_X_MIN, PLAY_X_MAX + 1, BLOCK_SIZE):
        pygame.draw.line(grid_surf, grid_color, (x, PLAY_Y_MIN), (x, PLAY_Y_MAX), 1)
        
    for y in range(PLAY_Y_MIN, PLAY_Y_MAX + 1, BLOCK_SIZE):
        pygame.draw.line(grid_surf, grid_color, (PLAY_X_MIN, y), (PLAY_X_MAX, y), 1)
        
    surface.blit(grid_surf, (0, 0))

def draw_snake_sprites(surface, snake_list, direction='RIGHT'):
    if not snake_list: return
    
    # Init if needed (lazy init)
    if not sprite_manager.initialized:
        sprite_manager.init_sprites()
        
    # Sombra global (optimizada)
    # Para sprites, podemos dibujar sombras simples o usar una copia negra de los sprites
    # Por simplicidad y rendimiento, usamos rectángulos de sombra como antes pero ajustados
    shadow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    
    for x, y in snake_list:
        pygame.draw.rect(shadow_surf, COLORS['shadow'], (x+4, y+4, BLOCK_SIZE, BLOCK_SIZE), border_radius=6)
    surface.blit(shadow_surf, (0,0))

    # Dibujar sprites
    for i, (x, y) in enumerate(snake_list):
        # Determinar vecinos
        # snake_list[0] es COLA, snake_list[-1] es CABEZA
        
        prev_block = snake_list[i-1] if i > 0 else None        # Hacia la cola
        next_block = snake_list[i+1] if i < len(snake_list) - 1 else None # Hacia la cabeza
        
        # Calcular relaciones (Dirección DESDE current HACIA vecino)
        rel_prev = None
        if prev_block:
            dx = prev_block[0] - x
            dy = prev_block[1] - y
            if dx > 0: rel_prev = 'RIGHT'
            elif dx < 0: rel_prev = 'LEFT'
            elif dy > 0: rel_prev = 'DOWN'
            elif dy < 0: rel_prev = 'UP'
            
        rel_next = None
        if next_block:
            dx = next_block[0] - x
            dy = next_block[1] - y
            if dx > 0: rel_next = 'RIGHT'
            elif dx < 0: rel_next = 'LEFT'
            elif dy > 0: rel_next = 'DOWN'
            elif dy < 0: rel_next = 'UP'
            
        sprite_key = 'body_ver' # Default fallback
        
        if not next_block: # HEAD (i == len-1)
            # La cabeza mira hacia el lado opuesto del cuerpo previo
            if rel_prev == 'DOWN': sprite_key = 'head_up'
            elif rel_prev == 'UP': sprite_key = 'head_down'
            elif rel_prev == 'RIGHT': sprite_key = 'head_left'
            elif rel_prev == 'LEFT': sprite_key = 'head_right'
            else: 
                # Caso 1 bloque (inicio) - Usar dirección actual
                if direction == 'UP': sprite_key = 'head_up'
                elif direction == 'DOWN': sprite_key = 'head_down'
                elif direction == 'LEFT': sprite_key = 'head_left'
                else: sprite_key = 'head_right'
            
        elif not prev_block: # TAIL (i == 0)
            # La cola se orienta para conectar con el cuerpo (next)
            # Si el cuerpo está ARRIBA (rel_next='UP'), la cola debe tener base arriba y punta abajo -> tail_down
            if rel_next == 'UP': sprite_key = 'tail_down'
            elif rel_next == 'DOWN': sprite_key = 'tail_up'
            elif rel_next == 'LEFT': sprite_key = 'tail_right'
            elif rel_next == 'RIGHT': sprite_key = 'tail_left'
            else: sprite_key = 'tail_up'
            
        else: # BODY
            # Verificar si es recto o esquina
            if (rel_prev == 'UP' and rel_next == 'DOWN') or (rel_prev == 'DOWN' and rel_next == 'UP'):
                sprite_key = 'body_ver'
            elif (rel_prev == 'LEFT' and rel_next == 'RIGHT') or (rel_prev == 'RIGHT' and rel_next == 'LEFT'):
                sprite_key = 'body_hor'
            else:
                # Esquina
                # Identificar qué direcciones conecta
                dirs = {rel_prev, rel_next}
                if 'UP' in dirs and 'RIGHT' in dirs: sprite_key = 'corner_ur'
                elif 'UP' in dirs and 'LEFT' in dirs: sprite_key = 'corner_ul'
                elif 'DOWN' in dirs and 'RIGHT' in dirs: sprite_key = 'corner_dr'
                elif 'DOWN' in dirs and 'LEFT' in dirs: sprite_key = 'corner_dl'
        
        img = sprite_manager.sprites.get(sprite_key)
        if img:
            surface.blit(img, (x, y))
        else:
            # Fallback por si falla alguna key
            pygame.draw.rect(surface, COLORS['snake_body'], (x, y, BLOCK_SIZE, BLOCK_SIZE))

# Redirigir la función antigua a la nueva para mantener compatibilidad inmediata
draw_snake_realistic = draw_snake_sprites

# Eliminamos la antigua función draw_snake_realistic para reemplazarla con la versión de sprites
# (En el código real, arriba estoy redefiniendo, aquí abajo borro la vieja implementación si estuviera separada
# pero como estoy usando SearchReplace, simplemente reemplazaré el bloque entero de la función antigua)

def draw_food(surface, x, y):
    # Animación de pulsación (scale)
    import math
    current_time = pygame.time.get_ticks()
    pulse = math.sin(current_time * 0.005) * 0.1 + 1.0 # Oscila entre 0.9 y 1.1
    
    # Base glow
    glow_size = int(BLOCK_SIZE * 2 * pulse)
    glow_surface = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
    pygame.draw.circle(glow_surface, (*COLORS['food'], 50), (glow_size//2, glow_size//2), glow_size//2)
    
    # Centrar glow
    surface.blit(glow_surface, (x + BLOCK_SIZE//2 - glow_size//2, y + BLOCK_SIZE//2 - glow_size//2))
    
    # Comida real (núcleo)
    center = (int(x + BLOCK_SIZE/2), int(y + BLOCK_SIZE/2))
    core_size = int((BLOCK_SIZE/2 - 2) * pulse)
    pygame.draw.circle(surface, COLORS['food'], center, core_size)
    
    # Brillo especular
    pygame.draw.circle(surface, (255, 255, 255, 180), (center[0] - core_size//3, center[1] - core_size//3), core_size//3)

def draw_game_over(surface, score, max_score=0):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLORS['overlay'])
    surface.blit(overlay, (0, 0))
    
    title = font_title.render("¡Juego Terminado!", True, COLORS['food'])
    
    # Score Actual
    score_msg = font_score.render(f"Puntuación Final: {score:04d}", True, COLORS['text'])
    
    # Max Score (Nuevo)
    max_msg = font_score.render(f"Récord del Nivel: {max_score:04d}", True, COLORS['snake_head'])
    
    restart_msg = font_msg.render("Presiona C para continuar o Q para Menú", True, COLORS['snake_body'])
    
    title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/3))
    score_rect = score_msg.get_rect(center=(WIDTH/2, HEIGHT/2 - 20))
    max_rect = max_msg.get_rect(center=(WIDTH/2, HEIGHT/2 + 20)) # Debajo del score
    restart_rect = restart_msg.get_rect(center=(WIDTH/2, HEIGHT/2 + 80))
    
    surface.blit(title, title_rect)
    surface.blit(score_msg, score_rect)
    surface.blit(max_msg, max_rect)
    surface.blit(restart_msg, restart_rect)
    
    pygame.display.update()

def play_physics_death_animation(surface, snake_list, direction, material='metal'):
    """
    Animación de colisión física avanzada:
    1. El cuerpo se rompe en segmentos físicos.
    2. La cabeza rebota según restitución.
    3. Partículas de impacto.
    4. Shake de pantalla.
    """
    # 1. Reproducir sonido
    sound_manager.play_collision(material)
    
    # 2. Configurar objetos físicos
    head_x, head_y = snake_list[-1]
    
    # Calcular velocidad inicial basada en dirección del impacto
    # Si ibamos a la derecha (dx > 0), el rebote es hacia la izquierda
    # Asumimos velocidad base constante
    base_speed = 8.0
    vx, vy = 0, 0
    if direction == 'RIGHT': vx = base_speed
    elif direction == 'LEFT': vx = -base_speed
    elif direction == 'UP': vy = -base_speed
    elif direction == 'DOWN': vy = base_speed
    
    # Rebote de la cabeza
    restitution = MATERIALS.get(material, {}).get('restitution', 0.5)
    head_vx = -vx * restitution
    head_vy = -vy * restitution
    
    # Crear segmentos físicos
    segments = []
    
    # Cabeza
    segments.append(PhysicsSegment(head_x, head_y, COLORS['snake_head'], (head_vx, head_vy)))
    
    # Cuerpo (dispersión por inercia "telescoping")
    # Los segmentos traseros siguen moviéndose hacia adelante un poco antes de detenerse
    for i, (x, y) in enumerate(snake_list[:-1]):
        # Un poco de aleatoriedad para el "crash"
        random_spread = 2.0
        svx = vx * 0.5 + random.uniform(-random_spread, random_spread)
        svy = vy * 0.5 + random.uniform(-random_spread, random_spread)
        segments.append(PhysicsSegment(x, y, COLORS['snake_body'], (svx, svy)))
    
    # Generar partículas de impacto en la posición de choque (estimada un poco adelante de la cabeza)
    impact_x = head_x + (BLOCK_SIZE if direction == 'RIGHT' else -BLOCK_SIZE if direction == 'LEFT' else 0)
    impact_y = head_y + (BLOCK_SIZE if direction == 'DOWN' else -BLOCK_SIZE if direction == 'UP' else 0)
    spawn_impact_particles(impact_x, impact_y, material)
    
    # Bucle de animación (aprox 1.5 segundos)
    start_time = time.time()
    clock = pygame.time.Clock()
    
    shake_duration = 0.3
    shake_intensity = PHYSICS['shake_intensity']
    
    while time.time() - start_time < 1.5:
        # Manejar salida forzada
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Calcular shake offset
        if time.time() - start_time < shake_duration:
            ox = random.randint(-shake_intensity, shake_intensity)
            oy = random.randint(-shake_intensity, shake_intensity)
        else:
            ox, oy = 0, 0
            
        # Dibujar fondo (con shake)
        surf_copy = pygame.Surface((WIDTH, HEIGHT))
        draw_background_gradient(surf_copy)
        # Podríamos mover todo el surf_copy, pero más fácil es blitear todo con offset
        
        # Dibujar paredes (estáticas relativas al nivel, afectadas por shake)
        draw_walls(surf_copy)
        
        # Actualizar y dibujar segmentos
        for seg in segments:
            seg.update()
            seg.draw(surf_copy)
            
        # Actualizar y dibujar partículas
        particle_pool.update_and_draw(surf_copy)
        
        # Blit final con shake
        surface.fill((0,0,0)) # Limpiar bordes por si el shake revela fondo
        surface.blit(surf_copy, (ox, oy))
        
        pygame.display.update()
        clock.tick(60)

# Mantener compatibilidad con llamadas antiguas si las hubiera, redirigiendo
def play_death_animation(surface, snake_list):
    # Default direction assumption or generic explosion
    play_physics_death_animation(surface, snake_list, 'RIGHT', 'metal')
