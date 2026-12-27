# 1. Getting started

[نسخهٔ فارسی](../fa/tutorials/01-getting-started.md)

Goal: build the code and compute the transmission of a carbon nanotube.

## Build

On Debian or Ubuntu, from the root of the repository:

```bash
sudo apt-get install gcc make gfortran python3-dev python3-venv
python3 -m venv ~/vides-env
source ~/vides-env/bin/activate
pip install numpy matplotlib
./build.sh
export PYTHONPATH="$PWD/src:$PWD"
```

The second and third lines create and enter a private Python environment. The
last line lets Python find the module from any folder. In a new terminal, repeat
the `source` and `export` lines. The simulator writes files such as `Phi.ini` into the
folder you run from, so work in a separate one:

```bash
mkdir -p ~/vides-work && cd ~/vides-work
```

## First simulation

Save this as `first.py` and run `python3 first.py`. It takes a few seconds.

```python
from NanoTCAD_ViDES import *

CNT = nanotube(13, 2)          # a (13,0) zigzag tube, about 2 nm long
print("Band gap (eV):", CNT.gap())

CNT.charge_T()                 # solve the transport problem

plot(CNT.E, CNT.T)
xlabel("Energy (eV)")
ylabel("Transmission")
savefig("cnt_transmission.png")
```

The gap printed is 0.753 eV, and the plot looks like this:

![Transmission of a (13,0) nanotube](../images/cnt_transmission.png)

## Reading the plot

- The transmission is zero in the middle: that is the band gap, where no
  states can carry current.
- The gap in the plot is 0.735 eV, slightly less than the 0.753 eV printed.
  `gap()` uses a simple formula, 2 × 0.144 nm × 2.7 eV / diameter, which is
  accurate for wide tubes. The plot comes from the full calculation.
- At each edge it rises to 2. Each step counts the conducting modes, and the
  first subband of a zigzag tube is doubly degenerate.
- The curve is symmetric about 0 eV, because the model treats electrons and
  holes alike.
- With no voltage applied, the length does not matter: the contacts continue the
  same tube on both sides, so this is one infinitely long, perfect tube.
- `gap()` is meant for semiconducting tubes. A (12,0) tube is metallic in this
  model: its transmission stays at 2, although `gap()` still returns 0.816 eV.

Next: [2. Concepts and conventions](02-concepts.md)
