"""
Comprehensive Unit Test Suite for ND Robotic Football Pathfinding Engine
Tests MinHeap, GridGraph, custom_dijkstra, and Bézier Trajectory Smoothing.
"""

import sys
import unittest
import numpy as np

# Ensure workspace artifacts are importable
sys.path.insert(0, '/workspace/artifacts')

from Bootstrap.dijkstra_grid import MinHeap, GridGraph, custom_dijkstra
from bezier_smoothing import extract_waypoints, quadratic_bezier, generate_bezier_trajectory


class TestMinHeap(unittest.TestCase):
    """Unit tests for custom MinHeap priority queue."""

    def test_priority_ordering(self):
        heap = MinHeap()
        heap.push((0, 0), 10.0)
        heap.push((1, 1), 2.5)
        heap.push((2, 2), 5.0)

        pri, item = heap.pop()
        self.assertEqual(item, (1, 1))
        self.assertEqual(pri, 2.5)

        pri, item = heap.pop()
        self.assertEqual(item, (2, 2))
        self.assertEqual(pri, 5.0)

        pri, item = heap.pop()
        self.assertEqual(item, (0, 0))
        self.assertEqual(pri, 10.0)

    def test_lazy_deletion_update(self):
        heap = MinHeap()
        heap.push((5, 5), 20.0)
        # Update (5,5) with lower priority
        heap.push((5, 5), 3.0)

        pri, item = heap.pop()
        self.assertEqual(item, (5, 5))
        self.assertEqual(pri, 3.0)
        self.assertTrue(heap.is_empty())

    def test_tie_breaking(self):
        heap = MinHeap()
        # Same priority should not crash due to tuple comparison
        heap.push((0, 1), 5.0)
        heap.push((1, 0), 5.0)

        pri1, item1 = heap.pop()
        pri2, item2 = heap.pop()
        self.assertEqual(pri1, 5.0)
        self.assertEqual(pri2, 5.0)
        self.assertTrue(heap.is_empty())


class TestGridGraph(unittest.TestCase):
    """Unit tests for GridGraph field representation."""

    def test_base_movement_and_obstacles(self):
        grid = GridGraph(width=10, height=10)
        self.assertEqual(grid.get_cost(0, 0), 1.0)

        grid.add_obstacle(0, 0)
        self.assertEqual(grid.get_cost(0, 0), float('inf'))

    def test_defender_penalty_zone(self):
        grid = GridGraph(width=20, height=20)
        # Add defender at (10, 10) radius 5, max penalty 20
        grid.add_defender(row=10, col=10, radius=5, max_penalty=20.0)

        # Center cost should be base 1.0 + max penalty 20.0 = 21.0
        self.assertAlmostEqual(grid.get_cost(10, 10), 21.0)

        # Outside radius (> 5.0) cost should be base 1.0
        self.assertEqual(grid.get_cost(0, 0), 1.0)

    def test_neighbors_8_directional(self):
        grid = GridGraph(width=5, height=5)
        # Center cell (2, 2) should have 8 neighbors
        neighbors = grid.get_neighbors(2, 2)
        self.assertEqual(len(neighbors), 8)

        # Corner cell (0, 0) should have 3 valid neighbors inside bounds
        corner_neighbors = grid.get_neighbors(0, 0)
        self.assertEqual(len(corner_neighbors), 3)


class TestDijkstraEngine(unittest.TestCase):
    """Unit tests for custom Dijkstra algorithm."""

    def test_straight_line_path(self):
        grid = GridGraph(width=10, height=10)
        path, cost, visited = custom_dijkstra(grid, (0, 0), (0, 4))
        self.assertIsNotNone(path)
        self.assertEqual(path, [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)])
        self.assertAlmostEqual(cost, 4.0)

    def test_defender_avoidance_path(self):
        grid = GridGraph(width=20, height=20)
        grid.add_defender(row=10, col=10, radius=5, max_penalty=50.0)
        path, cost, visited = custom_dijkstra(grid, (0, 0), (19, 19))
        self.assertIsNotNone(path)
        self.assertNotIn((10, 10), path)

    def test_unreachable_target(self):
        grid = GridGraph(width=5, height=5)
        # Enclose (4, 4) with obstacles
        grid.add_obstacle(3, 4)
        grid.add_obstacle(4, 3)
        grid.add_obstacle(3, 3)

        path, cost, visited = custom_dijkstra(grid, (0, 0), (4, 4))
        self.assertIsNone(path)
        self.assertEqual(cost, float('inf'))


class TestBezierSmoothing(unittest.TestCase):
    """Unit tests for Bézier curve trajectory generator."""

    def test_extract_waypoints(self):
        # Straight line of 5 nodes -> waypoints should only keep start & end
        path = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]
        waypoints = extract_waypoints(path)
        self.assertEqual(waypoints, [(0, 0), (0, 4)])

        # L-shaped path (0,0) -> (0,2) -> (2,2) -> waypoint at corner (0,2)
        l_path = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]
        l_waypoints = extract_waypoints(l_path)
        self.assertEqual(l_waypoints, [(0, 0), (0, 2), (2, 2)])

    def test_generate_bezier_trajectory(self):
        l_path = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]
        trajectory = generate_bezier_trajectory(l_path, samples_per_segment=10)
        self.assertIsInstance(trajectory, np.ndarray)
        self.assertGreater(len(trajectory), len(l_path))


if __name__ == '__main__':
    unittest.main(verbosity=2)
