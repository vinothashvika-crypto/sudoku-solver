"""Sudoku solver using backtracking with the 'fewest candidates first' heuristic."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

Grid = list[list[int]]
DIGITS = set(range(1, 10))
SAMPLES = Path(__file__).resolve().with_name("puzzles.txt")


def parse(text: str) -> Grid:
    """Read 81 cells. Digits 1-9 are givens; 0 or . are blanks. Spaces and newlines are ignored."""
    cells = [ch for ch in text if not ch.isspace() and ch != "|" and ch != "-" and ch != "+"]
    if len(cells) != 81:
        raise ValueError(f"expected 81 cells, got {len(cells)}")
    values = []
    for ch in cells:
        if ch in "0.":
            values.append(0)
        elif ch.isdigit():
            values.append(int(ch))
        else:
            raise ValueError(f"unexpected character {ch!r}")
    return [values[r * 9:(r + 1) * 9] for r in range(9)]


def candidates(grid: Grid, row: int, col: int) -> set[int]:
    used = set(grid[row]) | {grid[r][col] for r in range(9)}
    br, bc = 3 * (row // 3), 3 * (col // 3)
    used |= {grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)}
    return DIGITS - used


def is_valid(grid: Grid) -> bool:
    """True if no row, column or box repeats a digit (blanks are allowed)."""
    groups = [grid[r] for r in range(9)]
    groups += [[grid[r][c] for r in range(9)] for c in range(9)]
    groups += [[grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)]
               for br in (0, 3, 6) for bc in (0, 3, 6)]
    for group in groups:
        filled = [v for v in group if v]
        if len(filled) != len(set(filled)) or any(not 1 <= v <= 9 for v in filled):
            return False
    return True


class Solver:
    def __init__(self) -> None:
        self.guesses = 0

    def _most_constrained(self, grid: Grid) -> tuple[int, int, set[int]] | None:
        best = None
        for r in range(9):
            for c in range(9):
                if grid[r][c] == 0:
                    options = candidates(grid, r, c)
                    if best is None or len(options) < len(best[2]):
                        best = (r, c, options)
                        if len(options) <= 1:
                            return best
        return best

    def solve(self, grid: Grid) -> bool:
        """Fill the grid in place. Returns False if there is no solution."""
        cell = self._most_constrained(grid)
        if cell is None:
            return True
        row, col, options = cell
        for value in sorted(options):
            self.guesses += 1
            grid[row][col] = value
            if self.solve(grid):
                return True
        grid[row][col] = 0
        return False

    def count_solutions(self, grid: Grid, limit: int = 2) -> int:
        """Count solutions, stopping early at `limit` (used to check a puzzle is unique)."""
        cell = self._most_constrained(grid)
        if cell is None:
            return 1
        row, col, options = cell
        total = 0
        for value in options:
            grid[row][col] = value
            total += self.count_solutions(grid, limit - total)
            if total >= limit:
                break
        grid[row][col] = 0
        return total


def format_grid(grid: Grid) -> str:
    lines = []
    for r, row in enumerate(grid):
        if r in (3, 6):
            lines.append("------+-------+------")
        parts = []
        for c, v in enumerate(row):
            if c in (3, 6):
                parts.append("|")
            parts.append(str(v) if v else ".")
        lines.append(" ".join(parts))
    return "\n".join(lines)


def load_samples() -> list[tuple[str, str]]:
    samples = []
    for line in SAMPLES.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            name, puzzle = line.split(":", 1)
            samples.append((name.strip(), puzzle.strip()))
    return samples


def solve_and_print(text: str) -> bool:
    try:
        grid = parse(text)
    except ValueError as err:
        print(f"Invalid puzzle: {err}")
        return False
    print("Puzzle:\n" + format_grid(grid) + "\n")
    if not is_valid(grid):
        print("This puzzle breaks the rules: a row, column or box repeats a digit.")
        return False
    unique = Solver().count_solutions([row[:] for row in grid]) == 1
    solver = Solver()
    start = time.perf_counter()
    if not solver.solve(grid):
        print("No solution exists.")
        return False
    elapsed = (time.perf_counter() - start) * 1000
    print("Solution:\n" + format_grid(grid) + "\n")
    print(f"Solved in {elapsed:.1f} ms with {solver.guesses} guesses. "
          f"{'The solution is unique.' if unique else 'Warning: this puzzle has more than one solution.'}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Solve a Sudoku puzzle.")
    parser.add_argument("puzzle", nargs="?", help="81 characters, using 0 or . for blanks")
    parser.add_argument("--file", type=Path, help="read the puzzle from a text file")
    args = parser.parse_args()

    if args.file:
        ok = solve_and_print(args.file.read_text())
    elif args.puzzle:
        ok = solve_and_print(args.puzzle)
    else:
        samples = load_samples()
        print("Sample puzzles:")
        for i, (name, _) in enumerate(samples, 1):
            print(f"  {i}. {name}")
        choice = input("Pick one (number): ").strip()
        if not (choice.isdigit() and 1 <= int(choice) <= len(samples)):
            print("Please run again and pick a number from the list.")
            sys.exit(1)
        ok = solve_and_print(samples[int(choice) - 1][1])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
