from dataclasses import dataclass
from typing import Dict, Optional, Tuple
import math


class Sign:
    BOT = "⊥"
    NEG = "-" 
    ZERO = "0"
    POS = "+" 
    TOP = "⊤"


def sign_from_int(n: int) -> str:
    """Функция абстракции alpha(n) для конкретного целого числа."""
    if n < 0:
        return Sign.NEG
    if n == 0:
        return Sign.ZERO
    return Sign.POS


def sign_join(a: str, b: str) -> str:
    """Операция объединения (⊔) в решетке знаков."""
    if a == Sign.BOT:
        return b
    if b == Sign.BOT:
        return a
    if a == b:
        return a
    return Sign.TOP


def sign_negate(a: str) -> str:
    """Унарный минус в домене знаков."""
    if a == Sign.BOT:
        return Sign.BOT
    if a == Sign.POS:
        return Sign.NEG
    if a == Sign.NEG:
        return Sign.POS
    if a == Sign.ZERO:
        return Sign.ZERO
    return Sign.TOP


def sign_add(a: str, b: str) -> str:
    """Абстрактное сложение (+#) в домене знаков."""
    if a == Sign.BOT or b == Sign.BOT:
        return Sign.BOT
    if a == Sign.ZERO:
        return b
    if b == Sign.ZERO:
        return a
    if a == b and a in (Sign.POS, Sign.NEG):
        return a
    return Sign.TOP


def sign_sub(a: str, b: str) -> str:
    """Абстрактное вычитание (-#) в домене знаков."""
    return sign_add(a, sign_negate(b))


def sign_mul(a: str, b: str) -> str:
    """Абстрактное умножение (*#) в домене знаков."""
    if a == Sign.BOT or b == Sign.BOT:
        return Sign.BOT
    if a == Sign.ZERO or b == Sign.ZERO:
        return Sign.ZERO
    if a == Sign.TOP or b == Sign.TOP:
        return Sign.TOP
    return Sign.POS if a == b else Sign.NEG


@dataclass(frozen=True)
class Interval:
    """Интервал [low, high] или пустой интервал (is_bot=True)."""
    low: float
    high: float
    is_bot: bool = False

    @staticmethod
    def bot() -> "Interval":
        return Interval(1, 0, is_bot=True)

    @staticmethod
    def top() -> "Interval":
        return Interval(-math.inf, math.inf, is_bot=False)

    @staticmethod
    def const(c: int) -> "Interval":
        return Interval(c, c, is_bot=False)

    def __str__(self) -> str:
        if self.is_bot:
            return "⊥"
        lo = "-∞" if self.low == -math.inf else str(int(self.low))
        hi = "+∞" if self.high == math.inf else str(int(self.high))
        return f"[{lo}, {hi}]"


def iv_join(a: Interval, b: Interval) -> Interval:
    """Объединение (⊔) в решетке интервалов."""
    if a.is_bot:
        return b
    if b.is_bot:
        return a
    return Interval(min(a.low, b.low), max(a.high, b.high))


def iv_widen(old: Interval, new: Interval) -> Interval:
    """Оператор расширения (widening ∇) для гарантии сходимости в циклах."""
    if old.is_bot:
        return new
    if new.is_bot:
        return old
    lo = -math.inf if new.low < old.low else old.low
    hi = math.inf if new.high > old.high else old.high
    return Interval(lo, hi)


def iv_add(a: Interval, b: Interval) -> Interval:
    if a.is_bot or b.is_bot:
        return Interval.bot()
    return Interval(a.low + b.low, a.high + b.high)


def iv_sub(a: Interval, b: Interval) -> Interval:
    if a.is_bot or b.is_bot:
        return Interval.bot()
    return Interval(a.low - b.high, a.high - b.low)


def iv_mul(a: Interval, b: Interval) -> Interval:
    if a.is_bot or b.is_bot:
        return Interval.bot()
    candidates = [a.low * b.low, a.low * b.high, a.high * b.low, a.high * b.high]
    clean = [0.0 if math.isnan(x) else x for x in candidates]
    return Interval(min(clean), max(clean))


def sign_from_interval(iv: Interval) -> str:
    """Редукция интервала в уточненный знак (учет семантики условий)."""
    if iv.is_bot:
        return Sign.BOT
    if iv.low == 0 and iv.high == 0:
        return Sign.ZERO
    if iv.low > 0:
        return Sign.POS
    if iv.high < 0:
        return Sign.NEG
    return Sign.TOP



PROCEDURE_SOURCE = """
1:  def process_balance(a: int, b: int) -> int:
2:      pos_acc = 0
3:      neg_acc = 0
4:      diff = a - b
5:      if diff > 0:
6:          step = 2
7:          i = 0
8:          while i < diff:
9:              pos_acc = pos_acc + step
10:             i = i + 1
11:         result = pos_acc * diff
12:     else:
13:         penalty = -3
14:         neg_acc = diff + penalty
15:         result = neg_acc - 1
16:     return result
""".strip()


def concrete_procedure(a: int, b: int) -> Dict[str, Optional[int]]:
    """Конкретное выполнение процедуры для верификации."""
    pos_acc = 0
    neg_acc = 0
    diff = a - b
    step: Optional[int] = None
    i: Optional[int] = None
    penalty: Optional[int] = None

    if diff > 0:
        step = 2
        i = 0
        while i < diff:
            pos_acc = pos_acc + step
            i = i + 1
        result = pos_acc * diff
    else:
        penalty = -3
        neg_acc = diff + penalty
        result = neg_acc - 1

    return {
        "a": a,
        "b": b,
        "pos_acc": pos_acc,
        "neg_acc": neg_acc,
        "diff": diff,
        "step": step,
        "i": i,
        "penalty": penalty,
        "result": result,
    }


def abstract_interpret_procedure(
    a_init: int, b_init: int
) -> Dict[str, Tuple[str, Interval]]:
    """
    Выполняет абстрактную интерпретацию процедуры process_balance(a, b)
    одновременно в домене знаков и в интервальном домене, возвращая
    итоговые абстрактные состояния всех 9 переменных в точке выхода (строка 16).
    """
    vars_list = ["a", "b", "pos_acc", "neg_acc", "diff", "step", "i", "penalty", "result"]

    signs: Dict[str, str] = {v: Sign.BOT for v in vars_list}
    ivs: Dict[str, Interval] = {v: Interval.bot() for v in vars_list}

    signs["a"] = sign_from_int(a_init)
    ivs["a"] = Interval.const(a_init)

    signs["b"] = sign_from_int(b_init)
    ivs["b"] = Interval.const(b_init)

    signs["pos_acc"] = Sign.ZERO
    ivs["pos_acc"] = Interval.const(0)

    signs["neg_acc"] = Sign.ZERO
    ivs["neg_acc"] = Interval.const(0)

    signs["diff"] = sign_sub(signs["a"], signs["b"])
    ivs["diff"] = iv_sub(ivs["a"], ivs["b"])

    true_iv_diff = (
        Interval(max(1, ivs["diff"].low), ivs["diff"].high)
        if not ivs["diff"].is_bot and ivs["diff"].high >= 1
        else Interval.bot()
    )
    true_sign_diff = sign_from_interval(true_iv_diff)

    false_iv_diff = (
        Interval(ivs["diff"].low, min(0, ivs["diff"].high))
        if not ivs["diff"].is_bot and ivs["diff"].low <= 0
        else Interval.bot()
    )
    false_sign_diff = sign_from_interval(false_iv_diff)

    s_then = dict(signs)
    iv_then = dict(ivs)
    if true_iv_diff.is_bot:
        for v in vars_list:
            s_then[v] = Sign.BOT
            iv_then[v] = Interval.bot()
    else:
        s_then["diff"] = true_sign_diff
        iv_then["diff"] = true_iv_diff

        s_then["step"] = Sign.POS
        iv_then["step"] = Interval.const(2)

        s_then["i"] = Sign.ZERO
        iv_then["i"] = Interval.const(0)
        if iv_then["i"].low <= iv_then["diff"].high - 1:
            iv_then["pos_acc"] = iv_add(iv_then["pos_acc"], iv_then["step"]) 
            iv_then["i"] = iv_add(iv_then["i"], Interval.const(1))   

        while True:
            body_iv_i = (
                Interval(iv_then["i"].low, min(iv_then["i"].high, iv_then["diff"].high - 1))
                if iv_then["i"].low <= iv_then["diff"].high - 1
                else Interval.bot()
            )
            if body_iv_i.is_bot:
                break

            next_iv_pos = iv_add(iv_then["pos_acc"], iv_then["step"])
            next_iv_i = iv_add(body_iv_i, Interval.const(1))

            joined_pos = iv_join(iv_then["pos_acc"], next_iv_pos)
            joined_i = iv_join(iv_then["i"], next_iv_i)

            widened_pos = iv_widen(iv_then["pos_acc"], joined_pos)
            widened_i = iv_widen(iv_then["i"], joined_i)

            if widened_i.high > iv_then["diff"].high:
                widened_i = Interval(widened_i.low, iv_then["diff"].high)

            if widened_pos == iv_then["pos_acc"] and widened_i == iv_then["i"]:
                break

            iv_then["pos_acc"] = widened_pos
            iv_then["i"] = widened_i

        iv_then["i"] = Interval(max(iv_then["i"].low, iv_then["diff"].low), iv_then["i"].high)
        s_then["pos_acc"] = sign_from_interval(iv_then["pos_acc"])
        s_then["i"] = sign_from_interval(iv_then["i"])

        s_then["result"] = sign_mul(s_then["pos_acc"], s_then["diff"])
        iv_then["result"] = iv_mul(iv_then["pos_acc"], iv_then["diff"])

    s_else = dict(signs)
    iv_else = dict(ivs)
    if false_iv_diff.is_bot:
        for v in vars_list:
            s_else[v] = Sign.BOT
            iv_else[v] = Interval.bot()
    else:
        s_else["diff"] = false_sign_diff
        iv_else["diff"] = false_iv_diff

        s_else["penalty"] = Sign.NEG
        iv_else["penalty"] = Interval.const(-3)

        s_else["neg_acc"] = sign_add(s_else["diff"], s_else["penalty"])
        iv_else["neg_acc"] = iv_add(iv_else["diff"], iv_else["penalty"])

        s_else["result"] = sign_sub(s_else["neg_acc"], Sign.POS)
        iv_else["result"] = iv_sub(iv_else["neg_acc"], Interval.const(1))

    final_state: Dict[str, Tuple[str, Interval]] = {}
    for v in vars_list:
        merged_sign = sign_join(s_then[v], s_else[v])
        merged_iv = iv_join(iv_then[v], iv_else[v])
        final_state[v] = (merged_sign, merged_iv)

    return final_state


def main() -> None:
    print("Практическая работа №7. Часть 2.")
    print("Абстрактная интерпретация процедуры process_balance(a, b):")
    print("-" * 56)
    print(PROCEDURE_SOURCE)
    print("-" * 56)
    print("Введите два целых числа (a и b) через пробел (или 'q' для выхода):")

    while True:
        try:
            raw = input("> ").strip()
            if not raw:
                continue
            if raw.lower() in {"q", "quit", "exit"}:
                break
            parts = raw.split()
            if len(parts) != 2:
                print("Ошибка: введите ровно два целых числа (a и b) через пробел.")
                continue

            a_val, b_val = int(parts[0]), int(parts[1])
            abs_res = abstract_interpret_procedure(a_val, b_val)
            conc_res = concrete_procedure(a_val, b_val)

            print(f"\nРезультаты анализа для входа a = {a_val}, b = {b_val}:")
            print(f"{'Переменная':<12} | {'Знак (Sign)':<12} | {'Интервал (Доп.)':<18} | {'Конкретное знач.'}")
            print("-" * 66)
            for var_name, (sg_val, iv_val) in abs_res.items():
                c_val = conc_res[var_name]
                c_str = "не инициализ." if c_val is None else str(c_val)
                print(f"{var_name:<12} | {sg_val:<12} | {str(iv_val):<18} | {c_str}")
            print()
        except ValueError as err:
            print(f"Ошибка ввода: {err}")
        except (EOFError, KeyboardInterrupt):
            print()
            break


if __name__ == "__main__":
    main()