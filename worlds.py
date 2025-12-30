import pygame
from settings import *

class World:
    def __init__(self, id, name, description, theme_key, difficulty, unlock_score=0):
        self.id = id
        self.name = name
        self.description = description
        self.theme_key = theme_key
        self.difficulty = difficulty
        self.unlock_score = unlock_score
        self.locked = unlock_score > 0
        self.obstacles = [] # List of pygame.Rect
        self.tunnels = []   # List of {'entry': Rect, 'exit': (x, y), 'exit_dir': 'RIGHT'}
        self.decorations = [] # List of {'rect': Rect, 'type': 'tree/rock'}
        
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
        w3 = World('dungeon', 'Mazmorra Oscura', 'Pasillos estrechos y túneles mágicos.', 'Neon', 3, 10)
        # Walls creating rooms
        w3.add_obstacle(15, 5, 1, 15) # Vertical wall
        w3.add_obstacle(25, 10, 1, 15) # Vertical wall
        # Tunnels
        # Corregido: Coordenadas dentro del área jugable (Max Y ~24)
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
