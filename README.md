# Simulation code for "Relational Tension, Affective Mass, and the Structural Consequences of Blocked Circulation: Foundations of the Theory of Co-Suffering"

This repository contains the code, output, and figures that reproduce the agent-based simulation reported in Section 4.3 and Appendix A of the preprint by Masahiro Fujita (Kansai University).

## Contents

| File | Description |
|---|---|
| `sim_section4_3_v2.py` | Simulation script. Produces the correlations in Section 4.3, Table A1 in Appendix A, and Figures 1–2. |
| `sim_section4_3_v2_summary.json` | Output of the script: correlations of the collapse threshold with collapse frequency and recovery duration, and mean recovery duration, for each specification and load regime. |
| `fig4_3_collapse_frequency_v2.png` | Figure 1: Collapse frequency vs. resilience threshold. |
| `fig4_3_recovery_duration_v2.png` | Figure 2: Scale-adjusted severity (recovery duration) vs. resilience threshold. |
| `requirements.txt` | Python packages required to run the script. |

## Requirements

- Python 3.9 or later
- NumPy (1.22 or later; the reported results were produced with NumPy 2.x)
- Matplotlib

```
pip install -r requirements.txt
```

## Usage

```
python sim_section4_3_v2.py [output_dir]
```

The script writes `sim_section4_3_v2_summary.json` and the two figures to `output_dir` (by default, the directory containing the script) and prints the summary to standard output. All random number generators are seeded (thresholds: seed 20261215; loads: seed 101), so the output is deterministic.

## Model

Each of N = 200 independent agents receives a stochastic external load in each period and accumulates it without spontaneous decay in the main analysis. Agent i has a collapse threshold θ_i drawn once from a normal distribution (mean 1.0, SD 0.35) truncated to [0.4, 2.0]. When the accumulated level m_i exceeds θ_i, a collapse is recorded and the agent enters recovery, releasing r_i·θ_i per period until m_i ≤ 0.20·θ_i. Recovery duration therefore measures severity relative to the agent's own scale.

- Duality model: absorption α_i = 0.50 + 0.25·θ_i and release rate r_i = 0.14 / (1 + 0.90·θ_i) are both coupled with θ_i.
- Independent model: α and r are fixed for all agents at the values these functions take at the mean threshold.

Each specification is run for 500 periods across 30 trials under two load regimes (exponential loads with mean 0.11 and 0.15). Correlations are Pearson coefficients across the 200 agents between θ_i and each agent's mean over trials.

## Correspondence with the paper

| Paper | Key in `sim_section4_3_v2_summary.json` |
|---|---|
| Section 4.3, collapse frequency | `corr_freq` under `duality (main)` and `independent (main)` |
| Section 4.3, recovery duration | `corr_recovery` under `duality (main)` and `independent (main)` |
| Table A1, rows 3–4 | `absorption coupled only`, `release coupled only` |
| Table A1, decay δ = 0.06 | `duality, decay 0.06`, `independent, decay 0.06` |
| Table A1, gamma-distributed loads | `duality, gamma loads`, `independent, gamma loads` |
| Table A1, coupling strength | `duality, k_alpha 0.50`, `duality, beta 1.80`, `duality, beta 0.30`, `duality, beta 0.10` |
| Table A1, absolute release | `duality, absolute release`, `independent, absolute release` |

## Citation

If you use this code, please cite the preprint and this archive. Citation metadata are provided in `CITATION.cff`.

- **Preprint (SocArXiv)**: Fujita, M. (2026). *Relational Tension, Affective Mass, and the Structural Consequences of Blocked Circulation: Foundations of the Theory of Co-Suffering*. SocArXiv. https://doi.org/10.31235/osf.io/mbeps_v1
- **Code & Data (Zenodo)**: https://doi.org/10.5281/zenodo.25386798

## License

The code is released under the MIT License (see `LICENSE`). The figures and the summary output are released under CC BY 4.0.
