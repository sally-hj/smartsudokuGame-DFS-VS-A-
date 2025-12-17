"""
Sudoku Solver Visualizer - DFS vs A* Comparison (Sequential)
"""

import pygame
import time
import threading
from constants import *
from sudoku_board import SudokuBoard
from sudoku_solver import SudokuSolver
from sudoku_solver_astar import SudokuSolverAStar
from sudoku_visualizer import SudokuVisualizer
from sudoku_comparison import ComparisonVisualizer
from puzzles import PUZZLES


class Button:
    """Simple button class"""
    def __init__(self, x, y, width, height, text, color=BUTTON_COLOR):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = BUTTON_HOVER
        self.is_hovered = False
    
    def draw(self, screen, font):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, BORDER_COLOR, self.rect, 2, border_radius=8)
        
        text_surf = font.render(self.text, True, BUTTON_TEXT)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered
    
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


class SudokuApp:
    """Main Sudoku application with sequential comparison mode"""
    
    def __init__(self):
        """Initialize the application"""
        pygame.init()
        
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Sudoku Solver - DFS vs A* Sequential Comparison")
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = STATE_MENU
        
        # Fonts
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.menu_font = pygame.font.Font(None, MENU_FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        
        # Game variables
        self.selected_difficulty = None
        self.game_mode = None
        self.board = None
        self.visualizer = None
        self.solver = None
        self.selected_cell = None
        
        # Comparison variables
        self.comparison_visualizer = None
        self.dfs_solver = None
        self.astar_solver = None
        self.dfs_board = None
        self.astar_board = None
        self.comparison_results = None
        self.is_comparing = False
        self.comparison_difficulty = None
        self.comparison_step = 1  # 1 = DFS, 2 = A*
        
        self.create_menu_buttons()
        self.create_comparison_buttons()
    
    def create_menu_buttons(self):
        """Create menu buttons"""
        button_width = 250
        button_height = 50
        start_y = 200
        spacing = 70
        center_x = WIDTH // 2 - button_width // 2
        
        self.difficulty_buttons = {
            'demo': Button(center_x, start_y, button_width, button_height, "Demo"),
            'easy': Button(center_x, start_y + spacing, button_width, button_height, "Easy"),
            'medium': Button(center_x, start_y + spacing * 2, button_width, button_height, "Medium"),
            'hard': Button(center_x, start_y + spacing * 3, button_width, button_height, "Hard"),
            'compare': Button(center_x, start_y + spacing * 4, button_width, button_height, 
                            "Compare DFS vs A*", color=COMPARISON_COLOR)
        }
        
        # Mode selection buttons
        self.mode_buttons = {
            'manual': Button(center_x - 210, 280, 180, 50, "Play Manually"),
            'auto': Button(center_x + 30, 280, 180, 50, "Auto Solve (DFS)"),
            'astar': Button(center_x + 270, 280, 180, 50, "A* Algorithm", color=ASTAR_COLOR)
        }
    
    def create_comparison_buttons(self):
        """Create buttons for comparison difficulty selection"""
        button_width = 200
        button_height = 50
        start_y = 250
        spacing = 70
        center_x = WIDTH // 2 - button_width // 2
        
        self.comparison_difficulty_buttons = {
            'easy': Button(center_x, start_y, button_width, button_height, "Easy Comparison"),
            'medium': Button(center_x, start_y + spacing, button_width, button_height, "Medium Comparison"),
            'hard': Button(center_x, start_y + spacing * 2, button_width, button_height, "Hard Comparison")
        }
    
    def draw_menu(self):
        """Draw difficulty selection menu"""
        self.screen.fill(BG_COLOR)
        
        # Title
        title = self.title_font.render("🧩 Sudoku Solver - DFS vs A*", True, TITLE_COLOR)
        subtitle = self.small_font.render("Choose a difficulty level or compare algorithms", True, GRAY)
        
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 140))
        
        # Buttons
        for button in self.difficulty_buttons.values():
            button.draw(self.screen, self.menu_font)
        
        # Instructions
        inst = self.small_font.render("Click to select  |  ESC - Quit", True, GRAY)
        self.screen.blit(inst, (WIDTH // 2 - inst.get_width() // 2, HEIGHT - 50))
        
        pygame.display.flip()
    
    def draw_mode_select(self):
        """Draw game mode selection"""
        self.screen.fill(BG_COLOR)
        
        # Title
        title = self.title_font.render("Choose Algorithm", True, TITLE_COLOR)
        difficulty_text = f"Difficulty: {self.selected_difficulty.upper()}"
        subtitle = self.small_font.render(difficulty_text, True, GRAY)
        
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 180))
        
        # Buttons
        for button in self.mode_buttons.values():
            button.draw(self.screen, self.menu_font)
        
        # Instructions
        inst1 = self.small_font.render("Click to select algorithm", True, GRAY)
        inst2 = self.small_font.render("BACKSPACE - Go Back  |  ESC - Quit", True, GRAY)
        self.screen.blit(inst1, (WIDTH // 2 - inst1.get_width() // 2, HEIGHT - 100))
        self.screen.blit(inst2, (WIDTH // 2 - inst2.get_width() // 2, HEIGHT - 60))
        
        pygame.display.flip()
    
    def draw_comparison_select(self):
        """Draw comparison difficulty selection"""
        self.screen.fill(BG_COLOR)
        
        # Title
        title = self.title_font.render("Choose Difficulty for Comparison", True, TITLE_COLOR)
        subtitle = self.small_font.render("Compare DFS vs A* algorithms (DFS first, then A*)", True, GRAY)
        
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 140))
        
        # Buttons
        for button in self.comparison_difficulty_buttons.values():
            button.draw(self.screen, self.menu_font)
        
        # Instructions
        inst1 = self.small_font.render("Click to select difficulty for comparison", True, GRAY)
        inst2 = self.small_font.render("BACKSPACE - Go Back  |  ESC - Quit", True, GRAY)
        self.screen.blit(inst1, (WIDTH // 2 - inst1.get_width() // 2, HEIGHT - 100))
        self.screen.blit(inst2, (WIDTH // 2 - inst2.get_width() // 2, HEIGHT - 60))
        
        pygame.display.flip()
    
    def load_puzzle(self, difficulty, algorithm="dfs"):
        """Load a new puzzle for single algorithm mode"""
        puzzle = PUZZLES.get(difficulty, PUZZLES['easy'])
        self.board = SudokuBoard(puzzle)
        self.visualizer = SudokuVisualizer(self.screen, self.board)
        
        # Use slower delay for demo mode
        delay = DEMO_DELAY if difficulty == 'demo' else SOLVE_DELAY
        
        # Choose solver based on algorithm
        if algorithm == "astar":
            self.solver = SudokuSolverAStar(self.board, self.visualizer, delay)
            print(f"✓ Loaded {difficulty} puzzle for A* algorithm")
        else:
            self.solver = SudokuSolver(self.board, self.visualizer, delay)
            print(f"✓ Loaded {difficulty} puzzle for DFS algorithm")
        
        self.selected_cell = None
        self.state = STATE_PLAYING
        self.visualizer.draw(mode=self.game_mode, algorithm=algorithm.upper())
    
    def load_comparison(self, difficulty):
        """Load puzzle for comparison mode"""
        self.comparison_difficulty = difficulty
        puzzle = PUZZLES.get(difficulty, PUZZLES['medium'])
        
        # Create two independent boards
        self.dfs_board = SudokuBoard(puzzle)
        self.astar_board = SudokuBoard(puzzle)
        
        # Create comparison visualizer
        self.comparison_visualizer = ComparisonVisualizer(
            self.screen, self.dfs_board, self.astar_board, difficulty
        )
        
        print(f"✓ Loaded {difficulty} puzzle for comparison")
        print("  Sequential comparison: DFS first, then A*")
        print("  Press ENTER to start DFS...")
        
        # Start in waiting for DFS state
        self.state = STATE_COMPARISON_WAITING_DFS
        self.comparison_step = 1
    
    def solve_puzzle(self):
        """Solve the current puzzle with visualization"""
        self.state = STATE_SOLVING
        
        success = self.solver.solve(animate=True)
        
        if success:
            stats = self.solver.get_stats()
            print(f"✓ Puzzle solved!")
            print(f"  Time: {stats['solve_time']:.2f}s")
            print(f"  Steps: {stats['steps']}")
            print(f"  Backtracks: {stats['backtracks']}")
            self.state = STATE_COMPLETE
            
            # Redessiner avec les statistiques finales
            algorithm = "A*" if isinstance(self.solver, SudokuSolverAStar) else "DFS"
            self.visualizer.draw(
                steps=stats['steps'],
                backtracks=stats['backtracks'],
                solve_time=stats['solve_time'],
                mode=self.game_mode,
                algorithm=algorithm,
                is_complete=True
            )
        else:
            print("✗ Solving interrupted or stopped")
            self.state = STATE_PLAYING
    
    def start_dfs_comparison(self):
        """Start DFS for comparison"""
        print("\n🔵 Starting DFS algorithm...")
        
        # Create DFS solver with visualization
        self.dfs_solver = SudokuSolver(self.dfs_board, self.comparison_visualizer, SOLVE_DELAY)
        
        # Change state
        self.state = STATE_COMPARISON_DFS_ONLY
        
        # Run DFS in a thread
        dfs_thread = threading.Thread(target=self.run_dfs_comparison)
        dfs_thread.start()
        
        # Monitor DFS progress
        start_time = time.time()
        
        while dfs_thread.is_alive() and self.is_comparing:
            # Calculate current time
            current_time = time.time() - start_time
            
            # Update progress in visualizer
            if hasattr(self.dfs_solver, 'steps'):
                self.comparison_visualizer.update_dfs_progress(
                    current_time,
                    self.dfs_solver.steps,
                    self.dfs_solver.backtrack_count if hasattr(self.dfs_solver, 'backtrack_count') else 0
                )
            
            # Draw current state
            self.comparison_visualizer.draw_sequential(
                step=1,
                dfs_time=current_time,
                dfs_steps=self.dfs_solver.steps if hasattr(self.dfs_solver, 'steps') else 0,
                dfs_backtracks=self.dfs_solver.backtrack_count if hasattr(self.dfs_solver, 'backtrack_count') else 0
            )
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    self.is_comparing = False
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.dfs_solver.should_stop = True
                        self.is_comparing = False
                        self.state = STATE_MENU
                        return
                    elif event.key == pygame.K_BACKSPACE:
                        self.dfs_solver.should_stop = True
                        self.is_comparing = False
                        self.state = STATE_MENU
                        return
            
            time.sleep(0.01)
        
        # DFS finished
        dfs_thread.join()
        
        if hasattr(self.dfs_solver, 'solve_time') and self.dfs_solver.solve_time > 0:
            print(f"✓ DFS completed in {self.dfs_solver.solve_time:.3f}s")
            self.comparison_step = 2
            self.state = STATE_COMPARISON_WAITING_ASTAR
            print("\n🔴 DFS finished! Press ENTER to start A* algorithm...")
        else:
            print("✗ DFS stopped or failed")
            self.is_comparing = False
            self.state = STATE_MENU
    
    def start_astar_comparison(self):
        """Start A* for comparison"""
        print("\n🔴 Starting A* algorithm...")
        
        # Create A* solver with visualization
        self.astar_solver = SudokuSolverAStar(self.astar_board, self.comparison_visualizer, VISUALIZATION_DELAY)
        
        # Change state
        self.state = STATE_COMPARISON_ASTAR_ONLY
        
        # Run A* in a thread
        astar_thread = threading.Thread(target=self.run_astar_comparison)
        astar_thread.start()
        
        # Monitor A* progress
        start_time = time.time()
        
        while astar_thread.is_alive() and self.is_comparing:
            # Calculate current time
            current_time = time.time() - start_time
            
            # Update progress in visualizer
            if hasattr(self.astar_solver, 'steps'):
                self.comparison_visualizer.update_astar_progress(
                    current_time,
                    self.astar_solver.steps,
                    self.astar_solver.backtrack_count if hasattr(self.astar_solver, 'backtrack_count') else 0
                )
            
            # Draw current state
            self.comparison_visualizer.draw_sequential(
                step=2,
                dfs_time=self.dfs_solver.solve_time if hasattr(self.dfs_solver, 'solve_time') else 0,
                dfs_steps=self.dfs_solver.steps if hasattr(self.dfs_solver, 'steps') else 0,
                dfs_backtracks=self.dfs_solver.backtrack_count if hasattr(self.dfs_solver, 'backtrack_count') else 0,
                astar_time=current_time,
                astar_steps=self.astar_solver.steps if hasattr(self.astar_solver, 'steps') else 0,
                astar_backtracks=self.astar_solver.backtrack_count if hasattr(self.astar_solver, 'backtrack_count') else 0
            )
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    self.is_comparing = False
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.astar_solver.should_stop = True
                        self.is_comparing = False
                        self.state = STATE_MENU
                        return
                    elif event.key == pygame.K_BACKSPACE:
                        self.astar_solver.should_stop = True
                        self.is_comparing = False
                        self.state = STATE_MENU
                        return
            
            time.sleep(0.01)
        
        # A* finished
        astar_thread.join()
        
        if hasattr(self.astar_solver, 'solve_time') and self.astar_solver.solve_time > 0:
            print(f"✓ A* completed in {self.astar_solver.solve_time:.3f}s")
            
            # Get final statistics
            dfs_stats = self.dfs_solver.get_stats()
            astar_stats = self.astar_solver.get_stats()
            
            # Show results
            self.comparison_visualizer.set_results(dfs_stats, astar_stats)
            self.state = STATE_COMPARISON_RESULTS
            
            print("\n" + "="*60)
            print("COMPARISON COMPLETE!")
            print(f"DFS:  {dfs_stats['solve_time']:.3f}s | {dfs_stats['steps']} steps | {dfs_stats['backtracks']} backtracks")
            print(f"A*:   {astar_stats['solve_time']:.3f}s | {astar_stats.get('steps', 0)} nodes | {astar_stats.get('backtracks', 0)} backtracks")
            print("="*60)
        else:
            print("✗ A* stopped or failed")
            self.is_comparing = False
            self.state = STATE_MENU
    
    def run_dfs_comparison(self):
        """Run DFS for comparison"""
        self.dfs_solver.solve(animate=True)
    
    def run_astar_comparison(self):
        """Run A* for comparison"""
        self.astar_solver.solve(animate=True)
    
    def handle_manual_input(self, key):
        """Handle manual play input"""
        if not self.selected_cell:
            return
        
        row, col = self.selected_cell
        
        # Only allow input on non-fixed cells
        if self.board.is_fixed(row, col):
            print("Cannot modify fixed cell")
            return
        
        # Number keys
        if pygame.K_1 <= key <= pygame.K_9:
            num = key - pygame.K_0
            if self.board.is_valid_move(row, col, num):
                self.board.set_value(row, col, num)
                print(f"Placed {num} at ({row}, {col})")
            else:
                print(f"Invalid move: {num} at ({row}, {col})")
        
        # Delete/0 to clear (but not BACKSPACE as it's for menu)
        elif key in (pygame.K_DELETE, pygame.K_0):
            self.board.set_value(row, col, 0)
            print(f"Cleared ({row}, {col})")
        
        # Check if puzzle is complete
        if self.board.is_complete():
            print("🎉 Puzzle completed!")
            self.state = STATE_COMPLETE
            self.visualizer.mark_complete()
        
        # Determine algorithm for display
        algorithm = "DFS" if self.game_mode != "astar" else "A*"
        self.visualizer.draw(selected_cell=self.selected_cell, 
                            mode=self.game_mode, 
                            algorithm=algorithm)
    
    def handle_mouse_click(self, pos):
        """Handle mouse clicks"""
        if self.state == STATE_MENU:
            for difficulty, button in self.difficulty_buttons.items():
                if button.is_clicked(pos):
                    self.selected_difficulty = difficulty
                    
                    if difficulty == 'compare':
                        # Go to comparison difficulty selection
                        self.state = STATE_COMPARISON_SELECT
                    else:
                        self.state = STATE_MODE_SELECT
                    
                    print(f"\n📋 Selected: {difficulty.upper()}")
                    return
        
        elif self.state == STATE_MODE_SELECT:
            for mode, button in self.mode_buttons.items():
                if button.is_clicked(pos):
                    self.game_mode = mode
                    print(f"✓ Selected algorithm: {mode}")
                    
                    # Determine which algorithm to use
                    algorithm = "dfs"
                    if mode == "astar":
                        algorithm = "astar"
                    
                    self.load_puzzle(self.selected_difficulty, algorithm)
                    return
        
        elif self.state == STATE_COMPARISON_SELECT:
            for difficulty, button in self.comparison_difficulty_buttons.items():
                if button.is_clicked(pos):
                    self.load_comparison(difficulty)
                    return
        
        elif self.state == STATE_PLAYING and self.game_mode == 'manual':
            # Select cell on grid (for single mode)
            if MARGIN_X <= pos[0] < MARGIN_X + GRID_WIDTH and SINGLE_GRID_START_Y <= pos[1] < SINGLE_GRID_START_Y + GRID_WIDTH:
                col = (pos[0] - MARGIN_X) // CELL_SIZE
                row = (pos[1] - SINGLE_GRID_START_Y) // CELL_SIZE
                if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
                    self.selected_cell = (row, col)
                    print(f"Selected cell: ({row}, {col})")
                    
                    # Determine algorithm for display
                    algorithm = "DFS" if self.game_mode != "astar" else "A*"
                    self.visualizer.draw(selected_cell=self.selected_cell, 
                                        mode=self.game_mode, 
                                        algorithm=algorithm)
    
    def handle_events(self):
        """Handle user input"""
        mouse_pos = pygame.mouse.get_pos()
        
        # Update button hover states
        if self.state == STATE_MENU:
            for button in self.difficulty_buttons.values():
                button.check_hover(mouse_pos)
        elif self.state == STATE_MODE_SELECT:
            for button in self.mode_buttons.values():
                button.check_hover(mouse_pos)
        elif self.state == STATE_COMPARISON_SELECT:
            for button in self.comparison_difficulty_buttons.items():
                button[1].check_hover(mouse_pos)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse_click(mouse_pos)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                
                # Menu navigation
                elif self.state == STATE_MODE_SELECT and event.key == pygame.K_BACKSPACE:
                    self.state = STATE_MENU
                    print("← Back to menu")
                
                elif self.state == STATE_COMPARISON_SELECT and event.key == pygame.K_BACKSPACE:
                    self.state = STATE_MENU
                    print("← Back to menu")
                
                # BACKSPACE to return to menu from game
                elif self.state in [STATE_PLAYING, STATE_COMPLETE, STATE_COMPARISON_RESULTS] and event.key == pygame.K_BACKSPACE:
                    print("\n🔙 Returning to main menu...")
                    self.state = STATE_MENU
                    self.selected_difficulty = None
                    self.game_mode = None
                    self.board = None
                    self.visualizer = None
                    self.solver = None
                    self.comparison_visualizer = None
                    self.comparison_results = None
                    self.is_comparing = False
                
                # BACKSPACE during solving - stop and return to menu
                elif self.state == STATE_SOLVING and event.key == pygame.K_BACKSPACE:
                    if self.solver:
                        self.solver.should_stop = True
                    print("\n⏹️ Solving stopped - Returning to menu...")
                    self.state = STATE_MENU
                    self.selected_difficulty = None
                    self.game_mode = None
                    self.board = None
                    self.visualizer = None
                    self.solver = None
                    self.is_comparing = False
                
                # BACKSPACE during comparison - stop and return to menu
                elif self.state in [STATE_COMPARISON_DFS_ONLY, STATE_COMPARISON_ASTAR_ONLY] and event.key == pygame.K_BACKSPACE:
                    if self.dfs_solver:
                        self.dfs_solver.should_stop = True
                    if self.astar_solver:
                        self.astar_solver.should_stop = True
                    self.is_comparing = False
                    print("\n⏹️ Comparison stopped - Returning to menu...")
                    self.state = STATE_MENU
                    self.comparison_visualizer = None
                    self.comparison_results = None
                
                # During gameplay
                elif self.state == STATE_PLAYING:
                    if self.game_mode == 'manual':
                        # ENTER to auto-solve
                        if event.key == pygame.K_RETURN:
                            print("\n🤖 Starting auto-solve...")
                            self.solve_puzzle()
                        else:
                            self.handle_manual_input(event.key)
                    elif self.game_mode in ['auto', 'astar'] and event.key == pygame.K_RETURN:
                        print("\n🤖 Starting auto-solve...")
                        self.solve_puzzle()
                
                # Start DFS in comparison
                elif self.state == STATE_COMPARISON_WAITING_DFS and event.key == pygame.K_RETURN:
                    self.is_comparing = True
                    threading.Thread(target=self.start_dfs_comparison).start()
                
                # Start A* in comparison (after DFS)
                elif self.state == STATE_COMPARISON_WAITING_ASTAR and event.key == pygame.K_RETURN:
                    self.is_comparing = True
                    threading.Thread(target=self.start_astar_comparison).start()
                
                # After completion - SPACE for new puzzle
                elif self.state == STATE_COMPLETE and event.key == pygame.K_SPACE:
                    print("\n🔄 Returning to menu...")
                    self.state = STATE_MENU
                    self.selected_difficulty = None
                    self.game_mode = None
                
                # After comparison results - SPACE to return to menu
                elif self.state == STATE_COMPARISON_RESULTS and event.key == pygame.K_SPACE:
                    print("\n🔄 Returning to menu...")
                    self.state = STATE_MENU
                    self.comparison_results = None
                    self.comparison_visualizer = None
                    self.is_comparing = False
    
    def run(self):
        """Main application loop"""
        print("=" * 70)
        print("🧩 SUDOKU SOLVER - DFS vs A* SEQUENTIAL COMPARISON")
        print("=" * 70)
        print("\n📖 How to use:")
        print("  1. Single Algorithm Mode:")
        print("     - Choose difficulty (Demo/Easy/Medium/Hard)")
        print("     - Choose algorithm (Manual/DFS/A*)")
        print("     - Manual: Click cells, type 1-9 to fill")
        print("     - Press ENTER to auto-solve")
        print("     - See real-time visualization with steps, backtracks, and timer")
        print("")
        print("  2. Comparison Mode (Sequential):")
        print("     - Choose 'Compare DFS vs A*'")
        print("     - Choose difficulty (Easy/Medium/Hard)")
        print("     - STEP 1: Press ENTER to start DFS")
        print("     - Watch DFS solve with real-time stats")
        print("     - STEP 2: Press ENTER to start A*")
        print("     - Watch A* solve the same puzzle")
        print("     - Get detailed comparison results")
        print("")
        print("  General Controls:")
        print("     - BACKSPACE: Return to menu (stops solving)")
        print("     - SPACE: New puzzle/Return to menu")
        print("     - ESC: Quit")
        print("=" * 70 + "\n")
        
        while self.running:
            if self.state == STATE_MENU:
                self.draw_menu()
            elif self.state == STATE_MODE_SELECT:
                self.draw_mode_select()
            elif self.state == STATE_COMPARISON_SELECT:
                self.draw_comparison_select()
            elif self.state == STATE_COMPARISON_WAITING_DFS and self.comparison_visualizer:
                self.comparison_visualizer.draw_waiting(step=1, current_algorithm="DFS")
            elif self.state == STATE_COMPARISON_WAITING_ASTAR and self.comparison_visualizer:
                self.comparison_visualizer.draw_waiting(step=2, current_algorithm="A*", 
                                                       dfs_time=self.dfs_solver.solve_time if hasattr(self.dfs_solver, 'solve_time') else 0,
                                                       dfs_steps=self.dfs_solver.steps if hasattr(self.dfs_solver, 'steps') else 0)
            elif self.state == STATE_COMPARISON_RESULTS and self.comparison_visualizer:
                self.comparison_visualizer.draw_results()
            
            self.handle_events()
            self.clock.tick(60)
        
        pygame.quit()
        print("\n👋 Thanks for using Sudoku Solver Comparison!")


if __name__ == "__main__":
    app = SudokuApp()
    app.run()