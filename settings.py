# Configuración Visual Moderna
# Paleta de Colores (Tema Nord / Moderno)
COLORS = {
    'background': (30, 30, 46),      # Dark Blue-Grey
    'bg_gradient_top': (30, 30, 46), # Top gradient color
    'bg_gradient_bottom': (15, 15, 23), # Darker bottom color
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
    'button_active': (139, 233, 253), # Button active/selected
    'wall': (68, 71, 90),            # Wall color
    'shadow': (0, 0, 0, 80),         # Shadow color
    'eye_white': (255, 255, 255),
    'eye_pupil': (0, 0, 0),
    'scales': (0, 0, 0, 50),         # Scales pattern (dark semi-transparent)
    'highlight': (255, 255, 255, 60),# Shine/Reflection
    'particle': (255, 255, 255),      # Particle effect
    'spark': (255, 200, 50),          # Yellow/Orange Sparks
    'dust': (200, 200, 200)           # Gray Dust
}

# Dimensiones Generales
WIDTH = 800
HEIGHT = 600
BLOCK_SIZE = 20
DEFAULT_SPEED = 15

# Física y Colisiones
PHYSICS = {
    'friction': 0.9,       # Pérdida de velocidad por fricción (0.0 - 1.0)
    'restitution': 0.6,    # Rebote (0.0 = sin rebote, 1.0 = rebote perfecto)
    'gravity': 0.5,        # Gravedad (para partículas que caen)
    'shake_intensity': 10, # Intensidad del temblor de pantalla
    'scatter_force': 10    # Fuerza de dispersión de segmentos
}

# Materiales (Simulación)
MATERIALS = {
    'metal': {'restitution': 0.8, 'friction': 0.95, 'sound': 'clang', 'color': (200, 200, 220)},
    'wood':  {'restitution': 0.4, 'friction': 0.8,  'sound': 'thud',  'color': (139, 69, 19)},
    'rubber':{'restitution': 0.9, 'friction': 0.9,  'sound': 'boing', 'color': (255, 100, 100)}
}
CURRENT_MATERIAL = 'metal' # Material de las paredes por defecto

# Dimensiones UI
UI_HEIGHT = 60          # Altura de la barra superior
WALL_THICKNESS = 20     # Grosor de las paredes

# Área de Juego (Playable Area)
PLAY_X_MIN = WALL_THICKNESS
PLAY_X_MAX = WIDTH - WALL_THICKNESS
PLAY_Y_MIN = UI_HEIGHT + WALL_THICKNESS
PLAY_Y_MAX = HEIGHT - WALL_THICKNESS
