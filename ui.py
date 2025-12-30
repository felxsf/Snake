import pygame
import time
from settings import *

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

font_score = get_font(35, bold=True)
font_title = get_font(60, bold=True)
font_msg = get_font(30)
font_button = get_font(35, bold=True)

# --- Componentes UI ---

class Button:
    def __init__(self, text, x, y, width, height, action_value=None):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.action_value = action_value
        self.is_hovered = False
        self.is_selected = False
        
    def draw(self, surface):
        if self.is_selected:
            bg_color = COLORS['button_active']
            text_color = COLORS['background']
        elif self.is_hovered:
            bg_color = COLORS['button_hover']
            text_color = COLORS['text']
        else:
            bg_color = COLORS['button_bg']
            text_color = COLORS['text']
            
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['border'], self.rect, width=2, border_radius=8)
        
        text_surf = font_button.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered:
                return self.action_value
        return None

# --- Funciones de Dibujo ---

def draw_ui_header(surface, score, high_score=0):
    header_rect = pygame.Rect(0, 0, WIDTH, UI_HEIGHT)
    pygame.draw.rect(surface, COLORS['background'], header_rect)
    pygame.draw.line(surface, COLORS['border'], (0, UI_HEIGHT), (WIDTH, UI_HEIGHT), 2)
    
    score_text = f"SCORE: {score:04d}"
    text_surf = font_score.render(score_text, True, COLORS['text'])
    text_rect = text_surf.get_rect(center=(WIDTH // 2, UI_HEIGHT // 2))
    
    surface.blit(text_surf, text_rect)

def draw_walls(surface):
    # Paredes
    pygame.draw.rect(surface, COLORS['wall'], (0, UI_HEIGHT, WIDTH, WALL_THICKNESS))
    pygame.draw.rect(surface, COLORS['wall'], (0, HEIGHT - WALL_THICKNESS, WIDTH, WALL_THICKNESS))
    pygame.draw.rect(surface, COLORS['wall'], (0, UI_HEIGHT, WALL_THICKNESS, HEIGHT - UI_HEIGHT))
    pygame.draw.rect(surface, COLORS['wall'], (WIDTH - WALL_THICKNESS, UI_HEIGHT, WALL_THICKNESS, HEIGHT - UI_HEIGHT))
    
    # Borde decorativo interior
    inner_rect = pygame.Rect(WALL_THICKNESS, UI_HEIGHT + WALL_THICKNESS, 
                             WIDTH - 2*WALL_THICKNESS, HEIGHT - UI_HEIGHT - 2*WALL_THICKNESS)
    pygame.draw.rect(surface, COLORS['border'], inner_rect, width=2)

def draw_grid(surface):
    for x in range(PLAY_X_MIN, PLAY_X_MAX, BLOCK_SIZE):
        pygame.draw.line(surface, COLORS['grid'], (x, PLAY_Y_MIN), (x, PLAY_Y_MAX))
    for y in range(PLAY_Y_MIN, PLAY_Y_MAX, BLOCK_SIZE):
        pygame.draw.line(surface, COLORS['grid'], (PLAY_X_MIN, y), (PLAY_X_MAX, y))

def draw_snake_modern(surface, snake_list):
    if not snake_list:
        return
        
    # Sombra (Dibujar toda la serpiente desplazada)
    offset = 4
    shadow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    
    # Lógica para determinar dirección de la cabeza
    head_x, head_y = snake_list[-1]
    
    if len(snake_list) > 1:
        prev_x, prev_y = snake_list[-2]
        dx = head_x - prev_x
        dy = head_y - prev_y
    else:
        dx, dy = BLOCK_SIZE, 0
        
    for i, (x, y) in enumerate(snake_list):
        is_head = (i == len(snake_list) - 1)
        
        # Color base
        color = COLORS['snake_head'] if is_head else COLORS['snake_body']
        
        # Rectángulo base
        rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
        
        # Sombra
        shadow_rect = rect.move(offset, offset)
        pygame.draw.rect(shadow_surf, COLORS['shadow'], shadow_rect, border_radius=6)

        if is_head:
            # Cabeza redondeada
            pygame.draw.rect(surface, color, rect, border_radius=8)
            
            # Ojos
            eye_radius = 3
            pupil_radius = 1.5
            cx, cy = x + BLOCK_SIZE // 2, y + BLOCK_SIZE // 2
            
            if dx > 0: # Derecha
                eye1, eye2 = (cx + 2, cy - 4), (cx + 2, cy + 4)
            elif dx < 0: # Izquierda
                eye1, eye2 = (cx - 2, cy - 4), (cx - 2, cy + 4)
            elif dy < 0: # Arriba
                eye1, eye2 = (cx - 4, cy - 2), (cx + 4, cy - 2)
            else: # Abajo
                eye1, eye2 = (cx - 4, cy + 2), (cx + 4, cy + 2)
                
            pygame.draw.circle(surface, COLORS['eye_white'], eye1, eye_radius)
            pygame.draw.circle(surface, COLORS['eye_white'], eye2, eye_radius)
            pygame.draw.circle(surface, COLORS['eye_pupil'], eye1, pupil_radius)
            pygame.draw.circle(surface, COLORS['eye_pupil'], eye2, pupil_radius)
            
        else:
            # Cuerpo conectado
            if i < len(snake_list) - 1:
                next_x, next_y = snake_list[i+1]
                curr_rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
                next_rect = pygame.Rect(next_x, next_y, BLOCK_SIZE, BLOCK_SIZE)
                union_rect = curr_rect.union(next_rect)
                
                if x == next_x: # Vertical
                    union_rect.inflate_ip(-4, 0)
                else: # Horizontal
                    union_rect.inflate_ip(0, -4)
                    
                pygame.draw.rect(surface, color, union_rect, border_radius=4)
            else:
                pygame.draw.rect(surface, color, rect.inflate(-4, -4), border_radius=4)

    # Aplicar sombras
    surface.blit(shadow_surf, (0, 0))

def draw_food(surface, x, y):
    glow_surface = pygame.Surface((BLOCK_SIZE * 2, BLOCK_SIZE * 2), pygame.SRCALPHA)
    pygame.draw.circle(glow_surface, (*COLORS['food'], 50), (BLOCK_SIZE, BLOCK_SIZE), BLOCK_SIZE)
    surface.blit(glow_surface, (x - BLOCK_SIZE//2, y - BLOCK_SIZE//2))
    center = (int(x + BLOCK_SIZE/2), int(y + BLOCK_SIZE/2))
    pygame.draw.circle(surface, COLORS['food'], center, int(BLOCK_SIZE/2 - 2))

def draw_game_over(surface, score):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLORS['overlay'])
    surface.blit(overlay, (0, 0))
    
    title = font_title.render("¡Juego Terminado!", True, COLORS['food'])
    score_msg = font_msg.render(f"Puntuación Final: {score:04d}", True, COLORS['text'])
    restart_msg = font_msg.render("Presiona C para continuar o Q para Menú", True, COLORS['snake_head'])
    
    title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/3))
    score_rect = score_msg.get_rect(center=(WIDTH/2, HEIGHT/2))
    restart_rect = restart_msg.get_rect(center=(WIDTH/2, HEIGHT/2 + 60))
    
    surface.blit(title, title_rect)
    surface.blit(score_msg, score_rect)
    surface.blit(restart_msg, restart_rect)
    
    pygame.display.update()

def play_death_animation(surface, snake_list):
    # Animación simple de parpadeo
    for _ in range(3):
        surface.fill(COLORS['background'])
        draw_grid(surface)
        draw_walls(surface)
        # Dibujar serpiente en rojo
        for x, y in snake_list:
            pygame.draw.rect(surface, (255, 0, 0), [x, y, BLOCK_SIZE, BLOCK_SIZE])
        pygame.display.update()
        time.sleep(0.1)
        
        surface.fill(COLORS['background'])
        draw_grid(surface)
        draw_walls(surface)
        # Dibujar normal (blanco temporal para efecto)
        for x, y in snake_list:
             pygame.draw.rect(surface, (255, 255, 255), [x, y, BLOCK_SIZE, BLOCK_SIZE])
        pygame.display.update()
        time.sleep(0.1)
