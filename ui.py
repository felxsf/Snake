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

def draw_snake_sprites(surface, snake_list):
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
            else: sprite_key = 'head_up' # Caso 1 bloque (inicio)
            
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
