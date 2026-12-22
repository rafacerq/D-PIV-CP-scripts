"""
Small helper functions shared by the example scripts.

Snapshot files (results_complete_NNNNNN.npz) store all fields in the impeller
(blade-fixed) frame, with the origin (0, 0) at the impeller center:
    - "static" view:   plot the fields as stored (the impeller does not move)
    - "rotating" view: rotate positions and vectors by 'angle' about (0, 0)
                       to see them in the laboratory frame
"""
import glob
import json
import os
import warnings

import numpy as np


def list_snapshots(case_folder):
    """Sorted list of the snapshot files of one case."""
    return sorted(glob.glob(os.path.join(case_folder, 'results_complete_*.npz')))


def case_name(case_folder):
    return os.path.basename(os.path.normpath(case_folder))


def read_info(file):
    """Print the metadata stored in a snapshot file."""
    d = np.load(file)
    units = json.loads(str(d['units']))          # units of every field (JSON text)
    print(f"fluid: {d['fluid']}   rotation: {d['rpm']:.0f} rpm ({d['omega_rad_s']:.2f} rad/s)   "
          f"flow rate: {d['flow_rate_kgh']:.0f} kg/h   sampling: {d['fs_hz']:.0f} Hz")
    print('units:', units)
    print('angle convention:', d['angle_convention'])


def rotate(x, y, theta_deg):
    """Rotate points (or vector components) counter-clockwise by theta_deg."""
    t = np.deg2rad(theta_deg)
    return np.cos(t) * x - np.sin(t) * y, np.sin(t) * x + np.cos(t) * y


def background(d):
    """
    Two RGB(A) images for imshow(..., extent=extent):
        volute - fluid (and impeller disc) in white, walls in light gray
        blades - impeller blades and hub in dark gray, transparent elsewhere
    """
    extent = d['img_extent_mm']                   # [x_min, x_max, y_min, y_max] in mm
    rows, cols = d['img_mask_imp'].shape
    x = np.linspace(extent[0], extent[1], cols)
    y = np.linspace(extent[2], extent[3], rows)
    r = np.hypot(*np.meshgrid(x, y))              # distance to the impeller center

    imp_fluid = d['img_mask_imp'] == 0            # 0 = fluid, 255 = solid
    impeller = r <= r[imp_fluid].max() + 0.5      # impeller disc

    volute = np.where((d['img_mask_full'] == 0) | impeller, 1.0, 0.85)
    volute = np.dstack([volute] * 3)

    blades = np.zeros((rows, cols, 4))
    blades[impeller & ~imp_fluid] = (0.45, 0.45, 0.45, 1.0)
    return volute, blades, extent


def color_and_arrow_scale(files):
    """Common color limit and arrow scale (|W| = vmax -> arrow 2 grid cells long)."""
    speeds = []
    for f in files:
        d = np.load(f)
        s = np.hypot(d['U_rel'], d['V_rel'])
        speeds.append(s[np.isfinite(s)])
    vmax = np.percentile(np.concatenate(speeds), 99)
    dx = d['X'][0, 1] - d['X'][0, 0]              # grid spacing [mm]
    return vmax, vmax / (2 * dx)


# ----------------------------------------------------------------------------
# Phase average
# ----------------------------------------------------------------------------

def select_snapshots(files, phase, tol=None):
    """
    Files whose angle is within tol degrees of 'phase' (circular distance).
    Default tol: half of the angle swept between two snapshots, so that each
    impeller revolution contributes about one snapshot.
    """
    d = np.load(files[0])
    if tol is None:
        step = float(d['rpm']) * 360 / 60 / float(d['fs_hz'])   # degrees per snapshot
        tol = step / 2
    selected, angles = [], []
    for f in files:
        angle = float(np.load(f)['angle'])
        if abs((angle - phase + 180) % 360 - 180) <= tol:
            selected.append(f)
            angles.append(angle)
    return selected, np.array(angles), tol


def phase_statistics(files):
    """
    Point-by-point statistics over the selected snapshots, using only valid
    vectors (MASK_PIV != 4). All snapshots are on the same blade-fixed grid,
    so no interpolation is needed. 1/N (population) normalization.
    """
    U = np.array([np.load(f)['U_rel'] for f in files])          # shape (N, ny, nx)
    V = np.array([np.load(f)['V_rel'] for f in files])
    mask = np.array([np.load(f)['MASK_PIV'] for f in files])

    valid = mask != 4                                            # 4 = masked (NaN)
    with np.errstate(invalid='ignore'), warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)          # points with no data -> NaN
        U_mean = np.nanmean(np.where(valid, U, np.nan), axis=0)
        V_mean = np.nanmean(np.where(valid, V, np.nan), axis=0)
        u = U - U_mean                                           # fluctuations u', v'
        v = V - V_mean
        uu = np.nanmean(u * u, axis=0)
        vv = np.nanmean(v * v, axis=0)
        uv = np.nanmean(u * v, axis=0)

    # absolute velocity = relative velocity + Omega x r (clockwise rotation)
    d = np.load(files[0])
    w = float(d['omega_rad_s'])
    return dict(U_rel=U_mean, V_rel=V_mean,
                U_abs=U_mean + w * d['Y'] / 1000,               # X, Y in mm -> m
                V_abs=V_mean - w * d['X'] / 1000,
                u_rms=np.sqrt(uu), v_rms=np.sqrt(vv),
                uu=uu, vv=vv, uv=uv,
                COUNT=valid.sum(axis=0),                         # valid vectors per point
                COUNT_interp=(mask == 16).sum(axis=0))           # of which interpolated


def save_phase_average(path, files, stats, phase, tol, angles):
    """Save the phase-averaged fields and metadata to an NPZ file."""
    d = np.load(files[0])
    units = {'X': 'mm', 'Y': 'mm', 'U_rel': 'm/s', 'V_rel': 'm/s', 'U_abs': 'm/s',
             'V_abs': 'm/s', 'u_rms': 'm/s', 'v_rms': 'm/s', 'uu': 'm2/s2', 'vv': 'm2/s2',
             'uv': 'm2/s2', 'COUNT': '-', 'COUNT_interp': '-', 'phase_deg': 'deg',
             'tol_deg': 'deg', 'angles_deg': 'deg', 'rpm': 'rpm', 'flow_rate_kgh': 'kg/h'}
    np.savez_compressed(
        path, X=d['X'], Y=d['Y'], **stats,
        n_snapshots=len(files), phase_deg=phase, tol_deg=tol, angles_deg=angles,
        files=np.array([os.path.basename(f) for f in files]),
        rpm=d['rpm'], fluid=d['fluid'], flow_rate_kgh=d['flow_rate_kgh'],
        units=np.array(json.dumps(units)))


def phase_panels(stats, n_snapshots):
    """(title, field, colormap, vmin, vmax) of the scalar panels of the figure."""
    with np.errstate(invalid='ignore', divide='ignore'):
        interp_pct = 100 * stats['COUNT_interp'] / stats['COUNT']
    uv_lim = np.nanpercentile(np.abs(stats['uv']), 99)
    return [
        ("u' [m/s]", stats['u_rms'], 'viridis', 0, np.nanpercentile(stats['u_rms'], 99)),
        ("v' [m/s]", stats['v_rms'], 'viridis', 0, np.nanpercentile(stats['v_rms'], 99)),
        ("<u'v'> [m²/s²]", stats['uv'], 'RdBu_r', -uv_lim, uv_lim),
        ('COUNT (valid vectors) [-]', stats['COUNT'], 'magma', 0, n_snapshots),
        ('interpolated vectors [%]', interp_pct, 'magma', 0, 20),
    ]
