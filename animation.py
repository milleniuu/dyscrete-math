"""Покадрова візуалізація перефарбування неорієнтованого графа."""

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


COLORS = {-1: "gray", 0: "red", 1: "green", 2: "blue"}


def animate_coloring(
    vertices: list[str],
    edges: list[tuple[str, str]] | list[list[str]],
    frames: list[list[int]],
    positions: dict[str, tuple[float, float]] | None = None,
    interval: int = 750,
) -> FuncAnimation:
    """Показати зміни кольорів графа по кадрах.

    Порядок кольорів у кожному кадрі збігається з порядком vertices.
    0 — червоний, 1 — зелений, 2 — синій, -1 — колір ще не призначено.
    Якщо positions не передано, вершини розміщуються у два ряди.
    Збережіть повернений об'єкт і викличте plt.show(), щоб відкрити вікно.
    """
    if not frames:
        raise ValueError("Потрібен хоча б один кадр.")
    for frame in frames:
        if len(frame) != len(vertices):
            raise ValueError("Кожен кадр має містити по одному кольору на вершину.")
        if any(color not in COLORS for color in frame):
            raise ValueError("Коди кольорів у кадрах мають бути -1, 0, 1 або 2.")

    if positions is None:
        # index // 2 задає стовпець, index % 2 — ряд.
        positions = {
            vertex: (index // 2, index % 2)
            for index, vertex in enumerate(vertices)
        }

    coordinates = {vertex: tuple(positions[vertex]) for vertex in vertices}
    figure, axes = plt.subplots(figsize=(7, 5))

    for start, end in edges:
        start_x, start_y = coordinates[start]
        end_x, end_y = coordinates[end]
        axes.plot([start_x, end_x], [start_y, end_y], color="gray", linewidth=4)

    nodes = axes.scatter(
        [coordinates[vertex][0] for vertex in vertices],
        [coordinates[vertex][1] for vertex in vertices],
        s=700,
        c=[COLORS[color] for color in frames[0]],
        zorder=2,
    )
    for vertex in vertices:
        x, y = coordinates[vertex]
        axes.text(
            x, y, vertex, ha="center", va="center", color="white",
            fontsize=12, fontweight="bold", zorder=3,
        )

    axes.set_aspect("equal")
    axes.margins(0.2)
    axes.axis("off")

    def update(frame_index: int) -> None:
        nodes.set_facecolors([COLORS[color] for color in frames[frame_index]])
        axes.set_title(f"Перефарбування графа · кадр {frame_index + 1} із {len(frames)}")

    return FuncAnimation(figure, update, frames=len(frames), interval=interval, repeat=False)
