import json
print("="*20)
print("РОЗФАРБУВАННЯ ГРАФУ")
print("*"*20)
print("ДОСТУПНІ РЕЖИМИ")
print()
print("1. color\n2. check\n3. type\n4. visualize\n5. animate")
print("="*20)


def reading_file():
    while True:
        path = input("Введіть шлях до  JSON-файлу (або quit): ")
        if "quit" == path.lower().strip():
            break
        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)
                break
        except FileNotFoundError:
            print("Помилка: файл не знайдено. Повторіть ще раз.")
        except IsADirectoryError:
            print("Помилка: вказано шлях до папки. Повторіть ще раз.")
        except json.JSONDecodeError:
            print("Помилка: файл містить некоректний JSON.")
    vertices = data["vertices"]
    edges = data["edges"]
    print(f"Ваш граф містить {len(vertices)} вершин та {len(edges)} ребер.")
    return vertices, edges, data["colors"]


def get_choice():
    modes = {1: "color", 2: "check", 3: "type", 4: "visualize", 5: "animate"}
    choices = ["1", "2", "3", "4", "5"]
    while True:
        choice = input(">>> Введіть режим (1-5): ")
        if choice not in choices:
            print("Некоректний ввід.")
            continue
        choice = int(choice)
        break
    mode = modes[choice]
    return mode
