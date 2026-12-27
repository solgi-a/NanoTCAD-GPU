# 2. Concepts and conventions

[نسخهٔ فارسی](../fa/tutorials/02-concepts.md)

Goal: know what the simulator computes, and what its numbers mean.

## The two equations

**Transport (NEGF).** The channel is described by a tight-binding
Hamiltonian *H*, and each contact by a self-energy Σ. At every energy *E*
the code computes the Green's function

G(E) = [ (E + iη) I − H − Σ_S − Σ_D ]⁻¹

which gives the transmission *T(E)* and the charge on every atom. The current
follows from the Landauer formula

I = (2q/h) ∫ T(E) [ f_S(E) − f_D(E) ] dE

where f_S and f_D are the Fermi functions of the source and the drain.

**Electrostatics (Poisson).** Charge, doping and gate voltages set the
electrostatic potential in and around the channel.

Each needs the other's answer: the potential enters *H*, and the charge enters
Poisson's equation. `solve_self_consistent` alternates between them until the
potential stops changing.

```
potential --> NEGF --> charge --> Poisson --> new potential --> repeat
```

## Two ways to run

| You want | Call |
|---|---|
| Transport for a potential you choose | set `channel.Phi`, then `channel.charge_T()` |
| A real device with gates | build a grid and an interface, then `solve_self_consistent(...)` |

## Units and signs

| Quantity | Name in the code | Unit and sign |
|---|---|---|
| Length | all coordinates | nm |
| Energy | `E`, `mu1`, `mu2`, `Ef` | eV |
| Potential | `Phi` | V; **positive `Phi` moves the bands down** |
| Charge | `charge` | in units of *q*, per atom; electrons are negative. For 2D sheets, also per metre of width |
| Source, drain Fermi level | `mu1`, `mu2` | a drain voltage *V* is `mu2 = -V` |
| Gate Fermi level | `gate.Ef` | a gate voltage *V* is `Ef = -V` |
| Current, tubes and ribbons | `current()` | A |
| Current, 2D sheets | `current()` | A/m, per unit of width |

The minus signs are there because these are energies of electrons, which have
negative charge.

The solver's log always prints the current as "A/m". For nanotubes and
nanoribbons the value is really in A.

## Settings you will use

| Setting | Meaning |
|---|---|
| `channel.Elower`, `Eupper` | energy window; chosen automatically if you leave them alone |
| `channel.dE` | energy step (eV); smaller is more accurate and slower |
| `channel.eta` | the small number η above |
| `channel.Temp` | temperature (K) |
| `interface.normpoisson` | tolerance of the Poisson solver |
| `interface.normd` | the self-consistent loop stops when no potential changes by more than this (V) |
| `interface.underel` | damping from 0 to 1; raise it if the loop oscillates |
| `interface.modespace = "yes"` | nanotubes only: keep the lowest `channel.Nmodes` modes, which is much faster |

## The sign convention in practice

```python
from NanoTCAD_ViDES import *

CNT = nanotube(13, 6)
for shift in (0.0, 0.3):
    CNT.Phi = shift * ones(CNT.n * CNT.Nc)
    CNT.Elower = -1
    CNT.Eupper = 1
    CNT.charge_T()
    gap = CNT.E[CNT.T < 0.5]
    print("Phi =", shift, "V: gap from", gap.min(), "to", gap.max(), "eV")
```

The gap moves down by 0.3 eV.

Next: [3. A nanotube transistor](03-cnt-transistor.md)
