"""
Time series of the velocity at one point of the impeller (static impeller frame).

Give a point (x, y) in mm in the impeller frame (origin at the impeller center,
as in the snapshot files). The nearest grid point is used. Because the frame
rotates with the impeller, the point stays in the same place of the blade
channel during the whole sequence.

Usage:
    python probe_values.py <case_folder> <x_mm> <y_mm>

Example:
    python probe_values.py PIV_EPIC_v2/Water-Snapshots/test_RT_900rpm_2200_kgh 0 -40

Outputs (in probes/):
    <case>_x<x>_y<y>.csv   one line per snapshot:
                           file, timestamp_ms, angle_deg, U_rel, V_rel, U_abs, V_abs, MASK_PIV
                           (velocities in m/s; empty value = no data, MASK_PIV = 4)
    <case>_x<x>_y<y>.png   location of the point and the time series
"""
import argparse
import csv
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from epic_tools import list_snapshots, case_name, background

parser = argparse.ArgumentParser()
parser.add_argument('case_folder')
parser.add_argument('x', type=float, help='x [mm], impeller frame')
parser.add_argument('y', type=float, help='y [mm], impeller frame')
args = parser.parse_args()

case = case_name(args.case_folder)
files = list_snapshots(args.case_folder)

# nearest grid point
d = np.load(files[0])
i, j = np.unravel_index(np.argmin(np.hypot(d['X'] - args.x, d['Y'] - args.y)), d['X'].shape)
x, y = float(d['X'][i, j]), float(d['Y'][i, j])
print(f'{case}: requested ({args.x}, {args.y}) mm -> grid point ({x:.2f}, {y:.2f}) mm')

# read the value at that point in every snapshot
rows = []
for f in files:
    s = np.load(f)
    rows.append([os.path.basename(f), float(s['timestamp']), float(s['angle']),
                 s['U_rel'][i, j], s['V_rel'][i, j], s['U_abs'][i, j], s['V_abs'][i, j],
                 int(s['MASK_PIV'][i, j])])
t = np.array([r[1] for r in rows])
U_rel = np.array([r[3] for r in rows])
V_rel = np.array([r[4] for r in rows])
valid = np.isfinite(U_rel)
print(f'{valid.sum()} of {len(files)} snapshots have data at this point')
if not valid.any():
    print('warning: no data here - is the point inside a blade channel?')

# save the CSV (NaN written as an empty value)
os.makedirs('probes', exist_ok=True)
base = os.path.join('probes', f'{case}_x{x:.1f}_y{y:.1f}')
with open(base + '.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['file', 'timestamp_ms', 'angle_deg', 'U_rel_m_s', 'V_rel_m_s',
                'U_abs_m_s', 'V_abs_m_s', 'MASK_PIV'])
    for r in rows:
        w.writerow(r[:3] + ['' if np.isnan(v) else f'{v:.6f}' for v in r[3:7]] + [r[7]])

# figure: where the point is, and the time series
_, blades, extent = background(d)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={'width_ratios': [1, 2]})
ax1.imshow(blades, origin='lower', extent=extent)
ax1.plot(x, y, 'ro', ms=8)
ax1.set_aspect('equal')
ax1.set_xlim(-62, 62)
ax1.set_ylim(-62, 62)
ax1.set_xlabel('x [mm]  (impeller frame)')
ax1.set_ylabel('y [mm]  (impeller frame)')
ax1.set_title(f'probe at ({x:.1f}, {y:.1f}) mm')

ax2.plot(t, U_rel, '.-', lw=0.8, ms=3, label='U_rel')
ax2.plot(t, V_rel, '.-', lw=0.8, ms=3, label='V_rel')
ax2.set_xlabel('t [ms]')
ax2.set_ylabel('relative velocity [m/s]')
ax2.legend()
ax2.grid(alpha=0.3)
ax2.set_title(case)
fig.tight_layout()
fig.savefig(base + '.png', dpi=90)
plt.close(fig)
print(f'saved {base}.csv and {base}.png')
