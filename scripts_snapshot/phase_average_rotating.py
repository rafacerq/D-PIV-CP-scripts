"""
Phase average of one case, shown in the LABORATORY frame.

Uses the snapshots in which the impeller is at angle = phase (± tol), averages
them point by point (see epic_tools.phase_statistics) and plots the result with
the impeller rotated to that angle.

Usage:
    python phase_average_rotating.py <case_folder> [--phase DEG] [--tol DEG]

Example:
    python phase_average_rotating.py PIV_EPIC_v2/Oil-Mean-and-Snapshots/testoil_RT_600rpm_900kgh --phase 0

Outputs: phase_average_rotating/<case>_phase_<phase>.npz and .png
(the NPZ stores the fields on the impeller-frame grid, as in the snapshot files)
"""
import argparse
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.transforms import Affine2D

from epic_tools import (list_snapshots, case_name, rotate, background, select_snapshots,
                        phase_statistics, save_phase_average, phase_panels)

parser = argparse.ArgumentParser()
parser.add_argument('case_folder')
parser.add_argument('--phase', type=float, default=0.0, help='impeller angle [deg]')
parser.add_argument('--tol', type=float, default=None, help='half window [deg]')
args = parser.parse_args()

case = case_name(args.case_folder)
files, angles, tol = select_snapshots(list_snapshots(args.case_folder), args.phase, args.tol)
stats = phase_statistics(files)
n = len(files)
print(f'{case}: {n} snapshots with angle = {args.phase:.1f} ± {tol:.2f}°')

os.makedirs('phase_average_rotating', exist_ok=True)
base = os.path.join('phase_average_rotating', f'{case}_phase_{args.phase:05.1f}')
save_phase_average(base + '.npz', files, stats, args.phase, tol, angles)

# ---------------- figure: rotate everything to the impeller angle 'phase'
d = np.load(files[0])
volute, blades, extent = background(d)
X, Y = rotate(d['X'], d['Y'], args.phase)
U, V = rotate(stats['U_rel'], stats['V_rel'], args.phase)
speed = np.hypot(U, V)
vmax = np.nanpercentile(speed, 99)
dx = d['X'][0, 1] - d['X'][0, 0]

fig, axs = plt.subplots(2, 3, figsize=(21, 12), constrained_layout=True)
for ax in axs.flat:
    ax.imshow(volute, origin='lower', extent=extent)

# mean relative velocity W: colored arrows (one every two grid points)
ax = axs[0, 0]
s = (slice(None, None, 2), slice(None, None, 2))
q = ax.quiver(X[s], Y[s], U[s], V[s], speed[s], cmap='viridis', clim=(0, vmax),
              angles='xy', scale_units='xy', scale=vmax / (3 * dx), width=0.0025)
fig.colorbar(q, ax=ax, label='|W| [m/s]', shrink=0.8)
ax.set_title('mean relative velocity W')

# u', v', <u'v'>, COUNT, % interpolated
for ax, (label, field, cmap, vmin, vmax_) in zip(axs.flat[1:], phase_panels(stats, n)):
    field = np.where(stats['COUNT'] > 0, field, np.nan)
    pc = ax.pcolormesh(X, Y, field, cmap=cmap, vmin=vmin, vmax=vmax_, shading='auto')
    fig.colorbar(pc, ax=ax, label=label, shrink=0.8)
    ax.set_title(label.split(' [')[0])

for ax in axs.flat:
    ax.imshow(blades, origin='lower', extent=extent,
              transform=Affine2D().rotate_deg(args.phase) + ax.transData)
    ax.plot([0, 0], [0, -80], 'b-', lw=1.5)   # angle = 0 -> a blade root lies on this line
    ax.plot(0, 0, 'r+', ms=10, mew=2)
    ax.set_aspect('equal')
    ax.set_xlim(-62, 62)
    ax.set_ylim(-62, 62)
    ax.set_xlabel('x [mm]')
    ax.set_ylabel('y [mm]')

fig.suptitle(f'{case}  |  phase average at angle = {args.phase:.1f} ± {tol:.2f}°  ({n} snapshots)')
fig.savefig(base + '.png', dpi=90)
plt.close(fig)
print(f'saved {base}.npz and {base}.png')
