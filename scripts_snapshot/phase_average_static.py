"""
Phase average of one case, shown in the IMPELLER frame (static impeller).

Same calculation as phase_average_rotating.py, but the result is plotted as
stored in the files (blade-fixed frame), without rotation.

Usage:
    python phase_average_static.py <case_folder> [--phase DEG] [--tol DEG]

Example:
    python phase_average_static.py PIV_EPIC_v2/Oil-Mean-and-Snapshots/testoil_RT_600rpm_900kgh --phase 0

Outputs: phase_average_static/<case>_phase_<phase>.npz and .png
"""
import argparse
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from epic_tools import (list_snapshots, case_name, background, select_snapshots,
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

os.makedirs('phase_average_static', exist_ok=True)
base = os.path.join('phase_average_static', f'{case}_phase_{args.phase:05.1f}')
save_phase_average(base + '.npz', files, stats, args.phase, tol, angles)

# ---------------- figure: fields as stored (impeller frame)
d = np.load(files[0])
_, blades, extent = background(d)
X, Y = d['X'], d['Y']
U, V = stats['U_rel'], stats['V_rel']
speed = np.hypot(U, V)
vmax = np.nanpercentile(speed, 99)
dx = X[0, 1] - X[0, 0]

fig, axs = plt.subplots(2, 3, figsize=(21, 12), constrained_layout=True)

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
    ax.imshow(blades, origin='lower', extent=extent)
    ax.plot(0, 0, 'r+', ms=10, mew=2)
    ax.set_aspect('equal')
    ax.set_xlim(-62, 62)
    ax.set_ylim(-62, 62)
    ax.set_xlabel('x [mm]  (impeller frame)')
    ax.set_ylabel('y [mm]  (impeller frame)')

fig.suptitle(f'{case}  |  phase average at angle = {args.phase:.1f} ± {tol:.2f}°  ({n} snapshots)'
             '  |  impeller frame')
fig.savefig(base + '.png', dpi=90)
plt.close(fig)
print(f'saved {base}.npz and {base}.png')
