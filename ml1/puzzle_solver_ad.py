import sys

from puzzle_solver import Board, Puzzle

initial_nums = None
if len(sys.argv) > 1 and sys.argv[1].strip():
    initial_nums = [int(x) for x in sys.argv[1].split()]

puzzle = Puzzle(size=3, initial_nums=initial_nums)
solutions = puzzle.solve(find_shortest=True)
Board.print_shortest_path(solutions, True)
