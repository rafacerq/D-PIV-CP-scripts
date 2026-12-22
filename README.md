# D-PIV-CP – example scripts

This repository provides short Python scripts to load, visualize and post-process the
**D-PIV-CP** dataset (<https://doi.org/10.25824/redu/7D9GEC>): planar PIV velocity fields
measured in a transparent centrifugal pump with a seven-channel radial impeller, operating
with single-phase water or mineral oil at different rotational speeds, flow rates, impeller
angular positions and axial measurement planes.

The scripts are intentionally simple, so they can serve as a starting point for other
analyses (e.g. CFD validation, reduced-order and data-driven models).

## Installation

```bash
pip install -r requirements.txt
```

Download the NPZ files from the dataset record (<https://doi.org/10.25824/redu/7D9GEC>).
In the examples below, `DATA` is the folder where the dataset was extracted.

The scripts read the NPZ files of the dataset.

## Time-resolved instantaneous fields – `scripts_snapshot/`

Each file `results_complete_NNNNNN.npz` is one velocity field (700 Hz), stored in the
impeller (blade-fixed) frame with the origin at the impeller center.

| script | what it does |
|---|---|
| `plot_snapshots_rotating.py` | plots the fields in the laboratory frame (the impeller rotates by `angle`) |
| `plot_snapshots_static.py` | plots the fields as stored (static impeller) |
| `phase_average_rotating.py` | phase average at a given angle: mean velocity, u′, v′, ⟨u′v′⟩, COUNT (NPZ + figure, laboratory frame) |
| `phase_average_static.py` | same calculation, figure in the impeller frame |
| `probe_values.py` | time series of the velocity at a point (x, y) of a blade channel (CSV + figure) |
| `epic_tools.py` | small helper functions used by the scripts above |

```bash
cd scripts_snapshot
python plot_snapshots_rotating.py DATA/Water-Snapshots/test_RT_900rpm_2200_kgh --every 10
python phase_average_rotating.py  DATA/Oil-Mean-and-Snapshots/testoil_RT_600rpm_900kgh --phase 0
python probe_values.py            DATA/Water-Snapshots/test_RT_900rpm_2200_kgh 0 -40
```

## Encoder-synchronized ensemble-averaged fields – `scripts_averages/`

Each case folder `<case>_enc_NN` contains up to three files: `_complete` (volute + impeller,
absolute velocity), `_volute` (absolute velocity) and `_impeller` (relative velocity W).
Fields are in the laboratory frame, origin at the impeller center, with the impeller fixed
at the encoder angle `angle`.

| script | what it does |
|---|---|
| `plot_mean_fields.py` | plots mean velocity, U, V, u′, v′, Reynolds shear stress, COUNT and valid-vector ratio |
| `polar_components.py` | computes r, θ, radial and tangential velocity components and plots them |

```bash
cd scripts_averages
python plot_mean_fields.py  DATA/Water-Mean/test_900rpm_2200kgh_enc_00
python polar_components.py  DATA/Water-Mean/test_900rpm_2200kgh_enc_00 --region complete
```

## Conventions

The full list of variables (shape, type, unit and description) is in
[`DATA_DICTIONARY.md`](DATA_DICTIONARY.md).

- `X`, `Y` in mm, origin at the impeller center, x to the right, y upwards.
- The impeller rotates clockwise. The meaning of `angle` is given in the text field
  `angle_convention` stored in every NPZ file.
- Units of all fields are stored as a JSON text in the field `units`:
  `json.loads(str(np.load(file)['units']))`.
- Invalid values are `NaN`.

## Acknowledgements

We gratefully acknowledge the support of EPIC - Energy Production Innovation Center, hosted by
the University of Campinas (UNICAMP) and sponsored by FAPESP – The São Paulo Research Foundation
(Process Number 2017/15736-3). We also thank FAPESP for providing the PIV system used in this
research through the Multi-User Equipment program (Process Number 2019/20870-6). We acknowledge
the support and funding from Equinor Brazil and the support of ANP (Brazil's National Oil,
Natural Gas and Biofuels Agency) through the R&D levy regulation. The acknowledgments are also
extended to Center for Energy and Petroleum Studies (CEPETRO), School of Mechanical Engineering
(FEM), and Artificial Lift and Flow Assurance Research Group (ALFA).

## AI assistance

The scripts were updated, and this documentation was written, with the support of Claude
(Anthropic). All code and text were reviewed by the authors.

## License

The scripts are distributed under the
[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)
(see `LICENSE`): they can be used, modified and shared for noncommercial purposes, but not sold
or used commercially. The data are distributed under the license stated in the dataset record.

## Citation

If you use the dataset or these scripts, please cite the data descriptor and the dataset
record (<https://doi.org/10.25824/redu/7D9GEC>).
