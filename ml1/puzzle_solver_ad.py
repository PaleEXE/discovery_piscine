from puzzle_solver import Board, Puzzle

puzzle = Puzzle(3)
sols = puzzle.solve(True)
Board.print_shortest_path(sols)
