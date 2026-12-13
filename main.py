"""Командний інтерфейс програми перефарбування графа."""

import argparse
import matplotlib.pyplot as plt

from input.reading_file import reading_file
from input.graph import prepare_graph, draw_graph, DIGIT_TO_COLOR
from coloring import is_valid, ALGORITHMS, backtracking
from animation import animate_coloring


def create_parser():
    """Створює парсер аргументів командного рядка з довідкою."""
    parser = argparse.ArgumentParser(
        description="Перефарбування графу в три кольори (red, green, blue): "
                    "кожна вершина змінює колір, а суміжні вершини "
                    "отримують різні кольори.",
        epilog=(
            "приклади:\n"
            "  python main.py examples/square.json\n"
            "  python main.py examples/square.json --algo greedy\n"
            "  python main.py examples/square.json --mode check\n"
            "  python main.py examples/square.json --mode visualize\n"
            "  python main.py examples/wrong_triangle.json --mode animate"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "path",
        help="шлях до JSON-файлу з графом (поля vertices, edges, colors)",
    )
    parser.add_argument(
        "--mode",
        default="color",
        choices=["color", "check", "visualize", "animate"],
        help="color - знайти перефарбування; "
             "check - перевірити початкове розфарбування; "
             "visualize - намалювати граф до і після; "
             "animate - покрокова анімація бектрекінгу "
             "(за замовчуванням: color)",
    )
    parser.add_argument(
        "--algo",
        default="backtracking",
        choices=ALGORITHMS,
        help="алгоритм розфарбування: backtracking - перебір з поверненням; "
             "greedy - жадібний (швидкий, але може не знайти розв'язок); "
             "brute - повний перебір (лише для малих графів) "
             "(за замовчуванням: backtracking)",
    )
    return parser


def print_banner():
    """Виводить назву програми та доступні режими."""
    print("="*20)
    print("РОЗФАРБУВАННЯ ГРАФУ")
    print("*"*20)
    print("ДОСТУПНІ РЕЖИМИ")
    print()
    print("- color\n- check\n- visualize\n- animate")
    print()
    print("Вибір режиму: --mode <назва>")
    print("="*20)


def menu(path):
    """Зчитує з JSON вершини, ребра й початкові кольори."""
    vertices, edges, colors_names = reading_file(path)
    return vertices, edges, colors_names


def print_result(result, colors, indexed_edges, vertex_ids, algo):
    """Перевіряє і виводить перефарбування або повідомляє, що розв’язку не знайдено."""
    if result is None:
        if algo == "greedy":
            print("Жадібний алгоритм не знайшов розв'язку")
        else:
            print("Розфарбування неможливе")
    else:
        result_with_named_colors = []
        for digit in result:
            result_with_named_colors.append(DIGIT_TO_COLOR[digit])
        validation = is_valid(colors, result, indexed_edges)
        if validation:
            print("Можливість розфарбування перевірено ✓")
        else:
            print("Помилка: алгоритм повернув некоректне розфарбування")
        print_colors("Нові кольори:", vertex_ids, result_with_named_colors)


def print_colors(title, vertex_ids, colors_names):
    """Виводить заголовок і колір кожної вершини."""
    print(title)
    for vertex, color in zip(vertex_ids, colors_names):
        print(f"{vertex} -> {color}")


def main():
    """Обробляє аргументи командного рядка, готує граф і запускає вибраний режим."""
    args = create_parser().parse_args()
    print_banner()

    try:
        vertices, edges, colors_names = menu(args.path)
        vertex_ids, adj, indexed_edges, colors = prepare_graph(vertices, edges, colors_names)
    except ValueError as error:
        print("Помилка:", error)
        return

    n = len(vertex_ids)

    start_colors = []
    for color in colors:
        start_colors.append(DIGIT_TO_COLOR[color])
    print_colors("Початкові кольори:", vertex_ids, start_colors)

    if args.mode == "color":
        result, calls = ALGORITHMS[args.algo](n, adj, colors)
        print_result(result, colors, indexed_edges, vertex_ids, args.algo)
        print("Кількість кроків:", calls)
    elif args.mode == "animate":
        if args.algo != "backtracking":
            print("Анімація доступна лише для backtracking, в анімації буде використовуватися тільки він")
        frames = []
        result, calls = backtracking(n, adj, colors, frames=frames)

        print_result(result, colors, indexed_edges, vertex_ids, "backtracking")
        print("Кількість кроків:", calls)
        if frames:
            animating_graph = animate_coloring(vertex_ids, edges, frames)
            plt.show()
    elif args.mode == "visualize":
        result, calls = ALGORITHMS[args.algo](n, adj, colors)

        print_result(result, colors, indexed_edges, vertex_ids, args.algo)
        print("Кількість кроків:", calls)
        draw_graph(vertex_ids, indexed_edges, colors, title="До перефарбування")

        if result is not None:
            draw_graph(vertex_ids, indexed_edges, result, title="Після перефарбування")
    elif args.mode == "check":
        bad_edges = []
        for u, v in indexed_edges:
            if colors[u] == colors[v]:
                bad_edges.append([u, v])
        if not bad_edges:
            print("Початкове розфарбування правильне ✓")
        else:
            print("Початкове розфарбування неправильне ✗")
            for u, v in bad_edges:
                print(f"{vertex_ids[u]} - {vertex_ids[v]}: обидві {DIGIT_TO_COLOR[colors[u]]}")


if __name__ == "__main__":
    main()
