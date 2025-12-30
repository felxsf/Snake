import pygame
import time
import random
import sys
import os
import json
from settings import *
import ui

# Inicializar pygame
pygame.init()

# Configuración de Pantalla
dis = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Snake Moderno')

clock = pygame.time.Clock()

HIGHSCORE_FILE = "highscore.txt"
HIGHSCORE_FILE_JSON = "highscores.json"

def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip())
        except:
            return 0
    return 0

def save_highscore(score):
    with open(HIGHSCORE_FILE, "w") as f:
        f.write(str(score))

def load_world_highscores():
    if os.path.exists(HIGHSCORE_FILE_JSON):
        try:
            with open(HIGHSCORE_FILE_JSON, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_world_highscore(world_name, level_name, score):
    scores = load_world_highscores()
    
    if world_name not in scores:
        scores[world_name] = {}
    elif not isinstance(scores[world_name], dict):
        # Legacy format detected (resetting to support new structure)
        scores[world_name] = {}
        
    if level_name not in scores[world_name]:
        scores[world_name][level_name] = {"last": 0, "max": 0}
    
    # Update last score
    scores[world_name][level_name]["last"] = score
    
    # Update max score if higher
    if score > scores[world_name][level_name]["max"]:
        scores[world_name][level_name]["max"] = score
        
    try:
        with open(HIGHSCORE_FILE_JSON, "w") as f:
            json.dump(scores, f)
    except Exception as e:
        print(f"Error saving highscore: {e}")

def get_difficulty_name(speed):
    if speed <= 10: return "Fácil"
    if speed <= 15: return "Medio"
    return "Difícil"

def get_random_food():
    current_world = ui.world_manager.get_current()
    while True:
        fx = round(random.randrange(PLAY_X_MIN, PLAY_X_MAX - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
        fy = round(random.randrange(PLAY_Y_MIN, PLAY_Y_MAX - BLOCK_SIZE) / BLOCK_SIZE) * BLOCK_SIZE
        
        # Validar colisión con obstáculos del mundo
        if current_world:
            rect = pygame.Rect(fx, fy, BLOCK_SIZE, BLOCK_SIZE)
            if rect.collidelist(current_world.obstacles) != -1:
                continue
                
        return fx, fy

def gameLoop(speed):
    game_over = False
    game_close = False

    # Obtener mundo actual y aplicar tema
    current_world = ui.world_manager.get_current()
    if current_world:
        ui.theme_manager.apply_theme(current_world.theme_key)
        # Regenerar características aleatorias (ej. túneles) si aplica
        if hasattr(current_world, 'regenerate_features'):
            current_world.regenerate_features()

    current_speed = speed
    difficulty_name = get_difficulty_name(speed)
    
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
    
    # Flag for high score check
    checked_highscore = False

    # Load world specific highscore for display
    world_max_score = 0
    if current_world:
        all_scores = load_world_highscores()
        if current_world.name in all_scores and difficulty_name in all_scores[current_world.name]:
             # Handle legacy format if exists, though we overwrote it, let's be safe or just access new structure
             # Assuming new structure based on save_world_highscore
             entry = all_scores[current_world.name][difficulty_name]
             if isinstance(entry, dict):
                 world_max_score = entry.get("max", 0)
             else:
                 world_max_score = 0 # Legacy format ignored/reset implicitly

    # Timer for tunnel regeneration
    last_tunnel_change = pygame.time.get_ticks()
    TUNNEL_CHANGE_INTERVAL = 10000 # 10 seconds

    while not game_over:

        # Regenerar túneles dinámicamente si el mundo lo permite
        if current_world and current_world.random_tunnels:
            now = pygame.time.get_ticks()
            if now - last_tunnel_change > TUNNEL_CHANGE_INTERVAL:
                current_world.regenerate_features(snake_List, (foodx, foody))
                last_tunnel_change = now
                # Opcional: Podríamos añadir un sonido o efecto visual aquí

        while game_close:
            if not checked_highscore:
                current_score = Length_of_snake - 1
                
                # Global Highscore (Legacy/Global)
                high_score = load_highscore()
                if current_score > high_score:
                    high_score = current_score
                    save_highscore(high_score)
                
                # World Specific Highscore with Levels
                if current_world:
                    save_world_highscore(current_world.name, difficulty_name, current_score)
                    # Update local max score variable for display if we beat it
                    if current_score > world_max_score:
                        world_max_score = current_score

                # Check for unlocks (using global high score for now, or maybe world specific?)
                # Assuming unlocks are based on global progress or previous world progress.
                # Keeping global high_score for unlock_check as per previous logic for now.
                ui.world_manager.unlock_check(high_score)
                checked_highscore = True
            
            # Pass world/level max score for display if needed, or just current
            ui.draw_game_over(dis, Length_of_snake - 1, world_max_score)
            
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

        # Lógica de Túneles (Teletransporte)
        if current_world:
            head_rect = pygame.Rect(x1, y1, BLOCK_SIZE, BLOCK_SIZE)
            for tunnel in current_world.tunnels:
                if head_rect.colliderect(tunnel['entry']):
                    # Teletransportar
                    x1, y1 = tunnel['exit']
                    
                    # Forzar dirección de salida
                    new_dir = tunnel.get('exit_dir', 'RIGHT')
                    last_direction = new_dir
                    
                    if new_dir == 'RIGHT':
                        x1_change, y1_change = BLOCK_SIZE, 0
                    elif new_dir == 'LEFT':
                        x1_change, y1_change = -BLOCK_SIZE, 0
                    elif new_dir == 'UP':
                        x1_change, y1_change = 0, -BLOCK_SIZE
                    elif new_dir == 'DOWN':
                        x1_change, y1_change = 0, BLOCK_SIZE
                        
        # Lógica de Colisión con Obstáculos
        if current_world:
            head_rect = pygame.Rect(x1, y1, BLOCK_SIZE, BLOCK_SIZE)
            # Usar collidelist para optimizar
            if head_rect.collidelist(current_world.obstacles) != -1:
                 # Determinar material (por ahora genérico 'wood' para obstáculos)
                ui.play_physics_death_animation(dis, snake_List, last_direction, material='wood')
                game_close = True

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
        
        # Dibujar elementos del mundo (Obstáculos, Túneles)
        ui.draw_world_elements(dis)
        
        ui.draw_walls(dis)
        
        # Renderizado moderno de la serpiente
        ui.draw_snake_realistic(dis, snake_List, last_direction)
        
        # Dibujar comida
        ui.draw_food(dis, foodx, foody)
        
        # Partículas (efecto comer)
        ui.update_and_draw_particles(dis)
        
        # UI Header (al final para estar encima)
        ui.draw_ui_header(dis, Length_of_snake - 1, world_max_score)
        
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
            current_speed += 0.5 # Aumentar velocidad gradualmente

        clock.tick(current_speed)

def main_menu():
    print("Iniciando main_menu...")
    # Inicializar sistemas
    ui.sprite_manager.init_sprites()
    print("Sprites inicializados")
    
    # --- Configuración del Sistema de Menús ---
    menu_manager = ui.MenuManager()
    dashboard = ui.DashboardLayout(menu_manager)
    print("Dashboard creado")
    
    # Constantes para el área de contenido (Dashboard)
    CONTENT_WIDTH = WIDTH - 220 # Ajustado al ancho del Sidebar
    CX = CONTENT_WIDTH // 2
    CY = HEIGHT // 2
    
    # 1. Main Screen (Inicio)
    main_screen = ui.MenuScreen("SNAKE", menu_manager)
    
    btn_play = ui.Button("Jugar ahora", CX - 100, CY - 25, 200, 50, "GOTO_PLAY", ui.draw_icon_play)
    # Opcional: Mostrar último mundo jugado o algo así
    
    main_screen.add_component(btn_play)
    menu_manager.add_screen("main", main_screen)
    
    # 2. Play Selection Screen (Dificultad)
    play_screen = ui.MenuScreen("Dificultad", menu_manager)
    
    btn_easy = ui.Button("Fácil", CX - 100, CY - 60, 200, 50, 10)
    btn_medium = ui.Button("Medio", CX - 100, CY + 10, 200, 50, 15)
    btn_hard = ui.Button("Difícil", CX - 100, CY + 80, 200, 50, 25)
    # btn_back_play = ui.Button("Volver", CX - 100, CY + 150, 200, 50, "BACK", ui.draw_icon_back)
    
    play_screen.add_component(btn_easy)
    play_screen.add_component(btn_medium)
    play_screen.add_component(btn_hard)
    # play_screen.add_component(btn_back_play)
    
    menu_manager.add_screen("play", play_screen)
    
    # 3. Settings Screen
    settings_screen = ui.MenuScreen("Ajustes", menu_manager)
    
    # Dropdown de Temas
    themes_list = list(THEMES.keys())
    try:
        current_idx = themes_list.index(ui.theme_manager.current_theme_name)
    except ValueError:
        current_idx = 0
        
    theme_dropdown = ui.Dropdown(CX - 100, CY - 60, 200, 50, themes_list, current_idx)
    
    settings_screen.add_component(theme_dropdown)
    # No back button needed with sidebar
    
    menu_manager.add_screen("settings", settings_screen)

    # 4. Worlds Selection Screen
    # Ajustamos el ancho para que se centre en el área de contenido
    world_screen = ui.WorldSelectScreen(menu_manager, width=CONTENT_WIDTH, height=HEIGHT)
    
    # Inicializar Highscore
    current_hs = load_highscore()
    world_scores = load_world_highscores()
    world_screen.update_highscores(world_scores, current_hs)
    
    # Check unlocks initially too (in case file was edited or previous run)
    ui.world_manager.unlock_check(current_hs)
    
    menu_manager.add_screen("worlds", world_screen)
    
    # Start
    menu_manager.switch_to("main")
    
    menu_running = True
    print("Entrando al loop del menú")
    
    while menu_running:
        # Actualizar highscore si regresamos del juego
        # Lo hacemos en cada frame por simplicidad o cuando sea necesario
        # Mejor hacerlo cuando regresamos de gameLoop, pero aquí estamos en el loop principal.
        # gameLoop bloquea, así que al volver aquí, actualizamos.
        current_hs = load_highscore()
        world_scores = load_world_highscores()
        world_screen.update_highscores(world_scores, current_hs)
        
        # Fondo y Dashboard se dibujan juntos en dashboard.draw()
        # ui.draw_background_gradient(dis) # Ahora está en dashboard.draw para capas correctas
        
        # Dibujar Dashboard (Sidebar + Contenido)
        dashboard.draw(dis)
        
        pygame.display.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Delegar eventos al dashboard
            res = dashboard.handle_event(event)
                
            # Manejo de acciones globales
            if res == "EXIT":
                pygame.quit()
                sys.exit()
            elif res == "GOTO_MAIN":
                menu_manager.switch_to("main")
            elif res == "GOTO_PLAY":
                menu_manager.switch_to("play")
            elif res == "GOTO_WORLDS":
                menu_manager.switch_to("worlds")
            elif res == "GOTO_SETTINGS":
                menu_manager.switch_to("settings")
            elif res == "BACK":
                menu_manager.go_back()
            elif res == "START_GAME":
                # Iniciar juego con mundo seleccionado
                gameLoop(15) 
                menu_manager.switch_to("main")
            elif isinstance(res, int): # Dificultad seleccionada
                gameLoop(res)
                menu_manager.switch_to("main")
            elif isinstance(res, str) and res in THEMES: # Cambio de tema
                ui.theme_manager.apply_theme(res)
                    
        clock.tick(60)

if __name__ == "__main__":
    try:
        main_menu()
    except Exception as e:
        import traceback
        traceback.print_exc()
        # input("Press Enter to exit...")
