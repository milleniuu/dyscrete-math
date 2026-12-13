"""Підготовка та статична візуалізація неорієнтованого графа.

Модуль перевіряє вершини, ребра й початкові кольори, будує список
суміжності та малює граф із переданими кольорами.
"""

import networkx as nx
import matplotlib.pyplot as plt

COLOR_TO_DIGIT = {
    "red": 0,
    "green": 1,
    "blue": 2
}

DIGIT_TO_COLOR = {
    0: "red",
    1: "green",
    2: "blue"
}


def validate_vertex_id(vertex_id):
    """Перевіряє і повертає цілий або непорожній рядковий ID вершини.

    >>> validate_vertex_id(7)
    7
    >>> validate_vertex_id("a")
    'a'
    >>> validate_vertex_id(True)
    Traceback (most recent call last):
    ...
    ValueError: ID вершини не може бути логічним значенням.
    >>> validate_vertex_id(" ")
    Traceback (most recent call last):
    ...
    ValueError: ID вершини не може бути порожнім.
    >>> validate_vertex_id(1.5)
    Traceback (most recent call last):
    ...
    ValueError: Некоректний ID вершини: 1.5.
    """
    if isinstance(vertex_id, bool):
        raise ValueError("ID вершини не може бути логічним значенням.")
    if not isinstance(vertex_id, (int, str)):
        raise ValueError(f"Некоректний ID вершини: {vertex_id}.")
    if isinstance(vertex_id, str) and not vertex_id.strip():
        raise ValueError("ID вершини не може бути порожнім.")
    return vertex_id


def build_graph(vertices, edges):
    """Створює список суміжності та список індексованих ребер.

    >>> build_graph([7, "a", "b"], [[7, "a"], ["a", 7]])
    ([7, 'a', 'b'], [[1], [0], []], [(0, 1)])
    >>> build_graph([7], [[7, 7]])
    ([7], [[0]], [(0, 0)])
    >>> build_graph(["a", "a"], [])
    Traceback (most recent call last):
    ...
    ValueError: Повторюється ID вершини: a.
    >>> build_graph(["a"], [["a", "b"]])
    Traceback (most recent call last):
    ...
    ValueError: Ребро ['a', 'b'] містить невідому вершину.
    >>> build_graph(["a"], [["a"]])
    Traceback (most recent call last):
    ...
    ValueError: Некоректне ребро: ['a'].
    """
    if not isinstance(vertices, list):
        raise ValueError("Список вершин має бути списком.")
    if not isinstance(edges, list):
        raise ValueError("Список ребер має бути списком.")

    vertex_ids = []
    id_to_index = {}
    for vertex in vertices:
        vertex_id = validate_vertex_id(vertex)
        if vertex_id in id_to_index:
            raise ValueError(f"Повторюється ID вершини: {vertex_id}.")
        id_to_index[vertex_id] = len(vertex_ids)
        vertex_ids.append(vertex_id)

    n = len(vertex_ids)

    adj = [[] for _ in range(n)]
    indexed_edges = []
    seen_edges = set()

    for edge in edges:

        if not isinstance(edge, (list, tuple)) or len(edge) != 2:
            raise ValueError(f"Некоректне ребро: {edge}.")
        u_id = validate_vertex_id(edge[0])
        v_id = validate_vertex_id(edge[1])
        if u_id not in id_to_index or v_id not in id_to_index:
            raise ValueError(f"Ребро {edge} містить невідому вершину.")
        u = id_to_index[u_id]
        v = id_to_index[v_id]
        edge_key = (min(u, v), max(u, v))
        if edge_key in seen_edges:
            continue
        seen_edges.add(edge_key)
        adj[u].append(v)
        if u != v:
            adj[v].append(u)
        indexed_edges.append((u, v))
    return vertex_ids, adj, indexed_edges


def convert_colors(color_names):
    """Перетворює назви кольорів на їхні числові коди.

    >>> convert_colors([" RED ", "Green", "blue"])
    [0, 1, 2]
    >>> convert_colors("red")
    Traceback (most recent call last):
    ...
    ValueError: Початкові кольори мають бути списком.
    >>> convert_colors([0])
    Traceback (most recent call last):
    ...
    ValueError: Назва кольору має бути рядком.
    >>> convert_colors(["yellow"])
    Traceback (most recent call last):
    ...
    ValueError: Невідомий колір: yellow.
    """
    if not isinstance(color_names, list):
        raise ValueError("Початкові кольори мають бути списком.")
    colors = []
    for color in color_names:
        if not isinstance(color, str):
            raise ValueError("Назва кольору має бути рядком.")
        color = color.strip().lower()
        if color not in COLOR_TO_DIGIT:
            raise ValueError(f"Невідомий колір: {color}.")

        colors.append(COLOR_TO_DIGIT[color])

    return colors


def prepare_graph(vertices, edges, color_names):
    """Готує список вершин, суміжність, індексовані ребра та кольори.

    >>> prepare_graph(["b", "a"], [["a", "b"]], ["Blue", " red "])
    (['b', 'a'], [[1], [0]], [(1, 0)], [2, 0])
    >>> prepare_graph(["a", "b"], [], ["red"])
    Traceback (most recent call last):
    ...
    ValueError: Кількість кольорів має відповідати кількості вершин.
    """
    vertex_ids, adj, indexed_edges = build_graph(vertices, edges)
    colors = convert_colors(color_names)
    if len(colors) != len(vertex_ids):
        raise ValueError(
            "Кількість кольорів має відповідати кількості вершин."
        )
    return vertex_ids, adj, indexed_edges, colors


def draw_graph(vertex_ids, edges, colors,
               title="Початковий граф",
               save_path=None, show=True):
    """
    Візуалізує граф із початковими кольорами вершин.

    >>> draw_graph(["a", "b"], [(0, 1)], [0, 1], show=False)
    >>> draw_graph(["a"], [], [], show=False)
    Traceback (most recent call last):
    ...
    ValueError: Кількість кольорів має відповідати кількості вершин.
    >>> draw_graph(["a"], [(0, 1)], [0], show=False)
    Traceback (most recent call last):
    ...
    ValueError: Ребро містить некоректний індекс вершини.
    >>> draw_graph(["a"], [], [3], show=False)
    Traceback (most recent call last):
    ...
    ValueError: Некоректний код кольору: 3.
    """
    if len(vertex_ids) != len(colors):
        raise ValueError("Кількість кольорів має відповідати кількості вершин.")
    graph = nx.Graph()
    graph.add_nodes_from(vertex_ids)
    for u, v in edges:
        if not (0 <= u < len(vertex_ids) and 0 <= v < len(vertex_ids)):
            raise ValueError("Ребро містить некоректний індекс вершини.")

        graph.add_edge(vertex_ids[u], vertex_ids[v])
    node_colors = []

    for color in colors:
        if color not in DIGIT_TO_COLOR:
            raise ValueError(f"Некоректний код кольору: {color}.")

        node_colors.append(DIGIT_TO_COLOR[color])

    fig, ax = plt.subplots(figsize=(9, 6))

    if graph.number_of_nodes() > 0:
        positions = nx.spring_layout(graph, seed=42)

        nx.draw_networkx(
            graph,
            pos=positions,
            ax=ax,
            with_labels=True,
            node_color=node_colors,
            node_size=1000,
            font_size=12,
            font_weight="bold",
            edge_color="gray"
        )

    ax.set_title(title)
    ax.axis("off")

    if save_path is not None:
        fig.savefig(save_path, bbox_inches="tight")

    if show:
        plt.show()

    plt.close(fig)


if __name__ == "__main__":
    import doctest
    print(doctest.testmod(verbose=False))
