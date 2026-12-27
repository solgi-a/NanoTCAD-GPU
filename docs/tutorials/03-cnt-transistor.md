# 3. A nanotube transistor

[نسخهٔ فارسی](../fa/tutorials/03-cnt-transistor.md)

Goal: simulate a double-gate transistor and plot its transfer curve,
current against gate voltage.

The device is a 15 nm long (13,0) nanotube in SiO2. The first and last 5 nm
are doped and act as source and drain. Two gates cover the middle 5 nm.

```
            z = 0        5            10        15 nm
   x = +2               [  top gate  ]
                 SiO2
   x =  0    [ source  |   channel    |  drain   ]   nanotube
                 SiO2
   x = -2               [ bottom gate ]
```

## The script

It is a shortened version of
[demo/tutorial_idvgs.py](../../demo/tutorial_idvgs.py), with fewer voltages
and a stricter stopping condition. It runs for a few minutes, and longer on a
computer with few CPU cores.

```python
from NanoTCAD_ViDES import *

# 1. The channel
CNT = nanotube(13, 15)
CNT.Nmodes = 2                 # keep two modes (used with modespace, below)
CNT.mu2 = -0.1                 # drain voltage of 0.1 V

# 2. The grid: position, spacing, position, spacing, ...
x = nonuniformgrid(array([-2, 0.3, 0, 0.2, 2, 0.3]))
grid = grid3D(x, x, CNT.z, CNT.x, CNT.y, CNT.z)

# 3. Gates and oxide: xmin, xmax, ymin, ymax, zmin, zmax
top = gate("hex", 2, 2, -2, 2, 5, 10)
bottom = gate("hex", -2, -2, -2, 2, 5, 10)
SiO2 = region("hex", -2, 2, -2, 2, grid.gridz[0], grid.gridz[-1])
SiO2.eps = 3.9

# 4. Put them together and dope the ends
p = interface3D(grid, top, bottom, SiO2)
p.modespace = "yes"
box = [grid.xmin, grid.xmax, grid.ymin, grid.ymax]
dope_reservoir(grid, p, CNT, 5e-3, array(box + [0, 5]))
dope_reservoir(grid, p, CNT, 5e-3, array(box + [10, 15]))

# 5. Sweep the gate voltage
voltages = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
currents = []
for i, Vg in enumerate(voltages):
    for g in (top, bottom):
        g.Ef = -Vg
        set_gate(p, g)
    if i == 0:
        solve_init(grid, p, CNT)      # a good first guess
    p.normpoisson = 1e-1
    p.normd = 1e-3                    # stop when the potential changes < 1 mV
    solve_self_consistent(grid, p, CNT)
    currents.append(CNT.current())

for Vg, I in zip(voltages, currents):
    print("RESULT Vg = %.1f V   I = %.2e A" % (Vg, I))

semilogy(voltages, currents, "o-")
xlabel("Gate voltage (V)")
ylabel("Drain current (A)")
tight_layout()
savefig("transfer.png")

# 6. The potential along the tube at the last voltage
figure()
plot(CNT.z, p.Phi[grid.swap], ".")
xlabel("Position along the tube (nm)")
ylabel("Potential (V)")
savefig("potential.png")
```

![Transfer curve](../images/cnt_transfer.png)

## What to notice

- `grid.swap` lists the grid points that are atoms, so `p.Phi[grid.swap]` is
  the potential on the atoms.
- Each new voltage starts from the previous solution, which saves iterations.
- A positive gate voltage pulls the bands down in the channel, lowers the
  barrier between source and drain, and lets more current through.
- This device switches weakly: the current rises only about 20 times over
  0.5 V. The gate is just 5 nm long, so electrons can tunnel through the
  barrier. At 0 V nearly all of the current is tunnelling.
- `p.normd` decides how accurate the result is. The demo scripts use `5e-2`,
  which is quick but stops the loop early: here it gives currents 25-50% too low.
- A longer gate switches far better. With a 25 nm tube and a 15 nm gate, the
  current goes from about 4e-12 A at 0 V to 2e-6 A at 0.5 V.

Next: [4. Ribbons and your own Hamiltonian](04-ribbons-and-hamiltonians.md)
