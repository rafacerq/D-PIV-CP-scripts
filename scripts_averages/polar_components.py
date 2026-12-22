"""
Radial and tangential velocity components of a mean field.

With the origin at the impeller center, each grid point has
    r     = sqrt(X^2 + Y^2)                      radius [mm]
    theta = arctan2(Y, X)                        angle from the +x axis, counter-clockwise [deg]
and the velocity (U, V) is projected on the radial and tangential directions:
    u_rad   =  U cos(theta) + V sin(theta)       > 0: outwards
    u_theta = -U sin(theta) + V cos(theta)       > 0: counter-clockwise
The impeller rotates clockwise, so u_theta < 0 means "in the direction of rotation".

Usage:
    python polar_components.py <case_folder> [--region impeller|complete|volute]

Example:
    python polar_components.py PIV_EPIC_v2/Water-Mean/test_900rpm_2200kgh_enc_00 --region complete

Figure: figures_polar/<case>_<region>.png
"""
import argparse
import glob
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser()
parser.add_argument('case_folder')
parser.add_argument('--region', default='impeller', choices=['impeller', 'complete', 'volute'])
args = parser.parse_args()

f = glob.glob(os.path.join(args.case_folder, f'*_{args.region}.npz'))[0]
d = np.load(f)
X, Y = d['X'], d['Y']
if args.region == 'impeller':
    U, V, kind = d['U_rel'], d['V_rel'], 'relative velocity W'
else:
    U, V, kind = d['U_abs'], d['V_abs'], 'absolute velocity'

# ---------------- polar coordinates and velocity components
r = np.hypot(X, Y)
theta = np.arctan2(Y, X)                       # [rad]
u_rad = U * np.cos(theta) + V * np.sin(theta)
u_theta = -U * np.sin(theta) + V * np.cos(theta)

# check: the magnitude does not change
assert np.allclose(np.hypot(u_rad, u_theta), np.hypot(U, V), equal_nan=True)

# ---------------- figure
inside = np.isfinite(U)                        # show r and theta only where there is data
lim = np.nanpercentile(np.abs([u_rad, u_theta]), 99)
panels = [(np.where(inside, r, np.nan), 'r [mm]', 'viridis', None, None),
          (np.where(inside, np.degrees(theta), np.nan), 'theta [deg]', 'twilight', -180, 180),
          (u_rad, 'u_rad [m/s]  (> 0 outwards)', 'RdBu_r', -lim, lim),
          (u_theta, 'u_theta [m/s]  (> 0 counter-clockwise)', 'RdBu_r', -lim, lim)]

background = np.where(d['img_mask'] == 0, 1.0, 0.6)
fig, axs = plt.subplots(1, 4, figsize=(26, 6.5), constrained_layout=True)
for ax, (field, label, cmap, vmin, vmax) in zip(axs, panels):
    ax.imshow(background, cmap='gray', vmin=0, vmax=1, origin='lower', extent=d['img_extent_mm'])
    pc = ax.pcolormesh(X, Y, field, cmap=cmap, vmin=vmin, vmax=vmax, shading='auto')
    fig.colorbar(pc, ax=ax, label=label, shrink=0.8)
    ax.set_title(label.split(' [')[0])
    ax.plot(0, 0, 'r+', ms=10, mew=2)
    ax.set_aspect('equal')
    ax.set_xlabel('x [mm]')
    ax.set_ylabel('y [mm]')
    if args.region == 'impeller':
        ax.set_xlim(-62, 62)
        ax.set_ylim(-62, 62)

case = os.path.basename(os.path.normpath(args.case_folder))
fig.suptitle(f"{case}  |  {args.region}: {kind}  |  {d['fluid']}, {d['rpm']:.0f} rpm, "
             f"{d['flow_rate_kgh']:.0f} kg/h, angle = {d['angle']:.0f}°")
os.makedirs('figures_polar', exist_ok=True)
out = os.path.join('figures_polar', f'{case}_{args.region}.png')
fig.savefig(out, dpi=80)
print('saved', out)
