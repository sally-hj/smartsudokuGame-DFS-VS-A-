"""
Comparison visualization for DFS vs A* (Sequential)
"""

import pygame
from constants import *


class ComparisonVisualizer:
    """Visualizes sequential comparison between DFS and A* algorithms"""
    
    def __init__(self, screen, dfs_board, astar_board, difficulty):
        self.screen = screen
        self.dfs_board = dfs_board
        self.astar_board = astar_board
        self.difficulty = difficulty
        
        # Fonts
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.algorithm_font = pygame.font.Font(None, COMPARISON_FONT_SIZE)
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        self.comparison_font = pygame.font.Font(None, MENU_FONT_SIZE)
        
        # Statistics
        self.dfs_stats = None
        self.astar_stats = None
        self.dfs_time = 0
        self.astar_time = 0
        self.dfs_steps = 0
        self.astar_steps = 0
        self.dfs_backtracks = 0
        self.astar_backtracks = 0
        self.showing_results = False
        
        # Current solving cells for visualization
        self.dfs_current_cell = None
        self.astar_current_cell = None
        self.dfs_trying_value = None
        self.astar_trying_value = None
        self.dfs_backtracking = False
        self.astar_backtracking = False
    
    def reset(self):
        """Reset visualizer state"""
        self.dfs_time = 0
        self.astar_time = 0
        self.dfs_steps = 0
        self.astar_steps = 0
        self.dfs_backtracks = 0
        self.astar_backtracks = 0
        self.showing_results = False
        self.dfs_current_cell = None
        self.astar_current_cell = None
        self.dfs_trying_value = None
        self.astar_trying_value = None
        self.dfs_backtracking = False
        self.astar_backtracking = False
    
    def update_dfs_progress(self, time, steps, backtracks):
        """Update DFS progress"""
        self.dfs_time = time
        self.dfs_steps = steps
        self.dfs_backtracks = backtracks
    
    def update_astar_progress(self, time, steps, backtracks):
        """Update A* progress"""
        self.astar_time = time
        self.astar_steps = steps
        self.astar_backtracks = backtracks
    
    def update_dfs_cell(self, cell, value=None, backtracking=False):
        """Update DFS current cell for visualization"""
        self.dfs_current_cell = cell
        self.dfs_trying_value = value
        self.dfs_backtracking = backtracking
    
    def update_astar_cell(self, cell, value=None, backtracking=False):
        """Update A* current cell for visualization"""
        self.astar_current_cell = cell
        self.astar_trying_value = value
        self.astar_backtracking = backtracking
    
    def draw_waiting(self, step, current_algorithm, dfs_time=0, dfs_steps=0):
        """Draw waiting screen for sequential comparison"""
        self.screen.fill(BG_COLOR)
        
        # Title
        title_text = f"🧩 {self.difficulty.upper()} Difficulty - Sequential Comparison"
        title = self.title_font.render(title_text, True, TITLE_COLOR)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))
        
        # Draw both grids
        self._draw_grids()
        self._draw_numbers()
        
        y_pos = GRID_START_Y + GRID_WIDTH + 30
        
        # Step indicator
        step_text = f"STEP {step}/2"
        step_render = self.comparison_font.render(step_text, True, COMPARISON_COLOR)
        self.screen.blit(step_render, (WIDTH // 2 - step_render.get_width() // 2, y_pos))
        
        y_pos += 50
        
        # Current algorithm
        if step == 1:
            algo_text = f"Next Algorithm: {current_algorithm}"
            algo_color = DFS_COLOR
            instruction = "Press ENTER to start DFS algorithm"
            details = "DFS will solve using depth-first search with backtracking"
            
            # Show empty stats boxes for both algorithms
            self._draw_waiting_box(y_pos, "DFS", "Press ENTER to start", DFS_COLOR)
            self._draw_waiting_box(y_pos, "A*", "Waiting for DFS", ASTAR_COLOR)
        else:
            algo_text = f"Next Algorithm: {current_algorithm}"
            algo_color = ASTAR_COLOR
            instruction = "Press ENTER to start A* algorithm"
            details = "A* will solve using heuristic search with MRV"
            
            # Show DFS results and waiting A*
            self._draw_completed_box(y_pos, "DFS", dfs_time, dfs_steps, 0, DFS_COLOR)
            self._draw_waiting_box(y_pos, "A*", "Press ENTER to start", ASTAR_COLOR)
            
            # Show DFS results text
            y_pos += 10
            dfs_result = f"DFS completed in {dfs_time:.2f}s with {dfs_steps} steps"
            dfs_render = self.small_font.render(dfs_result, True, DFS_COLOR)
            self.screen.blit(dfs_render, (WIDTH // 2 - dfs_render.get_width() // 2, y_pos))
            y_pos += 30
        
        y_pos += 150  # Adjust after stats boxes
        
        algo_render = self.algorithm_font.render(algo_text, True, algo_color)
        self.screen.blit(algo_render, (WIDTH // 2 - algo_render.get_width() // 2, y_pos))
        
        y_pos += 50
        
        # Instruction
        inst_render = self.small_font.render(instruction, True, GRAY)
        self.screen.blit(inst_render, (WIDTH // 2 - inst_render.get_width() // 2, y_pos))
        
        y_pos += 30
        
        # Details
        details_render = self.small_font.render(details, True, LIGHT_GRAY)
        self.screen.blit(details_render, (WIDTH // 2 - details_render.get_width() // 2, y_pos))
        
        # Bottom instructions
        bottom_y = HEIGHT - 60
        if step == 1:
            bottom_text = "ENTER - Start DFS  |  BACKSPACE - Menu  |  ESC - Quit"
        else:
            bottom_text = "ENTER - Start A*  |  BACKSPACE - Menu  |  ESC - Quit"
        
        bottom_render = self.small_font.render(bottom_text, True, GRAY)
        self.screen.blit(bottom_render, (WIDTH // 2 - bottom_render.get_width() // 2, bottom_y))
        
        pygame.display.flip()
    
    def draw_sequential(self, step, dfs_time=0, dfs_steps=0, dfs_backtracks=0, 
                       astar_time=0, astar_steps=0, astar_backtracks=0):
        """Draw during sequential solving"""
        self.screen.fill(BG_COLOR)
        
        # Title with step indicator
        if step == 1:
            title_text = f"🧩 STEP 1/2: DFS Algorithm Solving..."
        else:
            title_text = f"🧩 STEP 2/2: A* Algorithm Solving..."
        
        title = self.title_font.render(title_text, True, TITLE_COLOR)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))
        
        # Draw both grids with current cell highlighting
        self._draw_grids()
        self._draw_numbers()
        
        y_pos = GRID_START_Y + GRID_WIDTH + 20
        
        # Current algorithm stats
        if step == 1:
            # Show DFS stats on left, waiting A* on right
            self._draw_dfs_stats_box(y_pos, dfs_time, dfs_steps, dfs_backtracks)
            self._draw_waiting_box(y_pos, "A*", "Waiting for DFS to finish", ASTAR_COLOR)
            
            # Progress message
            progress = f"DFS Solving... Time: {dfs_time:.2f}s | Steps: {dfs_steps} | Backtracks: {dfs_backtracks}"
            progress_color = DFS_COLOR
        else:
            # Show completed DFS on left, A* stats on right
            self._draw_completed_box(y_pos, "DFS", dfs_time, dfs_steps, dfs_backtracks, DFS_COLOR)
            self._draw_astar_stats_box(y_pos, astar_time, astar_steps, astar_backtracks)
            
            # Progress message
            progress = f"A* Solving... Time: {astar_time:.2f}s | Nodes: {astar_steps} | Backtracks: {astar_backtracks}"
            progress_color = ASTAR_COLOR
        
        # Progress message
        y_pos += 140
        progress_render = self.small_font.render(progress, True, progress_color)
        self.screen.blit(progress_render, (WIDTH // 2 - progress_render.get_width() // 2, y_pos))
        
        # Status message
        y_pos += 30
        if step == 1:
            status = "DFS in progress... (Press ENTER for A* when finished)"
        else:
            status = "A* in progress... (DFS completed)"
        
        status_render = self.small_font.render(status, True, GRAY)
        self.screen.blit(status_render, (WIDTH // 2 - status_render.get_width() // 2, y_pos))
        
        # Bottom instructions
        bottom_text = "BACKSPACE - Stop & Return to Menu  |  ESC - Quit"
        bottom_render = self.small_font.render(bottom_text, True, GRAY)
        self.screen.blit(bottom_render, (WIDTH // 2 - bottom_render.get_width() // 2, HEIGHT - 40))
        
        pygame.display.flip()
    
    def _draw_grids(self):
        """Draw both Sudoku grids with highlighting"""
        # Draw DFS grid
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = LEFT_GRID_X + col * CELL_SIZE
                y = GRID_START_Y + row * CELL_SIZE
                
                # Highlight current solving cell
                if self.dfs_current_cell and (row, col) == self.dfs_current_cell:
                    color = ERROR_COLOR if self.dfs_backtracking else SOLVING_COLOR
                    pygame.draw.rect(self.screen, color, 
                                   (x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=4)
                else:
                    # Cell background
                    color = WHITE
                    if (row // 3 + col // 3) % 2 == 0:
                        color = (250, 252, 255)
                    pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE))
        
        # Draw A* grid
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = RIGHT_GRID_X + col * CELL_SIZE
                y = GRID_START_Y + row * CELL_SIZE
                
                # Highlight current solving cell
                if self.astar_current_cell and (row, col) == self.astar_current_cell:
                    color = ERROR_COLOR if self.astar_backtracking else SOLVING_COLOR
                    pygame.draw.rect(self.screen, color, 
                                   (x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=4)
                else:
                    # Cell background
                    color = WHITE
                    if (row // 3 + col // 3) % 2 == 0:
                        color = (250, 252, 255)
                    pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE))
        
        # Draw grid lines
        for i in range(GRID_SIZE + 1):
            thickness = 3 if i % 3 == 0 else 1
            
            # DFS grid lines (blue)
            pygame.draw.line(self.screen, DFS_COLOR,
                           (LEFT_GRID_X, GRID_START_Y + i * CELL_SIZE),
                           (LEFT_GRID_X + GRID_WIDTH, GRID_START_Y + i * CELL_SIZE), thickness)
            pygame.draw.line(self.screen, DFS_COLOR,
                           (LEFT_GRID_X + i * CELL_SIZE, GRID_START_Y),
                           (LEFT_GRID_X + i * CELL_SIZE, GRID_START_Y + GRID_WIDTH), thickness)
            
            # A* grid lines (red)
            pygame.draw.line(self.screen, ASTAR_COLOR,
                           (RIGHT_GRID_X, GRID_START_Y + i * CELL_SIZE),
                           (RIGHT_GRID_X + GRID_WIDTH, GRID_START_Y + i * CELL_SIZE), thickness)
            pygame.draw.line(self.screen, ASTAR_COLOR,
                           (RIGHT_GRID_X + i * CELL_SIZE, GRID_START_Y),
                           (RIGHT_GRID_X + i * CELL_SIZE, GRID_START_Y + GRID_WIDTH), thickness)
    
    def _draw_numbers(self):
        """Draw numbers for both grids"""
        # Draw DFS numbers
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                value = self.dfs_board.get_value(row, col)
                if value != 0:
                    x = LEFT_GRID_X + col * CELL_SIZE + CELL_SIZE // 2
                    y = GRID_START_Y + row * CELL_SIZE + CELL_SIZE // 2
                    
                    # Special color for current trying value
                    if self.dfs_current_cell and (row, col) == self.dfs_current_cell and self.dfs_trying_value:
                        color = BLACK
                    else:
                        color = FIXED_COLOR if self.dfs_board.is_fixed(row, col) else DFS_COLOR
                    
                    text = self.font.render(str(value), True, color)
                    text_rect = text.get_rect(center=(x, y))
                    self.screen.blit(text, text_rect)
        
        # Draw A* numbers
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                value = self.astar_board.get_value(row, col)
                if value != 0:
                    x = RIGHT_GRID_X + col * CELL_SIZE + CELL_SIZE // 2
                    y = GRID_START_Y + row * CELL_SIZE + CELL_SIZE // 2
                    
                    # Special color for current trying value
                    if self.astar_current_cell and (row, col) == self.astar_current_cell and self.astar_trying_value:
                        color = BLACK
                    else:
                        color = FIXED_COLOR if self.astar_board.is_fixed(row, col) else ASTAR_COLOR
                    
                    text = self.font.render(str(value), True, color)
                    text_rect = text.get_rect(center=(x, y))
                    self.screen.blit(text, text_rect)
    
    def _draw_dfs_stats_box(self, y_pos, time, steps, backtracks):
        """Draw DFS stats box (solving)"""
        dfs_stats = [
            f"DFS Algorithm (SOLVING)",
            f"Time: {time:.2f}s",
            f"Steps: {steps}",
            f"Backtracks: {backtracks}",
            f"Speed: {steps/max(time, 0.001):.0f} steps/s"
        ]
        
        self._draw_stats_box(y_pos, dfs_stats, LEFT_GRID_X, DFS_COLOR, SOLVING_COLOR, box_height=130)
    
    def _draw_astar_stats_box(self, y_pos, time, steps, backtracks):
        """Draw A* stats box (solving)"""
        astar_stats = [
            f"A* Algorithm (SOLVING)",
            f"Time: {time:.2f}s",
            f"Nodes: {steps}",
            f"Backtracks: {backtracks}",
            f"Speed: {steps/max(time, 0.001):.0f} nodes/s"
        ]
        
        self._draw_stats_box(y_pos, astar_stats, RIGHT_GRID_X, ASTAR_COLOR, SOLVING_COLOR, box_height=130)
    
    def _draw_waiting_box(self, y_pos, algorithm, message, color):
        """Draw waiting box"""
        stats = [
            f"{algorithm} Algorithm (WAITING)",
            message,
            "Will start after current",
            "algorithm finishes"
        ]
        
        self._draw_stats_box(y_pos, stats, RIGHT_GRID_X if algorithm == "A*" else LEFT_GRID_X, color, LIGHT_GRAY, box_height=110)
    
    def _draw_completed_box(self, y_pos, algorithm, time, steps, backtracks, color):
        """Draw completed algorithm box"""
        if algorithm == "DFS":
            speed = f"Speed: {steps/max(time, 0.001):.0f} steps/s"
        else:
            speed = f"Speed: {steps/max(time, 0.001):.0f} nodes/s"
        
        stats = [
            f"{algorithm} Algorithm (COMPLETED)",
            f"Time: {time:.2f}s",
            f"Steps: {steps}" if algorithm == "DFS" else f"Nodes: {steps}",
            f"Backtracks: {backtracks}",
            speed
        ]
        
        position = LEFT_GRID_X if algorithm == "DFS" else RIGHT_GRID_X
        bg_color = (200, 230, 255) if algorithm == "DFS" else (255, 230, 230)
        
        self._draw_stats_box(y_pos, stats, position, color, bg_color, box_height=130)
    
    def _draw_stats_box(self, y_pos, stats, start_x, border_color, bg_color, box_height=None):
        """Draw a generic stats box"""
        box_width = GRID_WIDTH - 20
        box_x = start_x + 10
        
        if box_height is None:
            box_height = len(stats) * 25 + 20
        
        # Draw box
        box_rect = pygame.Rect(box_x, y_pos, box_width, box_height)
        pygame.draw.rect(self.screen, bg_color, box_rect, border_radius=8)
        pygame.draw.rect(self.screen, border_color, box_rect, 2, border_radius=8)
        
        # Draw stats
        for i, stat in enumerate(stats):
            text_color = border_color if i == 0 else TIMER_COLOR
            text = self.small_font.render(stat, True, text_color)
            text_x = box_x + 10
            text_y = y_pos + 10 + i * 25
            
            # Center text horizontally if it's short
            if len(stat) < 30:
                text_x = box_x + (box_width - text.get_width()) // 2
            
            self.screen.blit(text, (text_x, text_y))
    
    def draw_results(self):
        """Draw comparison results side by side"""
        if not self.dfs_stats or not self.astar_stats:
            return
        
        self.screen.fill(BG_COLOR)
        
        # Title
        title_text = f"📊 {self.difficulty.upper()} Difficulty - Comparison Results"
        title = self.title_font.render(title_text, True, TITLE_COLOR)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))
        
        # Draw both solved grids with their stats boxes
        self._draw_grids()
        self._draw_numbers()
        
        # Position for stats boxes
        y_pos = GRID_START_Y + GRID_WIDTH + 20
        
        # Draw completed boxes for both algorithms
        dfs_time = self.dfs_stats.get('solve_time', 0)
        astar_time = self.astar_stats.get('solve_time', 0)
        dfs_steps = self.dfs_stats.get('steps', 0)
        astar_nodes = self.astar_stats.get('steps', 0)
        dfs_backtracks = self.dfs_stats.get('backtracks', 0)
        astar_backtracks = self.astar_stats.get('backtracks', 0)
        
        # Draw DFS completed box
        self._draw_completed_box(y_pos, "DFS", dfs_time, dfs_steps, dfs_backtracks, DFS_COLOR)
        
        # Draw A* completed box
        self._draw_completed_box(y_pos, "A*", astar_time, astar_nodes, astar_backtracks, ASTAR_COLOR)
        
        y_pos -= 150
        
        # Comparison summary between the two grids
        self._draw_comparison_summary(y_pos, dfs_time, astar_time, dfs_steps, astar_nodes)
        
        # Bottom instructions
        y_pos = HEIGHT - 70
        instructions = "SPACE - Main Menu  |  BACKSPACE - Main Menu  |  ESC - Quit"
        text = self.small_font.render(instructions, True, GRAY)
        self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, y_pos))
        
        pygame.display.flip()
    
    def _draw_comparison_summary(self, y_pos, dfs_time, astar_time, dfs_steps, astar_nodes):
        """Draw comparison summary between the two algorithms"""
        # Determine winner
        if dfs_time < astar_time:
            winner = "DFS"
            winner_color = DFS_COLOR
            time_diff = astar_time - dfs_time
            percent_faster = (time_diff / astar_time) * 100 if astar_time > 0 else 0
            winner_text = f"🏆 DFS was {time_diff:.3f}s faster ({percent_faster:.1f}% faster)!"
        else:
            winner = "A*"
            winner_color = ASTAR_COLOR
            time_diff = dfs_time - astar_time
            percent_faster = (time_diff / dfs_time) * 100 if dfs_time > 0 else 0
            winner_text = f"🏆 A* was {time_diff:.3f}s faster ({percent_faster:.1f}% faster)!"
        

        current_y = y_pos
        # Comparison title
        comp_title = self.comparison_font.render("Comparison Summary", True, COMPARISON_COLOR)
        self.screen.blit(comp_title, (WIDTH // 2 - comp_title.get_width() // 2, current_y))
        
        current_y += 40 
        
        # Winner announcement
        winner_render = self.comparison_font.render(winner_text, True, winner_color)
        self.screen.blit(winner_render, (WIDTH // 2 - winner_render.get_width() // 2, current_y))
        
        current_y += 45
        
        # Key differences
        differences = [
            f"• Time Difference: {abs(dfs_time - astar_time):.3f}s",
            f"• Steps/Nodes Ratio: {dfs_steps/astar_nodes:.2f}" if astar_nodes > 0 else "• Steps/Nodes Ratio: N/A",
            f"• {'DFS' if dfs_time < astar_time else 'A*'} solved faster!"
        ]
        
        for i, diff in enumerate(differences):
            diff_render = self.small_font.render(diff, True, GRAY)
            self.screen.blit(diff_render, (WIDTH // 2 - diff_render.get_width() // 2, current_y + i * 25))
    
    def set_results(self, dfs_stats, astar_stats):
        """Set final results"""
        self.dfs_stats = dfs_stats
        self.astar_stats = astar_stats
        self.showing_results = True