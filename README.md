# NanoTCAD ViDES: Python 3, multicore and GPU

NanoTCAD ViDES simulates nanoscale transistors. It solves quantum transport
(NEGF) and electrostatics (Poisson) self-consistently for carbon nanotubes,
graphene and its nanoribbons, TMDs, silicon nanowires, and any tight-binding
Hamiltonian you supply.

The original code is by Gianluca Fiori and Giuseppe Iannaccone, University of
Pisa. This fork adds:

- **Modern toolchains:** Python 3.13, NumPy 2 and GCC 14.
- **Speed:** transport runs on all CPU cores and, optionally, an NVIDIA GPU.
- **Fixes** for several bugs in the original code.
- **Validation:** 16 experiments that compare CPU and GPU results.

## Quick start

On Debian or Ubuntu:

```bash
sudo apt-get install git gcc make gfortran python3-dev python3-venv
python3 -m venv ~/vides-env && source ~/vides-env/bin/activate
pip install numpy matplotlib
git clone https://github.com/solgi-a/NANO-TCAD-VIDES-GPU.git
cd NANO-TCAD-VIDES-GPU
./build.sh            # add --gpu for the CUDA backend (needs nvcc)
export PYTHONPATH="$PWD/src:$PWD"
```

Then, in Python:

```python
from NanoTCAD_ViDES import *

CNT = nanotube(13, 2)      # a (13,0) carbon nanotube, about 2 nm long
print(CNT.gap())           # band gap from a simple formula: 0.753 eV
CNT.charge_T()             # solve for charge and transmission
plot(CNT.E, CNT.T)
show()
```

## Documentation

- **[Tutorials](docs/tutorials/README.md):** five short pages, from the first run to a transistor. A good place to start. Also [in Persian (فارسی)](docs/fa/README.md).
- **[Full reference](docs/full-reference.md):** all changes and fixes, the GPU backend, settings, benchmarks and validation.
- **[Experiments](experiments/README.md):** how to reproduce the CPU and GPU comparisons.
- **[demo/](demo/):** example scripts.

## Performance

How much faster each type of calculation runs with a Tesla T4 GPU and 2 CPU
cores working together. The two groups have different baselines: single solves
are compared with one CPU thread, as in the original code, and complete
simulations with all CPU threads.

<img src="docs/images/speedup.png" width="720" alt="Speedup by calculation. One transport solve, against one CPU thread: carbon nanotube 12x, graphene nanoribbon 11x, mode-space nanotube 7.5x, TMD flake 4 to 5x, user Hamiltonian 3x, silicon nanowire 2.7x, bilayer graphene 1.9x. Complete simulation, against all CPU threads: TMD transistor 5.2x, silicene transistor 3.4 to 4.1x, graphene transistor 3.5 to 3.9x, self-consistent nanotube and nanoribbon 1.0 to 1.3x.">

Bars of the same color are the same material. Where a range was measured, the
bar ends at its middle.

CPU and GPU results agree to 1e-7 or better on the 13 devices tested. Small
devices can run slower on the GPU; set `VIDES_GPU=0` to stay on the CPU.
The self-consistent nanotube and nanoribbon runs gain little, because
Poisson's equation is still solved on the CPU.

## Credits and license

- **Original code and physics:** Gianluca Fiori and Giuseppe Iannaccone, University of Pisa ([website](http://vides.nanotcad.com/vides/)). If you use it in research, please cite D. Marian, E. G. Marin, M. Perucchini, G. Iannaccone and G. Fiori, "Multi-scale simulations of two dimensional material based devices: the NanoTCAD ViDES suite", *J. Comput. Electron.* 22, 1327-1337 (2023), [doi:10.1007/s10825-023-02048-2](https://doi.org/10.1007/s10825-023-02048-2).
- **Python 3 port:** [Manish Jagdish Thatte](https://github.com/manishthatte/NanoTCAD_ViDES).
- **GPU and multicore solver, fixes, tests:** A. Solgi, 2026.

Released under a BSD license; see [src/license.txt](src/license.txt).
