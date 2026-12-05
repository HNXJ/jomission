# `PVE-KIN-1` Consolidated Authorization Packet (2026-12-05)

- **Baseline preserved:** `764831e` (Batch 7 **98.0 / 100**, M1–M5 PASS); P0 diagnostic accepted at `2447f79`.
- **Full specification:** [SEAL_CANDIDATE_PVE_KIN_1.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_CANDIDATE_PVE_KIN_1.md) (`STATUS: SEAL CANDIDATE — DO NOT EXECUTE BEFORE OWNER APPROVAL`).

## Summary of Proposed Experiment
Two-stage gated test of middle-module (`M`) `PV->E` synaptic decay ($\tau$), conductance integral ($Q = w\tau$), `ipvM` / firing rate, and delay (`1.0` ms), paired across `n = 10` fresh seeds (`s11..s20`, exact sign-flip $p_{\min} = 2/1024 = 0.00195 < 0.01$, Holm-Bonferroni across $m = 5$ contrasts on `50–80 Hz` rate-normalized `E` modulation power):
1. **Stage 1 (Isolated-`M` gate, `60` runs + `10` parallel pilot probes, ~`18–25 min` on `vlix`):** Tests `A1` ($\tau=4.5$ ms, $Q=40$), `A2` ($\tau=3.0$ ms, $Q=40$), `W1` ($\tau=8.0$ ms, $Q=22.5$), `C1` (delay `1.0` ms), and `B0_pv_ctrl` (`ipvM` `PV`-excitability control) against `Ref_isoM` (`p_local=0.140`, `M_E` rate-matched within $\pm 5\%$). Advances to Stage 2 only if a non-control arm achieves $\ge +1.0$ dB above both `Ref_isoM` and `B0_pv_ctrl` (Intersection-Union Holm $p < 0.05$).
2. **Stage 2 (Full 3-unit column, `40` runs, ~`30–35 min` on `vlix`, gated on Stage 1):** Evaluates `Ref`, top advancing Stage 1 arm, `W1`, and `B0_pv_ctrl` across matched spiking (`counts`), unit RWS ($L_-, L_+$), and kernel-$K$ ($\sigma \in \{0.15, 0.20\}$) readouts in `50–80 Hz` and `50–150 Hz`.

## Ranked Owner Options

| Rank | Option | Action |
|---|---|---|
| **1 (Recommended)** | **Authorize Stage 1 only (`PVE-KIN-1` Isolated-`M` Gate) + `jaxfne 0.5.9 (351f6048)` pin** | Implements pre-execution `caminos_stack.py`/`V0–V3` hooks, seals `SEAL_CANDIDATE_PVE_KIN_1.md` Stage 1 (~`18–25 min` on `vlix`), runs `V0 -> V1 -> 60 isolated-M runs -> V2–V3`, and returns Stage 1 gate outcome before any Stage 2 runs |
| **2** | **Authorize Stage 1 + conditional Stage 2 (`PVE-KIN-1` full) + `jaxfne 0.5.9` pin** | Seals both stages (~`48–60 min` total if Stage 1 advances); Stage 2 runs automatically only if Stage 1 gate passes |
| **3** | **Maintain simulation hold** | Keeps `SEAL_CANDIDATE_PVE_KIN_1.md` unsealed; waits for Jarness `D8` writing qualification |
