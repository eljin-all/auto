from typing import Callable, Tuple
import sys

sys.setrecursionlimit(200_000)

INT32_MIN = -(2**31)
INT32_MAX = 2**31 - 1


def Z(x: int = 0) -> int:
    """Нулевая функция: Z(x) = 0."""
    return 0


def S(x: int) -> int:
    """Функция следования (инкремент): S(x) = x + 1."""
    return x + 1


def P(index: int, arity: int) -> Callable[..., int]:
    """
    Функция проекции P_index^arity(x_1, ..., x_arity) = x_index.
    """
    if not (1 <= index <= arity):
        raise ValueError(f"Некорректный индекс проекции: {index} при арности {arity}")

    def proj(*args: int) -> int:
        if len(args) != arity:
            raise ValueError(f"Ожидалось {arity} аргументов, получено {len(args)}")
        return args[index - 1]

    return proj


def compose(g: Callable[..., int], *hs: Callable[..., int]) -> Callable[..., int]:
    """
    Оператор суперпозиции (композиции)
    """
    def composed(*args: int) -> int:
        return g(*(h(*args) for h in hs))

    return composed


def prim_rec(g: Callable[..., int], h: Callable[..., int]) -> Callable[..., int]:
    """
    Оператор примитивной рекурсии R(g, h)
    """
    def rec(*args: int) -> int:
        *xs, y = args
        if y < 0:
            raise ValueError("Оператор примитивной рекурсии определен на N_0 (y >= 0)")
        acc = g(*xs)
        for i in range(y):
            acc = h(*xs, i, acc)
        return acc

    return rec


const_0 = Z
const_1 = compose(S, Z)

pred = prim_rec(
    g=Z,
    h=P(1, 2)
)

add = prim_rec(
    g=P(1, 1),
    h=compose(S, P(3, 3))
)

sub = prim_rec(
    g=P(1, 1),
    h=compose(pred, P(3, 3))
)

sg = prim_rec(
    g=Z,
    h=compose(const_1, P(1, 2))
)

nsg = prim_rec(
    g=const_1,
    h=compose(Z, P(1, 2))
)


lt_nat = compose(
    sg,
    compose(sub, P(2, 2), P(1, 2))
)


def encode_int(z: int) -> Tuple[int, int]:
    """Кодирует целое число z в пару (p, n) из N_0^2, где z = p - n."""
    if not (INT32_MIN <= z <= INT32_MAX):
        raise OverflowError(f"Число {z} выходит за пределы 32-битного диапазона [{INT32_MIN}, {INT32_MAX}]")
    if z >= 0:
        return (z, 0)
    return (0, -z)


def decode_code(code: int) -> int:
    """
    Декодирует результат вычисления из N_0 в {-1, 0, 1}:
      код 0 -> -1 (деление на ноль, y == 0)
      код 1 ->  0 (неправильная дробь, |x| >= |y|)
      код 2 ->  1 (правильная дробь, |x| < |y|)
    """
    mapping = {0: -1, 1: 0, 2: 1}
    return mapping[code]


abs_z = compose(add, P(1, 2), P(2, 2))

is_zero_z = compose(nsg, abs_z)

abs_x_proj = compose(abs_z, P(1, 4), P(2, 4))
abs_y_proj = compose(abs_z, P(3, 4), P(4, 4))
is_y_zero_proj = compose(is_zero_z, P(3, 4), P(4, 4))
is_proper_proj = compose(lt_nat, abs_x_proj, abs_y_proj)

f_prf_coded = compose(
    add,
    compose(nsg, is_y_zero_proj),
    is_proper_proj
)


def evaluate_fraction(x: int, y: int) -> int:
    """
    Вычисляет f(x, y) для целых x, y исключительно через построенную ПРФ f_prf_coded:
      1  — правильная дробь (|x| < |y|, y != 0)
      0  — неправильная дробь (|x| >= |y|, y != 0)
     -1  — деление на ноль (y == 0)
    """
    px, nx = encode_int(x)
    py, ny = encode_int(y)
    coded_result = f_prf_coded(px, nx, py, ny)
    return decode_code(coded_result)


def main() -> None:
    print("Вычисление f(x, y) средствами примитивной рекурсии:")
    print("   1 — правильная дробь (|x| < |y|)")
    print("   0 — неправильная дробь (|x| >= |y|)")
    print("  -1 — деление на ноль (y = 0)")
    print("Введите два целых числа x и y через пробел (или 'q' для выхода):")

    while True:
        try:
            raw = input("> ").strip()
            if not raw:
                continue
            if raw.lower() in {"q", "quit", "exit"}:
                break
            parts = raw.split()
            if len(parts) != 2:
                print("Ошибка: введите ровно два целых числа через пробел.")
                continue
            x, y = int(parts[0]), int(parts[1])
            res = evaluate_fraction(x, y)
            desc = {
                1: "правильная дробь",
                0: "неправильная дробь",
                -1: "деление на ноль (y = 0)",
            }[res]
            print(f"f({x}, {y}) = {res} ({desc})")
        except ValueError as err:
            print(f"Ошибка ввода: {err}")
        except OverflowError as err:
            print(f"Ошибка диапазона: {err}")
        except (EOFError, KeyboardInterrupt):
            print()
            break


if __name__ == "__main__":
    main()
