# 4. Ribbons and your own Hamiltonian

[نسخهٔ فارسی](../fa/tutorials/04-ribbons-and-hamiltonians.md)

Goal: use a graphene nanoribbon, then describe a material of your own.

## A graphene nanoribbon

```python
from NanoTCAD_ViDES import *

GNR = nanoribbon(6, 5)         # 12 atomic rows, 1.37 nm wide, 4.9 nm long
GNR.Elower = -2
GNR.Eupper = 2
GNR.dE = 0.01
GNR.charge_T()

print("Band gap (eV):", GNR.gap())
plot(GNR.E, GNR.T)
xlabel("Energy (eV)")
ylabel("Transmission")
savefig("gnr_transmission.png")
```

The first argument is half the number of atomic rows across the ribbon. For a
transistor, replace `nanotube` by `nanoribbon` in tutorial 3, leave out the
mode-space lines (`Nmodes` and `modespace`), and make the grid, gates and oxide
wide enough in `y` to hold the ribbon, which lies between 0 and 1.37 nm. A worked case
is [demo/tutorial_selfconsistentGNRschottky.py](../../demo/tutorial_selfconsistentGNRschottky.py),
which also uses metal (Schottky) contacts: `GNR.contact = "Schottky"`.

## Your own Hamiltonian

`Hamiltonian(n, Nc)` takes any tight-binding model made of `Nc` slices with
`n` atoms each. You fill in a table `H`:

- The first row holds the number of orbitals per atom, then zeros.
- Every other row is `[i, j, value]`. With `i == j` the value is an on-site
  energy, otherwise the coupling between atoms `i` and `j`. Atoms are numbered
  from 1, slice by slice, and each pair is listed once with `i < j`.
- With *m* orbitals per atom, `value` becomes the m × m block, written as m² numbers.

The simplest case is a chain of single atoms with coupling *t*. Its exact
answer is known: the transmission is 1 for |E| < 2|t|, and 0 outside.

```python
from NanoTCAD_ViDES import *

Nc = 12                        # atoms in the chain
t = -1.0                       # coupling (eV)

rows = [[1, 0, 0]]                                 # one orbital per atom
rows += [[i, i, 0.0] for i in range(1, Nc + 1)]    # on-site energies
rows += [[i, i + 1, t] for i in range(1, Nc)]      # couplings

chain = Hamiltonian(1, Nc)
chain.H = array(rows, dtype=complex)
chain.Elower = -3
chain.Eupper = 3
chain.dE = 0.05
chain.eta = 1e-5
chain.charge_T()

n = int(round((chain.Eupper - chain.Elower) / chain.dE))
E, T = chain.E[:n], chain.T[:n]
print("RESULT inside the band: ", T[abs(E) < 1.9].min(), T[abs(E) < 1.9].max())
print("RESULT outside the band:", T[abs(E) > 2.1].max())
```

The contacts are built automatically: the first four slices are repeated
forever on the left, and the last four on the right. These slices must therefore
look like the material of the contacts. Use at least 8 slices; with 4 or
fewer the program crashes.

A larger case, a ribbon written as a Hamiltonian, is
[demo/tutorial_Hamilton.py](../../demo/tutorial_Hamilton.py).

Next: [5. Two-dimensional materials](05-2d-materials.md)
