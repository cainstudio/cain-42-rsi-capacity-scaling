# CAP-2 — the capacity law scales, with one honest miss

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**126,000 task-runs, two seeds.** CAP-1 found that 128 slots removed the curation requirement over 56 behaviours. CAP-2 asks whether that law scales: **160 behaviours, six generations, capacity 32–512**.

## Design

- 16 primitive permutations over Z/64 give **196 distinct behaviours**.
- Universe **160**; base **12**; six generations propose **25 true new behaviours + 12 distractors** each.
- Tasks are **four chunks** from the universe; solved iff all four are in the library (exact membership).
- Admission probe: **512** four-chunk tasks; add a proposal only if it raises covered slots by ≥1.
- Capacities 32 / 64 / 128 / 160 / 256 / 512; arms FROZEN, GROW, ADMIT, LRU, LFU.
- 2 seeds × 300 tasks × 7 generations × 6 capacities × 5 arms = **126,000 rows**.

## Result (generation 6, pooled)

| Capacity | FROZEN | GROW | ADMIT | LRU | LFU |
|---:|---:|---:|---:|---:|---:|
| 32 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 64 | 0.000 | 0.007 | 0.008 | 0.005 | 0.003 |
| 128 | 0.000 | 0.070 | **0.375** | 0.270 | 0.293 |
| 160 | 0.000 | 0.823 | **1.000** | 0.865 | 0.825 |
| 256 | 0.000 | **1.000** | **1.000** | 1.000 | 1.000 |
| 512 | 0.000 | **1.000** | **1.000** | 1.000 | 1.000 |

Items at 256: ADMIT **160.0** true behaviours; GROW **192.5** (160 true + distractors). Verified admission reaches the ceiling with **32.5 fewer slots**.

## Verdict: `CAPACITY_SCALING_PARTIAL`

| Hypothesis | Result |
|---|---|
| H1 admission reaches 1.000 at 160 slots | **supported** |
| H2 blind growth reaches 1.000 at 256 slots | **supported** |
| H3 admission beats growth by ≥0.20 at 160 slots | **NOT supported** (pooled gap **0.177**; salt 1: 0.120, salt 2: 0.233) |
| H4 64 slots fail (≤0.10) | **supported** |
| H5 frozen is stale | **supported** |
| H6 admission compresses (160 vs 192.5) | **supported** |
| H7 both seeds agree | **NOT supported** (H3 split) |

**The law that survives:** the slots required scale with the number of distinct behaviours — **≈ the universe (160) for verified admission**, **≈ universe + distractors (196) for blind growth**. Capacity 512 saturates; more slots add nothing.

**The miss that is published:** at exactly 160 slots, blind growth is already close (0.82 pooled) and the 0.20 gap is seed-dependent. The honest claim is **capacity scaling**, not a guaranteed 20-point curation advantage at the threshold.

## The trinity

- **FALSEWORK:** `FALSEWORK.json` — grade REAL (low-severity seeded-RNG notes).
- **KEYSTONE witness:** `witness.py` — real: ADMIT160 1.000, GROW256 1.000, ADMIT64 0.025; a no-growth broken system: 0.000 everywhere. `WITNESS.txt` PASS.
- **PROOFLOOP:** `LOOP.json` + `verify_offline.py` — recomputes every rate, checks the expected hypothesis set including the failure, and re-runs the witness.

## Limits

- Constructed substrate; slots are library items, not bytes, latency or money.
- Exact membership isolates capacity from search and reasoning.
- One substrate family; no external benchmark, no customer workload.
- Study-signed, **not OMEGA-sealed**; 0 external attestations.

## What this does and does not establish

It establishes a **measured capacity law** for this substrate: below the number of distinct behaviours, capability collapses; at it, verified admission reaches the ceiling; at behaviours + distractors, blind growth does too. It does **not** establish general intelligence or unlimited RSI. The next constraint is not another slot — it is external validation on a task where membership is not given.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
