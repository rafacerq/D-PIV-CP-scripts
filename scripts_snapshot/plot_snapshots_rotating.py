"""
Plot the snapshots of one case in the LABORATORY frame: the impeller rotates.

Positions, velocity vectors and the impeller image are rotated by 'angle'
about the impeller center (0, 0). The volute does not move.

Usage:
    python plot_snapshots_rotating.py <case_folder> [--every N]

Example:
    python plot_snapshots_rotating.py PIV_EPIC_v2/Water-Snapshots/test_RT_900rpm_2200_kgh --every 10

Figures: figures_rotating/<case>/snapshot_NNNNNN.png
"""
import argparse
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.transforms import Affine2D

from epic_tools import list_snapshots, case_name, read_info, rotate, background, color_and_arrow_scale

parser = argparse.ArgumentParser()
parser.add_argument('case_folder')
parser.add_argument('--every', type=int, default=1, help='plot one snapshot every N')
args = parser.parse_args()

case = case_name(args.case_folder)
files = list_snapshots(args.case_folder)
out_dir = os.path.join('figures_rotating', case)
os.makedirs(out_dir, exist_ok=True)

read_info(files[0])
vmax, scale = color_and_arrow_scale(files)
volute, blades, extent = background(np.load(files[0]))     # masks are the same in all files

for f in files[::args.every]:
    d = np.load(f)
    angle = float(d['angle'])

    # rotate the grid and the relative velocity W to the laboratory frame
    X, Y = rotate(d['X'], d['Y'], angle)
    U, V = rotate(d['U_rel'], d['V_rel'], angle)

    fig, ax = plt.subplots(figsize=(12, 7.5))
    ax.imshow(volute, origin='lower', extent=extent)
    ax.imshow(blades, origin='lower', extent=extent,
              transform=Affine2D().rotate_deg(angle) + ax.transData)   # rotate the impeller image
    q = ax.quiver(X, Y, U, V, np.hypot(U, V), cmap='viridis', clim=(0, vmax),
                  angles='xy', scale_units='xy', scale=scale, width=0.002)
    ax.plot([0, 0], [0, -80], 'b-', lw=2)     # angle = 0 -> a blade root lies on this line
    ax.plot(0, 0, 'r+', ms=12, mew=2)

    fig.colorbar(q, ax=ax, label='|W| [m/s]', shrink=0.85)
    ax.set_aspect('equal')
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[2], extent[3])
    ax.set_xlabel('x [mm]')
    ax.set_ylabel('y [mm]')
    ax.set_title(f"{case}   t = {float(d['timestamp']):.2f} ms   angle = {angle:.1f}°")

    name = os.path.basename(f).replace('results_complete_', 'snapshot_').replace('.npz', '.png')
    fig.savefig(os.path.join(out_dir, name), dpi=100, bbox_inches='tight')
    plt.close(fig)

print(f'{len(files[::args.every])} figures saved in {out_dir}')
