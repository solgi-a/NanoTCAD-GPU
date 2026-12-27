# 5. Two-dimensional materials

[نسخهٔ فارسی](../fa/tutorials/05-2d-materials.md)

Goal: simulate a sheet that is wide in one direction.

A wide sheet repeats across its width, so the code solves one narrow strip
for many transverse wave vectors *k* and adds them up. This changes two things:

- You choose the range and step of *k*: `kmin`, `kmax`, `dk`.
- Transmission is per metre of width, and current is in A/m.

## Graphene

```python
from NanoTCAD_ViDES import *

FLAKE = graphene(5)            # 5 nm long
kF = 2 * pi / (3 * sqrt(3) * FLAKE.acc)            # where the bands touch
FLAKE.dk = 0.02
FLAKE.kmin = kF - 1
FLAKE.kmax = kF + 1
FLAKE.Elower = -0.5
FLAKE.Eupper = 0.5
FLAKE.dE = 0.02
FLAKE.charge_T()

n = int(round((FLAKE.Eupper - FLAKE.Elower) / FLAKE.dE))
plot(FLAKE.E[:n], FLAKE.T[:n])
xlabel("Energy (eV)")
ylabel("Transmission per metre")
savefig("graphene_transmission.png")
print("RESULT", FLAKE.E[n - 5], FLAKE.T[n - 5])
```

Graphene has no gap, so the transmission forms a "V" instead of a flat region
at zero. The small kinks come from the finite step `dk`.
The curve follows the theoretical value per unit of width, T = 2|E| / (πħv), with
ħv = 1.5 × 0.144 nm × 2.7 eV.

## TMD transistors

[module_TMD.py](../../module_TMD.py) describes a transition-metal
dichalcogenide with a 1.78 eV gap. The full transistor,
[demo/tutorial_TMD.py](../../demo/tutorial_TMD.py), follows the same five steps
as tutorial 3, with these differences:

| Nanotube | 2D sheet |
|---|---|
| `grid3D`, `interface3D` | `grid2D`, `interface2D` |
| boxes have x, y and z limits | boxes have x and y limits |
| transport along z | transport along y |

A sweep over voltage, *k* and energy adds up to many solves, so these scripts
run for a long time. Start with one or two voltages and a coarse `dk`. This is
also where a GPU helps: see the [full reference](../full-reference.md#gpu-acceleration-cuda).

Back to the [list of tutorials](README.md)
