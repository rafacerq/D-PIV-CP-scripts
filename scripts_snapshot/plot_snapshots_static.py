"""
Plot the snapshots of one case in the IMPELLER frame: the impeller is static.

The fields are plotted exactly as stored in the files (blade-fixed frame).
Only the impeller is drawn; the volute would rotate in this view.

Usage:
    python plot_snapshots_static.py <case_folder> [--every N]

Example:
    python plot_snapshots_static.py PIV_EPIC_v2/Water-Snapshots/test_RT_900rpm_2200_kgh --every 10

Figures: figures_static/<case>/snapshot_NNNNNN.png
"""
import argparse
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from epic_tools import list_snapshots, case_name, read_info, background, color_and_arrow_scale

parser = argparse.ArgumentParser()
parser.add_argument('case_folder')
parser.add_argument('--every', type=int, default=1, help='plot one snapshot every N')
args = parser.parse_args()

case = case_name(args.case_folder)
files = list_snapshots(args.case_folder)
out_dir = os.path.join('figures_static', case)
os.makedirs(out_dir, exist_ok=True)

read_info(files[0])
vmax, scale = color_and_arrow_scale(files)
volute, blades, extent = background(np.load(files[0]))     # masks are the same in all files

for f in files[::args.every]:
    d = np.load(f)
    X, Y = d['X'], d['Y']
    U, V = d['U_rel'], d['V_rel']             # relative velocity W, as stored

    fig, ax = plt.subplots(figsize=(9, 8))
    ax.imshow(blades, origin='lower', extent=extent)
    q = ax.quiver(X, Y, U, V, np.hypot(U, V), cmap='viridis', clim=(0, vmax),
                  angles='xy', scale_units='xy', scale=scale, width=0.0025)
    ax.plot(0, 0, 'r+', ms=12, mew=2)

    fig.colorbar(q, ax=ax, label='|W| [m/s]', shrink=0.85)
    ax.set_aspect('equal')
    ax.set_xlim(-62, 62)
    ax.set_ylim(-62, 62)
    ax.set_xlabel('x [mm]  (impeller frame)')
    ax.set_ylabel('y [mm]  (impeller frame)')
    ax.set_title(f"{case}\nt = {float(d['timestamp']):.2f} ms   angle = {float(d['angle']):.1f}°")

    name = os.path.basename(f).replace('results_complete_', 'snapshot_').replace('.npz', '.png')
    fig.savefig(os.path.join(out_dir, name), dpi=100, bbox_inches='tight')
    plt.close(fig)

print(f'{len(files[::args.every])} figures saved in {out_dir}')
