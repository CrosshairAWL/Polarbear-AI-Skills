# Handoff
Updated: 2026-11-24 | Branch: main

## Skill Auditor (`skill-audit`)
- **State**: Architecture and workflow drafted in discussion; paused before writing `skill-audit/SKILL.md` to refine design and incorporate additional rules.
- **Decisions**:
  - Separate `skill-audit` (behavioral reliability & stress-testing) from `efficient` (doc clarity & bloat trimming) with an explicit negative boundary.
  - Support two modes: **quick static audit** (default: trigger/overlap check, loopholes/ambiguity, temptation resistance, missing edge cases, rule conflicts, no-op bloat) and **deep behavioral audit** (opt-in: 3–5 scenarios covering happy path, edge case, boundary/temptation, near-miss trigger run in fresh isolated subagents with optional with-vs-without A/B comparison and binary pass/fail grading), plus repo-wide trigger collision check (`all`).
  - Keep read-only by default: output severity-ranked, evidence-backed findings (`Critical`/`Fail`, `Gap`, `Trim`) and minimal patch suggestions; only edit audited skills when asked.
  - Execute deep-mode tool tests in an isolated `/tmp/skill-audit-<skill>-<timestamp>/` fixture dir (or branched workspace) and clean up afterward; output chat summary + full report without polluting `git status`.
  - Keep any future saved regression test cases outside synced skill dirs (e.g., top-level `evals/`) so `sync-skills.sh` does not copy them into `~/.gemini/config/skills/`.
- **Blockers**: Open design decisions — default report destination (Antigravity artifact vs. `/tmp` path vs. gitignored repo folder), additional rules to add, and whether v1 should support saved regression cases.
- **Next**:
  1. Finalize open design decisions and collect any additional audit rules.
  2. Author `skill-audit/SKILL.md` (following `efficient/SKILL.md`), add it to `README.md`, and run `sync-skills.sh`.
  3. Dogfood `skill-audit` against `efficient/SKILL.md` (static + deep mode) to verify it works as intended.
- **Files**: `efficient/SKILL.md`, `README.md`, `sync-skills.sh`

## Token Check (`token-check`) — Future Enhancements
- **State**: Core `token-check` skill is implemented and committed (`dc48fdf`, `eb4da33`) with tiered counting, link following, `--all-skills`, `--budget`, and `--full` (Markdown hotspots, BPE density, and encoding comparison); optional future enhancements parked below.
- **Decisions**:
  - Execute `scripts/count_tokens.py` via shell rather than reading target docs so neither target files nor the script source consume chat context.
  - Keep `tiktoken` optional with an automatic `~4 chars/token` offline fallback; unlock BPE `chars/token` density (`TOKEN_DENSE_FILE`) and `o200k_base` vs. `cl100k_base` comparison (`ENCODING_DIVERGENCE`) automatically when `tiktoken` is active.
  - Maintain a clear boundary with `efficient` (`token-check` measures and diagnoses bloat; `efficient` rewrites/trims docs).
- **Next**:
  1. Run `./sync-skills.sh token-check` to sync the `--full` update to `~/.gemini/config/skills/token-check/` (and optionally set up a dedicated venv + `TIKTOKEN_CACHE_DIR` for offline exact BPE counts).
  2. Add a before/after diff mode (`--compare-git` or `--baseline`) to quantify exact tokens saved after trimming docs with `/efficient`.
  3. Consider auto-detecting a dedicated skills venv (e.g., `~/.local/share/ai-skills-venv`) and rough PDF/image token estimates if needed in daily use.
- **Files**: `token-check/SKILL.md`, `token-check/scripts/count_tokens.py`, `README.md`, `sync-skills.sh`

## ALELEON Submit Script Template (`ale-sst`)
- **State**: Early WIP (`b4adf75`) — requirements and cluster notes are being drafted in `ale-sst/ale-sstemp-req.md` for a skill that builds effective Slurm Submit Script Templates (SST) for HPC Computation Software (CS) installed by the ALELEON (ALE) installation team (TI).
- **Decisions**:
  - **First-order optimization**: Target 85–95% hardware efficiency with minimal, readable, portable SSTs across any valid `#SBATCH` allocation (zero oversubscription, utilize all allocated logical CPUs/SMT threads; avoid fragile hero-run pinning or manual UCX/OMPI flags unless proven necessary).
  - **4-phase workflow**: (1) Ask TI for the CS install log → (2) find/generate a small benchmark input (5–10 min; ~8–16 CPUs / 32G RAM on CN CPU, or 4 CPUs / 16G RAM / 1 GPU on CN GPU) → (3) run sanity & benchmark tests (CN CPU directly; CN GPU preferred, with IN GPU `tilla001` VM fallback for single-GPU/functional checks, noting its `ThreadsPerCore=1` and 1-GPU caveat) → (4) write the SST.
  - **Clean-room & `srun` conventions** (Slurm 25.05.7, `MpiDefault=pmix`, `task/cgroup,task/affinity`): begin SSTs with `ulimit -s unlimited` (+ `ulimit -l unlimited` for GPU/MPI), `ml purge` (+ `pyl unload` for Python CS), and explicit CS-specific thread vars; use bare `srun` for pure MPI and defensive `--cpus-per-task=${SLURM_CPUS_PER_TASK}` for hybrid.
  - **Planned modular docs**: Draft anticipates splitting heavy details into companion docs (e.g., `docs/input_workflow.md` for install-log parsing / Ask-on-Gap rules and `docs/launcher_matrix.md` for OpenMPI vs. non-MPI templates).
- **Blockers**: Waiting on user to finish `ale-sst/ale-sstemp-req.md` — pending sections/placeholders include full node list & RAM ceilings, ALE software/config specs, partition names, GPU GRES & memory `#SBATCH` conventions, multi-node network notes, and remaining workflow/launcher rules.
- **Next**:
  1. User finishes filling out `ale-sst/ale-sstemp-req.md`.
  2. Review finalized requirements together, then design and author `ale-sst/SKILL.md` (and any companion docs, keeping context lean via `efficient/SKILL.md`).
  3. Add `ale-sst` to `README.md` and sync via `./sync-skills.sh`.
- **Files**: `ale-sst/ale-sstemp-req.md`, `README.md`, `sync-skills.sh`
