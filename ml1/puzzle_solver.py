import random
from collections import deque
from copy import deepcopy
from enum import Enum
from typing import Optional


class Direction(Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    RIGHT = (0, 1)
    LEFT = (0, -1)


class Board:
    boards = []

    def __init__(
        self,
        grid: list[list[int]],
        zero_pos: tuple[int, int],
        parent_id: int,
        step: int,
    ) -> None:
        self.id = len(Board.boards)
        self.grid = grid
        self.zero_pos = zero_pos
        self.parent_id = parent_id
        self.step = step

        Board.boards.append(self)

    def to_string(self) -> str:
        return "".join(str(num) for row in self.grid for num in row)

    def copy(self) -> "Board":
        return Board(deepcopy(self.grid), self.zero_pos, self.id, self.step + 1)

    def move(self, direc: Direction) -> Optional["Board"]:
        row, col = self.zero_pos
        new_row = row + direc.value[0]
        new_col = col + direc.value[1]
        size = len(self.grid)

        if 0 <= new_row < size and 0 <= new_col < size:
            new_board = self.copy()

            new_board.grid[row][col] = new_board.grid[new_row][new_col]
            new_board.grid[new_row][new_col] = 0
            new_board.zero_pos = (new_row, new_col)

            return new_board

        return None

    def print_board(self) -> None:
        for row in self.grid:
            print(*row)

    @staticmethod
    def print_shortest_path(boards: list["Board"]) -> None:
        if not boards:
            print("\nPuzzle is unsolvable!")
            return

        shortest = min(boards, key=lambda b: b.step)

        print(f"Shortest path found: {shortest.step} moves\n")

        curr = shortest
        path = []

        while curr.id != 0:
            path.append(curr)
            curr = Board.boards[curr.parent_id]

        for board in reversed(path):
            print(f"Step {board.step}:")
            board.print_board()
            print()


class Puzzle:
    def __init__(self, size: int = 3) -> None:
        self.size = size
        self._seen: dict[str, Board] = {}

        nums = list(range(size**2))
        self.solution = "".join(str(num) for num in nums[1:]) + "0"

        random.shuffle(nums)

        zero_index = nums.index(0)
        zero_pos = (zero_index // size, zero_index % size)

        grid = [nums[i : i + size] for i in range(0, size**2, size)]

        self.initial_board = Board(grid, zero_pos, 0, 0)

        print("Initial state of the puzzle:\n")
        self.print_board()
        print()

    def is_seen(self, board: Board) -> bool:
        bhash = board.to_string()

        if bhash in self._seen and self._seen[bhash].step <= board.step:
            return True

        self._seen[bhash] = board
        return False

    def is_solved(self, board: Board) -> bool:
        return self.solution == board.to_string()

    def solve(self, find_shortest: bool = False) -> list[Board]:
        print("Solving the puzzle...")

        self._seen.clear()

        if self.is_solved(self.initial_board):
            return [self.initial_board]

        boards: deque[Board] = deque([self.initial_board])
        self._seen[self.initial_board.to_string()] = self.initial_board

        solutions = []

        while boards:
            current = boards.popleft()

            for direc in Direction:
                next_board = current.move(direc)

                if next_board is None:
                    continue

                if self.is_solved(next_board):
                    print(f"Solving in {next_board.step} moves")
                    solutions.append(next_board)

                    if not find_shortest:
                        return solutions

                    continue

                if self.is_seen(next_board):
                    continue

                boards.append(next_board)

        return solutions

    def print_board(self) -> None:
        self.initial_board.print_board()


if __name__ == "__main__":
    Board.boards.clear()

    puzzle = Puzzle(3)
    solutions = puzzle.solve(find_shortest=False)
    Board.print_shortest_path(solutions)
