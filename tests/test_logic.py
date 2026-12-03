"""Unit tests for Part 1 (logic tests) and the Part 3 idempotency demo.

Run from backend/:  python -m unittest discover -s tests -v

The exercise folders start with a digit (1_find_tailing_zero), so they cannot be
imported by name. Each main.py is loaded by its file path instead.
"""

import importlib.util
import unittest
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent


def load(relative_path):
    """Load a main.py as a fresh module, so module-level state starts clean."""
    path = BACKEND / relative_path
    spec = importlib.util.spec_from_file_location(path.parent.name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FindTailingZeroesTests(unittest.TestCase):
    def test_cases(self):
        solve = load("1_logic_test/1_find_tailing_zero/main.py").Solution()
        cases = [
            (7, 1),  # docstring example: 7! = 5040
            (25, 6),  # 25 = 5*5 adds two fives
            (100, 24),
            (0, 0),  # 0! = 1
            (-10, "number can not be negative"),  # docstring example
        ]
        for number, expected in cases:
            with self.subTest(number=number):
                self.assertEqual(solve.find_tailing_zeroes(number), expected)


class FindMaxIndexTests(unittest.TestCase):
    def test_cases(self):
        solve = load("1_logic_test/2_index_of_max/main.py").Solution()
        cases = [
            ([1, 2, 1, 3, 5, 6, 4], 5),  # docstring example
            ([], "list can not blank"),  # docstring example
            ([7], 0),
            ([-3, -1, -2], 1),
            ([4, 9, 9], 1),  # a tie keeps the first index
        ]
        for numbers, expected in cases:
            with self.subTest(numbers=numbers):
                self.assertEqual(solve.find_max_index(numbers), expected)


class NumberToThaiTests(unittest.TestCase):
    def test_cases(self):
        solve = load("1_logic_test/3_number_to_thai/main.py").Solution()
        cases = [
            (101, "หนึ่งร้อยเอ็ด"),  # docstring example
            (-1, "number can not less than 0"),  # docstring example
            (0, "ศูนย์"),
            (1, "หนึ่ง"),
            (10, "สิบ"),
            (11, "สิบเอ็ด"),
            (20, "ยี่สิบ"),
            (21, "ยี่สิบเอ็ด"),
            (1_005, "หนึ่งพันห้า"),
            (20_000, "สองหมื่น"),
            (1_000_000, "หนึ่งล้าน"),
            (1_000_001, "หนึ่งล้านหนึ่ง"),
            (1_000_101, "หนึ่งล้านหนึ่งร้อยเอ็ด"),
            (10_000_000, "สิบล้าน"),
            (10_000_001, "number can not more than 10000000"),
        ]
        for number, expected in cases:
            with self.subTest(number=number):
                self.assertEqual(solve.number_to_thai(number), expected)


class NumberToRomanTests(unittest.TestCase):
    def test_cases(self):
        solve = load("1_logic_test/4_number_to_roman/main.py").Solution()
        cases = [
            (101, "CI"),  # docstring example
            (-1, "number can not less than 0"),  # docstring example
            (1, "I"),
            (4, "IV"),
            (9, "IX"),
            (40, "XL"),
            (90, "XC"),
            (400, "CD"),
            (900, "CM"),
            (1994, "MCMXCIV"),
            (3999, "MMMCMXCIX"),
            (0, "number can not be zero"),
            (4000, "number can not more than 3999"),
        ]
        for number, expected in cases:
            with self.subTest(number=number):
                self.assertEqual(solve.number_to_roman(number), expected)


class IdempotencyKeyTests(unittest.TestCase):
    def setUp(self):
        self.demo = load("3_api_concept/1_idempotency/main.py")

    def test_a_retry_with_the_same_key_creates_one_payment(self):
        first = self.demo.create_payment("key-a", {"amount": 500})
        retry = self.demo.create_payment("key-a", {"amount": 500})
        self.assertEqual(first, (201, {"id": 1, "amount": 500}))
        self.assertEqual(retry, first)
        self.assertEqual(len(self.demo.payments), 1)

    def test_a_new_key_creates_a_new_payment(self):
        self.demo.create_payment("key-a", {"amount": 500})
        other = self.demo.create_payment("key-b", {"amount": 500})
        self.assertEqual(other, (201, {"id": 2, "amount": 500}))
        self.assertEqual(len(self.demo.payments), 2)

    def test_the_same_key_with_another_body_is_rejected(self):
        self.demo.create_payment("key-a", {"amount": 500})
        status, body = self.demo.create_payment("key-a", {"amount": 999})
        self.assertEqual(status, 409)
        self.assertIn("error", body)
        self.assertEqual(len(self.demo.payments), 1)


if __name__ == "__main__":
    unittest.main()
