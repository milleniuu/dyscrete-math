from input.reading_file import reading_file, get_choice
from coloring import backtracking, greedy, brute_force, is_valid

def menu():
    vertices, edges = reading_file()
    choice_name = get_choice()
    return vertices, edges, choice_name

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
    vertices, edges, choice_name = menu()

    n = len(vertices)

    vertex_index = create_vertex_index(vertices)
    edge_index = create_edges_index(edges, vertex_index)
    adj = create_adj(edge_index, n)


    print("Кількість вершин:", n)
    print("Індекси вершин:", vertex_index)
    print("Ребра:", edge_index)
    print("Список суміжності:", adj)
    print("Обраний режим:", choice_name)



if __name__ == "__main__":
    main()
