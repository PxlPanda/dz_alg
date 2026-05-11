import unittest

from graph_representations import (
    adjacency_list_from_edges,
    adjacency_matrix_from_edges,
    convert_graph,
    incidence_matrix_from_edges,
    ordered_edge_list_from_edges,
    view_outgoing_arcs,
)


VERTICES_COUNT = 5
EDGES = [
    (1, 2),
    (1, 4),
    (2, 3),
    (3, 1),
    (3, 5),
    (4, 3),
    (5, 4),
]


class GraphRepresentationsTest(unittest.TestCase):
    def test_view_outgoing_arcs_for_all_representations(self):
        expected = [(3, 1), (3, 5)]

        adjacency_matrix = adjacency_matrix_from_edges(VERTICES_COUNT, EDGES)
        incidence_matrix = incidence_matrix_from_edges(VERTICES_COUNT, EDGES)
        adjacency_list = adjacency_list_from_edges(VERTICES_COUNT, EDGES)
        ordered_edge_list = ordered_edge_list_from_edges(EDGES)

        self.assertEqual(
            view_outgoing_arcs(adjacency_matrix, "матрица смежности", 3),
            expected,
        )
        self.assertEqual(
            view_outgoing_arcs(incidence_matrix, "матрица инцидентности", 3),
            expected,
        )
        self.assertEqual(
            view_outgoing_arcs(adjacency_list, "список смежности", 3),
            expected,
        )
        self.assertEqual(view_outgoing_arcs(EDGES, "список дуг", 3), expected)
        self.assertEqual(
            view_outgoing_arcs(ordered_edge_list, "упорядоченный список дуг", 3),
            expected,
        )

    def test_convert_edge_list_to_all_required_representations(self):
        self.assertEqual(
            convert_graph(EDGES, "список дуг", "матрица смежности"),
            [
                [0, 1, 0, 1, 0],
                [0, 0, 1, 0, 0],
                [1, 0, 0, 0, 1],
                [0, 0, 1, 0, 0],
                [0, 0, 0, 1, 0],
            ],
        )

        self.assertEqual(
            convert_graph(EDGES, "список дуг", "список смежности"),
            {
                1: [2, 4],
                2: [3],
                3: [1, 5],
                4: [3],
                5: [4],
            },
        )

        self.assertEqual(
            convert_graph(EDGES, "список дуг", "матрица инцидентности"),
            [
                [-1, -1, 0, 1, 0, 0, 0],
                [1, 0, -1, 0, 0, 0, 0],
                [0, 0, 1, -1, -1, 1, 0],
                [0, 1, 0, 0, 0, -1, 1],
                [0, 0, 0, 0, 1, 0, -1],
            ],
        )

    def test_convert_from_adjacency_matrix_to_edge_list(self):
        adjacency_matrix = adjacency_matrix_from_edges(VERTICES_COUNT, EDGES)

        self.assertEqual(
            convert_graph(adjacency_matrix, "матрица смежности", "список дуг"),
            EDGES,
        )


if __name__ == "__main__":
    unittest.main()
