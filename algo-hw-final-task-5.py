from __future__ import annotations

import uuid
from collections import deque

import matplotlib.pyplot as plt
import networkx as nx


class Node:
    def __init__(self, key, color="skyblue"):
        self.left: Node | None = None
        self.right: Node | None = None
        self.val = key
        self.color = color
        self.id = str(uuid.uuid4())


def add_edges(graph, node, pos, x=0, y=0, layer=1):
    if node is not None:
        graph.add_node(node.id, color=node.color, label=node.val)

        if node.left:
            graph.add_edge(node.id, node.left.id)
            l = x - 1 / 2 ** layer
            pos[node.left.id] = (l, y - 1)
            add_edges(graph, node.left, pos, x=l, y=y - 1, layer=layer + 1)

        if node.right:
            graph.add_edge(node.id, node.right.id)
            r = x + 1 / 2 ** layer
            pos[node.right.id] = (r, y - 1)
            add_edges(graph, node.right, pos, x=r, y=y - 1, layer=layer + 1)

    return graph


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    s = hex_color.strip()
    if s.startswith("#"):
        s = s[1:]
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    r = int(s[0:2], 16)
    g = int(s[2:4], 16)
    b = int(s[4:6], 16)
    return r, g, b


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = rgb
    r = max(0, min(255, int(r)))
    g = max(0, min(255, int(g)))
    b = max(0, min(255, int(b)))
    return f"#{r:02X}{g:02X}{b:02X}"


def generate_gradient_colors(n: int, base: str = "#1296F0") -> list[str]:
    """
    Генерує n унікальних hex-кольорів від темного до світлого на основі base.
    """
    if n <= 0:
        return []
    br, bg, bb = _hex_to_rgb(base)

    # Темний відтінок: затемнюємо base
    dark = (br * 0.25, bg * 0.25, bb * 0.25)
    # Світлий відтінок: наближаємо до білого, але зберігаємо "відтінок" base
    light = (
        br + (255 - br) * 0.80,
        bg + (255 - bg) * 0.80,
        bb + (255 - bb) * 0.80,
    )

    if n == 1:
        return [_rgb_to_hex((int(light[0]), int(light[1]), int(light[2])))]

    colors: list[str] = []
    for i in range(n):
        t = i / (n - 1)
        r = dark[0] * (1 - t) + light[0] * t
        g = dark[1] * (1 - t) + light[1] * t
        b = dark[2] * (1 - t) + light[2] * t
        colors.append(_rgb_to_hex((r, g, b)))
    return colors


def dfs_iterative(root: Node | None) -> list[Node]:
    """DFS (preorder) через стек, без рекурсії."""
    if root is None:
        return []
    order: list[Node] = []
    stack: list[Node] = [root]
    while stack:
        node = stack.pop()
        order.append(node)
        # right першим, щоб left обробився раніше (LIFO)
        if node.right is not None:
            stack.append(node.right)
        if node.left is not None:
            stack.append(node.left)
    return order


def bfs_iterative(root: Node | None) -> list[Node]:
    """BFS через чергу, без рекурсії."""
    if root is None:
        return []
    order: list[Node] = []
    q: deque[Node] = deque([root])
    while q:
        node = q.popleft()
        order.append(node)
        if node.left is not None:
            q.append(node.left)
        if node.right is not None:
            q.append(node.right)
    return order


def _build_nx_tree(root: Node):
    tree = nx.DiGraph()
    pos = {root.id: (0, 0)}
    add_edges(tree, root, pos)
    labels = {node[0]: node[1]["label"] for node in tree.nodes(data=True)}
    colors = [node[1]["color"] for node in tree.nodes(data=True)]
    return tree, pos, labels, colors


def draw_tree_step(root: Node, *, title: str, ax) -> None:
    tree, pos, labels, colors = _build_nx_tree(root)
    ax.clear()
    ax.set_title(title)
    nx.draw(
        tree,
        pos=pos,
        labels=labels,
        arrows=False,
        node_size=2500,
        node_color=colors,
        ax=ax,
    )


def visualize_traversal(
    root: Node,
    order: list[Node],
    *,
    traversal_name: str,
    base_color: str = "#1296F0",
    pause_seconds: float = 0.8,
) -> None:
    """
    Покроково перемальовує дерево: на кожному кроці "відвіданий" вузол отримує новий колір.
    """
    step_colors = generate_gradient_colors(len(order), base=base_color)

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.canvas.manager.set_window_title(traversal_name)

    for i, node in enumerate(order):
        node.color = step_colors[i]
        draw_tree_step(
            root,
            title=f"{traversal_name}: step {i + 1}/{len(order)} (visit {node.val})",
            ax=ax,
        )
        plt.pause(pause_seconds)

    plt.show()


def create_demo_tree() -> Node:
    # Дерево як в умові (Task 4 приклад)
    root = Node(0)
    root.left = Node(4)
    root.left.left = Node(5)
    root.left.right = Node(10)
    root.right = Node(1)
    root.right.left = Node(3)
    return root


def main() -> None:
    root = create_demo_tree()

    # DFS (стек)
    dfs_order = dfs_iterative(root)
    visualize_traversal(
        root,
        dfs_order,
        traversal_name="DFS (stack)",
        base_color="#1296F0",
        pause_seconds=0.8,
    )

    # Для BFS краще "скинути" кольори (щоб візуально починати з нуля)
    for node in dfs_order:
        node.color = "skyblue"

    # BFS (черга)
    bfs_order = bfs_iterative(root)
    visualize_traversal(
        root,
        bfs_order,
        traversal_name="BFS (queue)",
        base_color="#1296F0",
        pause_seconds=0.8,
    )


if __name__ == "__main__":
    main()


