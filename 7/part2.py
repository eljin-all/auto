from typing import Dict, Optional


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


def abstract_interpret_procedure(a_init: int, b_init: int) -> Dict[str, str]:
    """
    Выполняет абстрактную интерпретацию процедуры process_balance(a, b)
    в домене знаков Sign = {⊥, -, 0, +, ⊤}, возвращая итоговые знаки
    всех 9 переменных в точке выхода (строка 16).
    """
    vars_list = ["a", "b", "pos_acc", "neg_acc", "diff", "step", "i", "penalty", "result"]
    signs: Dict[str, str] = {v: Sign.BOT for v in vars_list}

    signs["a"] = sign_from_int(a_init)
    signs["b"] = sign_from_int(b_init)

    signs["pos_acc"] = Sign.ZERO

    signs["neg_acc"] = Sign.ZERO

    signs["diff"] = sign_sub(signs["a"], signs["b"])

    can_enter_then = signs["diff"] in (Sign.POS, Sign.TOP)
    can_enter_else = signs["diff"] in (Sign.NEG, Sign.ZERO, Sign.TOP)

    s_then = dict(signs)
    if not can_enter_then:
        for v in vars_list:
            s_then[v] = Sign.BOT
    else:
        s_then["diff"] = Sign.POS

        s_then["step"] = Sign.POS

        s_then["i"] = Sign.ZERO

        s_then["pos_acc"] = sign_add(s_then["pos_acc"], s_then["step"])
        s_then["i"] = sign_add(s_then["i"], Sign.POS)

        while True:
            next_pos = sign_join(s_then["pos_acc"], sign_add(s_then["pos_acc"], s_then["step"]))
            next_i = sign_join(s_then["i"], sign_add(s_then["i"], Sign.POS))
            if next_pos == s_then["pos_acc"] and next_i == s_then["i"]:
                break
            s_then["pos_acc"] = next_pos
            s_then["i"] = next_i

        s_then["result"] = sign_mul(s_then["pos_acc"], s_then["diff"])

    s_else = dict(signs)
    if not can_enter_else:
        for v in vars_list:
            s_else[v] = Sign.BOT
    else:
        if signs["diff"] == Sign.TOP:
            s_else["diff"] = Sign.TOP

        s_else["penalty"] = Sign.NEG

        s_else["neg_acc"] = (
            Sign.NEG
            if s_else["diff"] in (Sign.NEG, Sign.ZERO)
            else sign_add(s_else["diff"], s_else["penalty"])
        )

        s_else["result"] = sign_sub(s_else["neg_acc"], Sign.POS)

    return {v: sign_join(s_then[v], s_else[v]) for v in vars_list}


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
            print(f"{'Переменная':<12} | {'Знак (Sign)':<12} | {'Конкретное знач.'}")
            print("-" * 46)
            for var_name, sg_val in abs_res.items():
                c_val = conc_res[var_name]
                c_str = "не инициализ." if c_val is None else str(c_val)
                print(f"{var_name:<12} | {sg_val:<12} | {c_str}")
            print()
        except ValueError as err:
            print(f"Ошибка ввода: {err}")
        except (EOFError, KeyboardInterrupt):
            print()
            break


if __name__ == "__main__":
    main()