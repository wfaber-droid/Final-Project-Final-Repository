"""
ND Robotic Football: Field Visualizer
Renders 2D football field grid, defender hazard coverage zones, and receiver path overlays using Matplotlib.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

def plot_field_and_route(grid, path, start, target, title="ND Robotic Football Route", save_path=None):
    """
    Renders a 2D football field with defenders and calculated route overlay.
    
    Parameters:
        grid (GridGraph): The grid graph containing dimensions and defenders.
        path (list): List of (row, col) tuples representing the route.
        start (tuple): (row, col) of robot starting position.
        target (tuple): (row, col) of receiver/pass target destination.
        title (str): Title for the plot.
        save_path (str): File path to save the output image.
    """
    fig, ax = plt.subplots(figsize=(12, 6.5))
    
    # 1. Draw Field Turf Background (Notre Dame Field Colors)
    ax.set_facecolor('#2e7d32')  # Dark field green
    
    # Field boundary
    ax.set_xlim(-2, grid.width + 2)
    ax.set_ylim(-2, grid.height + 2)
    
    # Outer white boundary line
    rect = patches.Rectangle((0, 0), grid.width, grid.height, linewidth=2, edgecolor='white', facecolor='none')
    ax.add_patch(rect)
    
    # 2. Draw Yard Lines & Hash Mark Indicators
    for col in range(10, grid.width, 10):
        ax.axvline(x=col, color='white', linestyle='--', alpha=0.5, linewidth=1)
        # Yard line text (e.g., 10, 20, 30, 40, 50, 40, 30, 20, 10)
        yard_num = col if col <= 50 else 100 - col
        ax.text(col, 2, f"{yard_num}", color='white', fontsize=9, fontweight='bold', ha='center', alpha=0.7)
        ax.text(col, grid.height - 3, f"{yard_num}", color='white', fontsize=9, fontweight='bold', ha='center', alpha=0.7)
        
    # End zones (Left = 0..10, Right = 90..100 if standard field, or grid ends)
    ez_left = patches.Rectangle((0, 0), 10, grid.height, color='#1b5e20', alpha=0.6)
    ez_right = patches.Rectangle((grid.width - 10, 0), 10, grid.height, color='#1b5e20', alpha=0.6)
    ax.add_patch(ez_left)
    ax.add_patch(ez_right)
    ax.text(5, grid.height / 2, "ND ENDZONE", color='#c99700', fontsize=11, fontweight='bold', ha='center', va='center', rotation=90, alpha=0.8)
    ax.text(grid.width - 5, grid.height / 2, "TARGET ZONE", color='#c99700', fontsize=11, fontweight='bold', ha='center', va='center', rotation=270, alpha=0.8)

    # 3. Draw Defenders and Penalty Coverage Rings
    for dr, dc, radius, max_pen in grid.defenders:
        # Outer hazard zone circle
        defender_zone = patches.Circle((dc, dr), radius, color='#d32f2f', alpha=0.25, linestyle=':', linewidth=1.5)
        ax.add_patch(defender_zone)
        
        # Inner high-hazard core
        inner_zone = patches.Circle((dc, dr), radius * 0.4, color='#b71c1c', alpha=0.4)
        ax.add_patch(inner_zone)
        
        # Defender position marker
        ax.plot(dc, dr, marker='X', markersize=9, color='#d32f2f', markeredgecolor='black', markeredgewidth=1)
        ax.text(dc, dr + radius + 1.2, f"Defender (P={max_pen:.0f})", color='#ffcdd2', fontsize=8, fontweight='bold', ha='center')

    # 4. Draw Obstacles (if any)
    for r, c in grid.blocked_nodes:
        obs = patches.Rectangle((c - 0.5, r - 0.5), 1, 1, color='black', alpha=0.8)
        ax.add_patch(obs)

    # 5. Draw Receiver Route Path Overlay
    if path:
        cols = [c for r, c in path]
        rows = [r for r, c in path]
        
        # Plot route line (Gold #FFD700 for Notre Dame Gold)
        ax.plot(cols, rows, color='#FFD700', linewidth=3.5, linestyle='-', label='Dijkstra Optimal Route', zorder=4)
        
        # Waypoint nodes
        ax.scatter(cols[::max(1, len(cols)//15)], rows[::max(1, len(rows)//15)], color='#FFC107', s=20, zorder=5)

    # 6. Mark Start (Robot) & Target (Receiver)
    sr, sc = start
    tr, tc = target
    ax.plot(sc, sr, marker='o', markersize=12, color='#2196F3', markeredgecolor='white', markeredgewidth=2, label='Start (QB/Robot)', zorder=6)
    ax.plot(tc, tr, marker='*', markersize=16, color='#FF9800', markeredgecolor='white', markeredgewidth=1.5, label='Pass Target', zorder=6)

    # Titles and Legends
    ax.set_title(title, fontsize=13, fontweight='bold', color='#ffffff', pad=12)
    ax.set_xlabel("Field Width (Yard Columns)", fontsize=10, color='white')
    ax.set_ylabel("Field Height (Yard Rows)", fontsize=10, color='white')
    ax.tick_params(colors='white')
    ax.grid(False)
    
    # Legend
    legend = ax.legend(loc='upper right', facecolor='#004d40', edgecolor='white', labelcolor='white', fontsize=9)
    legend.get_frame().set_alpha(0.85)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"Field visualization saved to {save_path}")
    plt.close()
