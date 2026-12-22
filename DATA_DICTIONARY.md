# Data dictionary

All files are NumPy `.npz` archives. Load them with `d = np.load(file)` and read a variable
with `d['X']`. Text variables are stored as NumPy strings: use `str(d['fluid'])`.
Units of every variable are also stored in each file as a JSON text:
`json.loads(str(d['units']))`.

General conventions:

- `X`, `Y` in mm, origin at the impeller center, x to the right, y upwards.
- The impeller rotates clockwise.
- Invalid values are `NaN`.
- Image masks: `0` = fluid, `255` = solid. Place them with `img_extent_mm`
  (e.g. `plt.imshow(img, origin='lower', extent=d['img_extent_mm'])`).
- The definition of `angle = 0` and of the frames of reference is given in the text
  variable `angle_convention` of each file.

## Time-resolved instantaneous fields

Files: `<case>/results_complete_NNNNNN.npz`, one file per velocity field.
Grid size (ny, nx): 66 × 106 (water) and 99 × 159 (mineral oil). Images: 1600 × 2560 pixels.
Velocity fields are stored in the impeller (blade-fixed) frame.

| variable | shape | dtype | unit | description |
|---|---|---|---|---|
| `X`, `Y` | (ny, nx) | float64 | mm | grid coordinates, impeller frame |
| `U_rel`, `V_rel` | (ny, nx) | float64 | m/s | relative velocity W (impeller frame) |
| `U_abs`, `V_abs` | (ny, nx) | float64 | m/s | absolute velocity, U = W + Ω × r, components in the impeller frame |
| `MASK_PIV` | (ny, nx) | uint8 | – | vector flag: 0 valid, 1 rejected, 4 masked (NaN), 16 interpolated |
| `img_mask_full` | (1600, 2560) | uint8 | – | volute walls, laboratory frame |
| `img_mask_imp` | (1600, 2560) | uint8 | – | impeller blades and hub, impeller frame |
| `img_extent_mm` | (4,) | float64 | mm | image limits [x_min, x_max, y_min, y_max] |
| `angle` | scalar | float64 | deg | angular position of the impeller |
| `timestamp` | scalar | float64 | ms | time of the field, n / `fs_hz` |
| `rpm` | scalar | float64 | rpm | rotational speed |
| `omega_rad_s` | scalar | float64 | rad/s | angular speed Ω |
| `fluid` | scalar | str | – | `'water'` or `'mineral oil'` |
| `flow_rate_kgh` | scalar | float64 | kg/h | nominal mass flow rate |
| `fs_hz` | scalar | float64 | Hz | acquisition frequency |
| `units` | scalar | str (JSON) | – | unit of each variable |
| `angle_convention` | scalar | str | – | origin, axes, rotation direction, angle reference, frames, mask codes |

To see a field in the laboratory frame, rotate positions and vectors counter-clockwise by
`angle` about (0, 0) (see `scripts_snapshot/plot_snapshots_rotating.py`).

## Encoder-synchronized ensemble-averaged fields

Files: `<case>_enc_NN/<case>_enc_NN_<region>.npz`, where `NN` is the encoder angle and
`<region>` is:

- `complete` – volute and impeller passages, absolute velocity
- `volute` – volute only, absolute velocity
- `impeller` – impeller passages only, relative velocity W

Grid size (ny, nx): 66 × 106 (water) and 99 × 159 (mineral oil). Images: 1600 × 2560 pixels.
Fields are in the laboratory frame, with the impeller fixed at `angle` in every image.

| variable | shape | dtype | unit | description |
|---|---|---|---|---|
| `X`, `Y` | (ny, nx) | float64 | mm | grid coordinates, laboratory frame |
| `U_abs`, `V_abs` | (ny, nx) | float64 | m/s | mean absolute velocity (`complete` and `volute` files) |
| `U_rel`, `V_rel` | (ny, nx) | float64 | m/s | mean relative velocity W (`impeller` files) |
| `u_rms`, `v_rms` | (ny, nx) | float64 | m/s | √⟨u′u′⟩ and √⟨v′v′⟩, 1/N normalization |
| `uv` | (ny, nx) | float64 | m²/s² | Reynolds shear correlation ⟨u′v′⟩, 1/N normalization (all subsets except Water-Mean) |
| `uv_rms_abs` | (ny, nx) | float64 | m²/s² | √⟨(u′v′)²⟩, rms of the product u′v′, sign not available (Water-Mean only) |
| `COUNT` | (ny, nx) | int32 | – | number of valid vectors averaged at each point |
| `MASK_geom` | (ny, nx) | uint8 | – | 0 inside the region, 255 outside |
| `img_mask` | (1600, 2560) | uint8 | – | image mask of the region |
| `img_extent_mm` | (4,) | float64 | mm | image limits [x_min, x_max, y_min, y_max] |
| `region` | scalar | str | – | `'complete'`, `'volute'` or `'impeller'` |
| `angle` | scalar | float64 | deg | nominal encoder angle (0, 10, 20 or 30) |
| `rpm` | scalar | float64 | rpm | rotational speed |
| `omega_rad_s` | scalar | float64 | rad/s | angular speed Ω |
| `fluid` | scalar | str | – | `'water'` or `'mineral oil'` |
| `flow_rate_kgh` | scalar | float64 | kg/h | nominal mass flow rate |
| `axial_position` | scalar | str | – | measurement plane: `'mid'`, `'hub'` or `'shroud'` |
| `z_mm` | scalar | float64 | mm | plane position from the impeller mid-height: 0 (mid), −3 (hub), +3 (shroud) |
| `n_images` | scalar | int64 | – | number of image pairs acquired (maximum possible `COUNT`) |
| `units` | scalar | str (JSON) | – | unit and definition of each variable |
| `angle_convention` | scalar | str | – | angle reference and frames of reference |
