from input.reading_file import reading_file, get_choice
from coloring import backtracking, greedy, brute_force, is_valid
from animation import animate_coloring

import argparse
import matplotlib.pyplot as plt

COLOR_TO_DIGIT = {"red": 0, "green": 1, "blue": 2}
DIGIT_TO_COLOR = {0: "red", 1: "green", 2: "blue"}


def menu():
    colors = []
    vertices, edges, colors_names = reading_file()
    choice_name = get_choice()
    for color in colors_names:
        colors.append(COLOR_TO_DIGIT[color])
    return vertices, edges, colors, colors_names, choice_name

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
    vertices, edges, colors, colors_names, choice_name = menu()

    n = len(vertices)

    vertex_index = create_vertex_index(vertices)
    edge_index = create_edges_index(edges, vertex_index)
    adj = create_adj(edge_index, n)


    print("Кількість вершин:", n)
    print("Початкові кольори:", colors_names)
    print("Обраний режим:", choice_name)

    frames = None
    if choice_name == "animate":
        frames = [colors.copy()]

    result, calls = backtracking(n, adj, colors, frames=frames)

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

    if frames is not None:
        movie = animate_coloring(vertices, edges, frames)
        plt.show()

if __name__ == "__main__":
    main()
