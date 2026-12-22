"""
Plot the phase-locked mean fields of one case.

Each case folder (<case>_enc_NN) has up to three files:
    <case>_enc_NN_complete.npz   volute + impeller passages, absolute velocity (U_abs, V_abs)
    <case>_enc_NN_volute.npz     volute only,                absolute velocity (U_abs, V_abs)
    <case>_enc_NN_impeller.npz   impeller passages only,     relative velocity (U_rel, V_rel)
(oil at 900 rpm: impeller file only)

All fields are in the laboratory frame, origin (0, 0) at the impeller center.
The impeller is fixed at the angle 'angle' in every image, so nothing has to be rotated.

Usage:
    python plot_mean_fields.py <case_folder>

Example:
    python plot_mean_fields.py PIV_EPIC_v2/Water-Mean/test_900rpm_2200kgh_enc_00

Figures: figures_mean/<case>_<region>.png
"""
import argparse
import glob
import json
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# reference line of angle = 0 (see 'angle_convention' in the files):
#   water: a blade root lies on the negative y axis
#   oil:   a blade tip is at (-9, -55) mm, close to the tip of the volute tongue;
#          the line goes from the impeller center to that blade tip
REFERENCE_LINE = {'water': ([0, 0], [0, -80]),
                  'mineral oil': ([0, -9], [0, -55])}

parser = argparse.ArgumentParser()
parser.add_argument('case_folder')
args = parser.parse_args()

os.makedirs('figures_mean', exist_ok=True)

for f in sorted(glob.glob(os.path.join(args.case_folder, '*.npz'))):
    d = np.load(f)
    units = json.loads(str(d['units']))
    region = str(d['region'])
    print(f"{os.path.basename(f)}: {d['fluid']}, {d['rpm']:.0f} rpm, {d['flow_rate_kgh']:.0f} kg/h, "
          f"angle = {d['angle']:.0f}°, plane = {d['axial_position']} (z = {d['z_mm']:+.0f} mm), "
          f"{d['n_images']} images")

    X, Y = d['X'], d['Y']
    if region == 'impeller':                       # relative velocity W
        U, V, name = d['U_rel'], d['V_rel'], '|W|'
    else:                                          # absolute velocity
        U, V, name = d['U_abs'], d['V_abs'], '|U|'
    speed = np.hypot(U, V)

    # Reynolds shear stress: <u'v'>, or sqrt(<(u'v')^2>) in the Water-Mean files
    uv_key = 'uv' if 'uv' in d.files else 'uv_rms_abs'
    uv = d[uv_key]
    uv_lim = np.nanpercentile(np.abs(uv), 99)
    uv_cmap, uv_vmin = ('RdBu_r', -uv_lim) if uv_key == 'uv' else ('viridis', 0)

    # background image: fluid in white, solid parts in gray
    background = np.where(d['img_mask'] == 0, 1.0, 0.6)
    extent = d['img_extent_mm']

    #          field                    title                                   colorbar label        colormap   vmin     vmax
    vlim = np.nanpercentile(np.abs([U, V]), 99)
    c = 'rel' if region == 'impeller' else 'abs'
    panels = [(speed,                  f'mean velocity {name}',                f'{name} [m/s]',      'viridis', 0,       np.nanpercentile(speed, 99)),
              (U,                      f'U_{c}: x component',                  f'U_{c} [m/s]',       'RdBu_r',  -vlim,   vlim),
              (V,                      f'V_{c}: y component',                  f'V_{c} [m/s]',       'RdBu_r',  -vlim,   vlim),
              (d['u_rms'],             "u' = sqrt(<u'u'>)",                    "u' [m/s]",           'viridis', 0,       np.nanpercentile(d['u_rms'], 99)),
              (d['v_rms'],             "v' = sqrt(<v'v'>)",                    "v' [m/s]",           'viridis', 0,       np.nanpercentile(d['v_rms'], 99)),
              (uv,                     units['definitions'][uv_key],           f'{uv_key} [m²/s²]',  uv_cmap,   uv_vmin, uv_lim),
              (d['COUNT'],             'COUNT: valid vectors per point',       'COUNT [-]',          'magma',   0,       int(d['n_images'])),
              (100 * d['COUNT'] / d['n_images'], 'valid vectors / n_images',   '[%]',                'magma',   0,       100)]
    panels = [panels[i] for i in (0, 1, 2, 6, 3, 4, 5, 7)]       # row 1: |U|, U, V, COUNT; row 2: u', v', uv, %

    fig, axs = plt.subplots(2, 4, figsize=(27, 10), constrained_layout=True)
    for ax, (field, title, label, cmap, vmin, vmax) in zip(axs.flat, panels):
        ax.imshow(background, cmap='gray', vmin=0, vmax=1, origin='lower', extent=extent)
        if title.startswith('COUNT') or label == '[%]':
            field = np.where(d['MASK_geom'] == 0, field, np.nan)   # show COUNT only inside the region
        pc = ax.pcolormesh(X, Y, field, cmap=cmap, vmin=vmin, vmax=vmax, shading='auto')
        fig.colorbar(pc, ax=ax, label=label, shrink=0.85)
        ax.set_title(title)

    # mean velocity vectors on the first panel (one every two grid points)
    s = (slice(None, None, 2), slice(None, None, 2))
    axs[0, 0].quiver(X[s], Y[s], U[s], V[s], color='k', width=0.0015)

    for ax in axs.flat:
        ax.plot(0, 0, 'r+', ms=10, mew=2)          # impeller center
        if region == 'complete':
            ax.plot(*REFERENCE_LINE[str(d['fluid'])], 'b-', lw=1.5)
        if region == 'impeller':                   # zoom on the impeller
            ax.set_xlim(-62, 62)
            ax.set_ylim(-62, 62)
        ax.set_aspect('equal')
        ax.set_xlabel('x [mm]')
        ax.set_ylabel('y [mm]')

    case = os.path.basename(os.path.normpath(args.case_folder))
    fig.suptitle(f"{case}  |  {region}  |  {d['fluid']}, {d['rpm']:.0f} rpm, {d['flow_rate_kgh']:.0f} kg/h, "
                 f"angle = {d['angle']:.0f}°, plane {d['axial_position']}, {d['n_images']} images")
    out = os.path.join('figures_mean', f'{case}_{region}.png')
    fig.savefig(out, dpi=80)
    plt.close(fig)
    print('   saved', out)
