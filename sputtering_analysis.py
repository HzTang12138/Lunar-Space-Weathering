"""Stage 4: Reproduce sputtering-yield and elemental fractionation figures.

Usage: python stage4_analysis.py
Dependencies: numpy, matplotlib (no specialized simulation packages)
Source: Huang & Hirabayashi (2026), doi:10.1029/2025GL118718;
user-provided Lunar_Impact_Sputtering_Data.xlsx values transcribed as source_yields.csv.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
REGIONS = ["Pristine", "Crater wall", "Crater floor", "Ejecta"]
ELEMENTS = ["Fe", "Si", "O"]
STOICHIOMETRIC_ATOM_FRACTIONS = np.array([2/7, 1/7, 4/7], dtype=float) # Fe2SiO4

with (ROOT / "source_yields.csv").open(newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
assert [r["region"] for r in rows] == REGIONS
Y = np.array([[float(r[element]) for element in ELEMENTS] for r in rows])
assert Y.shape == (4, 3) and np.all(Y >= 0)

# f_i^sputter = Y_i / sum_j Y_j. E_i = f_i^sputter / x_i^fayalite
Y_total = Y.sum(axis=1)
f_sputter = Y / Y_total[:, None]
E = f_sputter / STOICHIOMETRIC_ATOM_FRACTIONS[None, :]

with (ROOT / "stage4_computed_results.csv").open("w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["region", "yield_Fe", "yield_Si", "yield_O", "sum_yields", "sputtered_Fe_fraction", "E_Fe", "E_Si", "E_O"])
    for region, y, tot, fractions, e in zip(REGIONS, Y, Y_total, f_sputter, E):
        writer.writerow([region, *[f"{v:.8f}" for v in y], f"{tot:.8f}", f"{fractions[0]:.8f}", *[f"{v:.8f}" for v in e]])

# Fig A1: directly reproduces the four surface-environment element yields
x = np.arange(len(REGIONS))
fig, ax = plt.subplots(figsize=(9.2, 5.4), layout="constrained")
bar_width = 0.23
for j, element in enumerate(ELEMENTS):
    ax.bar(x + (j-1)*bar_width, Y[:, j], width=bar_width, label=element)
ax.set_xticks(x, REGIONS)
ax.set_ylabel("Sputtering yield (atoms / incident ion)")
ax.set_title("Figure A1 | Elemental sputtering yields across surface environments")
ax.legend(title="Element")
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)
fig.savefig(ROOT / "Figure_A1_Sputtering_Yields.png", dpi=220)
plt.close(fig)

# Fig A2: our derived fractionation index, not a surface-abundance measurement
fig, ax = plt.subplots(figsize=(9.2, 5.4), layout="constrained")
for j, element in enumerate(ELEMENTS):
    ax.plot(x, E[:, j], marker="o", linewidth=2, label=element)
ax.axhline(1, linestyle="--", linewidth=1, color="gray", label="No fractionation (E=1)")
ax.set_xticks(x, REGIONS)
ax.set_ylabel("E = sputtered atomic fraction / initial atomic fraction")
ax.set_title("Figure A2 | Relative elemental fractionation of sputtered material")
ax.set_ylim(bottom=0)
ax.legend()
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)
fig.savefig(ROOT / "Figure_A2_Fractionation_Index.png", dpi=220)
plt.close(fig)

print("Stage 4 finished. Calculated Fe indices:")
for region, e in zip(REGIONS, E[:, 0]):
    print(f"  {region:14s}: {e:.4f}")
print("Outputs saved in", ROOT)
