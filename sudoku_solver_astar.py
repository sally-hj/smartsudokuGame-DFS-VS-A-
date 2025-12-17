"""
A* algorithm for Sudoku solving with visualization
"""

import time
import pygame
import heapq
from constants import VISUALIZATION_DELAY


class SudokuSolverAStar:
    """Solves Sudoku using A* search algorithm with visualization"""
    
    def __init__(self, board, visualizer=None, delay=VISUALIZATION_DELAY):
        """Initialize A* solver"""
        self.board = board
        self.visualizer = visualizer
        self.delay = delay
        
        # Statistics
        self.steps = 0
        self.backtrack_count = 0
        self.nodes_expanded = 0
        self.should_stop = False
        self.start_time = 0
        self.solve_time = 0
        
        # For A* algorithm
        self.priority_queue = []
        self.visited = set()
        
        # Current state for visualization
        self.current_cell = None
        self.trying_value = None
        self.backtracking = False
    
    def heuristic(self, board_state):
        """Heuristic function for A* - number of empty cells remaining"""
        empty = 0
        for row in range(9):
            for col in range(9):
                if board_state[row][col] == 0:
                    empty += 1
        return empty
    
    def get_possible_values(self, row, col, board_state):
        """Get all possible values for a cell"""
        possible = []
        
        for num in range(1, 10):
            valid = True
            
            # Check row
            for c in range(9):
                if board_state[row][c] == num:
                    valid = False
                    break
            
            if not valid:
                continue
            
            # Check column
            for r in range(9):
                if board_state[r][col] == num:
                    valid = False
                    break
            
            if not valid:
                continue
            
            # Check 3x3 box
            box_row, box_col = 3 * (row // 3), 3 * (col // 3)
            for r in range(box_row, box_row + 3):
                for c in range(box_col, box_col + 3):
                    if board_state[r][c] == num:
                        valid = False
                        break
                if not valid:
                    break
            
            if valid:
                possible.append(num)
        
        return possible
    
    def get_most_constrained_cell(self, board_state):
        """Find the cell with the fewest possible values (MRV heuristic)"""
        best_cell = None
        min_options = 10  # More than maximum (9)
        
        for row in range(9):
            for col in range(9):
                if board_state[row][col] == 0:
                    options = self.get_possible_values(row, col, board_state)
                    num_options = len(options)
                    
                    if num_options < min_options:
                        min_options = num_options
                        best_cell = (row, col, options)
                    
                    # If we find a cell with only 1 option, return immediately
                    if num_options == 1:
                        return best_cell
        
        return best_cell
    
    def board_to_tuple(self, board_state):
        """Convert board to tuple for hashing"""
        return tuple(tuple(row) for row in board_state)
    
    def solve(self, animate=True):
        """Solve using A* algorithm with visualization"""
        self.steps = 0
        self.backtrack_count = 0
        self.nodes_expanded = 0
        self.should_stop = False
        self.start_time = time.time()
        self.priority_queue = []
        self.visited = set()
        
        # Initialize priority queue with initial state
        initial_state = [row[:] for row in self.board.board]
        initial_tuple = self.board_to_tuple(initial_state)
        
        # f_score = g_score + h_score
        g_score = 0  # Cost so far
        h_score = self.heuristic(initial_state)  # Heuristic estimate
        f_score = g_score + h_score
        
        # Priority queue: (f_score, g_score, state, path)
        heapq.heappush(self.priority_queue, (f_score, g_score, initial_state, []))
        self.visited.add(initial_tuple)
        
        print(f"🔴 A* Solving puzzle...")
        
        while self.priority_queue and not self.should_stop:
            # Check for user interruption
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.should_stop = True
                    break
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                        self.should_stop = True
                        break
            
            if self.should_stop:
                break
            
            # Get node with lowest f_score
            f_score, g_score, current_state, path = heapq.heappop(self.priority_queue)
            self.nodes_expanded += 1
            self.steps += 1
            
            # Update board for visualization
            for row in range(9):
                for col in range(9):
                    self.board.set_value(row, col, current_state[row][col])
            
            # Check if solved
            solved = True
            for row in range(9):
                for col in range(9):
                    if current_state[row][col] == 0:
                        solved = False
                        break
                if not solved:
                    break
            
            if solved:
                # Solution found!
                self.solve_time = time.time() - self.start_time
                
                print(f"✓ A* Puzzle solved! Time: {self.solve_time:.3f}s | "
                      f"Nodes expanded: {self.nodes_expanded}")
                return True
            
            # Get most constrained cell for visualization
            best_cell = self.get_most_constrained_cell(current_state)
            
            if best_cell is None:
                # No valid moves from this state
                self.backtrack_count += 1
                continue
            
            row, col, possible_values = best_cell
            
            # Update current cell for visualization
            self.current_cell = (row, col)
            if self.visualizer:
                self.visualizer.update_astar_cell((row, col))
            
            # Try each possible value
            for value in possible_values:
                if self.should_stop:
                    break
                
                # Update trying value for visualization
                self.trying_value = value
                
                # Create new state
                new_state = [r[:] for r in current_state]
                new_state[row][col] = value
                
                # Check if visited
                new_tuple = self.board_to_tuple(new_state)
                if new_tuple in self.visited:
                    continue
                
                # Calculate scores
                new_g_score = g_score + 1
                new_h_score = self.heuristic(new_state)
                new_f_score = new_g_score + new_h_score
                
                # Add to priority queue
                new_path = path + [(row, col, value)]
                heapq.heappush(self.priority_queue, (new_f_score, new_g_score, new_state, new_path))
                self.visited.add(new_tuple)
                
                # Update board for visualization
                self.board.set_value(row, col, value)
                
                # Visualize
                if self.visualizer and animate:
                    self.visualizer.update_astar_cell((row, col), value, False)
                    time.sleep(self.delay)
                    pygame.event.pump()
            
            # Backtrack visualization
            if self.visualizer and animate and not self.should_stop:
                self.backtrack_count += 1
                self.visualizer.update_astar_cell((row, col), None, True)
                time.sleep(self.delay / 2)
                pygame.event.pump()
        
        self.solve_time = time.time() - self.start_time
        print(f"✗ A* failed to solve puzzle. Time: {self.solve_time:.3f}s")
        return False
    
    def get_stats(self):
        """Return A* solving statistics"""
        return {
            'steps': self.steps,
            'backtracks': self.backtrack_count,
            'nodes_expanded': self.nodes_expanded,
            'solve_time': self.solve_time,
            'algorithm': 'A*'
        }