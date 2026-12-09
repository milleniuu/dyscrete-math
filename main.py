from input.reading_file import reading_file, get_choice
from coloring import backtracking, greedy, brute_force, is_valid


def menu():
    vertices, edges = reading_file()
    choice_name = get_choice()
    return vertices, edges, choice_name


def vertex_index(vertices):
    vertex_index_dict = {}
    for index, vertex in enumerate(vertices):
        vertex_index_dict[vertex] = index
    return vertex_index_dict


def edges_index(edges, vertex_index_dict):

    all_edges_list = []
    for edge in edges:
        current_edge_list = []
        for vertex in edge:
            current_edge_list.append(vertex_index_dict[vertex])
        all_edges_list.append(current_edge_list)
    return all_edges_list


def create_adj(all_edges_list, n):
    pass


def main():
    vertices, edges, choice_name = menu()


if __name__ == "__main__":
    main()
