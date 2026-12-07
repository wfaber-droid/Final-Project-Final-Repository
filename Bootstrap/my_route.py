from dijkstra_grid import GridGraph, custom_dijkstra

# 1 Initialize field size (width x height)
 # Standard ND Robotic Football field dimensions: 100 x 53 field = GridGraph(width=100, height=53)
field = GridGraph(width=100, height=53)

field.add_defender(row=25, col=50, radius=8, max_penalty=25.0)
field.add_defender(row=35, col=70, radius=5, max_penalty=15.0)

#impassable obstacle 
field.add_obstacle(row=25, col=51)

#Set start coordinates and target
start_pos = (0, 0)
target_pos = (50, 99)

path, total_cost, nodes_visited = custom_dijkstra(field, start_pos, target_pos)

if path:
    print(f" Path Found!")
    print(f"Total Steps (nodes in route): {len(path)}") 
    print(f"Total Weighted Movement Cost: {total_cost:.2f}") 
    print(f"Nodes Visited during search: {nodes_visited}") 
    print(f"Start: {path[0]} -&gt; End: {path[-1]}") 
    print("\nFirst 5 steps along route:", path[:5])
else:
    print("No valid route found! Target is completely blocked.")