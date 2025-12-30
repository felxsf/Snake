import pygame
import time
import random
import sys
from settings import *
import ui

# Inicializar pygame
pygame.init()

# Configuración de Pantalla
dis = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Snake Moderno')

clock = pygame.time.Clock()

def get_random_food():
    fx = round(random.randrange(PLAY_X_MIN, PLAY_X_MAX - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
    fy = round(random.randrange(PLAY_Y_MIN, PLAY_Y_MAX - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
    return fx, fy

def gameLoop(speed):
    game_over = False
    game_close = False

    x1 = round((PLAY_X_MIN + PLAY_X_MAX) / 2 / BLOCK_SIZE) * BLOCK_SIZE
    y1 = round((PLAY_Y_MIN + PLAY_Y_MAX) / 2 / BLOCK_SIZE) * BLOCK_SIZE

    x1_change = 0
    y1_change = 0

    snake_List = []
    Length_of_snake = 1

    foodx, foody = get_random_food()
    
    # Limpiar partículas al iniciar
    ui.particle_pool.clear()

    # Track last direction for physics impact
    last_direction = 'RIGHT'

    while not game_over:

        while game_close:
            ui.draw_game_over(dis, Length_of_snake - 1)
            
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        game_over = True
                        game_close = False
                        return 
                    if event.key == pygame.K_c:
                        gameLoop(speed)
                        return
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and x1_change == 0:
                    x1_change = -BLOCK_SIZE
                    y1_change = 0
                    last_direction = 'LEFT'
                elif event.key == pygame.K_RIGHT and x1_change == 0:
                    x1_change = BLOCK_SIZE
                    y1_change = 0
                    last_direction = 'RIGHT'
                elif event.key == pygame.K_UP and y1_change == 0:
                    y1_change = -BLOCK_SIZE
                    x1_change = 0
                    last_direction = 'UP'
                elif event.key == pygame.K_DOWN and y1_change == 0:
                    y1_change = BLOCK_SIZE
                    x1_change = 0
                    last_direction = 'DOWN'

        if x1 >= PLAY_X_MAX or x1 < PLAY_X_MIN or y1 >= PLAY_Y_MAX or y1 < PLAY_Y_MIN:
            # Seleccionar material aleatorio o basado en nivel para probar
            # Para demostración, usaremos el definido en settings o aleatorio
            import random
            mat = random.choice(list(MATERIALS.keys()))
            ui.play_physics_death_animation(dis, snake_List, last_direction, material=mat)
            game_close = True
        
        x1 += x1_change
        y1 += y1_change
        
        # Fondo Gradiente Moderno
        ui.draw_background_gradient(dis)
        
        # Grid eliminado visualmente, pero mantenemos la llamada por si queremos reactivarlo
        # ui.draw_grid(dis) 
        
        ui.draw_walls(dis)
        
        # Renderizado moderno de la serpiente
        ui.draw_snake_realistic(dis, snake_List)
        
        # Dibujar comida
        ui.draw_food(dis, foodx, foody)
        
        # Partículas (efecto comer)
        ui.update_and_draw_particles(dis)
        
        # UI Header (al final para estar encima)
        ui.draw_ui_header(dis, Length_of_snake - 1)
        
        snake_Head = []
        snake_Head.append(x1)
        snake_Head.append(y1)
        snake_List.append(snake_Head)
        if len(snake_List) > Length_of_snake:
            del snake_List[0]

        for x in snake_List[:-1]:
            if x == snake_Head:
                # Colisión con uno mismo: 'rubber' (carne/goma)
                ui.play_physics_death_animation(dis, snake_List, last_direction, material='rubber')
                game_close = True

        pygame.display.update()

        if x1 == foodx and y1 == foody:
            # Generar efecto visual de comer
            ui.spawn_eat_particles(foodx, foody)
            foodx, foody = get_random_food()
            Length_of_snake += 1

        clock.tick(speed)

def main_menu():
    # Inicializar sistemas
    ui.sprite_manager.init_sprites()
    
    menu_running = True
    selected_speed = 15
    
    btn_width = 200
    btn_height = 60
    center_x = WIDTH // 2 - btn_width // 2
    start_y = HEIGHT // 2 - 50
    
    # Crear botones usando la clase de ui
    btn_easy = ui.Button("Fácil", center_x, start_y, btn_width, btn_height, 10)
    btn_medium = ui.Button("Medio", center_x, start_y + 80, btn_width, btn_height, 15)
    btn_hard = ui.Button("Difícil", center_x, start_y + 160, btn_width, btn_height, 25)
    
    buttons = [btn_easy, btn_medium, btn_hard]
    btn_medium.is_selected = True
    
    while menu_running:
        # Fondo Gradiente Moderno
        ui.draw_background_gradient(dis)
        
        # Título y subtítulo
        title = ui.font_title.render("SNAKE", True, COLORS['snake_head'])
        title_rect = title.get_rect(center=(WIDTH/2, HEIGHT/4))
        dis.blit(title, title_rect)
        
        subtitle = ui.font_msg.render("Selecciona Dificultad para Empezar", True, COLORS['text'])
        subtitle_rect = subtitle.get_rect(center=(WIDTH/2, HEIGHT/4 + 60))
        dis.blit(subtitle, subtitle_rect)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            for btn in buttons:
                res = btn.handle_event(event)
                if res:
                    selected_speed = res
                    for b in buttons: b.is_selected = False
                    btn.is_selected = True
                    gameLoop(selected_speed)
                    menu_running = True
        
        for btn in buttons:
            btn.draw(dis)
            
        pygame.display.update()
        clock.tick(60)

if __name__ == "__main__":
    main_menu()
