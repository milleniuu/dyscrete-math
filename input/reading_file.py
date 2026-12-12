import json
import sys


def reading_file(path):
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

    vertices = data["vertices"]
    edges = data["edges"]
    colors = data["colors"]
    print(f"Ваш граф містить {len(vertices)} вершин та {len(edges)} ребер.")
    return vertices, edges, colors
