import pygame
import random
from settings import *

class World:
    def __init__(self, id, name, description, theme_key, difficulty, unlock_score=0, random_tunnels=False):
        self.id = id
        self.name = name
        self.description = description
        self.theme_key = theme_key
        self.difficulty = difficulty
        self.unlock_score = unlock_score
        self.locked = unlock_score > 0
        self.random_tunnels = random_tunnels
        self.obstacles = [] # List of pygame.Rect
        self.tunnels = []   # List of {'entry': Rect, 'exit': (x, y), 'exit_dir': 'RIGHT'}
        self.decorations = [] # List of {'rect': Rect, 'type': 'tree/rock'}
        
    def regenerate_features(self, snake_body=None, food_pos=None):
        if self.random_tunnels:
            self.tunnels = []
            # Generar 1 par de túneles aleatorios
            # Rango de grid
            grid_w = (PLAY_X_MAX - PLAY_X_MIN) // BLOCK_SIZE
            grid_h = (PLAY_Y_MAX - PLAY_Y_MIN) // BLOCK_SIZE
            
            def get_valid_pos():
                for _ in range(100):
                    x = random.randint(1, grid_w - 2)
                    y = random.randint(1, grid_h - 2)
                    real_x = PLAY_X_MIN + x * BLOCK_SIZE
                    real_y = PLAY_Y_MIN + y * BLOCK_SIZE
                    rect = pygame.Rect(real_x, real_y, BLOCK_SIZE, BLOCK_SIZE)
                    
                    # Chequear colisión con obstáculos
                    if rect.collidelist(self.obstacles) != -1:
                        continue
                        
                    # Chequear colisión con snake
                    if snake_body:
                        collision_snake = False
                        for sx, sy in snake_body:
                            if rect.collidepoint(sx, sy):
                                collision_snake = True
                                break
                        if collision_snake:
                            continue
                            
                    # Chequear colisión con comida
                    if food_pos:
                        fx, fy = food_pos
                        if rect.collidepoint(fx, fy):
                            continue

                    # Evitar centro (spawn de snake) si no hay snake_body (inicio del juego)
                    if not snake_body:
                        cx, cy = grid_w//2, grid_h//2
                        if abs(x - cx) > 5 or abs(y - cy) > 5:
                            return x, y
                    else:
                        return x, y
                        
                return 5, 5 # Fallback
            
            x1, y1 = get_valid_pos()
            x2, y2 = get_valid_pos()
            
            # Asegurar que no sean el mismo
            while x1 == x2 and y1 == y2:
                x2, y2 = get_valid_pos()
                
            self.add_tunnel(x1, y1, x2, y2)

    def add_obstacle(self, x, y, width=1, height=1):
        # x, y in grid coordinates (relative to playable area if we want, or absolute)
        # Let's use absolute pixel coordinates snapped to grid for simplicity in rendering
        # But for definition, grid coords are easier.
        # Let's assume input is in grid units relative to PLAY_X_MIN, PLAY_Y_MIN
        
        real_x = PLAY_X_MIN + x * BLOCK_SIZE
        real_y = PLAY_Y_MIN + y * BLOCK_SIZE
        w = width * BLOCK_SIZE
        h = height * BLOCK_SIZE
        
        self.obstacles.append(pygame.Rect(real_x, real_y, w, h))
        
    def add_tunnel(self, x1, y1, x2, y2, exit_dir1='RIGHT', exit_dir2='LEFT'):
        # Two-way tunnel by default
        # Tunnel 1 -> 2
        rect1 = pygame.Rect(PLAY_X_MIN + x1 * BLOCK_SIZE, PLAY_Y_MIN + y1 * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
        exit2 = (PLAY_X_MIN + x2 * BLOCK_SIZE, PLAY_Y_MIN + y2 * BLOCK_SIZE)
        
        # Tunnel 2 -> 1
        rect2 = pygame.Rect(PLAY_X_MIN + x2 * BLOCK_SIZE, PLAY_Y_MIN + y2 * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
        exit1 = (PLAY_X_MIN + x1 * BLOCK_SIZE, PLAY_Y_MIN + y1 * BLOCK_SIZE)
        
        self.tunnels.append({'entry': rect1, 'exit': exit2, 'exit_dir': exit_dir2, 'color': (255, 100, 255)})
        self.tunnels.append({'entry': rect2, 'exit': exit1, 'exit_dir': exit_dir1, 'color': (255, 100, 255)})

class WorldManager:
    def __init__(self):
        self.worlds = {}
        self.current_world_id = 'classic'
        self.init_worlds()
        
    def init_worlds(self):
        # 1. Classic World
        w1 = World('classic', 'Clásico', 'El campo de juego tradicional. Sin obstáculos.', 'Classic', 1, 0)
        # No obstacles
        self.worlds['classic'] = w1
        
        # 2. Forest World
        w2 = World('forest', 'Bosque Encantado', 'Árboles bloquean tu camino. Cuidado con las raíces.', 'Retro', 2, 0) # Unlocked for testing
        # Add some "trees" (obstacles)
        # Center block
        w2.add_obstacle(10, 10, 2, 2)
        w2.add_obstacle(25, 10, 2, 2)
        w2.add_obstacle(10, 20, 2, 2)
        w2.add_obstacle(25, 20, 2, 2)
        self.worlds['forest'] = w2
        
        # 3. Dungeon World
        w3 = World('dungeon', 'Mazmorra Oscura', 'Pasillos estrechos y túneles mágicos.', 'Neon', 3, 10, random_tunnels=True)
        # Walls creating rooms
        w3.add_obstacle(15, 5, 1, 15) # Vertical wall
        w3.add_obstacle(25, 10, 1, 15) # Vertical wall
        # Tunnels
        # Iniciales (se regenerarán si random_tunnels=True al iniciar juego)
        w3.add_tunnel(5, 5, 35, 20, 'DOWN', 'UP')
        self.worlds['dungeon'] = w3
        
        # 4. Ocean World
        w4 = World('ocean', 'Arrecife Coral', 'Navega entre corales peligrosos.', 'Ocean', 4, 15)
        w4.add_obstacle(5, 5, 5, 1)
        w4.add_obstacle(30, 20, 5, 1) # Corregido Y=25 -> Y=20 para estar dentro
        w4.add_obstacle(20, 15, 2, 2)
        self.worlds['ocean'] = w4

    def get_current(self):
        return self.worlds.get(self.current_world_id)
    
    def set_world(self, world_id):
        if world_id in self.worlds:
            # Check if unlocked logic could go here, but UI usually handles it
            self.current_world_id = world_id
            
    def unlock_check(self, high_score):
        for w in self.worlds.values():
            if w.locked and high_score >= w.unlock_score:
                w.locked = False
                return True # Something unlocked
        return False

# Global instance
world_manager = WorldManager()
