"""Зчитування графа з JSON-файлу.

Модуль зчитує вершини, ребра й початкові кольори. Якщо файл не знайдено,
шлях веде до папки або JSON некоректний, програма просить ввести інший
шлях або quit для виходу.
"""

import json
import sys


def reading_file(path):
    """Зчитує з JSON вершини, ребра і початкові кольори графа.

    >>> from pathlib import Path
    >>> project_root = Path(__file__).resolve().parent.parent
    >>> reading_file(project_root / "examples" / "right_triangle.json")
    Ваш граф містить 3 вершин та 3 ребер.
    (['a', 'b', 'c'], [['a', 'b'], ['b', 'c'], ['a', 'c']], ['red', 'green', 'blue'])
    """
    while True:
        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)
            break
        except FileNotFoundError:
            print("Помилка: файл не знайдено.")
        except IsADirectoryError:
            print("Помилка: вказано шлях до папки.")
        except json.JSONDecodeError:
            print("Помилка: файл містить некоректний JSON.")

        path = input("Введіть інший шлях (або quit): ").strip()
        if path.lower() == "quit":
            sys.exit("Вихід з програми.")

    if not isinstance(data, dict):
        raise ValueError("JSON-файл має містити об’єкт графа.")

    try:
        vertices = data["vertices"]
        edges = data["edges"]
        colors = data["colors"]
    except KeyError as error:
        raise ValueError(
            f"У JSON-файлі відсутнє обов'язкове поле {error.args[0]!r}."
        ) from None

    if not isinstance(vertices, list) or not isinstance(edges, list):
        raise ValueError("Поля vertices і edges мають бути списками.")

    print(f"Ваш граф містить {len(vertices)} вершин та {len(edges)} ребер.")
    return vertices, edges, colors


if __name__ == "__main__":
    import doctest
    print(doctest.testmod(verbose=False))
