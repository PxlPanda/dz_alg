"""Graph representations for assignments 2-4.

The module uses 1-based vertex numbers.  For matrices, row/column index 0
corresponds to vertex 1, index 1 to vertex 2, and so on.
"""

from __future__ import annotations

from collections import defaultdict
from pprint import pprint
from typing import Iterable, TypeAlias


Arc: TypeAlias = tuple[int, int]
AdjacencyMatrix: TypeAlias = list[list[int]]
IncidenceMatrix: TypeAlias = list[list[int]]
AdjacencyList: TypeAlias = dict[int, list[int]]
EdgeList: TypeAlias = list[Arc]


REPRESENTATION_ALIASES = {
    "adjacency_matrix": "adjacency_matrix",
    "matrix_adjacency": "adjacency_matrix",
    "матрица смежности": "adjacency_matrix",
    "смежности": "adjacency_matrix",
    "incidence_matrix": "incidence_matrix",
    "matrix_incidence": "incidence_matrix",
    "матрица инцидентности": "incidence_matrix",
    "инцидентности": "incidence_matrix",
    "adjacency_list": "adjacency_list",
    "list_adjacency": "adjacency_list",
    "список смежности": "adjacency_list",
    "смежность": "adjacency_list",
    "edge_list": "edge_list",
    "arc_list": "edge_list",
    "список дуг": "edge_list",
    "список ребер": "edge_list",
    "ordered_edge_list": "ordered_edge_list",
    "ordered_arc_list": "ordered_edge_list",
    "упорядоченный список дуг": "ordered_edge_list",
    "упорядоченный список ребер": "ordered_edge_list",
}


def normalize_representation(name: str) -> str:
    """Return the internal representation name."""
    normalized_name = name.strip().lower().replace("-", "_")
    normalized_name = " ".join(normalized_name.split())

    if normalized_name not in REPRESENTATION_ALIASES:
        available = ", ".join(sorted(set(REPRESENTATION_ALIASES)))
        raise ValueError(
            f"Неизвестное представление графа: {name!r}. "
            f"Доступные варианты: {available}"
        )

    return REPRESENTATION_ALIASES[normalized_name]


def adjacency_matrix_from_edges(vertices_count: int, edges: Iterable[Arc]) -> AdjacencyMatrix:
    """Build an adjacency matrix from an iterable of directed arcs."""
    matrix = [[0 for _ in range(vertices_count)] for _ in range(vertices_count)]

    for start, finish in edges:
        _validate_vertex(start, vertices_count)
        _validate_vertex(finish, vertices_count)
        matrix[start - 1][finish - 1] += 1

    return matrix


def incidence_matrix_from_edges(vertices_count: int, edges: Iterable[Arc]) -> IncidenceMatrix:
    """Build a directed incidence matrix.

    For every arc column, -1 marks the start vertex and 1 marks the end vertex.
    A loop has 2 in the only incident row, because the start and end are equal.
    """
    edges = list(edges)
    matrix = [[0 for _ in edges] for _ in range(vertices_count)]

    for edge_index, (start, finish) in enumerate(edges):
        _validate_vertex(start, vertices_count)
        _validate_vertex(finish, vertices_count)

        if start == finish:
            matrix[start - 1][edge_index] = 2
        else:
            matrix[start - 1][edge_index] = -1
            matrix[finish - 1][edge_index] = 1

    return matrix


def adjacency_list_from_edges(vertices_count: int, edges: Iterable[Arc]) -> AdjacencyList:
    """Build an adjacency list from an iterable of directed arcs."""
    adjacency_list = {vertex: [] for vertex in range(1, vertices_count + 1)}

    for start, finish in edges:
        _validate_vertex(start, vertices_count)
        _validate_vertex(finish, vertices_count)
        adjacency_list[start].append(finish)

    return adjacency_list


def ordered_edge_list_from_edges(edges: Iterable[Arc]) -> EdgeList:
    """Build an ordered edge list sorted by start vertex, then by end vertex."""
    return sorted(list(edges), key=lambda edge: (edge[0], edge[1]))


def view_outgoing_arcs(graph, representation: str, vertex: int) -> EdgeList:
    """Return arcs that go out of the selected vertex.

    Args:
        graph: graph in one of the supported representations.
        representation: representation name in English or Russian.
        vertex: 1-based vertex number.

    Returns:
        List of tuples (i, j), where i is the start vertex and j is the end
        vertex of an outgoing arc.
    """
    representation = normalize_representation(representation)

    if representation == "adjacency_matrix":
        return _outgoing_from_adjacency_matrix(graph, vertex)
    if representation == "incidence_matrix":
        return _outgoing_from_incidence_matrix(graph, vertex)
    if representation == "adjacency_list":
        return _outgoing_from_adjacency_list(graph, vertex)
    if representation in {"edge_list", "ordered_edge_list"}:
        return _outgoing_from_edge_list(graph, vertex)

    raise ValueError(f"Представление {representation!r} не поддерживается")


def convert_graph(graph, from_representation: str, to_representation: str):
    """Convert a graph from one representation to another.

    Supported target representations:
    - adjacency matrix / матрица смежности
    - incidence matrix / матрица инцидентности
    - adjacency list / список смежности
    - edge list / список дуг

    The ordered edge list is accepted as an initial representation.  It is also
    available as an extra target representation, although assignment 4 does not
    require it.
    """
    from_representation = normalize_representation(from_representation)
    to_representation = normalize_representation(to_representation)

    vertices_count, edges = _to_edges(graph, from_representation)

    if to_representation == "adjacency_matrix":
        return adjacency_matrix_from_edges(vertices_count, edges)
    if to_representation == "incidence_matrix":
        return incidence_matrix_from_edges(vertices_count, edges)
    if to_representation == "adjacency_list":
        return adjacency_list_from_edges(vertices_count, edges)
    if to_representation == "edge_list":
        return list(edges)
    if to_representation == "ordered_edge_list":
        return ordered_edge_list_from_edges(edges)

    raise ValueError(f"Представление {to_representation!r} не поддерживается")


def _outgoing_from_adjacency_matrix(matrix: AdjacencyMatrix, vertex: int) -> EdgeList:
    vertices_count = len(matrix)
    _validate_vertex(vertex, vertices_count)
    _validate_square_matrix(matrix)

    result = []
    for column_index, count in enumerate(matrix[vertex - 1], start=1):
        if count < 0:
            raise ValueError("Матрица смежности не может содержать отрицательные значения")
        result.extend((vertex, column_index) for _ in range(count))

    return result


def _outgoing_from_incidence_matrix(matrix: IncidenceMatrix, vertex: int) -> EdgeList:
    vertices_count = len(matrix)
    _validate_vertex(vertex, vertices_count)
    _validate_incidence_matrix(matrix)

    result = []
    columns_count = len(matrix[0]) if matrix else 0

    for column_index in range(columns_count):
        column = [matrix[row_index][column_index] for row_index in range(vertices_count)]

        if column[vertex - 1] == 2:
            result.append((vertex, vertex))
            continue

        if column[vertex - 1] != -1:
            continue

        finish = _find_vertex_by_incidence_value(column, 1)
        result.append((vertex, finish))

    return result


def _outgoing_from_adjacency_list(adjacency_list: AdjacencyList, vertex: int) -> EdgeList:
    if vertex not in adjacency_list:
        return []

    return [(vertex, finish) for finish in adjacency_list[vertex]]


def _outgoing_from_edge_list(edge_list: EdgeList, vertex: int) -> EdgeList:
    return [(start, finish) for start, finish in edge_list if start == vertex]


def _to_edges(graph, representation: str) -> tuple[int, EdgeList]:
    if representation == "adjacency_matrix":
        _validate_square_matrix(graph)
        vertices_count = len(graph)
        edges = []
        for row_index, row in enumerate(graph, start=1):
            for column_index, count in enumerate(row, start=1):
                if count < 0:
                    raise ValueError(
                        "Матрица смежности не может содержать отрицательные значения"
                    )
                edges.extend((row_index, column_index) for _ in range(count))
        return vertices_count, edges

    if representation == "incidence_matrix":
        _validate_incidence_matrix(graph)
        vertices_count = len(graph)
        edges = []
        columns_count = len(graph[0]) if graph else 0

        for column_index in range(columns_count):
            column = [graph[row_index][column_index] for row_index in range(vertices_count)]

            if 2 in column:
                vertex = _find_vertex_by_incidence_value(column, 2)
                edges.append((vertex, vertex))
                continue

            start = _find_vertex_by_incidence_value(column, -1)
            finish = _find_vertex_by_incidence_value(column, 1)
            edges.append((start, finish))

        return vertices_count, edges

    if representation == "adjacency_list":
        if not isinstance(graph, dict):
            raise TypeError("Список смежности должен быть словарем")

        vertices = set(graph)
        edges = []

        for start, finishes in graph.items():
            for finish in finishes:
                vertices.add(finish)
                edges.append((start, finish))

        vertices_count = max(vertices, default=0)
        return vertices_count, edges

    if representation in {"edge_list", "ordered_edge_list"}:
        edges = list(graph)
        vertices_count = max((max(start, finish) for start, finish in edges), default=0)
        return vertices_count, edges

    raise ValueError(f"Представление {representation!r} не поддерживается")


def _find_vertex_by_incidence_value(column: list[int], value: int) -> int:
    try:
        return column.index(value) + 1
    except ValueError as exc:
        raise ValueError(
            f"Некорректная матрица инцидентности: в столбце {column} нет значения {value}"
        ) from exc


def _validate_vertex(vertex: int, vertices_count: int) -> None:
    if vertex < 1 or vertex > vertices_count:
        raise ValueError(
            f"Номер вершины должен быть от 1 до {vertices_count}, получено: {vertex}"
        )


def _validate_square_matrix(matrix: AdjacencyMatrix) -> None:
    if not isinstance(matrix, list):
        raise TypeError("Матрица смежности должна быть списком списков")

    vertices_count = len(matrix)
    if any(not isinstance(row, list) or len(row) != vertices_count for row in matrix):
        raise ValueError("Матрица смежности должна быть квадратной")


def _validate_incidence_matrix(matrix: IncidenceMatrix) -> None:
    if not isinstance(matrix, list):
        raise TypeError("Матрица инцидентности должна быть списком списков")

    if not matrix:
        return

    columns_count = len(matrix[0])
    if any(not isinstance(row, list) or len(row) != columns_count for row in matrix):
        raise ValueError("Все строки матрицы инцидентности должны иметь одинаковую длину")

    for column_index in range(columns_count):
        values_count = defaultdict(int)
        for row in matrix:
            values_count[row[column_index]] += 1

        is_loop = values_count[2] == 1 and values_count[0] == len(matrix) - 1
        is_regular_arc = (
            values_count[-1] == 1
            and values_count[1] == 1
            and values_count[0] == len(matrix) - 2
        )

        if not is_loop and not is_regular_arc:
            raise ValueError(
                "Некорректная матрица инцидентности: каждый столбец должен "
                "содержать либо одну -1 и одну 1, либо одну 2 для петли"
            )


def _demo() -> None:
    vertices_count = 5
    edges: EdgeList = [
        (1, 2),
        (1, 4),
        (2, 3),
        (3, 1),
        (3, 5),
        (4, 3),
        (5, 4),
    ]

    adjacency_matrix = adjacency_matrix_from_edges(vertices_count, edges)
    incidence_matrix = incidence_matrix_from_edges(vertices_count, edges)
    adjacency_list = adjacency_list_from_edges(vertices_count, edges)
    edge_list = list(edges)
    ordered_edge_list = ordered_edge_list_from_edges(edges)

    print("Задание 2. Представления графа")
    print("\nМатрица смежности:")
    pprint(adjacency_matrix)

    print("\nМатрица инцидентности:")
    pprint(incidence_matrix)

    print("\nСписок смежности:")
    pprint(adjacency_list)

    print("\nСписок дуг:")
    pprint(edge_list)

    print("\nУпорядоченный список дуг:")
    pprint(ordered_edge_list)

    print("\nЗадание 3. Дуги, исходящие из вершины 3:")
    for representation_name, graph in [
        ("матрица смежности", adjacency_matrix),
        ("матрица инцидентности", incidence_matrix),
        ("список смежности", adjacency_list),
        ("список дуг", edge_list),
        ("упорядоченный список дуг", ordered_edge_list),
    ]:
        outgoing_arcs = view_outgoing_arcs(graph, representation_name, 3)
        print(f"{representation_name}: {outgoing_arcs}")

    print("\nЗадание 4. Перевод из списка дуг в другие представления:")
    for target_representation in [
        "матрица смежности",
        "матрица инцидентности",
        "список смежности",
    ]:
        converted_graph = convert_graph(edge_list, "список дуг", target_representation)
        print(f"\n{target_representation}:")
        pprint(converted_graph)


if __name__ == "__main__":
    _demo()
