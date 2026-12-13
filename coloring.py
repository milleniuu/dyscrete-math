"""Перефарбування графа: кожна вершина має змінити колір (0, 1, 2),
а кінці кожного ребра мають бути різного кольору.

Спільний інтерфейс усіх алгоритмів:
    algo(n, adj, colors) -> (result | None, calls)

    n      - кількість вершин (вершини 0..n-1)
    adj    - список списків сусідів, adj[v] = [u1, u2, ...]
    colors - початкові кольори, colors[v] in {0, 1, 2}
    result - нові кольори або None, якщо розфарбування неможливе
    calls  - лічильник викликів solve (для порівняння алгоритмів)
"""
import itertools
import sys
from collections import deque


# ---------------------------------------------------------------- ГОТОВО
def bfs_components(n: int, adj: list[list[int]]) -> list[list[int]]:
    """Компоненти зв'язності; кожна компонента - вершини в порядку BFS.

    >>> bfs_components(4, [[1], [0], [3], [2]])
    [[0, 1], [2, 3]]
    >>> bfs_components(0, [])
    []
    """
    seen = [False] * n
    components = []
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        order, q = [], deque([s])
        while q:
            v = q.popleft()
            order.append(v)
            for u in adj[v]:
                if not seen[u]:
                    seen[u] = True
                    q.append(u)
        components.append(order)
    return components


def backtracking(
    n: int, adj: list[list[int]], colors: list[int], *,
    frames: list[list[int]] | None = None,
) -> tuple[list[int] | None, int]:
    """Бектрекінг + forward checking + компоненти зв'язності.

    >>> backtracking(3, [[1, 2], [0, 2], [0, 1]], [0, 0, 0])[0] is None
    True
    >>> backtracking(2, [[0]], [0, 1])[0] is None   # петля
    True
    >>> backtracking(0, [], [])[0]
    []
    >>> backtracking(2, [[1], [0]], [0, 0])[0] in ([1, 2], [2, 1])
    True

    Forward checking відсікає обидві гілки до виклику solve для третьої вершини.
    >>> backtracking(3, [[1, 2], [0, 2], [0, 1]], [0, 0, 0])
    (None, 3)

    Після невдалого вибору кольору 0 для вершини 1 відкат повертає
    колір 0 у список дозволених для вершини 2.
    >>> backtracking(3, [[1, 2], [0, 2], [0, 1]], [0, 1, 2])[0]
    [1, 2, 0]

    solve завершує першу компоненту, але друга компонента не має розв’язку.
    >>> backtracking(4, [[], [2, 3], [1, 3], [1, 2]], [0, 0, 0, 0])[0] is None
    True

    Кадри зберігають проміжні стани, включно з відкатом кольору.
    >>> triangle = [[1, 2], [0, 2], [0, 1]]
    >>> frames = []
    >>> result, _ = backtracking(3, triangle, [0, 1, 2], frames=frames)
    >>> frames[0]
    [-1, -1, -1]
    >>> frames[2:4]
    [[1, 0, -1], [1, -1, -1]]
    >>> frames[-1] == result
    True
    """
    # Петля v-v: кінці завжди одного кольору, розв'язку немає.
    for v in range(n):
        if v in adj[v]:
            return None, 0

    # Глибина рекурсії = розмір компоненти, тож піднімаємо ліміт лише
    # настільки, наскільки треба (10**6 може обвалити інтерпретатор).
    sys.setrecursionlimit(max(sys.getrecursionlimit(), n + 100))

    avail = [[c for c in range(3) if c != colors[v]] for v in range(n)]
    result = [-1] * n
    if frames is not None:
        frames.append(result.copy())
    calls = 0

    def remove_from_neighbors(v: int, c: int, changes: list[tuple[int, int]]) -> bool:
        """Forward checking: прибрати c у ще не пофарбованих сусідів.
        Усі зміни пишемо в changes. False, якщо в когось не лишилось кольорів."""
        for u in adj[v]:
            if result[u] == -1 and c in avail[u]:
                avail[u].remove(c)
                changes.append((u, c))
                if not avail[u]:
                    return False
        return True

    def undo(changes: list[tuple[int, int]]) -> None:
        """Повернути вилучені кольори, зберігаючи порядок за зростанням
        (щоб результати були відтворюваними)."""
        for u, c in reversed(changes):
            avail[u].append(c)
            avail[u].sort()

    def solve(order: list[int], i: int) -> bool:
        nonlocal calls
        calls += 1
        if i == len(order):
            return True
        v = order[i]
        for c in list(avail[v]):
            result[v] = c
            if frames is not None:
                frames.append(result.copy())
            changes = []
            if remove_from_neighbors(v, c, changes) and solve(order, i + 1):
                return True
            undo(changes)
            result[v] = -1          # відкат кольору вершини
            if frames is not None:
                frames.append(result.copy())
        return False

    for order in bfs_components(n, adj):
        if not solve(order, 0):
            return None, calls
    return result, calls


# ------------------------------------------------- Людина 4 / Людина 1
def is_valid(
    colors: list[int],
    result: list[int] | tuple[int, ...] | None,
    edges: list[tuple[int, int]],
) -> bool:
    """Повертає True, якщо result є правильним перефарбуванням графа.

    colors містить початкові кольори, edges — пари індексів вершин від 0.
    result — список або кортеж нових кольорів (цілі 0, 1, 2) або None.

    >>> is_valid([0, 0], [1, 2], [(0, 1)])
    True
    >>> is_valid([0, 0], [0, 2], [(0, 1)])   # вершина 0 не змінила колір
    False
    >>> is_valid([0, 0], [1, 1], [(0, 1)])   # обидві змінили колір, але він однаковий
    False
    >>> is_valid([0], [3], [])               # колір поза палітрою
    False
    >>> is_valid([0, 1], [2], [])            # бракує кольору другої вершини
    False
    >>> is_valid([0], [1], [(0, 0)])         # петля
    False
    >>> is_valid([0], None, [])
    False
    """
    if not isinstance(result, (list, tuple)) or len(result) != len(colors):
        return False

    for old_color, new_color in zip(colors, result):
        if not isinstance(new_color, int) or isinstance(new_color, bool):
            return False
        if new_color not in (0, 1, 2) or new_color == old_color:
            return False

    for u, v in edges:
        if result[u] == result[v]:
            return False
    return True


def greedy(
    n: int, adj: list[list[int]], colors: list[int]
) -> tuple[list[int] | None, int]:
    """Жадібний (Людина 1). Без повернень.

    Ідея: йти в порядку BFS, брати перший дозволений колір (не початковий і
    не колір уже пофарбованого сусіда). Якщо такого немає - повернути
    (None, calls). Може помилково сказати "неможливо", коли розв'язок є.

    >>> greedy(2, [[1], [0]], [0, 0])[0] in ([1, 2], [2, 1])
    True
    >>> greedy(3, [[1, 2], [0, 2], [0, 1]], [0, 0, 0])[0] is None
    True
    >>> greedy(0, [], [])
    ([], 0)
    >>> greedy(2, [[0]], [0, 1])[0] is None   # петля
    True

    Помилка жадібного: трикутник з кольорами [0, 1, 2]. Жадібний бере
    0 -> 1, 1 -> 0, і для вершини 2 лишається тільки колір 2 - її
    початковий. Але розв'язок [1, 2, 0] існує (його знаходить бектрекінг).
    >>> triangle = [[1, 2], [0, 2], [0, 1]]
    >>> greedy(3, triangle, [0, 1, 2])
    (None, 3)
    >>> backtracking(3, triangle, [0, 1, 2])[0]
    [1, 2, 0]
    """
    # Петля v-v: кінці завжди одного кольору, розв'язку немає.
    for v in range(n):
        if v in adj[v]:
            return None, 0

    result = [-1] * n
    calls = 0
    for order in bfs_components(n, adj):
        for v in order:
            calls += 1
            used = {result[u] for u in adj[v]}   # кольори пофарбованих сусідів
            for c in range(3):
                if c != colors[v] and c not in used:
                    result[v] = c
                    break
            else:                                 # жодного кольору - здаємось
                return None, calls
    return result, calls


def brute_force(
    n: int, adj: list[list[int]], colors: list[int]
) -> tuple[list[int] | None, int]:
    """Повний перебір (Людина 1): 2^n комбінацій (по 2 варіанти на вершину).

    Ідея: itertools.product по спискам дозволених кольорів, на кожну
    комбінацію - перевірка всіх ребер; calls = кількість перевірених
    комбінацій. Практично до n ~ 20.

    >>> brute_force(2, [[1], [0]], [0, 0])[0] in ([1, 2], [2, 1])
    True
    >>> brute_force(3, [[1, 2], [0, 2], [0, 1]], [0, 0, 0])
    (None, 8)
    >>> brute_force(0, [], [])
    ([], 1)
    >>> brute_force(2, [[0]], [0, 1])[0] is None   # петля
    True
    >>> brute_force(4, [[1, 2], [0, 2], [0, 1, 3], [2]], [2, 0, 0, 1])[0]
    [0, 1, 2, 0]
    """
    # Петля v-v: кінці завжди одного кольору, розв'язку немає.
    for v in range(n):
        if v in adj[v]:
            return None, 0

    # Кожне неорієнтоване ребро беремо один раз (u < v).
    edges = [(u, v) for u in range(n) for v in adj[u] if u < v]
    options = [[c for c in range(3) if c != colors[v]] for v in range(n)]

    calls = 0
    for combo in itertools.product(*options):
        calls += 1
        if all(combo[u] != combo[v] for u, v in edges):
            return list(combo), calls
    return None, calls


ALGORITHMS = {
    "backtracking": backtracking,
    "greedy": greedy,
    "brute": brute_force,
}


if __name__ == "__main__":
    import doctest
    print(doctest.testmod(verbose=False))
