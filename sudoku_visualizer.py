"""
Visualization for Sudoku solving process
"""

import pygame
from constants import *


class SudokuVisualizer:
    """Handles visual rendering of Sudoku solving"""
    
    def __init__(self, screen, board):
        """Initialize visualizer"""
        self.screen = screen
        self.board = board
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.is_complete = False
        
    def draw(self, current_cell=None, trying_value=None, backtracking=False, 
             steps=0, backtracks=0, selected_cell=None, mode=None, solve_time=0, algorithm="DFS"):
        """Draw the current board state"""
        self.screen.fill(BG_COLOR)
        
        # Draw title based on mode and algorithm
        if mode == 'manual':
            title_text = f"Sudoku - Manual Play ({algorithm})"
        elif mode == 'auto':
            title_text = f"Sudoku - {algorithm} Solver"
        else:
            title_text = f"Sudoku {algorithm} Solver"
        
        title = self.title_font.render(title_text, True, TITLE_COLOR)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 15))
        
        # Draw grid and numbers
        self._draw_grid(selected_cell, algorithm)
        self._draw_numbers(current_cell, trying_value, backtracking, selected_cell, mode, algorithm)
        
        # Draw statistics
        if mode == 'auto' or current_cell or self.is_complete:
            self._draw_stats(steps, backtracks, solve_time, algorithm)
        
        # Draw instructions
        self._draw_instructions(mode, algorithm)
        
        pygame.display.flip()
    
    def _draw_grid(self, selected_cell=None, algorithm="DFS"):
        """Draw the Sudoku grid with algorithm-specific colors"""
        grid_color = DFS_COLOR if algorithm == "DFS" else ASTAR_COLOR
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = MARGIN_X + col * CELL_SIZE
                y = SINGLE_GRID_START_Y + row * CELL_SIZE
                
                # Highlight selected cell
                if selected_cell and (row, col) == selected_cell:
                    highlight_color = (200, 220, 255) if algorithm == "DFS" else (255, 220, 220)
                    pygame.draw.rect(self.screen, highlight_color, 
                                   (x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2))
                # Alternating 3x3 box colors
                elif (row // 3 + col // 3) % 2 == 0:
                    pygame.draw.rect(self.screen, (250, 252, 255), 
                                   (x, y, CELL_SIZE, CELL_SIZE))
                else:
                    pygame.draw.rect(self.screen, WHITE, 
                                   (x, y, CELL_SIZE, CELL_SIZE))
        
        # Draw grid lines
        for i in range(GRID_SIZE + 1):
            thickness = 3 if i % 3 == 0 else 1
            
            # Horizontal lines
            pygame.draw.line(self.screen, grid_color,
                           (MARGIN_X, SINGLE_GRID_START_Y + i * CELL_SIZE),
                           (MARGIN_X + GRID_WIDTH, SINGLE_GRID_START_Y + i * CELL_SIZE), thickness)
            
            # Vertical lines
            pygame.draw.line(self.screen, grid_color,
                           (MARGIN_X + i * CELL_SIZE, SINGLE_GRID_START_Y),
                           (MARGIN_X + i * CELL_SIZE, SINGLE_GRID_START_Y + GRID_WIDTH), thickness)
    
    def _draw_numbers(self, current_cell=None, trying_value=None, backtracking=False,
                     selected_cell=None, mode=None, algorithm="DFS"):
        """Draw the numbers on the board"""
        text_color = DFS_COLOR if algorithm == "DFS" else ASTAR_COLOR
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                value = self.board.get_value(row, col)
                
                x = MARGIN_X + col * CELL_SIZE + CELL_SIZE // 2
                y = SINGLE_GRID_START_Y + row * CELL_SIZE + CELL_SIZE // 2
                
                # Highlight current solving cell
                if current_cell and (row, col) == current_cell:
                    rect = pygame.Rect(MARGIN_X + col * CELL_SIZE + 2, 
                                      SINGLE_GRID_START_Y + row * CELL_SIZE + 2,
                                      CELL_SIZE - 4, CELL_SIZE - 4)
                    color = ERROR_COLOR if backtracking else SOLVING_COLOR
                    if self.is_complete:
                        color = SOLVED_COLOR
                    pygame.draw.rect(self.screen, color, rect, border_radius=4)
                
                # Draw number
                if value != 0:
                    # Choose color based on cell type
                    if self.board.is_fixed(row, col):
                        color = FIXED_COLOR
                        font = self.font
                    elif current_cell and (row, col) == current_cell and trying_value:
                        color = BLACK
                        font = self.font
                    elif mode == 'manual':
                        color = BUTTON_COLOR
                        font = self.font
                    else:
                        color = text_color
                        font = self.font
                    
                    text = font.render(str(value), True, color)
                    text_rect = text.get_rect(center=(x, y))
                    self.screen.blit(text, text_rect)
    
    def _draw_stats(self, steps, backtracks, solve_time=0, algorithm="DFS"):
        """Draw solving statistics"""
        y_pos = SINGLE_GRID_START_Y + GRID_WIDTH + 20
        
        # Format time
        if solve_time < 1:
            time_text = f"Time: {solve_time*1000:.0f} ms"
        elif solve_time < 60:
            time_text = f"Time: {solve_time:.2f} s"
        else:
            minutes = int(solve_time // 60)
            seconds = solve_time % 60
            time_text = f"Time: {minutes}:{seconds:05.2f}"
        
        # Create statistics texts
        if algorithm == "A*":
            stats_text1 = f"Algorithm: {algorithm}"
            stats_text2 = f"Nodes Expanded: {steps}"
            stats_text3 = f"Time: {solve_time:.3f}s"
        else:
            stats_text1 = f"Algorithm: {algorithm}"
            stats_text2 = f"Steps: {steps}  |  Backtracks: {backtracks}"
            stats_text3 = time_text
        
        text1 = self.small_font.render(stats_text1, True, TITLE_COLOR)
        text2 = self.small_font.render(stats_text2, True, TIMER_COLOR)
        text3 = self.small_font.render(stats_text3, True, TIMER_COLOR)
        
        # Find max width
        max_width = max(text1.get_width(), text2.get_width(), text3.get_width())
        
        # Background box
        padding = 10
        box_rect = pygame.Rect(WIDTH // 2 - max_width // 2 - padding, 
                               y_pos - 5, 
                               max_width + padding * 2, 
                               text1.get_height() + text2.get_height() + text3.get_height() + 20)
        
        pygame.draw.rect(self.screen, WHITE, box_rect, border_radius=8)
        pygame.draw.rect(self.screen, GRID_COLOR, box_rect, 2, border_radius=8)
        
        # Display statistics
        self.screen.blit(text1, (WIDTH // 2 - text1.get_width() // 2, y_pos))
        self.screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, y_pos + text1.get_height() + 5))
        self.screen.blit(text3, (WIDTH // 2 - text3.get_width() // 2, y_pos + text1.get_height() + text2.get_height() + 10))
    
    def _draw_instructions(self, mode=None, algorithm="DFS"):
        """Draw instructions"""
        y_pos = HEIGHT - 45
        
        if self.is_complete:
            text = f"🎉 {algorithm} Puzzle Solved!  |  SPACE - New Puzzle  |  ESC - Quit"
            color = ACCENT_COLOR
        elif mode == 'manual':
            text = "Click to select | 1-9 to fill | ENTER - Auto-solve | ESC - Quit"
            color = GRAY
        elif mode == 'auto':
            text = f"ENTER - Start {algorithm} Solving | ESC - Quit"
            color = GRAY
        else:
            text = "ESC - Quit"
            color = GRAY
        
        instruction = self.small_font.render(text, True, color)
        
        # Background for completion
        if self.is_complete:
            padding = 8
            box_rect = pygame.Rect(WIDTH // 2 - instruction.get_width() // 2 - padding, 
                                   y_pos - 3, 
                                   instruction.get_width() + padding * 2, 
                                   instruction.get_height() + 6)
            
            pygame.draw.rect(self.screen, (255, 240, 240), box_rect, border_radius=6)
            pygame.draw.rect(self.screen, ACCENT_COLOR, box_rect, 2, border_radius=6)
        
        self.screen.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, y_pos))
    
    def mark_complete(self):
        """Mark the puzzle as complete"""
        self.is_complete = True

    