import unittest
from part2 import (
    Sign,
    Interval,
    sign_from_int,
    sign_join,
    sign_add,
    sign_sub,
    sign_mul,
    abstract_interpret_procedure,
    concrete_procedure,
    PROCEDURE_SOURCE,
)


class TestAbstractDomains(unittest.TestCase):
    """Тесты решетки знаков и абстрактной арифметики."""

    def test_procedure_line_count(self) -> None:
        """Проверка требования методички: >= 10 строк кода без комментариев."""
        code_lines = [
            line.strip()
            for line in PROCEDURE_SOURCE.splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertGreaterEqual(len(code_lines), 10)

    def test_sign_lattice_operations(self) -> None:
        self.assertEqual(sign_join(Sign.POS, Sign.POS), Sign.POS)
        self.assertEqual(sign_join(Sign.POS, Sign.NEG), Sign.TOP)
        self.assertEqual(sign_join(Sign.BOT, Sign.ZERO), Sign.ZERO)

        self.assertEqual(sign_add(Sign.POS, Sign.POS), Sign.POS)
        self.assertEqual(sign_add(Sign.NEG, Sign.NEG), Sign.NEG)
        self.assertEqual(sign_add(Sign.POS, Sign.NEG), Sign.TOP)

        self.assertEqual(sign_sub(Sign.NEG, Sign.POS), Sign.NEG)
        self.assertEqual(sign_mul(Sign.NEG, Sign.NEG), Sign.POS)
        self.assertEqual(sign_mul(Sign.POS, Sign.ZERO), Sign.ZERO)


class TestAbstractInterpretationSoundness(unittest.TestCase):
    """Проверка корректности (теорема о безопасности / soundness) на разных входах."""

    def verify_soundness_for_inputs(self, a: int, b: int) -> None:
        abs_state = abstract_interpret_procedure(a, b)
        conc_state = concrete_procedure(a, b)

        for var_name, (abs_sign, abs_iv) in abs_state.items():
            conc_val = conc_state[var_name]
            if conc_val is None:
                continue
            conc_sign = sign_from_int(conc_val)
            self.assertIn(
                abs_sign,
                {conc_sign, Sign.TOP},
                f"Нарушение корректности знака для {var_name}: {conc_sign} не покрыт {abs_sign}",
            )
            self.assertFalse(abs_iv.is_bot)
            self.assertLessEqual(abs_iv.low, conc_val)
            self.assertGreaterEqual(abs_iv.high, conc_val)

    def test_branch_then_positive_diff(self) -> None:
        """Случай a > b (выполняется ветка if и цикл while)."""
        self.verify_soundness_for_inputs(5, 2)
        res = abstract_interpret_procedure(5, 2)
        self.assertEqual(res["diff"][0], Sign.POS)
        self.assertEqual(res["pos_acc"][0], Sign.POS)
        self.assertEqual(res["result"][0], Sign.POS)
        self.assertEqual(res["penalty"][0], Sign.BOT)

    def test_branch_else_zero_diff(self) -> None:
        """Случай a == b (выполняется ветка else, diff == 0)."""
        self.verify_soundness_for_inputs(4, 4)
        res = abstract_interpret_procedure(4, 4)
        self.assertEqual(res["diff"][0], Sign.ZERO)
        self.assertEqual(res["penalty"][0], Sign.NEG)
        self.assertEqual(res["neg_acc"][0], Sign.NEG)
        self.assertEqual(res["result"][0], Sign.NEG)
        self.assertEqual(res["step"][0], Sign.BOT)

    def test_branch_else_negative_diff(self) -> None:
        """Случай a < b (выполняется ветка else, diff < 0)."""
        self.verify_soundness_for_inputs(-3, 4)
        res = abstract_interpret_procedure(-3, 4)
        self.assertEqual(res["diff"][0], Sign.NEG)
        self.assertEqual(res["result"][0], Sign.NEG)
        self.assertEqual(res["result"][1], Interval(-11, -11))

    def test_negative_inputs_with_positive_diff(self) -> None:
        """Оба входных аргумента отрицательны, но a > b (-2 > -6)."""
        self.verify_soundness_for_inputs(-2, -6)
        res = abstract_interpret_procedure(-2, -6)
        self.assertEqual(res["a"][0], Sign.NEG)
        self.assertEqual(res["b"][0], Sign.NEG)
        self.assertEqual(res["diff"][0], Sign.POS)
        self.assertEqual(res["result"][0], Sign.POS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
