import pygame
import time
import random
import sys

# Inicializar pygame
pygame.init()

# --- Configuración Visual Moderna ---

# Paleta de Colores (Tema Nord / Moderno)
COLORS = {
    'background': (30, 30, 46),      # Dark Blue-Grey
    'grid': (40, 40, 60),            # Lighter grid lines
    'snake_head': (139, 233, 253),   # Cyan
    'snake_body': (98, 114, 164),    # Muted Purple/Blue
    'food': (255, 121, 198),         # Pink
    'text': (248, 248, 242),         # Off-white
    'score_bg': (68, 71, 90),        # UI Background
    'overlay': (30, 30, 46, 200),    # Semi-transparent dark
    'border': (51, 51, 51),          # #333333
    'button_bg': (68, 71, 90),       # Button default
    'button_hover': (98, 114, 164),  # Button hover
    'button_active': (139, 233, 253) # Button active/selected
}

# Dimensiones
WIDTH = 800
HEIGHT = 600
BLOCK_SIZE = 20
DEFAULT_SPEED = 15

# Configuración de Pantalla
dis = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Snake Moderno')

clock = pygame.time.Clock()

# Tipografías
def get_font(size, bold=False):
    fonts = ['Segoe UI', 'Roboto', 'Helvetica', 'Arial', 'sans-serif']
    for font_name in fonts:
        try:
            return pygame.font.SysFont(font_name, size, bold=bold)
        except:
            continue
    return pygame.font.Font(None, size)

font_score = get_font(28, bold=True)
font_title = get_font(60, bold=True)
font_msg = get_font(30)
font_button = get_font(35, bold=True)

# --- Clases UI ---

class Button:
    def __init__(self, text, x, y, width, height, action_value=None):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.action_value = action_value
        self.is_hovered = False
        self.is_selected = False
        
    def draw(self, surface):
        # Color según estado
        if self.is_selected:
            bg_color = COLORS['button_active']
            text_color = COLORS['background']
        elif self.is_hovered:
            bg_color = COLORS['button_hover']
            text_color = COLORS['text']
        else:
            bg_color = COLORS['button_bg']
            text_color = COLORS['text']
            
        # Dibujar botón con bordes redondeados
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=8)
        
        # Borde decorativo
        pygame.draw.rect(surface, COLORS['border'], self.rect, width=2, border_radius=8)
        
        # Texto centrado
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

def draw_grid():
    for x in range(0, WIDTH, BLOCK_SIZE):
        pygame.draw.line(dis, COLORS['grid'], (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, BLOCK_SIZE):
        pygame.draw.line(dis, COLORS['grid'], (0, y), (WIDTH, y))

def draw_snake(snake_list):
    for i, (x, y) in enumerate(snake_list):
        # Color diferente para la cabeza
        color = COLORS['snake_head'] if i == len(snake_list) - 1 else COLORS['snake_body']
        
        # Dibujar rectángulo redondeado con borde
        rect = pygame.Rect(x, y, BLOCK_SIZE, BLOCK_SIZE)
        pygame.draw.rect(dis, color, rect.inflate(-2, -2), border_radius=6)
        
        # Borde decorativo para cada segmento (opcional, pero consistente con el estilo)
        # pygame.draw.rect(dis, COLORS['border'], rect.inflate(-2, -2), width=1, border_radius=6)

def draw_food(x, y):
    # Efecto de brillo
    glow_surface = pygame.Surface((BLOCK_SIZE * 2, BLOCK_SIZE * 2), pygame.SRCALPHA)
    pygame.draw.circle(glow_surface, (*COLORS['food'], 50), (BLOCK_SIZE, BLOCK_SIZE), BLOCK_SIZE)
    dis.blit(glow_surface, (x - BLOCK_SIZE//2, y - BLOCK_SIZE//2))
    
    # Comida principal
    center = (int(x + BLOCK_SIZE/2), int(y + BLOCK_SIZE/2))
    pygame.draw.circle(dis, COLORS['food'], center, int(BLOCK_SIZE/2 - 2))

def draw_score(score):
    score_text = font_score.render(f"Puntuación: {score}", True, COLORS['text'])
    bg_rect = score_text.get_rect(topleft=(20, 20))
    bg_rect.inflate_ip(30, 20)
    
    # Fondo con borde decorativo
    pygame.draw.rect(dis, COLORS['score_bg'], bg_rect, border_radius=8)
    pygame.draw.rect(dis, COLORS['border'], bg_rect, width=2, border_radius=8)
    
    dis.blit(score_text, (35, 30))

def draw_game_over(score):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLORS['overlay'])
    dis.blit(overlay, (0, 0))
    
    title = font_title.render("¡Juego Terminado!", True, COLORS['food'])
    score_msg = font_msg.render(f"Puntuación Final: {score}", True, COLORS['text'])
    restart_msg = font_msg.render("Presiona C para continuar o Q para Menú", True, COLORS['snake_head'])
    
    title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/3))
    score_rect = score_msg.get_rect(center=(WIDTH/2, HEIGHT/2))
    restart_rect = restart_msg.get_rect(center=(WIDTH/2, HEIGHT/2 + 60))
    
    dis.blit(title, title_rect)
    dis.blit(score_msg, score_rect)
    dis.blit(restart_msg, restart_rect)
    
    pygame.display.update()

def main_menu():
    menu_running = True
    selected_speed = 15
    
    # Crear botones
    btn_width = 200
    btn_height = 60
    center_x = WIDTH // 2 - btn_width // 2
    start_y = HEIGHT // 2 - 50
    
    btn_easy = Button("Fácil", center_x, start_y, btn_width, btn_height, 10)
    btn_medium = Button("Medio", center_x, start_y + 80, btn_width, btn_height, 15)
    btn_hard = Button("Difícil", center_x, start_y + 160, btn_width, btn_height, 25)
    
    buttons = [btn_easy, btn_medium, btn_hard]
    
    # Pre-seleccionar medio
    btn_medium.is_selected = True
    
    while menu_running:
        dis.fill(COLORS['background'])
        
        # Título
        title = font_title.render("SNAKE", True, COLORS['snake_head'])
        title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/4))
        dis.blit(title, title_rect)
        
        subtitle = font_msg.render("Selecciona Dificultad para Empezar", True, COLORS['text'])
        subtitle_rect = subtitle.get_rect(center=(WIDTH/2, HEIGHT/4 + 60))
        dis.blit(subtitle, subtitle_rect)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Manejar eventos de botones
            for btn in buttons:
                res = btn.handle_event(event)
                if res:
                    selected_speed = res
                    # Marcar solo el seleccionado
                    for b in buttons: b.is_selected = False
                    btn.is_selected = True
                    # Iniciar juego
                    gameLoop(selected_speed)
                    # Al volver del juego, restaurar menú
                    menu_running = True
        
        for btn in buttons:
            btn.draw(dis)
            
        pygame.display.update()
        clock.tick(60)

# --- Lógica del Juego ---

def gameLoop(speed):
    game_over = False
    game_close = False

    x1 = WIDTH / 2
    y1 = HEIGHT / 2

    x1_change = 0
    y1_change = 0

    snake_List = []
    Length_of_snake = 1

    foodx = round(random.randrange(0, WIDTH - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
    foody = round(random.randrange(0, HEIGHT - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE

    while not game_over:

        while game_close:
            draw_game_over(Length_of_snake - 1)
            
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        game_over = True
                        game_close = False
                        return # Volver al menú
                    if event.key == pygame.K_c:
                        gameLoop(speed)
                        return
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True # Volver al menú
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and x1_change == 0:
                    x1_change = -BLOCK_SIZE
                    y1_change = 0
                elif event.key == pygame.K_RIGHT and x1_change == 0:
                    x1_change = BLOCK_SIZE
                    y1_change = 0
                elif event.key == pygame.K_UP and y1_change == 0:
                    y1_change = -BLOCK_SIZE
                    x1_change = 0
                elif event.key == pygame.K_DOWN and y1_change == 0:
                    y1_change = BLOCK_SIZE
                    x1_change = 0

        if x1 >= WIDTH or x1 < 0 or y1 >= HEIGHT or y1 < 0:
            game_close = True
        
        x1 += x1_change
        y1 += y1_change
        
        dis.fill(COLORS['background'])
        draw_grid()
        
        # Dibujar borde del área de juego
        pygame.draw.rect(dis, COLORS['border'], (0, 0, WIDTH, HEIGHT), width=2)
        
        draw_food(foodx, foody)
        
        snake_Head = []
        snake_Head.append(x1)
        snake_Head.append(y1)
        snake_List.append(snake_Head)
        if len(snake_List) > Length_of_snake:
            del snake_List[0]

        for x in snake_List[:-1]:
            if x == snake_Head:
                game_close = True

        draw_snake(snake_List)
        draw_score(Length_of_snake - 1)

        pygame.display.update()

        if x1 == foodx and y1 == foody:
            foodx = round(random.randrange(0, WIDTH - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
            foody = round(random.randrange(0, HEIGHT - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
            Length_of_snake += 1

        clock.tick(speed)

if __name__ == "__main__":
    main_menu()
