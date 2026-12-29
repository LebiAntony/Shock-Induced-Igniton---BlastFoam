# Sample case: 23° wedge

Two-stage blastFoam case. `Allrun` runs the inert flow to 0.2 ms, then switches `type` in `constant/phaseProperties` to `reacting` and continues to 0.4 ms.

| | |
|---|---|
| Inlet | 3259.3 m/s at 23° to the wall, 300 K, 1 bar |
| Mixture | H₂:O₂ = 2:1 without N₂ (mass fractions 0.111 and 0.889) |
| Mach number | about 6.0 in this mixture (the same speed is Mach 8 in H₂-air) |
| Domain | 130 × 50 mm, wedge tip 30 mm from the inlet |
| Grid | 975 × 375, 0.13 mm cells |
| Wall | Slip |

```bash
./Allrun      # mesh, inert stage, reacting stage, reconstruction
./Allclean    # remove all results
```

`Allrun` uses `numberOfSubdomains` in `system/decomposeParDict` (16). Set it to your core count first. Fields are written every 1 µs, which takes about 20 GB over the full run; raise `writeInterval` in `system/controlDict` to save space.

## What to expect

The inert shock heats the gas to only about 845 K, which is too cold to ignite within the domain by the zero-dimensional estimate. The case is a reference for the setup. For ignition, use a steeper wedge.

## Changing the wedge angle or mixture

The wall is the bottom boundary and the flow comes in at the wedge angle, so a new angle needs no new mesh. This prints the values to enter in `0/U`, `0/H2`, `0/O2` and `0/N2`:

```bash
python scripts/wedge_conditions.py --wedge 26 --n2 3.76
```

| Wedge | H₂:O₂:N₂ | `0/U` (m/s) | H₂ / O₂ / N₂ mass fractions | Estimated ignition length |
|:---:|:---:|:---:|:---:|:---:|
| 26° | 2:1:3.76 | (2939.24 -1433.56 0) | 0.0285 / 0.2264 / 0.7451 | 6.5 mm |
| 29° | 2:1:3.76 | (2860.19 -1585.43 0) | 0.0285 / 0.2264 / 0.7451 | 1.3 mm |
| 35° | 2:1:3.76 | (2678.80 -1875.71 0) | 0.0285 / 0.2264 / 0.7451 | 0.26 mm |

All three are Mach 8 at 300 K and 1 bar. Refine the grid so that the ignition length spans many cells: the study used 28 µm cells at 26° and 29° and 9 µm at 35°, in much smaller domains.
