> This is the full reference. For a short overview see the [front page](../README.md); to learn the code step by step, see the [tutorials](tutorials/README.md). [نسخهٔ فارسی](fa/full-reference.md)

# NanoTCAD ViDES — Python 3 fork with a batched CPU/GPU NEGF solver

**NanoTCAD ViDES** is a self-consistent NEGF (Non-Equilibrium Green's Function) + Poisson solver for nanoscale device simulation, developed by Prof. Gianluca Fiori and Prof. Giuseppe Iannaccone at the University of Pisa.

This fork runs the original code on modern toolchains (Python 3.13, NumPy
2.x, GCC 14) and adds a batched NEGF energy sweep that uses all CPU cores
and, optionally, an NVIDIA GPU. The CPU results do not depend on the number of
threads (see [the note on reproducibility](#reproducibility)). It also fixes several bugs in the legacy code and ships a suite
of experiments that checks every result on both backends.

## What is new in this version, and how it differs from earlier ones

Three generations of this code exist. The table says what each adds; the
sections after it describe the newest in detail.

| | Original (Pisa, 2011-2023) | Python 3 port (M. J. Thatte, April 2026) | This version |
|---|---|---|---|
| Python / NumPy / GCC | Python 2.7, NumPy 1.x, old GCC | Python 3.13, NumPy 2.x, GCC 14 | same as the port |
| NEGF energy sweep | one energy at a time, one core | unchanged | batched over energy; all cores; optional CUDA GPU; CPU and GPU together |
| Contact self-energy | Lopez-Sancho decimation (GNR), `selfH_new` (Hamiltonian) | unchanged | Sancho-Rubio decimation; batched GPU decimation; `selfH_dec`; eigen method pipelined with the GPU solve (default) |
| CPU results | reference | same | same solver code; independent of the thread count. Nanoribbon contacts use a more stable algorithm, so those numbers agree with the original to its accuracy, not bit for bit |
| Known bugs | Zincblend nondeterministic (uninitialised memory), `writeout` crash, Python 2 scripts | not fixed | fixed (below) |
| Validation | stored reference files in `test/` | none | 40+ scenarios on both backends; every tutorial, regression test and physics law run on CPU and GPU (R1, R2, P1) |
| Experiments | none | none | 16 CPU-vs-GPU experiments, each with a report |

### New: the GPU and concurrency layer

- **Batched NEGF over energy** (`src/vides_rgf_batch.c/.h`, `src/vides_gpu.cu`).
  The recursion stays sequential in the block index and cuBLAS batches
  hundreds of energies at once. It is opt-in (`./build.sh --gpu`), and the
  build without it is the original CPU code.
- **CPU threads** (`VIDES_THREADS`). Energies spread over all cores, each
  running the stock scalar code into its own slot: the results are
  bit-identical to serial for any thread count.
- **Hybrid CPU+GPU split.** Every batch is divided between the GPU and the
  CPU threads according to the throughput each side measured on earlier
  batches of the same shape.
- **Pipeline.** The CPU threads build the eigen self-energies of the next
  chunk of energies while the GPU solves the current one. It is used only
  when the energies span more than one chunk and the block has at least 8
  orbitals; thinner blocks go through the hybrid split instead (on a T4,
  a 2-orbital block runs at 0.3x the CPU, and the pipeline would have sent
  all of it to the GPU).
- **Contact self-energies on the GPU.** Batched Sancho-Rubio decimation
  (`vides_decimation_batch`) for GNR and, as an option, the Hamiltonian
  path (`selfH_dec`).
- **Singular-energy guard** (Hamiltonian path). An energy that lands on a
  lead band edge or bound state makes the Green's function diverge: T far
  above the number of channels, or non-finite values. That energy is now
  re-solved slightly shifted and a warning is printed. This was seen on
  both backends: T = 4.4e11 on the CPU and 1.2e5 on the GPU at one energy,
  and a charge of 1e193.
- **Persistent GPU state**: one cuBLAS handle per process, a device memory
  pool, blocking waits that do not take a core from the CPU threads.

### Fixed in the legacy code

| Problem | Cause | Fix |
|---|---|---|
| Zincblend / nanowire Hamiltonian changed from run to run (checksum 6475.9 against 1e294); `reg_zincblend` could hang for hours | uninitialised memory: `H_aux` and related buffers were `malloc`ed and never zeroed (`Zinc.c`), and the local `pot` array in `hamiltonian.f` and `hamil.f` was never set | buffers zeroed; `pot` set explicitly; Fortran built with `-finit-local-zero` |
| segfault in the Zincblend path | `writeout` printed non-string arguments as strings | printed through `str()` |
| `ciccione` raised a float-index error under NumPy 2 | `sum([])` is the float 0.0 | integer slice starts |
| bilayer graphene and Zincblend classes failed under Python 3 | Python 2 integer division for array sizes | `//` |
| wide GNR leads gave inaccurate or non-finite self-energies | the transfer-matrix form of the decimation overflowed one matrix and underflowed the other (inf*0 = NaN) | Sancho-Rubio form: residuals 1e-12 to 1e-8 |
| missing prototype for `LDOSMODE` | declared under another name | renamed (undefined behaviour removed) |
| a pull that changed a file `#include`d by `NanoTCAD_ViDESmod.c` did not rebuild the module | the Makefile knew only the including file | dependencies added |
| `import NanoTCAD_ViDES` crashed when mpi4py was installed without an MPI library | only `ImportError` was caught, but mpi4py raises `RuntimeError` | both caught; the module runs without MPI |
| about 30 scripts in `demo/` and `test/` did not parse | Python 2 syntax | converted; every tracked `.py` now compiles |

### New: tests and experiments

- **`test/test_gpu_vs_cpu.py`**: seven cases, two of them labelled
  diagnostics (an energy on a near-singular resonance, where neither
  backend is accurate).
- **`test/gpu_emulation/`**: the real CUDA driver executed on the CPU
  against emulated CUDA and cuBLAS, so the algorithm can be checked
  without a GPU.
- **`experiments/run_all.py`**: 16 experiments, with a plan, ETA, progress
  lines and a heartbeat for long steps, and a self-contained
  `report.html`: C1-C4 (correctness), A1-A2 (accuracy), S1-S7 (speed),
  R1 (19 tutorials, including those from the ViDES web site), R2 (the 9
  original regression tests against their stored results), P1 (physics
  laws). A scenario that hangs is stopped after a time limit with a stack
  dump.
- **`experiments/visualize/`**: after each experiment, a drawing of the
  device it simulated (gates, dielectrics, doping, atoms coloured by
  charge, the potential along the device). Optional: `--visualize
  true|false`.
- **`experiments/ab_initio/run_tutorial14.py`**: Quantum ESPRESSO and
  Wannier90 (built from source when the distribution has no package) to
  produce the data of tutorial 14.

### What changed in behaviour

- <a id="reproducibility"></a>**Reproducibility.** With `VIDES_GPU=0
  VIDES_THREADS=1` every energy runs the original solver code. Two things can
  differ from the original numbers: nanoribbon contacts, whose decimation was
  rewritten (below), and cases that hit one of the bugs fixed above. More threads
  give bit-identical results, with one exception found in December 2026: if
  a program solves another kind of device before a `Hamiltonian` one, the
  transmission at its first few energies can differ by about 1e-15 (rounding
  error) from run to run.
- On the Hamiltonian path the contact self-energy is the **eigen method on
  every build**; earlier GPU builds used decimation. `VIDES_SELFH=dec`
  restores it. The eigen method is more accurate at small `eta` and, on a
  T4, was faster on Zincblend (1.4 s against 7.3 s).
- The GPU build prints, per NEGF call, which backend it chose and the
  batch size.
- A GPU failure mid-run (out of memory, a singular block) redoes that
  batch on the CPU with a warning.

### Measured on a Tesla T4 (Kaggle, 2 Xeon cores)

| Quantity | Result |
|---|---|
| Agreement CPU vs GPU | solver 1e-12 or better; 13 whole devices 1.0e-7 or better; 108 of 108 regression checks; threads bit-identical |
| NEGF solver alone | 2.1x (n = 8) to 21x (n = 32) |
| Whole devices, against the stock single-thread CPU | CNT 12x, GNR 11x, mode-space CNT 7.5x, TMD flake 4-5x, Hamiltonian 16x40 3x, Si nanowire 2.7x, bilayer flake 1.9x |
| Tutorials | TMD FET 5.2x, silicene FET 3.4-4.1x, graphene Id(Vds) 3.5-3.9x; self-consistent tutorials 1.0-1.3x |

The T4 is a weak double-precision GPU (1/32 of its FP32 rate); expect more
on an A100 or H100. The self-consistent tutorials gain little because
their Poisson solver still runs on the CPU. Every number can be
reproduced with `python3 experiments/run_all.py` (below).

## What Was Patched

### Python 2 → 3 C API

| Old API (Python 2) | Replacement (Python 3) | Method |
|---|---|---|
| `PyInt_AsLong()` | `PyLong_AsLong()` | Preprocessor macro |
| `PyInt_FromLong()` | `PyLong_FromLong()` | Preprocessor macro |
| `PyString_AsString()` | `PyBytes_AsString(PyUnicode_AsEncodedString(...))` | Preprocessor macro + `#if PY_MAJOR_VERSION` guards |
| `Py_InitModule()` | `PyModule_Create()` with `PyModuleDef` | Conditional compilation in `NanoTCAD_ViDESmod.c` |

### NumPy 2.x C API

| Old API | Replacement | Method |
|---|---|---|
| `PyArray_DOUBLE` | `NPY_DOUBLE` | Preprocessor macro |
| `PyArray_CDOUBLE` | `NPY_CDOUBLE` | Preprocessor macro |
| `PyArray_INT` | `NPY_INT` | Preprocessor macro |
| `PyArray_FromDimsAndData()` | `PyArray_SimpleNewFromData()` | Compatibility shim in `compat_array.h` |
| NumPy headers at `numpy/core/include/` | `numpy/_core/include/` | Updated path in `configure.py` |

### GCC 14 Fortran/C Compatibility

| Flag | Purpose |
|---|---|
| `-std=gnu89` | Allow legacy C89 constructs |
| `-Wno-implicit-function-declaration` | Suppress missing prototype warnings |
| `-Wno-int-conversion` | Allow implicit int/pointer conversions |
| `-Wno-incompatible-pointer-types` | Allow mismatched pointer assignments |
| `-fallow-argument-mismatch` | Fortran: relax strict argument checking |
| `-std=legacy` | Fortran: allow F77 syntax |

### New Files Added

- `src/vides_compat.h` — Master compatibility header
- `src/compat_array.h` — `PyArray_FromDimsAndData()` replacement for NumPy 2.x

## Building

Requirements: Python 3 with its headers and NumPy, `gcc`, `make` and `gfortran`
(`apt-get install gcc make gfortran python3-dev` on Debian/Ubuntu). LAPACK and
BLAS are not needed: the routines used are bundled in `src/`.

```bash
./build.sh            # CPU only
./build.sh --gpu      # with the CUDA backend (needs nvcc, see below)
```

This leaves the compiled module `NanoTCAD_ViDESmod.so` next to its Python
wrapper `NanoTCAD_ViDES.py` in `src/`. Use it in place with
`PYTHONPATH=src`, or add `--install` to copy both (and `section.py`) into
`/usr/lib/python3.13` (needs write access there). The manual equivalent is
`cd src && python3 configure.py && make`.

## Usage

```python
import sys
sys.path.insert(0, 'src')
from NanoTCAD_ViDES import *

# Create a (10,0) zigzag CNT, 15 nm long
CNT = nanotube(10, 15)
print(f"Bandgap: {CNT.gap():.4f} eV")  # 0.9795 eV
```

See `demo/` for tutorial scripts (Id-Vgs sweeps, Poisson solutions, Schottky contacts, etc.).

## GPU acceleration (CUDA)

The NEGF solver can optionally run its energy sweep on an NVIDIA GPU. This
is **opt-in**: without `GPU=1` no CUDA code is compiled and everything runs on
the CPU.

### What is actually accelerated

All four device paths reach the same place — a sweep over energy whose body
is a Recursive Green's Function recursion (`rgfblock.c`) over `Nc` blocks of
small `n x n` complex matrices:

| Entry point | Class | Recursion |
|---|---|---|
| `CNT_charge_T` | `nanotube.charge_T()` | `LDOS` (standard) |
| `CNTmode_charge_T` | `nanotube.mode_charge_T()` | `LDOSMODE` (mode space) |
| `GNR_charge_T` | `nanoribbon.charge_T()` | `LDOS` (standard) |
| `H_charge_T` | `Hamiltonian`, `Zincblend` | `LDOS_Lake` |

A single `n x n` inversion — `n` is typically 20–200 — is far too small to
fill a GPU, and moving one across PCIe per energy point would be slower than
staying on the CPU. The energy points, however, are completely independent.
So the GPU backend keeps the recursion sequential in the block index and
batches over **energy** instead: each cuBLAS call (`cublasZgetrfBatched`,
`cublasZgetriBatched`, `cublasZgemmStridedBatched`) handles hundreds of
matrices at once. The batch size is chosen at run time from free device
memory.

The energy-independent Hamiltonian blocks are uploaded once per batch and
shared across the whole batch with a zero stride, so only the self-energies
scale with the batch.

**Contact self-energies are batched on the GPU too.** On the CPU they are
computed one energy at a time, and once the solve itself moved to the GPU
they became most of the run time. Where the self-energy comes from
Lopez-Sancho decimation, the GPU now runs that recursion for the whole
batch of energies at once (`vides_decimation_batch_gpu`):

| Entry point | Contact self-energy | On the GPU build |
|---|---|---|
| `CNT_charge_T`, `CNTmode_charge_T` | analytical (`selfanalitical*`) | CPU, already cheap |
| `GNR_charge_T` | decimation (`selfGNR` → `Gzerozero`) | batched on the GPU |
| `H_charge_T` | eigen method (`selfH_new`) or decimation (`selfH_dec`) | decimation, batched on the GPU |

`selfH_new` relies on a non-Hermitian eigensolver (`zgeev`) that has no
batched CUDA 11 equivalent, so the Hamiltonian path gained a decimation
alternative, `selfH_dec`, built on the same lead cell. Both are exact in
principle; scored by the residual of the lead's own fixed-point equation,
the eigen method stays at ~1e-12 for any `eta`, while decimation reaches
~1e-12–1e-9 at moderate `eta` but only ~1e-6 at band edges as `eta`
approaches 1e-8. The eigen method is also cheaper per energy on a CPU;
decimation batches. The default is the eigen method on every build: on a
GPU run the CPU threads compute the self-energies of the next chunk of
energies while the GPU solves the current one, which on the T4 was no
slower than batched GPU decimation (equal per energy on one core, and the
CPU side scales with cores; S2, S7). `VIDES_SELFH=dec` selects the GPU
decimation. Experiments A1 and A2 measure this trade-off.

All decimation in the code (`Gzerozero`, used by `selfGNR`, `selfH_dec`
and `selfH_W`, and the GPU batch) uses the Sancho-Rubio form. The
original transfer-matrix (Lopez-Sancho) form could let one of its two
transfer matrices overflow while the other underflowed, which gave
inaccurate or non-finite self-energies for some leads and energies (wide
graphene ribbons in particular) and stopped the GPU from converging.

### Building

```bash
./build.sh --gpu            # or: cd src && python3 configure.py && make GPU=1
```

`build.sh` is plain POSIX `sh`, so it also runs where there is no tcsh
(Colab, Kaggle). If `nvcc` rejects the default architecture list, override
it:

```bash
CUDA_ARCH="-arch=sm_75" ./build.sh --gpu
```

The default list targets Pascal through Ampere with a PTX fallback, and uses
only APIs available in CUDA 11.

### On Google Colab

```python
!apt-get -qq install -y gfortran
!git clone -q https://github.com/solgi-a/NANO-TCAD-VIDES-GPU.git /content/NANO-TCAD-VIDES-GPU
!cd /content/NANO-TCAD-VIDES-GPU && ./build.sh --gpu
import sys; sys.path.insert(0, '/content/NANO-TCAD-VIDES-GPU/src')
from NanoTCAD_ViDES import *
```

A word on what to expect: Colab's default runtime is a **T4**, which runs
FP64 at 1/32 of its FP32 rate (~0.25 TFLOPS) — comparable to a good multicore
CPU. The whole solver is FP64, matching the CPU path, so the gain on a T4
comes from replacing thousands of launch-latency-bound tiny solves with a few
throughput-bound batched ones, not from raw arithmetic. Expect a solid but
not dramatic speedup there, and considerably more on a V100 or A100 runtime,
whose FP64 rate is 1/2. The speedup also grows with `n`, `Nc` and the number
of energy points; for a very small device the CPU may still win.

### Controlling it at run time

| Variable | Effect |
|---|---|
| `VIDES_GPU=0` | Force the CPU path even on a GPU build |
| `VIDES_GPU_BATCH=N` | Cap the number of energies per batch |
| `VIDES_SELFH=eig` / `dec` | Hamiltonian path: eigen-method or decimation contact self-energy (default: `eig`, pipelined with the GPU solve on a GPU run) |
| `VIDES_PROFILE=1` | Print a per-call split: self-energy time, NEGF solve time, the rest (`2` also prints every hybrid split) |
| `VIDES_THREADS=N` | CPU worker threads (default: all online cores; `1` = the stock serial path) |
| `VIDES_HYBRID=0` | GPU only: do not give the CPU threads a share of each batch (default `1` on a GPU) |
| `VIDES_HYBRID_SHARE=f` | Fix the CPU share of each batch at `f` (0..1) instead of adapting it |
| `VIDES_PIPELINE=0` | Hamiltonian path: do not overlap the eigen self-energies with the GPU solve (it is only used for multi-chunk runs with blocks of 8 or more orbitals) |
| `VIDES_GPU_POOL=0` | Allocate GPU buffers per call instead of reusing them from a pool |
| `VIDES_GPU_SPIN=1` | Busy-wait for the GPU instead of sleeping (frees nothing for the CPU threads) |

Each NEGF call prints which backend it selected and the batch size. If the
GPU fails mid-run (out of memory, a singular block in the batched LU), the
driver prints a warning and redoes that batch on the CPU rather than losing
the bias point.

### CPU and GPU working together

Every energy point is independent, so beyond batching energies on the GPU
the driver (`src/vides_rgf_batch.c`) uses the CPU cores at the same time:

- **CPU threads.** The CPU paths (NEGF solve, decimation, eigen
  self-energy) spread energies over all cores. Each energy runs exactly
  the stock scalar code into its own output slot, so the results are
  bit-identical to the serial ones for any thread count (checked in C4
  and S4: difference exactly 0). The bundled LAPACK is compiled with `-frecursive` (only it: the nanowire
  builders keep their large static arrays)
  and the first energy of the first parallel call runs alone, so its
  one-time initialisation cannot race.
- **Hybrid split.** Each batch is divided between the GPU, running on a
  background thread, and the CPU threads, running at the same time. The
  share follows the throughput each side measured on earlier batches of
  the same shape (energies per second, smoothed), so that both finish
  together: small devices end up mostly on the CPU, large ones mostly on
  the GPU, and neither side sits idle. The GPU waits by sleeping
  (`cudaDeviceScheduleBlockingSync`), so it does not take a core from the
  CPU threads.
- **Pipeline.** On the Hamiltonian path with the eigen self-energy (the
  default; CPU only, which took 81–93% of its GPU runs), the GPU solves
  chunk *k* while all CPU threads build the self-energies of chunk *k+1*
  (double buffering). Charge is still accumulated in energy order, so the
  result is unchanged. It is used only when the energies need more than
  one chunk and the block has at least 8 orbitals; otherwise the batch goes
  through the hybrid split, which can give the CPU a share (the pipeline's
  background job is GPU only).
- **Persistent GPU state.** The cuBLAS handle lives for the whole process
  and device buffers go back to a pool for the next call, which matters
  when a structure is summed over a transverse wave vector (graphene,
  bilayer: hundreds to thousands of short calls). One mutex serialises
  GPU use between the worker threads.

### Verifying it

Correctness is not assumed. The CPU and GPU paths implement the same
recursion, so they must agree to round-off:

```bash
cd src && PYTHONPATH=. python3 ../test/test_gpu_vs_cpu.py
```

This runs each device path twice — once with `VIDES_GPU=0`, once with it
enabled — and reports the largest absolute and relative deviation in charge,
transmission and the energy grid. They will not match bit for bit, since a
batched cuBLAS gemm sums in a different order than the reference `zgemm`;
the default tolerance is `1e-6` relative and the actual deviation is always
printed so you can judge it yourself.

There is also a host-side type check that needs no GPU and no CUDA toolkit:

```bash
sh test/gpu_syntax_check/check_syntax.sh
```

And, more usefully, the GPU driver can be **executed and checked without a
GPU at all**:

```bash
sh test/gpu_emulation/run_test.sh
```

This emulates the CUDA runtime and the cuBLAS batched calls on the CPU
(device memory is host memory; kernel launches are replayed serially over
the grid), compiles the real `vides_gpu.cu` against it, and runs the actual
`vides_rgf_batch_gpu()` against the stock `LDOS` / `LDOS_Lake` / `LDOSMODE`
path on identical input. Only the launch configuration is rewritten — the
algorithm, the indexing and the cuBLAS argument order under test are the
shipped ones. It covers all three recursion variants, degenerate shapes
(`Nc=2`, `NB=1`), device-memory accounting, and the batch-size chooser.

What it cannot cover: `nvcc` codegen, real CUDA semantics (races,
coalescing, launch limits), and the `__syncthreads()` reduction in
`k_trace_prod`, which is launched with one thread per block under emulation
— the reduction tree is checked separately instead.

### Status

**Verified on a real GPU** (Google Colab, Tesla T4, CUDA, `sm_75`): all four
device paths run on the GPU and agree with the CPU path to round-off.
The batched GPU decimation is validated on the same T4 by the experiments
suite below (C2: CPU and GPU agree to 2.3e-8, both with lead residuals of
the same size).

| Case | Charge, relative to peak | Transmission, relative to peak |
|---|---|---|
| CNT (`LDOS`) | 1.5e-10 | 1.8e-10 |
| CNT mode space (`LDOSMODE`) | 1.2e-15 | 1.6e-15 |
| GNR (`LDOS`) | 3.8e-09 | 1.5e-15 |
| Hamiltonian / nanowire (`LDOS_Lake`) | 2.7e-11 | 2.0e-15 |

One caveat applies to both backends, not just the GPU. If an energy point
lands exactly on a near-singular resonance — for example a graphene
ribbon's zigzag edge states at the band centre, with a small `eta` — the
inversion there is ill-conditioned and the result at that one energy is
accurate to only a few digits. The CPU and GPU then disagree there (on the
T4, by ~7e-7 in integrated charge), because cuBLAS and LAPACK round
differently and the conditioning amplifies it. Neither value is the
"right" one. Shifting the grid by half a step, or using a larger `eta`,
removes it. `test_gpu_vs_cpu.py` keeps such a case as a diagnostic
(`hamiltonian_ongrid`).

Speed is measured with `test/benchmark_gpu.py` (below).

### When the GPU helps and when it does not

Measured on a Colab T4 (2 CPU threads): the whole experiment suite agrees
between CPU and GPU, and large devices are much faster on the GPU.

| Device | CPU → GPU |
|---|---|
| CNT 19×10, CNT Schottky | 8–9 s → 0.8 s (about 11×) |
| GNR 12×10 | 17.7 s → 1.7 s (about 10×) |
| Bare solver, n = 32 | 10 s → 0.24 s (42×) |
| Graphene I–V tutorial, 1617 solves | 13 min 47 s → 2 min 23 s (5.8×) |
| Hamiltonian / nanowire devices | 1.0–1.6× |
| Vacancy ribbon, bilayer flake, tiny single solves | 0.1–0.9× (GPU is slower) |

These numbers come from an earlier version and a separate run, so they differ
from the table [above](#measured-on-a-tesla-t4-kaggle-2-xeon-cores), which also
uses another baseline (one CPU thread) for whole devices. The bilayer flake has
improved since: it is now 1.9x faster than one CPU thread.

Why small problems do not gain:

- Every process pays about 0.3–0.4 s once to start CUDA (context, cuBLAS
  handle, buffers). A solve that takes 20–70 ms on the CPU cannot make
  that back.
- Blocks of 5–16 orbitals are too small to fill the GPU, and the T4 runs
  FP64 at 1/32 of its FP32 rate, so the CPU wins on such matrices.
- On the Hamiltonian path 83–93% of the GPU time is the contact
  self-energy, which costs about as much per energy as the CPU's eigen
  method. Larger leads, or many devices or k-points per batch, give the GPU
  more work per energy.
- The hybrid CPU+GPU split is a median 1.08× faster than GPU only, but its
  first batch only measures the split, and when both sides take about equal
  time it can be slightly slower (0.9–1.0×). Colab's two CPU threads are
  one physical core, so thread scaling there is only 1.0–1.2×; a machine
  with real cores gains more.

If a run is dominated by many tiny solves, set `VIDES_GPU=0` to stay on
the CPU.

### Benchmarking

```bash
cd src && PYTHONPATH=. python3 ../test/benchmark_gpu.py --quick   # a few minutes
cd src && PYTHONPATH=. python3 ../test/benchmark_gpu.py           # full sweep
```

For each path it times the same charge/transmission solve on the CPU and
the GPU across growing devices, and prints block size `n`, block count
`Nc`, energy points `NE`, the times, and the speedup. The first GPU call
in a process includes one-off CUDA start-up and is reported separately
("GPU first"); the speedup uses the steady-state time, which is what each
further solve in a self-consistent loop costs.

The results are also saved to `benchmark_results.json`. To plot them:

```bash
cd src && python3 ../test/plot_benchmark.py benchmark_results.json   # writes benchmark.png
```

One column per device path: time per solve on a log scale (CPU, GPU
steady state, GPU first call) above the speedup, with the 1x break-even
line marked. The same numbers are printed as a table.

### Experiments: every process, CPU vs GPU, in one command

`experiments/` holds a suite of 16 experiments that compare the CPU and
GPU results of every NEGF process (the solver alone, the contact
self-energy alone, whole devices), the accuracy of the two self-energy
methods, and the speed of each process and of whole devices:

```bash
./build.sh --gpu
python3 experiments/run_all.py --quick     # a few minutes
python3 experiments/run_all.py             # full sizes
```

In Colab use `%run experiments/run_all.py --quick` so the figures appear
inline. It prints the plan with an estimate per experiment and the total
ETA, then each step with the experiment's and the overall ETA, then a
verdict, table and figure per experiment and a summary; everything is also
written to `experiments/results/report.html`. See
[experiments/README.md](../experiments/README.md).

| id | kind | compares |
|---|---|---|
| C1 | correctness | NEGF solver alone (std, Lake, mode space) |
| C2 | correctness | contact self-energy (decimation) alone |
| C3 | correctness | whole devices: CNT, CNT mode, GNR, Hamiltonian, Schottky CNT/GNR, vacancy ribbon, Si nanowire, 2D graphene / bilayer / TMD |
| A1 | accuracy | eigen vs decimation self-energy vs `eta` |
| A2 | accuracy | accuracy vs speed, backend x self-energy method |
| S1 | speed | NEGF solver scaling in `n`, `Nc`, energies per batch |
| S2 | speed | self-energy time per energy, each method and backend |
| S3 | speed | whole devices, with time breakdown |
| R1 | correctness | the tutorials in `demo/` as real simulations, incl. self-consistent FETs and I-V sweeps |
| R2 | correctness | the regression tests in `test/` against their stored reference data |
| P1 | correctness | physics laws: integer/symmetric T, band shift, reciprocity, neutrality, I-V behaviour |
| C4 | correctness | every concurrent mode (threads, hybrid, GPU only) against the serial CPU |
| S4 | speed | CPU thread scaling of the solver, decimation and eigen self-energy |
| S5 | speed | CPU+GPU co-execution vs CPU alone and GPU alone, over problem size |
| S6 | speed | per-call GPU overhead with and without the memory pool |
| S7 | speed | whole devices in every execution mode: stock CPU, CPU threads, GPU only, proposed |

**Results on a Tesla T4:** summarised in "What is new in this version"
above; each experiment's module in `experiments/exps/` documents its cases,
metric and pass threshold.

### Files

| File | Role |
|---|---|
| `src/vides_rgf_batch.h` | Batched NEGF API shared by both backends |
| `src/vides_rgf_batch.c` | CPU reference (calls the stock `LDOS`), threads, hybrid CPU+GPU dispatcher, pipeline jobs |
| `src/vides_gpu.cu` | CUDA backend |
| `src/vides_gpu_stub.c` | No-op stubs for CPU-only builds |
| `test/test_gpu_vs_cpu.py` | GPU-vs-CPU numerical comparison |
| `test/gpu_syntax_check/` | Type check for `vides_gpu.cu` without CUDA |
| `test/benchmark_gpu.py` | CPU vs GPU timing across device sizes |
| `test/plot_benchmark.py` | Plots the benchmark results |
| `test/gpu_emulation/` | Runs `vides_gpu.cu` on the CPU and checks it against the stock path |
| `experiments/` | CPU-vs-GPU correctness, accuracy and speed experiments (`run_all.py`) |
| `experiments/visualize/` | Optional device drawings for the reports |
| `experiments/ab_initio/` | Quantum ESPRESSO / Wannier90 pipeline for tutorial 14 |


## Credits

- **Original NanoTCAD ViDES**: Gianluca Fiori & Giuseppe Iannaccone, University of Pisa
  - Website: http://vides.nanotcad.com/vides/
  - Paper: D. Marian, E. G. Marin, M. Perucchini, G. Iannaccone and G. Fiori,
    "Multi-scale simulations of two dimensional material based devices: the
    NanoTCAD ViDES suite", *J. Comput. Electron.* 22, 1327-1337 (2023),
    [doi:10.1007/s10825-023-02048-2](https://doi.org/10.1007/s10825-023-02048-2)
- **Python 3.13 / NumPy 2.x / GCC 14 patches**: Manish Jagdish Thatte (GitHub: https://github.com/manishthatte/NanoTCAD_ViDES)
- **CUDA backend, concurrency layer, bug fixes, tests and experiments**:
  see "What is new in this version". The physics and
  numerics remain the original authors' work.
