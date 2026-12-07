"""
ND Robotic Football: Field Navigation & Route Pathfinding Engine
Bootstrap Subproject: Custom Weighted Grid Graph & Dijkstra's Algorithm Engine
"""

import math
import heapq
import time

class MinHeap:
    """
    Custom Min-Heap implementation for Dijkstra's Algorithm.
    Stores entries: [priority, count, item]
    Supports push, pop, and update operations with tie-breaking.
    """
    def __init__(self):
        self.heap = []
        self.entry_finder = {}
        self.REMOVED = '<removed-item>'
        self.counter = 0

    def push(self, item, priority):
        """Add a new item or update the priority of an existing item."""
        if item in self.entry_finder:
            self.remove_item(item)
        self.counter += 1
        entry = [priority, self.counter, item]
        self.entry_finder[item] = entry
        heapq.heappush(self.heap, entry)

    def remove_item(self, item):
        """Mark an existing item as REMOVED."""
        entry = self.entry_finder.pop(item, None)
        if entry:
            entry[2] = self.REMOVED

    def pop(self):
        """Remove and return the lowest priority item (priority, item)."""
        while self.heap:
            priority, count, item = heapq.heappop(self.heap)
            if item != self.REMOVED:
                del self.entry_finder[item]
                return priority, item
        raise KeyError('pop from an empty min heap')

    def is_empty(self):
        return not bool(self.entry_finder)


class GridGraph:
    """
    Represents a robotic football field as a weighted grid graph.
    Field dimensions: width (columns) x height (rows).
    Supports base movement costs, defender penalty zones, and turn penalties.
    """
    def __init__(self, width=100, height=53):
        self.width = width
        self.height = height
        self.defenders = []  # List of (r, c, radius, penalty_cost)
        self.blocked_nodes = set()

    def add_defender(self, row, col, radius=3, max_penalty=10.0):
        """Add a defender creating a concentric penalty zone on the field."""
        self.defenders.append((row, col, radius, max_penalty))

    def add_obstacle(self, row, col):
        """Block a grid node entirely."""
        self.blocked_nodes.add((row, col))

    def get_cost(self, r, c):
        """Calculate terrain movement cost at node (r, c) including defender penalty zones."""
        if (r, c) in self.blocked_nodes:
            return float('inf')
        
        base_cost = 1.0
        penalty = 0.0
        for dr, dc, radius, max_pen in self.defenders:
            dist = math.hypot(r - dr, c - dc)
            if dist <= radius:
                # Linear drop-off penalty closer to the defender
                penalty += max_pen * (1.0 - (dist / radius))
        return base_cost + penalty

    def get_neighbors(self, r, c):
        """Get 8-directional valid neighboring nodes and step costs."""
        directions = [
            (-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),  # Orthogonal
            (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)),        # Diagonal
            (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2))
        ]
        neighbors = []
        for dr, dc, weight_multiplier in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.height and 0 <= nc < self.width:
                node_cost = self.get_cost(nr, nc)
                if node_cost < float('inf'):
                    neighbors.append(((nr, nc), weight_multiplier * node_cost))
        return neighbors


def custom_dijkstra(graph, start, target):
    """
    Custom implementation of Dijkstra's Algorithm using MinHeap.
    Returns: (path, total_cost, nodes_visited_count)
    """
    pq = MinHeap()
    distances = {start: 0.0}
    predecessors = {start: None}
    pq.push(start, 0.0)
    
    nodes_visited = 0

    while not pq.is_empty():
        current_dist, current_node = pq.pop()
        nodes_visited += 1

        if current_node == target:
            break

        if current_dist > distances.get(current_node, float('inf')):
            continue

        r, c = current_node
        for neighbor, edge_weight in graph.get_neighbors(r, c):
            new_dist = current_dist + edge_weight
            if new_dist < distances.get(neighbor, float('inf')):
                distances[neighbor] = new_dist
                predecessors[neighbor] = current_node
                pq.push(neighbor, new_dist)

    if target not in distances:
        return None, float('inf'), nodes_visited

    # Reconstruct path
    path = []
    curr = target
    while curr is not None:
        path.append(curr)
        curr = predecessors[curr]
    path.reverse()

    return path, distances[target], nodes_visited


if __name__ == '__main__':
    grid = GridGraph(width=20, height=20)
    grid.add_defender(row=10, col=10, radius=5, max_penalty=15.0)
    
    start_node = (0, 0)
    target_node = (19, 19)
    
    t0 = time.perf_counter()
    path, cost, visited = custom_dijkstra(grid, start_node, target_node)
    t1 = time.perf_counter()
    
    print(f"Path length (nodes): {len(path)}")
    print(f"Total path cost: {cost:.2f}")
    print(f"Nodes visited: {visited}")
    print(f"Execution time: {(t1 - t0)*1000:.3f} ms")
