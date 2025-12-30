import pygame
import time
import random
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

# --- Sistema de Partículas ---

class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.life = 255
        self.size = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 10
        self.size = max(0, self.size - 0.1)

    def draw(self, surface):
        if self.life > 0:
            color = (*COLORS['particle'], int(self.life))
            # Pygame < 2.0 doesn't support alpha in draw.circle directly without surface
            # But we are using pygame-ce modern enough
            s = pygame.Surface((int(self.size*2)+2, int(self.size*2)+2), pygame.SRCALPHA)
            pygame.draw.circle(s, color, (int(self.size)+1, int(self.size)+1), int(self.size))
            surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))

active_particles = []

def spawn_eat_particles(x, y):
    for _ in range(10):
        active_particles.append(Particle(x + BLOCK_SIZE//2, y + BLOCK_SIZE//2))

def update_and_draw_particles(surface):
    for p in active_particles[:]:
        p.update()
        if p.life <= 0:
            active_particles.remove(p)
        else:
            p.draw(surface)

# --- Funciones de Dibujo ---

def draw_background_gradient(surface):
    # Crear un gradiente vertical
    # Para optimizar, creamos una superficie de 1 pixel de ancho y la escalamos
    gradient_surf = pygame.Surface((1, HEIGHT))
    
    top_color = COLORS['bg_gradient_top']
    bottom_color = COLORS['bg_gradient_bottom']
    
    # Rellenar la superficie pixel a pixel (es solo 1xHEIGHT, es rápido)
    for y in range(HEIGHT):
        # Interpolación lineal
        ratio = y / HEIGHT
        r = int(top_color[0] * (1 - ratio) + bottom_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bottom_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bottom_color[2] * ratio)
        gradient_surf.set_at((0, y), (r, g, b))
        
    # Escalar al ancho de la pantalla
    gradient_surf = pygame.transform.scale(gradient_surf, (WIDTH, HEIGHT))
    surface.blit(gradient_surf, (0, 0))

def draw_ui_header(surface, score, high_score=0):
    # Fondo transparente para el header (ya que el gradiente cubre todo)
    # Solo dibujamos la línea separadora sutil
    pygame.draw.line(surface, COLORS['border'], (0, UI_HEIGHT), (WIDTH, UI_HEIGHT), 1)
    
    score_text = f"SCORE: {score:04d}"
    text_surf = font_score.render(score_text, True, COLORS['text'])
    text_rect = text_surf.get_rect(center=(WIDTH // 2, UI_HEIGHT // 2))
    
    surface.blit(text_surf, text_rect)

def draw_walls(surface):
    # En lugar de bloques sólidos, dibujamos un borde brillante sutil
    # que delimita el área de juego.
    
    # Rectángulo del área de juego (borde externo de las paredes actuales)
    # Pero queremos que las paredes sean invisibles o sutiles.
    # Vamos a dibujar una línea "neon" o borde fino donde termina el área jugable.
    
    play_rect = pygame.Rect(PLAY_X_MIN, PLAY_Y_MIN, PLAY_X_MAX - PLAY_X_MIN, PLAY_Y_MAX - PLAY_Y_MIN)
    
    # Borde sutil
    pygame.draw.rect(surface, (60, 60, 80), play_rect, width=1)
    
    # Esquinas redondeadas decorativas
    corner_len = 15
    corner_color = COLORS['snake_head'] # Usar color cyan para acento moderno
    
    # Top-Left
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MIN), (PLAY_X_MIN + corner_len, PLAY_Y_MIN), 2)
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MIN), (PLAY_X_MIN, PLAY_Y_MIN + corner_len), 2)
    
    # Top-Right
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MIN), (PLAY_X_MAX - corner_len, PLAY_Y_MIN), 2)
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MIN), (PLAY_X_MAX, PLAY_Y_MIN + corner_len), 2)
    
    # Bottom-Left
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MAX), (PLAY_X_MIN + corner_len, PLAY_Y_MAX), 2)
    pygame.draw.line(surface, corner_color, (PLAY_X_MIN, PLAY_Y_MAX), (PLAY_X_MIN, PLAY_Y_MAX - corner_len), 2)
    
    # Bottom-Right
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MAX), (PLAY_X_MAX - corner_len, PLAY_Y_MAX), 2)
    pygame.draw.line(surface, corner_color, (PLAY_X_MAX, PLAY_Y_MAX), (PLAY_X_MAX, PLAY_Y_MAX - corner_len), 2)

def draw_grid(surface):
    # Cuadrícula eliminada o muy sutil (puntos)
    # Si queremos puntos sutiles:
    for x in range(PLAY_X_MIN, PLAY_X_MAX, BLOCK_SIZE):
        for y in range(PLAY_Y_MIN, PLAY_Y_MAX, BLOCK_SIZE):
            # Dibujar un pixel muy tenue en las intersecciones
            if x % (BLOCK_SIZE * 2) == 0 and y % (BLOCK_SIZE * 2) == 0: # Menos denso
                surface.set_at((x, y), (255, 255, 255)) # White pixel
                # Pero necesitamos alpha... set_at no maneja alpha blending con el fondo
                # Mejor no dibujar nada para un look "limpio" total como pidió el usuario.
                pass
    pass

def draw_snake_realistic(surface, snake_list):
    if not snake_list:
        return
        
    # Superficie para sombra
    offset = 4
    shadow_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    
    # Datos de la cabeza
    head_x, head_y = snake_list[-1]
    
    # Calcular dirección de la cabeza
    if len(snake_list) > 1:
        prev_x, prev_y = snake_list[-2]
        dx = head_x - prev_x
        dy = head_y - prev_y
    else:
        dx, dy = BLOCK_SIZE, 0
        
    snake_len = len(snake_list)

    for i, (x, y) in enumerate(snake_list):
        is_head = (i == snake_len - 1)
        is_tail = (i == 0)
        
        # Color base
        base_color = COLORS['snake_head'] if is_head else COLORS['snake_body']
        
        rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
        
        # Sombra en cada segmento (un poco difuminada visualmente al apilarse)
        shadow_rect = rect.move(offset, offset)
        if is_tail:
            # Cola más pequeña
            shadow_rect.inflate_ip(-8, -8)
        pygame.draw.rect(shadow_surf, COLORS['shadow'], shadow_rect, border_radius=6)

        # Dibujado del cuerpo
        if is_head:
            # Cabeza: Forma más orgánica (elipse modificada o rect redondeado)
            pygame.draw.rect(surface, base_color, rect, border_radius=10)
            
            # Ojos
            eye_radius = 3.5
            pupil_radius = 1.5
            cx, cy = x + BLOCK_SIZE // 2, y + BLOCK_SIZE // 2
            
            # Posición ojos según dirección
            offset_eye = 5
            offset_side = 4
            
            if dx > 0: # Derecha
                eye1 = (cx + offset_eye, cy - offset_side)
                eye2 = (cx + offset_eye, cy + offset_side)
            elif dx < 0: # Izquierda
                eye1 = (cx - offset_eye, cy - offset_side)
                eye2 = (cx - offset_eye, cy + offset_side)
            elif dy < 0: # Arriba
                eye1 = (cx - offset_side, cy - offset_eye)
                eye2 = (cx + offset_side, cy - offset_eye)
            else: # Abajo
                eye1 = (cx - offset_side, cy + offset_eye)
                eye2 = (cx + offset_side, cy + offset_eye)
                
            pygame.draw.circle(surface, COLORS['eye_white'], eye1, eye_radius)
            pygame.draw.circle(surface, COLORS['eye_white'], eye2, eye_radius)
            pygame.draw.circle(surface, COLORS['eye_pupil'], eye1, pupil_radius)
            pygame.draw.circle(surface, COLORS['eye_pupil'], eye2, pupil_radius)
            
            # Brillo en la cabeza (reflejo)
            highlight_rect = pygame.Rect(x + 4, y + 4, BLOCK_SIZE//3, BLOCK_SIZE//3)
            s_highlight = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
            pygame.draw.ellipse(s_highlight, COLORS['highlight'], highlight_rect)
            surface.blit(s_highlight, (0,0)) # Blit relative to surface? No, highlight_rect is absolute if we use draw directly
            # Actually easier to draw direct to surface with alpha color
            # But pygame.draw primitives don't support alpha color directly unless surface has alpha
            # So we use a temp surface for the highlight dot
            h_surf = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
            pygame.draw.ellipse(h_surf, COLORS['highlight'], (4, 4, 6, 6))
            surface.blit(h_surf, (x, y))

        elif is_tail:
            # Cola: Se estrecha
            tail_rect = rect.inflate(-6, -6)
            pygame.draw.rect(surface, base_color, tail_rect, border_radius=5)
        else:
            # Segmento del cuerpo
            # Conectar visualmente con el siguiente para fluidez
            next_x, next_y = snake_list[i+1]
            
            curr_rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
            next_rect = pygame.Rect(next_x, next_y, BLOCK_SIZE, BLOCK_SIZE)
            union_rect = curr_rect.union(next_rect)
            
            # Estrechar para efecto "tubular"
            if x == next_x: # Vertical
                union_rect.inflate_ip(-4, 0)
            else: # Horizontal
                union_rect.inflate_ip(0, -4)
                
            pygame.draw.rect(surface, base_color, union_rect, border_radius=6)
            
            # --- Textura de Escamas ---
            # Dibujar un pequeño patrón (diamante o círculo) en el centro
            scale_surf = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
            cx, cy = BLOCK_SIZE // 2, BLOCK_SIZE // 2
            # Patrón de escama: un rombo oscuro semitransparente
            pts = [(cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)]
            pygame.draw.polygon(scale_surf, COLORS['scales'], pts)
            surface.blit(scale_surf, (x, y))
            
            # --- Brillo / Reflejo (Volumen 3D) ---
            # Línea tenue blanca en la parte superior/izquierda para simular luz
            shine_surf = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
            if x == next_x: # Vertical
                # Brillo a la izquierda
                pygame.draw.line(shine_surf, COLORS['highlight'], (4, 0), (4, BLOCK_SIZE), 2)
            else: # Horizontal
                # Brillo arriba
                pygame.draw.line(shine_surf, COLORS['highlight'], (0, 4), (BLOCK_SIZE, 4), 2)
            surface.blit(shine_surf, (x, y))

    # Aplicar sombras al fondo (primero)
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
