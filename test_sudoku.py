import unittest

from sudoku import Solver, format_grid, is_valid, load_samples, parse

EASY = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
EASY_SOLUTION = "534678912672195348198342567859761423426853791713924856961537284287419635345286179"


def flat(grid):
    return "".join(str(v) for row in grid for v in row)


def is_complete_solution(grid):
    return is_valid(grid) and all(all(row) for row in grid)


class SudokuTest(unittest.TestCase):
    def test_parse_accepts_dots_and_whitespace(self):
        grid = parse(EASY.replace("0", ".")[:40] + "\n" + EASY[40:])
        self.assertEqual(grid[0], [5, 3, 0, 0, 7, 0, 0, 0, 0])

    def test_parse_rejects_wrong_length_and_letters(self):
        with self.assertRaises(ValueError):
            parse("123")
        with self.assertRaises(ValueError):
            parse("a" * 81)

    def test_parse_reads_its_own_output(self):
        grid = parse(EASY)
        self.assertEqual(parse(format_grid(grid)), grid)

    def test_solves_easy_puzzle(self):
        grid = parse(EASY)
        self.assertTrue(Solver().solve(grid))
        self.assertEqual(flat(grid), EASY_SOLUTION)

    def test_solutions_keep_the_givens(self):
        for name, puzzle in load_samples():
            with self.subTest(name):
                grid = parse(puzzle)
                self.assertTrue(Solver().solve(grid))
                self.assertTrue(is_complete_solution(grid))
                for given, solved in zip(puzzle, flat(grid)):
                    if given != "0":
                        self.assertEqual(given, solved)

    def test_sample_puzzles_are_unique(self):
        for name, puzzle in load_samples():
            with self.subTest(name):
                self.assertEqual(Solver().count_solutions(parse(puzzle)), 1)

    def test_detects_broken_and_unsolvable_puzzles(self):
        broken = parse("55" + "0" * 79)
        self.assertFalse(is_valid(broken))
        # Valid-looking but impossible: the last cell of row 1 can't be anything.
        impossible = parse("123456780" + "0" * 9 + "000000009" + "0" * 54)
        self.assertTrue(is_valid(impossible))
        self.assertFalse(Solver().solve(impossible))

    def test_empty_grid_has_many_solutions(self):
        self.assertEqual(Solver().count_solutions(parse("0" * 81)), 2)


if __name__ == "__main__":
    unittest.main()
