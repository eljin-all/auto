import unittest
from part1 import (
    Z,
    S,
    P,
    add,
    sub,
    pred,
    sg,
    nsg,
    lt_nat,
    evaluate_fraction,
    INT32_MIN,
    INT32_MAX,
)


class TestPrimitiveRecursiveFunctions(unittest.TestCase):
    """Тесты базовых примитивно-рекурсивных функций."""

    def test_basic_blocks(self) -> None:
        self.assertEqual(Z(42), 0)
        self.assertEqual(S(0), 1)
        self.assertEqual(S(9), 10)
        self.assertEqual(P(2, 3)(10, 20, 30), 20)

    def test_arithmetic_prf(self) -> None:
        self.assertEqual(pred(0), 0)
        self.assertEqual(pred(5), 4)
        self.assertEqual(add(7, 8), 15)
        self.assertEqual(sub(10, 3), 7)
        self.assertEqual(sub(3, 10), 0)
        self.assertEqual(sg(0), 0)
        self.assertEqual(sg(12), 1)
        self.assertEqual(nsg(0), 1)
        self.assertEqual(nsg(12), 0)
        self.assertEqual(lt_nat(3, 5), 1)
        self.assertEqual(lt_nat(5, 5), 0)
        self.assertEqual(lt_nat(7, 5), 0)


class TestFractionClassifier(unittest.TestCase):
    """Тесты целевой функции f(x, y) на всех классах целых чисел."""

    def test_division_by_zero(self) -> None:
        """Если y == 0, результат должен быть -1 при любом x."""
        self.assertEqual(evaluate_fraction(0, 0), -1)
        self.assertEqual(evaluate_fraction(5, 0), -1)
        self.assertEqual(evaluate_fraction(-7, 0), -1)

    def test_proper_fractions_positive(self) -> None:
        """Правильные дроби с положительными числами: |x| < |y| -> 1."""
        self.assertEqual(evaluate_fraction(0, 5), 1)
        self.assertEqual(evaluate_fraction(1, 2), 1)
        self.assertEqual(evaluate_fraction(3, 4), 1)
        self.assertEqual(evaluate_fraction(99, 100), 1)

    def test_proper_fractions_negative(self) -> None:
        """Правильные дроби с отрицательными числами: |x| < |y| -> 1."""
        self.assertEqual(evaluate_fraction(-1, 2), 1)
        self.assertEqual(evaluate_fraction(1, -2), 1)
        self.assertEqual(evaluate_fraction(-3, -4), 1)
        self.assertEqual(evaluate_fraction(0, -10), 1)

    def test_improper_fractions_equal_abs(self) -> None:
        """Граничный случай |x| == |y| (дробь равна 1 или -1) -> неправильная -> 0."""
        self.assertEqual(evaluate_fraction(5, 5), 0)
        self.assertEqual(evaluate_fraction(-5, 5), 0)
        self.assertEqual(evaluate_fraction(5, -5), 0)
        self.assertEqual(evaluate_fraction(-5, -5), 0)

    def test_improper_fractions_greater_abs(self) -> None:
        """Неправильные дроби с |x| > |y| -> 0."""
        self.assertEqual(evaluate_fraction(7, 3), 0)
        self.assertEqual(evaluate_fraction(-7, 3), 0)
        self.assertEqual(evaluate_fraction(7, -3), 0)
        self.assertEqual(evaluate_fraction(-7, -3), 0)

    def test_int32_overflow_guard(self) -> None:
        """Проверка контроля границ 32-битного представления."""
        with self.assertRaises(OverflowError):
            evaluate_fraction(INT32_MAX + 1, 2)
        with self.assertRaises(OverflowError):
            evaluate_fraction(2, INT32_MIN - 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
