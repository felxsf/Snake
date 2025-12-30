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
    'overlay': (30, 30, 46, 200)     # Semi-transparent dark
}

# Dimensiones
WIDTH = 800
HEIGHT = 600
BLOCK_SIZE = 20
SPEED = 15

# Configuración de Pantalla
dis = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Snake Moderno')

clock = pygame.time.Clock()

# Tipografías
def get_font(size, bold=False):
    # Intentar usar fuentes modernas del sistema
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
        
        # Dibujar rectángulo redondeado
        rect = pygame.Rect(x, y, BLOCK_SIZE - 2, BLOCK_SIZE - 2) # -2 para un pequeño espacio
        pygame.draw.rect(dis, color, rect, border_radius=6)

def draw_food(x, y):
    # Efecto de brillo (círculo más grande semitransparente)
    # Nota: Para alpha necesitamos una superficie separada
    glow_surface = pygame.Surface((BLOCK_SIZE * 2, BLOCK_SIZE * 2), pygame.SRCALPHA)
    pygame.draw.circle(glow_surface, (*COLORS['food'], 50), (BLOCK_SIZE, BLOCK_SIZE), BLOCK_SIZE)
    dis.blit(glow_surface, (x - BLOCK_SIZE//2, y - BLOCK_SIZE//2))
    
    # Comida principal
    center = (int(x + BLOCK_SIZE/2), int(y + BLOCK_SIZE/2))
    pygame.draw.circle(dis, COLORS['food'], center, int(BLOCK_SIZE/2 - 2))

def draw_score(score):
    score_text = font_score.render(f"Puntuación: {score}", True, COLORS['text'])
    # Fondo del score (opcional, estilo badge)
    bg_rect = score_text.get_rect(topleft=(20, 20))
    bg_rect.inflate_ip(20, 10) # Añadir padding
    pygame.draw.rect(dis, COLORS['score_bg'], bg_rect, border_radius=10)
    dis.blit(score_text, (30, 25))

def draw_game_over(score):
    # Overlay semitransparente
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLORS['overlay'])
    dis.blit(overlay, (0, 0))
    
    # Texto
    title = font_title.render("¡Juego Terminado!", True, COLORS['food'])
    score_msg = font_msg.render(f"Puntuación Final: {score}", True, COLORS['text'])
    restart_msg = font_msg.render("Presiona C para continuar o Q para salir", True, COLORS['snake_head'])
    
    # Centrar textos
    title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/3))
    score_rect = score_msg.get_rect(center=(WIDTH/2, HEIGHT/2))
    restart_rect = restart_msg.get_rect(center=(WIDTH/2, HEIGHT/2 + 60))
    
    dis.blit(title, title_rect)
    dis.blit(score_msg, score_rect)
    dis.blit(restart_msg, restart_rect)
    
    pygame.display.update()

# --- Lógica del Juego ---

def gameLoop():
    game_over = False
    game_close = False

    x1 = WIDTH / 2
    y1 = HEIGHT / 2

    x1_change = 0
    y1_change = 0

    snake_List = []
    Length_of_snake = 1

    # Asegurar que la comida aparezca alineada al grid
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
                    if event.key == pygame.K_c:
                        gameLoop()
                if event.type == pygame.QUIT:
                    game_over = True
                    game_close = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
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

        # Mover
        if x1 >= WIDTH or x1 < 0 or y1 >= HEIGHT or y1 < 0:
            game_close = True
        
        x1 += x1_change
        y1 += y1_change
        
        # Dibujar Fondo
        dis.fill(COLORS['background'])
        draw_grid()
        
        # Comida
        draw_food(foodx, foody)
        
        # Serpiente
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

        # Comer
        if x1 == foodx and y1 == foody:
            foodx = round(random.randrange(0, WIDTH - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
            foody = round(random.randrange(0, HEIGHT - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
            Length_of_snake += 1

        clock.tick(SPEED)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    gameLoop()
