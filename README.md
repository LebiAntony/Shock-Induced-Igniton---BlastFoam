# Shock-Induced Ignition on a Wedge with blastFoam

![blastFoam 6.2](https://img.shields.io/badge/blastFoam-6.2-C8501E) ![OpenFOAM 9](https://img.shields.io/badge/OpenFOAM-9-1F5A99) ![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-555)

A supersonic hydrogen-oxygen-nitrogen stream hits a wedge. The oblique shock heats the gas, the gas ignites a short distance downstream, and the heat release turns the shock into an oblique detonation. This is the process behind oblique detonation engines, and it is closely related to ignition in rotating detonation engines (RDEs). The repository holds a sample blastFoam case, the analytical checks, the results and the full report.

![Temperature field on the 26° wedge: steady inert shock, then ignition and oblique detonation](media/wedge_26deg_temperature.gif)

*Temperature on the 26° wedge, in wedge-aligned axes. The inert flow settles into a steady oblique shock, then chemistry is switched on. [Full video, including the start-up transient](media/wedge_26deg_temperature.mp4).*

## What was studied

- **Wedge angle:** 26°, 29° and 35° with H₂:O₂:N₂ = 2:1:3.76
- **Nitrogen dilution:** H₂:O₂:N₂ = 2:1:n with n = 2, 3, 5 and 7 on the 26° wedge
- **Checks:** inert shock angles against the θ-β-M relation; ignition lengths and detonation angles against Li, Kailasanath & Oran (1994)

## Results

![Summary of the wedge-angle and nitrogen studies](figures/summary.png)

| Wedge angle | Inert shock angle, CFD / theory | Induction length, CFD | Induction length, Li et al. |
|:---:|:---:|:---:|:---:|
| 26° | 35.0° / 34.0° | 2.00 mm | 2.06 mm |
| 29° | 38.7° / 37.9° | 1.60 mm | 1.00 mm |
| 35° | 46.6° / 46.4° | 0.40 mm | 0.27 mm |

- Inert shock angles agree within 3 % with the θ-β-M relation at Mach 8.
- A steeper wedge gives a stronger shock and earlier ignition.
- Reacting wave angles are 12 to 15 % below the reference at 26° and 29°.
- More nitrogen lowers the detonation angle, from 46.9° at n = 2 to about 40.5° at n = 7.

## Numerical setup

Conditions of the study, as given in the report:

| | |
|---|---|
| Solver | `blastFoam` 6.2 on OpenFOAM 9 |
| Equations | Compressible, inviscid (slip wall), multi-species, unsteady |
| Chemistry | Finite-rate H₂/O₂, Ó Conaire et al. (2004), 10 species |
| Inflow | Mach 8, 300 K, 101325 Pa |
| Initial field | Air at rest, 300 K, 101325 Pa |
| Numerics | HLLC flux, MUSCL van Leer reconstruction, RK4SSP time integration (from the sample case) |
| Time step | Adaptive, max Courant number 0.5 |
| Parallel | 8 subdomains |

| Wedge angle | Domain | Cell size | Grid |
|:---:|:---:|:---:|:---:|
| 26° | 10 × 4 mm | 28 µm | 357 × 143 |
| 29° | 9.5 × 5 mm | 28 µm | 340 × 179 |
| 35° | 4 × 5 mm | 9 µm | 445 × 555 |

Each case runs in two stages. The inert stage establishes the oblique shock, and the reacting stage restarts from that field with chemistry on.

## Repository layout

```
cases/      Sample blastFoam case (23° wedge)
mechanism/  H2/O2 mechanism of the case, converted for Cantera
scripts/    Shock relations, inlet values and ignition length, plots
data/       Values behind the plots, with their sources
figures/    Generated figures
media/      Animation of the 26° case
docs/       Full project report (PDF)
```

## Run it

### Simulations

blastFoam 6.x is built against [OpenFOAM 9](https://openfoam.org/version/9) (the openfoam.org release). With OpenFOAM 9 installed and sourced:

```bash
mkdir -p $HOME/OpenFOAM && cd $HOME/OpenFOAM
git clone --branch v6.2.0 https://github.com/synthetik-technologies/blastfoam.git
cd blastfoam
echo "source $HOME/OpenFOAM/blastfoam/etc/bashrc" >> $HOME/.bashrc
source $HOME/.bashrc
./Allwmake -j
```

Open a new terminal, then:

```bash
cd cases/wedge_23deg
./Allrun
```

The [case README](cases/wedge_23deg/README.md) covers the settings, what to expect and how to change the wedge angle or mixture.

### Analytical scripts

```bash
pip install -r requirements.txt
python scripts/oblique_shock.py                  # constant-gamma shock relations used in the report
python scripts/wedge_conditions.py --wedge 26    # inlet values and expected ignition length
python scripts/plot_results.py                   # redraws figures/summary.png
```

## Limitations

- CFD induction lengths were read along lines at different heights above the wall (0.1, 0.2 and 0.01 mm) and measured from the wedge tip. The shock crosses each line at a different distance from the tip, so the lengths are not strictly like for like.
- The grid was limited by run time (about 48 h on 8 cores per case). At 29° and 35° the shock and the heat release show up as a single temperature rise in the sampled profiles, which a finer grid might separate.
- The reference uses a two-step global reaction and this study uses detailed kinetics, so some difference in ignition length is expected.
- The nitrogen study compares a 26° wedge here with a 23° wedge in the reference.
- Ignition length is very sensitive to the temperature behind the shock. With temperature-dependent heat capacities, a zero-dimensional estimate at the stated conditions gives 6.5, 1.3 and 0.26 mm. The 26° CFD value is much shorter than that, and the difference is not yet explained.
- The SDToolbox lengths in Table 9 of the report are not repeated here. They assume a constant heat capacity ratio across the shock and use the gas constant of air to compute velocity.

## References

1. C. Li, K. Kailasanath, E. S. Oran, "Detonation structures behind oblique shocks," *Physics of Fluids* 6(4), 1600-1611, 1994. [doi:10.1063/1.868273](https://doi.org/10.1063/1.868273)
2. M. Ó Conaire, H. J. Curran, J. M. Simmie, W. J. Pitz, C. K. Westbrook, "A comprehensive modeling study of hydrogen oxidation," *International Journal of Chemical Kinetics* 36(11), 603-622, 2004.
3. J. Heylmun, P. Vonk, T. Brewer, *blastFoam 6.0 User Guide*, Synthetik Applied Technologies. [Repository](https://github.com/synthetik-technologies/blastfoam)
4. [Shock and Detonation Toolbox](https://shepherd.caltech.edu/EDL/PublicResources/sdt/), Explosion Dynamics Laboratory, Caltech.

## Author

**Lebi Antony Joseph**. Project carried out at ISAE-ENSMA under Prof. Florent Virot, 2026. The full write-up is in [docs/report.pdf](docs/report.pdf).

Code and case files are released under the [GPL-3.0](LICENSE), the license of OpenFOAM and blastFoam. The report is not covered by that license.
