# Making ALELEON Submit Script Template 

## 0. Terminology

- ALE: ALELEON Supercomputer.
- CS: HPC Computation Software.
- SST: Slurm submit script template.
- TI: ALE CS installation team. 

## 1. Main Task

Make effective SST for the designated installed CS. 

## 2. ALE Specs: Nodes

Category: 
- Compute node (CN): Batch job, multi-node MPI.
- Interactive node (IN): Open OnDemand apps, single-node batch job by permission. 

Specs:
| Partition | Node Category | Nodes | CPU per node | RAM per node | GPU per node | Network | 
| --- | --- | --- | --- | --- | --- | --- | 
| `epyc` | CN CPU | 3x baremetal | 1x AMD EPYC 7702P, SMT on | 240G | None | 100G RoCE |  
| `ampere` | CN GPU | 1x baremetal | 1x AMD TR 3955WX, SMT on | 120G | 2x RTX 3090 SLI | 25G RoCE |
| `torti` | IN CPU | 2x XCP-ng VM | 1x AMD TR 3990X, 32 vCPU | 55G | None | 25G RoCE | 
| `tilla` | IN GPU | 2x XCP-ng VM | 1x AMD TR 3990X, 32 vCPU | 55G | 1x RTX 3090 passthrough | 25G RoCE | 

## 3. ALE Specs: OS and Config 

## 4. Workflow and Rules

Phases:
1. Ask TI about the CS install log.
2. Search or generate small benchmark input.
3. Sanity and benchmark test.
4. Make the SST. 

## WIP, Random Bubbling

### Huba2 Gemini holysheet
Performance Goal: Robust First-Order Optimization (Not Hero-Run Tuning)
Target 85–95% of hardware efficiency with minimal, readable script complexity. Prioritize zero oversubscription, clean resource utilization, and portability across any #SBATCH allocation size. Do not chase the final 5% with fragile, topology-specific pinning or complex launcher flags unless a benchmark proves the default fails or severely degrades.


### Cluster Invariants, Performance Goal & Testbed Routing

#### Performance Goal: First-Order Optimization (Not Hero-Run Tuning)
* Target **85–95% hardware efficiency** with minimal, readable, portable SSTs that work across any valid `#SBATCH` allocation.
* Prioritize: **zero thread oversubscription**, **full use of allocated hardware threads**, and **clean job startup/exit**.
* **Anti-goal:** Do **not** chase the last 3–5% with fragile NUMA/socket rankfiles, hardcoded core lists, or unnecessary MPI/UCX transport flags.

#### Hardware & Slurm Invariants
* **Slurm Stack:** Slurm 25.05.7 | `MpiDefault=pmix` | `SelectTypeParameters=CR_CORE_MEMORY` | `TaskPlugin=task/cgroup,task/affinity` | `ConstrainCores/Devices/RAM/Swap=yes`.
* **Minimum Allocation:** 2 CPUs (1 physical core on bare-metal CN).
* **Node Specs & Ceilings:**
  * **CN CPU:** 1x AMD EPYC 7702P — 64 cores / **128 logical CPUs** (`ThreadsPerCore=2`, 1 Socket, 1 NUMA), `[XXX GB]` RAM.
  * **CN GPU:** 1x AMD TR 3955WX — 16 cores / **32 logical CPUs** (`ThreadsPerCore=2`), **2x RTX 3090 (NVLink)**, `[XXX GB]` RAM.
  * **IN GPU (`tilla001`):** XCP-ng VM (TR 3990X host) — **32 vCPUs** (`ThreadsPerCore=1`, 1 Socket, 1 NUMA), **1x RTX 3090**, 57 GB RAM.
* **`#SBATCH` Conventions:**
  * Partitions: CN CPU `[name]`, CN GPU `[name]`, IN GPU `tilla`.
  * GPU GRES: `[--gres=gpu:<N> or --gres=gpu:rtx_3090:<N>]` (never use `--gpus-per-task=1` for MPI GPU jobs unless required, to avoid `ConstrainDevices=yes` peer-access blocks).
  * Memory: `[--mem= / --mem-per-cpu= / default X GB per CPU]`.
* **Network (Multi-Node):** `[100G Ethernet RoCE — works out-of-the-box; do NOT add manual UCX_*/OMPI_MCA_* flags unless noted in CS install log]`.

#### Threading, Environment & Verified `srun` Policy
* **Default Threading:** Always utilize **all allocated logical CPUs (hardware threads)** by default—do **not** restrict jobs to physical cores only.
* **Clean-Room Environment:** Terminal defaults leave `OMP_*`, `OPENBLAS_*`, `MKL_*`, and `FFTW_*` undefined. Every SST must start with `ulimit -s unlimited` (add `ulimit -l unlimited` for GPU/MPI), `ml purge` (plus `pyl unload` for Python CS), and explicitly export only the threading variables needed by the CS.
* **Verified `srun` Binding on Bare-Metal CN (`ThreadsPerCore=2`):**
  * **Pure MPI (`-n N -c 1`):** Bare `srun` binds each rank to a distinct hardware thread automatically (no `--cpu-bind` needed).
  * **Hybrid (`-n N -c M`):** `srun` assigns each rank a non-overlapping `M`-thread slice of physical cores + SMT siblings. Always pass `--cpus-per-task=${SLURM_CPUS_PER_TASK}` defensively.

#### Testbed Routing (Benchmark Sizing: 5–10 min, 8–16 CPUs / 1 GPU)
* **CPU Software:** Test directly on **CN CPU** (8–16 spare CPUs on a busy CN is valid for back-to-back A/B checks and `--cpu-bind=verbose` mask verification).
* **GPU Software:** Test on **CN GPU** when available. If CN GPU is congested, fall back to **IN GPU (`tilla001`)** for functional, PMIx handshake, single-GPU, and oversubscription checks.
  * *VM Caveat:* `tilla001` exposes `ThreadsPerCore=1` and 1x RTX 3090—it **cannot** validate bare-metal SMT masks or 2-GPU rank mapping.

*(For raw CS install log parsing & Ask-on-Gap rules, see `docs/input_workflow.md`. For OpenMPI vs. Non-MPI launcher templates, see `docs/launcher_matrix.md`.)*
