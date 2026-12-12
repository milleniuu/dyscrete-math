from input.reading_file import reading_file
from coloring import is_valid, ALGORITHMS
from animation import animate_coloring
from input.graph import prepare_graph, draw_graph, DIGIT_TO_COLOR
import argparse
import matplotlib.pyplot as plt

def print_banner():

    print("="*20)
    print("РОЗФАРБУВАННЯ ГРАФУ")
    print("*"*20)
    print("ДОСТУПНІ РЕЖИМИ")
    print()
    print(" 1. color\n2. check\n3. visualize\n4. animate")
    print("="*20)

def menu(path):

    vertices, edges, colors_names = reading_file(path) 

    return vertices, edges, colors_names



def main():
    print_banner()
    
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--mode", default="color", choices=["color", "check", "visualize", "animate"])
    parser.add_argument("--algo", default="backtracking", choices=ALGORITHMS)
    args = parser.parse_args()

    vertices, edges, colors_names = menu(args.path)


    try:
        vertex_ids, adj, indexed_edges, colors= prepare_graph(vertices, edges, colors_names)
    except ValueError as error:
        print("Помилка:", error)
        return
    n = len(vertex_ids)



    print("Кількість вершин:", n)
    print("Початкові кольори:", colors_names)

    if args.mode == "color":
        try:
            result, calls = ALGORITHMS[args.algo](n, adj, colors)
        except NotImplementedError:
            print("Алгоритм ще не реалізований")
            return

        if result is None:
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
            print("Кольори:", result_with_named_colors)
    else:
        print("Режим ще не реалізован")


if __name__ == "__main__":
    main()
