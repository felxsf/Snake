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
    'dust': (200, 200, 200),          # Gray Dust
    # UI Moderno
    'icon_primary': (248, 248, 242),  # Off-white
    'icon_secondary': (139, 233, 253),# Cyan
    'focus_outline': (139, 233, 253), # Focus color
    
    # UI Component Specifics
    'button_text': (248, 248, 242),   # Text on buttons
    'card_bg': (68, 71, 90),          # Background for cards/panels
    'card_border': (51, 51, 51),      # Border for cards
    'locked_text': (255, 100, 100),   # Text for locked state
    'unlocked_text': (100, 255, 100), # Text for unlocked state
    'progress_bar_bg': (40, 40, 60),  # Progress bar background
    'progress_bar_fill': (139, 233, 253), # Progress bar fill
}

# --- TEMAS (Paletas de Colores) ---
THEMES = {
    'Classic': {
        'background': (20, 20, 25),
        'bg_gradient_top': (20, 20, 25),
        'bg_gradient_bottom': (30, 30, 40),
        'snake_head': (0, 255, 255),
        'snake_body': (100, 100, 255),
        'food': (255, 50, 50),
        'text': (255, 255, 255),
        'border': (255, 255, 255),
        'grid': (255, 255, 255, 10),
        'shadow': (0, 0, 0, 100),
        'button_bg': (40, 40, 50),
        'button_text': (255, 255, 255),
        'card_bg': (30, 30, 40),
        'card_border': (100, 100, 100)
    },
    'Neon': {
        'background': (5, 0, 10),
        'bg_gradient_top': (10, 0, 20),
        'bg_gradient_bottom': (40, 0, 60),
        'snake_head': (57, 255, 20),
        'snake_body': (200, 0, 255),
        'food': (255, 255, 0),
        'text': (0, 255, 255),
        'border': (255, 0, 255),
        'grid': (0, 255, 255, 20),
        'shadow': (255, 0, 255, 50),
        'button_bg': (20, 0, 40),
        'button_text': (0, 255, 255),
        'card_bg': (10, 0, 20),
        'card_border': (255, 0, 255),
        'progress_bar_bg': (20, 0, 40),
        'progress_bar_fill': (57, 255, 20)
    },
    'Retro': {
        'background': (155, 188, 15), # Lightest
        'bg_gradient_top': (155, 188, 15),
        'bg_gradient_bottom': (139, 172, 15), # Light
        'snake_head': (15, 56, 15),   # Darkest
        'snake_body': (48, 98, 48),   # Dark
        'food': (15, 56, 15),
        'text': (15, 56, 15),         # Darkest (for light bg)
        'border': (15, 56, 15),
        'grid': (15, 56, 15, 20),
        'shadow': (139, 172, 15, 100),
        # UI Specifics for Retro
        'button_bg': (48, 98, 48),    # Dark
        'button_hover': (15, 56, 15), # Darkest
        'button_active': (15, 56, 15),
        'button_text': (155, 188, 15),# Lightest (High Contrast on Dark Button)
        'card_bg': (139, 172, 15),    # Light
        'card_border': (15, 56, 15),  # Darkest
        'locked_text': (15, 56, 15),
        'unlocked_text': (15, 56, 15),
        'icon_primary': (155, 188, 15), # Lightest (for buttons)
        'focus_outline': (15, 56, 15),
        'progress_bar_bg': (48, 98, 48),
        'progress_bar_fill': (15, 56, 15)
    },
    'Ocean': {
        'background': (0, 30, 60),
        'bg_gradient_top': (0, 105, 148),
        'bg_gradient_bottom': (0, 30, 60),
        'snake_head': (255, 165, 0),
        'snake_body': (255, 200, 0),
        'food': (255, 100, 100),
        'text': (200, 240, 255),
        'border': (0, 100, 200),
        'grid': (255, 255, 255, 15),
        'shadow': (0, 0, 20, 150),
        'button_bg': (0, 50, 100),
        'button_text': (200, 240, 255),
        'card_bg': (0, 40, 80),
        'card_border': (0, 100, 200)
    }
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
