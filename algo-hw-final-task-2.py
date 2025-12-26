import sys
import turtle


def _add(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return (a[0] + b[0], a[1] + b[1])


def _mul(v: tuple[float, float], k: float) -> tuple[float, float]:
    return (v[0] * k, v[1] * k)


def _rot90_ccw(v: tuple[float, float]) -> tuple[float, float]:
    # (x, y) -> (-y, x)
    return (-v[1], v[0])


def _dot(a: tuple[float, float], b: tuple[float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1]


def _draw_polygon(t: turtle.Turtle, points: list[tuple[float, float]]) -> None:
    # points: [p0, p1, ..., pk] (без повторення p0 в кінці)
    t.penup()
    t.goto(points[0])
    t.pendown()
    for p in points[1:]:
        t.goto(p)
    t.goto(points[0])


def _draw_square(
    t: turtle.Turtle,
    a: tuple[float, float],
    u: tuple[float, float],
    v: tuple[float, float],
) -> None:
    b = _add(a, u)
    c = _add(b, v)
    d = _add(a, v)
    _draw_polygon(t, [a, b, c, d])


def pythagoras_tree(
    t: turtle.Turtle,
    level: int,
    a: tuple[float, float],
    u: tuple[float, float],
    v: tuple[float, float],
) -> None:
    """
    Рекурсивно малює “дерево Піфагора”.

    Представлення квадрата:
    - `a` — нижній лівий кут
    - `u` — вектор сторони (нижня грань)
    - `v` — вектор сторони (ліва грань, напрям "вгору" відносно квадрата)
    """
    _draw_square(t, a, u, v)
    if level <= 0:
        return

    # Кути батьківського квадрата
    b = _add(a, u)
    c = _add(b, v)
    d = _add(a, v)

    # Для класичного “дерева Піфагора” використовуємо прямокутний рівнобедрений трикутник
    # на верхній грані D->C: вершина E — в середині + підйом на s/2 у напрямку v.
    e = _add(_add(d, _mul(u, 0.5)), _mul(v, 0.5))

    # Ліва "нога" трикутника: D -> E
    u_left = _add(_mul(u, 0.5), _mul(v, 0.5))
    # Права "нога" трикутника: E -> C
    u_right = _add(_mul(u, 0.5), _mul(v, -0.5))

    # Перпендикуляри до нових базових векторів (потрібні для квадратів-нащадків)
    # Обираємо напрям так, щоб квадрат "ріс" у той самий бік, що й батьківський (уздовж v).
    v_left = _rot90_ccw(u_left)
    if _dot(v_left, v) < 0:
        v_left = _mul(v_left, -1.0)

    v_right = _rot90_ccw(u_right)
    if _dot(v_right, v) < 0:
        v_right = _mul(v_right, -1.0)

    pythagoras_tree(t, level - 1, d, u_left, v_left)
    pythagoras_tree(t, level - 1, e, u_right, v_right)


def draw(level: int = 6, size: int = 120) -> None:
    screen = turtle.Screen()
    screen.bgcolor("white")
    screen.title(f"Pythagoras Tree (level={level})")

    t = turtle.Turtle(visible=False)
    t.speed(0)
    t.pensize(1)
    t.color("black")

    # Прискорення: не перемальовувати кожен крок
    screen.tracer(0, 0)

    # Базовий квадрат (по центру внизу екрану)
    a = (-size / 2, -screen.window_height() / 2 + 40)
    u = (float(size), 0.0)
    v = (0.0, float(size))

    pythagoras_tree(t, level, a, u, v)
    screen.update()
    screen.mainloop()


def main() -> None:
    level = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    draw(level=level, size=size)


if __name__ == "__main__":
    main()


