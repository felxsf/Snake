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
                return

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
