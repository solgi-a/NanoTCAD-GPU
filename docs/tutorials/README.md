# Tutorials

[نسخهٔ فارسی](../fa/tutorials/README.md)

A first introduction to the simulator. They assume basic Python and some
familiarity with semiconductors, and each one builds on those before it.

| | Tutorial | Covers |
|---|---|---|
| 1 | [Getting started](01-getting-started.md) | building the code and plotting a transmission curve |
| 2 | [Concepts and conventions](02-concepts.md) | equations, units and signs |
| 3 | [A nanotube transistor](03-cnt-transistor.md) | gates, oxide, doping and a voltage sweep |
| 4 | [Ribbons and your own Hamiltonian](04-ribbons-and-hamiltonians.md) | simulating other materials |
| 5 | [Two-dimensional materials](05-2d-materials.md) | graphene and TMD sheets |

## The demo scripts

[demo/](../../demo/) holds the original example scripts. Set `PYTHONPATH` as in
tutorial 1, then run them from inside `demo/`. Times are approximate, on an
8-core CPU without a GPU.

| Script | Shows | Time | Notes |
|---|---|---|---|
| `tutorial_CNT.py` | nanotube transmission | seconds | |
| `tutorial_GNR.py` | nanoribbon with a voltage across it | seconds | |
| `tutorial_Hamilton.py` | user-defined Hamiltonian | seconds | |
| `tutorial_03_grid.py` | building a 3D grid | seconds | no plot |
| `tutorial_GNRphonon.py` | phonons and scattering rates in a ribbon | seconds | writes `.out` files |
| `tutorial_PoissonCNT.py` | electrostatics only, then transport | seconds | stops with an error at the end (1) |
| `tutorial_selfconsistent.py` | self-consistent nanotube transistor | 15 s | stops with an error at the end (1) |
| `tutorial_selfconsistentGNRschottky.py` | nanoribbon with Schottky contacts | 10 s | |
| `tutorial_idvgs.py` | nanotube transfer curve | 1 min | `transfer.out` ends with unused zero rows |
| `tutorial_TMD.py` | TMD transistor | long | run `mkdir datiout` first |
| `tutorial_idvds_graphene.py` | graphene transistor, output curve | long | needs `mpi4py` and an MPI library; run `mkdir datiout_idvds` first |

(1) The error comes from the last plotting step: `section()` calls
`raw_input`, which Python 3 no longer has. The simulation itself has finished
by then. To see the potential, replace the `section(...)` line with the plot
from step 6 of [tutorial 3](03-cnt-transistor.md).

## More examples

The original authors' site, http://vides.nanotcad.com/vides/, has further
tutorials. The [experiments](../../experiments/README.md) run many of them
unattended and check the results.
