"""
Automated Benchmarking & Test Suite for Bootstrap Subproject
Compares Custom Dijkstra Pathfinding Engine vs. NetworkX Reference Implementation
"""

import time
import unittest
import pandas as pd
import networkx as nx
from dijkstra_grid import GridGraph, custom_dijkstra

def grid_to_networkx(grid):
    """Convert GridGraph into a NetworkX DiGraph for reference benchmarking."""
    G = nx.DiGraph()
    for r in range(grid.height):
        for c in range(grid.width):
            if (r, c) in grid.blocked_nodes:
                continue
            for (nr, nc), weight in grid.get_neighbors(r, c):
                G.add_edge((r, c), (nr, nc), weight=weight)
    return G


class TestDijkstraEngine(unittest.TestCase):
    """Unit test suite for custom Dijkstra engine correctness."""
    
    def test_direct_path_no_defenders(self):
        grid = GridGraph(width=10, height=10)
        path, cost, visited = custom_dijkstra(grid, (0, 0), (9, 9))
        self.assertIsNotNone(path)
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (9, 9))
        
    def test_defender_avoidance(self):
        grid = GridGraph(width=20, height=20)
        # Place strong defender directly in the middle
        grid.add_defender(row=10, col=10, radius=5, max_penalty=50.0)
        path, cost, visited = custom_dijkstra(grid, (0, 0), (19, 19))
        
        # Check that path stays away from the center defender node (10, 10)
        self.assertNotIn((10, 10), path)
        
    def test_unreachable_target(self):
        grid = GridGraph(width=10, height=10)
        # Block surrounding target (9,9)
        grid.add_obstacle(8, 9)
        grid.add_obstacle(9, 8)
        grid.add_obstacle(8, 8)
        path, cost, visited = custom_dijkstra(grid, (0, 0), (9, 9))
        self.assertIsNone(path)
        self.assertEqual(cost, float('inf'))


def run_benchmarks():
    """Run performance benchmarks across increasing grid dimensions."""
    grid_sizes = [10, 20, 30, 40, 50, 60, 80, 100]
    results = []

    print("Running performance benchmark suite...")
    for size in grid_sizes:
        nodes_count = size * size
        grid = GridGraph(width=size, height=size)
        
        # Add a couple of defenders
        grid.add_defender(row=size//2, col=size//2, radius=size//4, max_penalty=20.0)
        grid.add_defender(row=size//3, col=2*size//3, radius=size//5, max_penalty=15.0)

        start = (0, 0)
        target = (size - 1, size - 1)

        # 1. Custom Dijkstra Benchmark
        t0 = time.perf_counter()
        custom_path, custom_cost, visited = custom_dijkstra(grid, start, target)
        t1 = time.perf_counter()
        custom_time_ms = (t1 - t0) * 1000.0

        # 2. NetworkX Reference Benchmark
        G = grid_to_networkx(grid)
        t0 = time.perf_counter()
        nx_path = nx.dijkstra_path(G, start, target, weight='weight')
        nx_cost = nx.dijkstra_path_length(G, start, target, weight='weight')
        t1 = time.perf_counter()
        nx_time_ms = (t1 - t0) * 1000.0

        # Verify path cost accuracy
        cost_diff = abs(custom_cost - nx_cost)

        results.append({
            'grid_dim': size,
            'node_count': nodes_count,
            'custom_time_ms': custom_time_ms,
            'nx_time_ms': nx_time_ms,
            'custom_cost': custom_cost,
            'nx_cost': nx_cost,
            'cost_diff': cost_diff,
            'nodes_visited': visited
        })
        print(f"Grid {size}x{size} ({nodes_count} nodes): Custom={custom_time_ms:.2f}ms | NetworkX={nx_time_ms:.2f}ms | Cost Diff={cost_diff:.6f}")

    df = pd.DataFrame(results)
    df.to_csv('/workspace/scratch/benchmark_results.csv', index=False)
    print("Benchmark results saved to /workspace/scratch/benchmark_results.csv")
    return df


if __name__ == '__main__':
    print("=== Running Unit Tests ===")
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDijkstraEngine)
    runner = unittest.TextTestRunner(verbosity=2)
    test_result = runner.run(suite)
    
    if test_result.wasSuccessful():
        print("\nAll unit tests PASSED!")
        run_benchmarks()
    else:
        print("\nUnit tests failed!")
