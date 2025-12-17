"""
DFS-based Sudoku solver with backtracking
"""

import time
import pygame
from constants import SOLVE_DELAY


class SudokuSolver:
    """Solves Sudoku using DFS with backtracking"""
    
    def __init__(self, board, visualizer=None, delay=SOLVE_DELAY):
        """Initialize solver with board and optional visualizer"""
        self.board = board
        self.visualizer = visualizer
        self.delay = delay
        self.steps = 0
        self.backtrack_count = 0
        self.should_stop = False
        self.start_time = 0
        self.solve_time = 0  # Temps de résolution en secondes
        
        # Current state for visualization
        self.current_cell = None
        self.trying_value = None
        self.backtracking = False
    
    def solve(self, animate=True):
        """Solve the puzzle using DFS with backtracking"""
        self.steps = 0
        self.backtrack_count = 0
        self.should_stop = False
        self.start_time = time.time()  # Démarrer le chronomètre
        self.solve_time = 0
        
        print("🔵 DFS Solving puzzle...")
        result = self._solve_recursive(animate)
        
        # Calculer le temps écoulé
        self.solve_time = time.time() - self.start_time
        
        if result:
            # Update visualization
            if self.visualizer and animate:
                self.visualizer.update_dfs_cell(None)
            
            print(f"✓ DFS Puzzle solved! Time: {self.solve_time:.2f}s | Steps: {self.steps} | Backtracks: {self.backtrack_count}")
        elif self.should_stop:
            print("✗ DFS Solving stopped by user")
        else:
            print("✗ No solution found")
        
        return result
    
    def _solve_recursive(self, animate=True):
        """Recursive DFS solver"""
        # Process pygame events but DON'T stop unless explicitly told
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.should_stop = True
                return False
            # Stop on ESC or BACKSPACE
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self.should_stop = True
                    return False
        
        if self.should_stop:
            return False
        
        # Find next empty cell
        empty = self.board.find_empty()
        if empty is None:
            return True  # Puzzle solved!
        
        row, col = empty
        self.steps += 1
        
        # Update current cell for visualization
        self.current_cell = (row, col)
        if self.visualizer:
            self.visualizer.update_dfs_cell((row, col))
        
        # Try numbers 1-9
        for num in range(1, 10):
            if self.should_stop:
                return False
            
            if self.board.is_valid_move(row, col, num):
                # Place number
                self.board.set_value(row, col, num)
                
                # Update trying value for visualization
                self.trying_value = num
                self.backtracking = False
                
                # Visualize
                if self.visualizer and animate:
                    self.visualizer.update_dfs_cell((row, col), num, False)
                    time.sleep(self.delay)
                    pygame.event.pump()  # Keep pygame responsive
                
                # Recurse
                if self._solve_recursive(animate):
                    return True
                
                # Backtrack
                self.board.set_value(row, col, 0)
                self.backtrack_count += 1
                
                # Update for visualization
                self.backtracking = True
                
                # Visualize backtracking
                if self.visualizer and animate:
                    self.visualizer.update_dfs_cell((row, col), None, True)
                    time.sleep(self.delay / 2)
                    pygame.event.pump()  # Keep pygame responsive
        
        return False
    
    def get_stats(self):
        """Return solving statistics"""
        return {
            'steps': self.steps,
            'backtracks': self.backtrack_count,
            'solve_time': self.solve_time
        }