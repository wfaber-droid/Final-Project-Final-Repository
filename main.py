"""
ND Robotic Football: Field Navigation & Route Pathfinding Engine
Main Application CLI & Playbook Simulator with Interactive Defender Placement
"""

import sys
import time
import numpy as np
from Bootstrap.dijkstra_grid import GridGraph, custom_dijkstra
from field_visualizer import plot_field_and_route
from bezier_smoothing import extract_waypoints, generate_bezier_trajectory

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


def run_play_config(name, description, start, target, defenders, obstacles, save_image=True, img_filename="custom_play_route.png"):
    """Executes pathfinding and Bézier trajectory smoothing for a given configuration."""
    print(f"\n==========================================")
    print(f"🏈 SIMULATING: {name}")
    print(f"Description: {description}")
    print(f"==========================================")
    
    field = GridGraph(width=100, height=53)
    
    # Add defenders
    for dr, dc, radius, pen in defenders:
        field.add_defender(int(dr), int(dc), float(radius), float(pen))
        
    # Add obstacles
    for r, c in obstacles:
        field.add_obstacle(int(r), int(c))
        
    t0 = time.perf_counter()
    path, cost, visited = custom_dijkstra(field, start, target)
    t1 = time.perf_counter()
    exec_time_ms = (t1 - t0) * 1000.0
    
    if path:
        waypoints = extract_waypoints(path)
        bezier_pts = generate_bezier_trajectory(path, samples_per_segment=25)
        
        print(f"✅ Route Calculation & Trajectory Smoothing Successful!")
        print(f"   • Discrete Grid Steps (Nodes): {len(path)}")
        print(f"   • Key Turn Waypoints:        {len(waypoints)}")
        print(f"   • Smoothed Bezier Points:    {len(bezier_pts)}")
        print(f"   • Total Weighted Path Cost:  {cost:.2f}")
        print(f"   • Nodes Expanded (Visited):  {visited}")
        print(f"   • Execution Speed:          {exec_time_ms:.3f} ms")
        print(f"   • Start Node:               {start}")
        print(f"   • Target Destination:       {target}")
        print(f"   • Active Defenders:         {len(defenders)}")
        
        if save_image:
            plot_field_and_route(
                field, path, start, target,
                title=f"ND Football: {name}",
                save_path=img_filename
            )
            print(f"   • Visual Plot Generated:    {img_filename}")
    else:
        print("❌ No valid route could be computed! Path is completely blocked by defenders/obstacles.")
        
    return path, cost, visited


def run_preset_play(play_key, save_image=True):
    """Runs a preset playbook scenario."""
    play = PLAYBOOK[play_key]
    img_name = f"play_{play_key}_bezier_route.png"
    return run_play_config(
        name=play['name'],
        description=play['description'],
        start=play['start'],
        target=play['target'],
        defenders=play['defenders'],
        obstacles=play['obstacles'],
        save_image=save_image,
        img_filename=img_name
    )


def interactive_custom_builder():
    """Allows user to interactively place defenders, change start/target, and run pathfinder."""
    print("\n----------------------------------------------------")
    print("🛠️  INTERACTIVE DEFENDER & FIELD SCENARIO BUILDER")
    print("----------------------------------------------------")
    print("Field Dimensions: 100 yard width (0..99) x 53 yard height (0..52)")
    
    # 1. Start Position
    try:
        s_str = input("Enter Start Position (row, col) [default 5, 20]: ").strip()
        if s_str:
            sr, sc = map(int, s_str.replace(',', ' ').split())
            start = (sr, sc)
        else:
            start = (5, 20)
    except Exception:
        print("Invalid input! Using default start (5, 20).")
        start = (5, 20)

    # 2. Target Position
    try:
        t_str = input("Enter Pass Target Position (row, col) [default 45, 80]: ").strip()
        if t_str:
            tr, tc = map(int, t_str.replace(',', ' ').split())
            target = (tr, tc)
        else:
            target = (45, 80)
    except Exception:
        print("Invalid input! Using default target (45, 80).")
        target = (45, 80)

    # 3. Defender List Management
    defenders = []
    
    print("\n--- Defender Placement Setup ---")
    while True:
        print(f"\nCurrent Defenders ({len(defenders)} active):")
        if not defenders:
            print("  (None placed yet)")
        else:
            for idx, (dr, dc, rad, pen) in enumerate(defenders, 1):
                print(f"  [{idx}] Row={dr}, Col={dc}, Radius={rad} yards, Max Penalty={pen}")

        print("\nOptions: [A] Add Defender | [R] Remove Defender | [P] Use Preset Defense Scheme | [D] Done & Calculate Route")
        action = input("Select choice (A/R/P/D): ").strip().upper()

        if action == 'A':
            try:
                d_input = input("Enter Defender (row, col, radius, max_penalty) e.g., '25, 50, 7, 30': ").strip()
                dr, dc, rad, pen = map(float, d_input.replace(',', ' ').split())
                defenders.append((int(dr), int(dc), float(rad), float(pen)))
                print(f"✅ Added Defender {len(defenders)} at Row={int(dr)}, Col={int(dc)}.")
            except Exception:
                print("⚠️ Invalid format! Please enter 4 numbers separated by commas or spaces.")
        
        elif action == 'R':
            if not defenders:
                print("No defenders to remove!")
                continue
            try:
                rem_idx = int(input(f"Enter defender number to remove (1-{len(defenders)}): ").strip())
                if 1 <= rem_idx <= len(defenders):
                    removed = defenders.pop(rem_idx - 1)
                    print(f"Removed Defender {rem_idx}.")
                else:
                    print("Invalid index.")
            except Exception:
                print("Invalid input.")

        elif action == 'P':
            print("Preset Defensive Schemes:")
            print("  1. Cover 2 Twin High Safety (2 Safeties)")
            print("  2. Heavy Blitz (3 D-Linemen + 1 Linebacker)")
            print("  3. Nickel Coverage (1 CB, 2 LBs, 1 Safety)")
            p_choice = input("Select preset (1-3): ").strip()
            if p_choice == '1':
                defenders = [(35, 50, 8, 35.0), (40, 75, 8, 35.0)]
            elif p_choice == '2':
                defenders = [(12, 35, 5, 50.0), (12, 45, 5, 50.0), (12, 55, 5, 50.0), (25, 60, 6, 25.0)]
            elif p_choice == '3':
                defenders = [(15, 20, 6, 30.0), (22, 35, 7, 25.0), (25, 50, 7, 25.0), (38, 65, 8, 35.0)]
            else:
                print("Invalid choice.")
            print(f"Loaded preset scheme with {len(defenders)} defenders.")

        elif action == 'D':
            break

    # 4. Calculate Route & Save Visual Plot
    play_name = "Custom User-Designed Scenario"
    desc = f"Custom route from {start} to {target} with {len(defenders)} defenders."
    run_play_config(
        name=play_name,
        description=desc,
        start=start,
        target=target,
        defenders=defenders,
        obstacles=[],
        save_image=True,
        img_filename="custom_scenario_bezier_route.png"
    )


def interactive_modify_preset():
    """Allows user to pick an existing playbook play and modify defender positions."""
    print("\n----------------------------------------------------")
    print("✏️  MODIFY DEFENDERS ON EXISTING PLAYBOOK ROUTE")
    print("----------------------------------------------------")
    for key, play in PLAYBOOK.items():
        print(f" [{key}] {play['name']}")
    
    choice = input("Select play to modify (1-4): ").strip()
    if choice not in PLAYBOOK:
        print("Invalid selection.")
        return

    play = PLAYBOOK[choice]
    defenders = list(play['defenders'])
    start = play['start']
    target = play['target']

    print(f"\nModifying Play: {play['name']}")
    print(f"Current Defenders ({len(defenders)}):")
    for idx, (dr, dc, rad, pen) in enumerate(defenders, 1):
        print(f"  [{idx}] Row={dr}, Col={dc}, Radius={rad}, Penalty={pen}")

    print("\nActions: [1] Add New Defender | [2] Move Defender | [3] Remove Defender")
    mod_act = input("Select action (1-3): ").strip()

    if mod_act == '1':
        try:
            d_input = input("Enter New Defender (row, col, radius, max_penalty): ").strip()
            dr, dc, rad, pen = map(float, d_input.replace(',', ' ').split())
            defenders.append((int(dr), int(dc), float(rad), float(pen)))
            print("✅ Added defender.")
        except Exception:
            print("Invalid input format.")

    elif mod_act == '2':
        try:
            m_idx = int(input(f"Enter defender index to move (1-{len(defenders)}): ").strip())
            if 1 <= m_idx <= len(defenders):
                new_coords = input("Enter new (row, col) e.g., '22, 40': ").strip()
                new_r, new_c = map(int, new_coords.replace(',', ' ').split())
                old_dr, old_dc, rad, pen = defenders[m_idx - 1]
                defenders[m_idx - 1] = (new_r, new_c, rad, pen)
                print(f"✅ Shifted Defender {m_idx} from ({old_dr}, {old_dc}) to ({new_r}, {new_c}).")
        except Exception:
            print("Invalid input.")

    elif mod_act == '3':
        try:
            r_idx = int(input(f"Enter defender index to remove (1-{len(defenders)}): ").strip())
            if 1 <= r_idx <= len(defenders):
                defenders.pop(r_idx - 1)
                print(f"✅ Removed defender {r_idx}.")
        except Exception:
            print("Invalid input.")

    # Run updated play
    mod_title = f"{play['name']} (Modified Defenders)"
    mod_desc = f"Modified playbook route with {len(defenders)} active defenders."
    img_out = f"play_{choice}_modified_route.png"
    run_play_config(
        name=mod_title,
        description=mod_desc,
        start=start,
        target=target,
        defenders=defenders,
        obstacles=play['obstacles'],
        save_image=True,
        img_filename=img_out
    )


def print_menu():
    print("\n🏈 ND ROBOTIC FOOTBALL PATHFINDING ENGINE 🏈")
    print("--------------------------------------------")
    print("Select an option:")
    for key, play in PLAYBOOK.items():
        print(f" [{key}] Preset Play: {play['name']}")
    print(" [A] Run All Preset Playbook Scenarios")
    print(" [C] Custom Interactive Field & Defender Builder")
    print(" [M] Modify Defenders on an Existing Playbook Route")
    print(" [Q] Quit Application")
    print("--------------------------------------------")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--all':
        print("Running all playbook scenarios non-interactively...")
        for key in PLAYBOOK:
            run_preset_play(key, save_image=True)
        print("\nAll playbook simulations finished successfully!")
        return

    while True:
        print_menu()
        choice = input("Enter option (1-4, A, C, M, Q): ").strip().upper()
        
        if choice in PLAYBOOK:
            run_preset_play(choice, save_image=True)
        elif choice == 'A':
            for key in PLAYBOOK:
                run_preset_play(key, save_image=True)
        elif choice == 'C':
            interactive_custom_builder()
        elif choice == 'M':
            interactive_modify_preset()
        elif choice == 'Q':
            print("Exiting Pathfinding Engine. Go Irish 🍀!")
            break
        else:
            print("Invalid selection, please try again.")


if __name__ == '__main__':
    main()
