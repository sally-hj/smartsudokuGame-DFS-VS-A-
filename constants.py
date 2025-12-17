"""
Constants for Sudoku Solver with DFS Visualization
"""

# Window dimensions for comparison view
WIDTH = 1400  # Augmenté pour deux grilles
HEIGHT = 740  # Augmenté
GRID_SIZE = 9
CELL_SIZE = 44  # Un peu plus petit pour tenir deux grilles
GRID_WIDTH = CELL_SIZE * GRID_SIZE

# Positions des deux grilles
LEFT_GRID_X = 100
RIGHT_GRID_X = WIDTH // 2 + 200
GRID_START_Y = 95  # Descendu un peu pour laisser place aux titres

# Pour le mode single (compatibilité)
MARGIN_X = (WIDTH // 2 - GRID_WIDTH) // 2  # Pour centrer une seule grille
SINGLE_GRID_START_Y = 70

# Colors - Modern palette
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
GRAY = (120, 120, 130)
LIGHT_GRAY = (220, 220, 230)

# Modern color scheme
BG_COLOR = (245, 247, 250)
GRID_COLOR = (180, 190, 200)
BORDER_COLOR = (60, 70, 90)
TIMER_COLOR = (40, 50, 80)

# Algorithm-specific colors
DFS_COLOR = (70, 130, 230)      # Bleu pour DFS
ASTAR_COLOR = (255, 107, 107)   # Rouge pour A*
COMPARISON_COLOR = (100, 200, 100)  # Vert pour comparaison

# Highlighting
HIGHLIGHT_COLOR = (230, 240, 255)
SELECTED_COLOR = (100, 150, 255)
FIXED_COLOR = (30, 40, 60)
SOLVING_COLOR = (255, 220, 180)
SOLVED_COLOR = (200, 255, 220)
ERROR_COLOR = (255, 180, 180)
MANUAL_COLOR = (180, 200, 255)

# UI Colors
BUTTON_COLOR = (70, 130, 230)
BUTTON_HOVER = (90, 150, 250)
BUTTON_TEXT = WHITE
TITLE_COLOR = (40, 50, 80)
ACCENT_COLOR = (255, 107, 107)

# Fonts
FONT_SIZE = 36  # Réduit pour les deux grilles
SMALL_FONT_SIZE = 22
MENU_FONT_SIZE = 28
TITLE_FONT_SIZE = 38
COMPARISON_FONT_SIZE = 32

# Timing
SOLVE_DELAY = 0.005  # seconds between each step (normal)
DEMO_DELAY = 0.08    # seconds for demo mode (slower for visualization)
VISUALIZATION_DELAY = 0.02  # Délai pour la visualisation A*

# Game states
STATE_MENU = "menu"
STATE_MODE_SELECT = "mode_select"
STATE_PLAYING = "playing"
STATE_SOLVING = "solving"
STATE_COMPLETE = "complete"
STATE_COMPARISON_SELECT = "comparison_select"
STATE_COMPARISON_WAITING_DFS = "comparison_waiting_dfs"
STATE_COMPARISON_DFS_ONLY = "comparison_dfs_only"
STATE_COMPARISON_WAITING_ASTAR = "comparison_waiting_astar"
STATE_COMPARISON_ASTAR_ONLY = "comparison_astar_only"
STATE_COMPARISON_RESULTS = "comparison_results"