from input.reading_file import reading_file, get_choice
from coloring import backtracking, greedy, brute_force, is_valid
import argparse


COLOR_TO_DIGIT = {"red": 0, "green": 1, "blue": 2}
DIGIT_TO_COLOR = {0: "red", 1: "green", 2: "blue"}



def menu():
    color_to_digits_list = []
    vertices, edges, colors = reading_file()
    choice_name = get_choice()
    for color in colors:
        color_to_digits_list.append(COLOR_TO_DIGIT[color])
    return vertices, edges, color_to_digits_list, choice_name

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
    vertices, edges, colors, choice_name = menu()

    n = len(vertices)

    vertex_index = create_vertex_index(vertices)
    edge_index = create_edges_index(edges, vertex_index)
    adj = create_adj(edge_index, n)


    print("Кількість вершин:", n)
    print("Індекси вершин:", vertex_index)
    print("Ребра:", edge_index)
    print("Кольори:", colors)
    print("Список суміжності:", adj)
    print("Обраний режим:", choice_name)



if __name__ == "__main__":
    main()
