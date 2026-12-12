from input.reading_file import reading_file
from coloring import is_valid, ALGORITHMS

from animation import 

import argparse
import matplotlib.pyplot as plt

COLOR_TO_DIGIT = {"red": 0, "green": 1, "blue": 2}
DIGIT_TO_COLOR = {0: "red", 1: "green", 2: "blue"}


def menu(path):
    colors = []
    vertices, edges, colors_names = reading_file(path) 
    # choice_name = get_choice()
    for color in colors_names:
        colors.append(COLOR_TO_DIGIT[color])
    return vertices, edges, colors, colors_names  #, choice_name

def create_vertex_index(vertices):
    vertex_index = {}
    for index, vertex in enumerate(vertices):
        vertex_index[vertex] = index
    return vertex_index

def create_edges_index(edges, vertex_index):

    all_edges = []
    for edge in edges:
        current_edge = []
        for vertex in edge:
            current_edge.append(vertex_index[vertex])
        all_edges.append(current_edge)
    return all_edges


def create_adj(all_edges, n):
    adj = [[] for _ in range(n)]
    for first, second in all_edges:
        adj[first].append(second)
        adj[second].append(first)
    return adj



def main():
    
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--mode", default="color", choices=["color", "check", "visualize", "animate"]) #статичний візуалайз 
    parser.add_argument("--algo", default="backtracking", choices=ALGORITHMS)
    args = parser.parse_args()

    vertices, edges, colors, colors_names = menu(args.path) #choice name

    n = len(vertices)

    vertex_index = create_vertex_index(vertices)
    edge_index = create_edges_index(edges, vertex_index)
    adj = create_adj(edge_index, n)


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
            validation = is_valid(colors, result, edge_index)
            if validation:
                print("Можливість розфарбування перевірено ✓")
            else:
                print("Помилка: алгоритм повернув некоректне розфарбування")
            print("Кольори:", result_with_named_colors)
    else:
        print("Режим ще не реалізован")


if __name__ == "__main__":
    main()
