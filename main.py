"""
ND Robotic Football: Field Navigation & Route Pathfinding Engine
Main Application CLI & Playbook Simulator
"""

import sys
import time
from Bootstrap.dijkstra_grid import GridGraph, custom_dijkstra
from field_visualizer import plot_field_and_route

PLAYBOOK = {
    "1": {
        "name": "Slant Route vs. Linebacker Zone",
        "description": "Quick diagonal cut past mid-level linebacker coverage.",
        "start": (5, 20),
        "target": (28, 55),
        "defenders": [
            (18, 35, 7, 30.0),  # Inside linebacker
            (10, 50, 6, 20.0)   # Safety depth coverage
        ],
        "obstacles": []
    },
    "2": {
        "name": "Out Route vs. Press Cornerback",
        "description": "Vertical stem upfield followed by sharp break toward sideline.",
        "start": (5, 15),
        "target": (35, 5),
        "defenders": [
            (20, 15, 6, 40.0),  # Cornerback squatting on vertical stem
            (30, 20, 5, 15.0)   # Over-the-top safety
        ],
        "obstacles": []
    },
    "3": {
        "name": "Post Route vs. Cover 2 Safety Trap",
        "description": "Deep route splitting twin high safety coverage zones.",
        "start": (5, 25),
        "target": (45, 80),
        "defenders": [
            (35, 50, 8, 35.0),  # Left Safety
            (40, 75, 8, 35.0),  # Right Safety
            (20, 45, 5, 15.0)   # Middle Linebacker drop
        ],
        "obstacles": []
    },
    "4": {
        "name": "Screen Pass vs. Heavy Blitz",
        "description": "Receiver slips behind heavy blitzing defensive line to find open field.",
        "start": (5, 45),
        "target": (20, 75),
        "defenders": [
            (12, 35, 5, 50.0),  # Defensive Tackle Blitz
            (12, 45, 5, 50.0),  # Nose Tackle Blitz
            (12, 55, 5, 50.0),  # Defensive End Blitz
            (25, 60, 6, 25.0)   # Linebacker drop
        ],
        "obstacles": [(12, 40), (12, 50)]  # Blocked D-line collision nodes
    }
}


def run_play(play_key, save_image=True):
    """Executes a play call scenario from the playbook."""
    play = PLAYBOOK[play_key]
    print(f"\n==========================================")
    print(f"🏈 PLAY CALL: {play['name']}")
    print(f"Description: {play['description']}")
    print(f"==========================================")
    
    field = GridGraph(width=100, height=53)
    
    # Add defenders
    for dr, dc, radius, pen in play['defenders']:
        field.add_defender(dr, dc, radius, pen)
        
    # Add obstacles
    for r, c in play['obstacles']:
        field.add_obstacle(r, c)
        
    start = play['start']
    target = play['target']
    
    t0 = time.perf_counter()
    path, cost, visited = custom_dijkstra(field, start, target)
    t1 = time.perf_counter()
    exec_time_ms = (t1 - t0) * 1000.0
    
    if path:
        print(f"✅ Route Calculation Successful!")
        print(f"   • Total Route Steps (Nodes): {len(path)}")
        print(f"   • Total Weighted Path Cost:  {cost:.2f}")
        print(f"   • Nodes Expanded (Visited):  {visited}")
        print(f"   • Execution Speed:          {exec_time_ms:.3f} ms")
        print(f"   • Start Node:               {start}")
        print(f"   • Target Destination:       {target}")
        
        img_name = f"play_{play_key}_route.png"
        if save_image:
            plot_field_and_route(
                field, path, start, target,
                title=f"ND Football: {play['name']}",
                save_path=img_name
            )
            print(f"   • Visual Plot Generated:    {img_name}")
    else:
        print("❌ No valid route could be computed! Path is completely blocked.")
        
    return path, cost, visited


def print_menu():
    print("\n🏈 ND ROBOTIC FOOTBALL PATHFINDING ENGINE 🏈")
    print("--------------------------------------------")
    print("Select a Playbook Receiver Route to Simulate:")
    for key, play in PLAYBOOK.items():
        print(f" [{key}] {play['name']}")
    print(" [A] Run All Playbook Scenarios")
    print(" [Q] Quit Application")
    print("--------------------------------------------")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--all':
        print("Running all playbook scenarios non-interactively...")
        for key in PLAYBOOK:
            run_play(key, save_image=True)
        print("\nAll playbook simulations finished successfully!")
        return

    while True:
        print_menu()
        choice = input("Enter option (1-4, A, Q): ").strip().upper()
        
        if choice in PLAYBOOK:
            run_play(choice, save_image=True)
        elif choice == 'A':
            for key in PLAYBOOK:
                run_play(key, save_image=True)
        elif choice == 'Q':
            print("Exiting Pathfinding Engine. Go Irish 🍀!")
            break
        else:
            print("Invalid selection, please try again.")


if __name__ == '__main__':
    main()
