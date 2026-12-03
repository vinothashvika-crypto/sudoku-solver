# Sudoku Solver

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Algorithm](https://img.shields.io/badge/algorithm-backtracking-orange?style=flat)
![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen?style=flat)

A command-line Sudoku solver. It solves even "the world's hardest Sudoku" in about 0.15 seconds using backtracking search with a smart cell-picking rule.

## Features

- Solves any valid 9 × 9 puzzle, or reports that it has no solution
- Rejects puzzles that already break the rules
- Checks whether the solution is **unique** (a well-made Sudoku has exactly one)
- Reports the solve time and the number of guesses
- Accepts puzzles as an argument, from a file, or from the built-in samples

## How to run

```bash
python3 sudoku.py                    # pick from the sample puzzles
python3 sudoku.py 530070000600195000098000060800060003400803001700020006060000280000419005000080079
python3 sudoku.py --file my_puzzle.txt
```

Puzzles are 81 characters read row by row, with `0` or `.` for blanks. Spaces, newlines and `|`, `-`, `+` are ignored, so you can paste a grid.

```
Solution:
5 3 4 | 6 7 8 | 9 1 2
6 7 2 | 1 9 5 | 3 4 8
1 9 8 | 3 4 2 | 5 6 7
------+-------+------
8 5 9 | 7 6 1 | 4 2 3
...
Solved in 0.4 ms with 51 guesses. The solution is unique.
```

## How it works

1. **Backtracking:** fill an empty cell with a digit that fits. Continue until the board is full. If a cell has no valid digit left, undo the last choice and try the next one.
2. **Fewest candidates first:** the solver always fills the cell with the *fewest* possible digits next. A cell with only one option needs no guessing, and choosing tightly constrained cells finds dead ends early. This makes the search thousands of times faster than going cell by cell.
3. **Uniqueness check:** `count_solutions()` runs the same search but keeps going after the first solution, stopping as soon as it finds a second.

## Running the tests

```bash
python3 -m unittest -v
```
