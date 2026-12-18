"""Agent-based simulation for Section 4.3 and Appendix A (preprint v2).

Severity is measured net of scale: during recovery each node releases
r_i * theta_i per step, i.e. release is expressed as a proportion of the
node's own threshold. The duality model couples absorption and proportional
release to theta_i; the independent model fixes both at the values implied
by the mean threshold. There is no spontaneous decay in the main analysis
(decay = 0): retained emotion does not dissipate with time alone.

Usage: python sim_section4_3_v2.py [output_dir]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

N_AGENTS, N_STEPS, N_TRIALS, SEED = 200, 500, 30, 101
BASE_ALPHA, K_ALPHA = 0.50, 0.25
BASE_REC, BETA_REC = 0.14, 0.90
REGIMES = {"Moderate Load": 0.11, "High Load": 0.15}


def sample_thetas(n: int, rng: np.random.Generator) -> np.ndarray:
    """Truncated normal thresholds on [0.4, 2.0]."""
    t = rng.normal(loc=1.0, scale=0.35, size=n * 3)
    return t[(t >= 0.4) & (t <= 2.0)][:n]


def simulate(theta, load, couple_absorb=True, couple_release=True, decay=0.0,
             k_alpha=K_ALPHA, beta=BETA_REC, absolute_release=False,
             load_dist="exponential", seed=SEED):
    """Return per-agent collapse frequency and mean recovery duration."""
    rng = np.random.default_rng(seed)
    n, mean_t = len(theta), float(theta.mean())
    alpha = BASE_ALPHA + k_alpha * (theta if couple_absorb else np.full(n, mean_t))
    rate = BASE_REC / (1.0 + beta * (theta if couple_release else np.full(n, mean_t)))
    release = rate if absolute_release else rate * theta
    count, dur = np.zeros(n), np.zeros(n)
    for _ in range(N_TRIALS):
        m, rec, timer = np.zeros(n), np.zeros(n, bool), np.zeros(n, int)
        for _ in range(N_STEPS):
            if load_dist == "exponential":
                x = rng.exponential(load, n)
            else:
                x = rng.gamma(4.0, load / 4.0, n)
            act = ~rec
            m[act] = (1.0 - decay) * m[act] + alpha[act] * x[act]
            hit = act & (m > theta)
            count[hit] += 1
            rec[hit], timer[hit] = True, 0
            timer[rec] += 1
            m[rec] = np.maximum(0.0, m[rec] - release[rec])
            done = rec & (m <= 0.20 * theta)
            dur[done] += timer[done]
            rec[done] = False
    with np.errstate(divide="ignore", invalid="ignore"):
        return count / (N_TRIALS * N_STEPS), np.where(count > 0, dur / count, np.nan)


def corr(theta, y):
    ok = ~np.isnan(y)
    return round(float(np.corrcoef(theta[ok], y[ok])[0, 1]), 3)


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    theta = sample_thetas(N_AGENTS, np.random.default_rng(20261215))
    IND = dict(couple_absorb=False, couple_release=False)
    specs = {
        "duality (main)": {},
        "independent (main)": IND,
        "absorption coupled only": dict(couple_release=False),
        "release coupled only": dict(couple_absorb=False),
        "duality, decay 0.06": dict(decay=0.06),
        "independent, decay 0.06": dict(decay=0.06, **IND),
        "duality, beta 0.10": dict(beta=0.10),
        "duality, beta 0.30": dict(beta=0.30),
        "duality, beta 1.80": dict(beta=1.80),
        "duality, k_alpha 0.50": dict(k_alpha=0.50),
        "duality, gamma loads": dict(load_dist="gamma"),
        "independent, gamma loads": dict(load_dist="gamma", **IND),
        "duality, absolute release": dict(absolute_release=True),
        "independent, absolute release": dict(absolute_release=True, **IND),
    }
    summary, main_res = {}, {}
    for label, load in REGIMES.items():
        summary[label] = {}
        for name, kw in specs.items():
            f, d = simulate(theta, load, **kw)
            summary[label][name] = {"corr_freq": corr(theta, f), "corr_recovery": corr(theta, d),
                                    "mean_recovery": round(float(np.nanmean(d)), 2)}
            if "(main)" in name:
                main_res[label, name.split()[0]] = (f, d)
    (out / "sim_section4_3_v2_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=1))

    for idx, ylab, title, fname, loc in (
        (0, "Collapse frequency (per step)", "Figure 1: Collapse Frequency vs. Resilience Threshold",
         "fig4_3_collapse_frequency_v2.png", "upper right"),
        (1, "Mean recovery duration (steps)", "Figure 2: Scale-Adjusted Severity (Recovery Duration) vs. Resilience Threshold",
         "fig4_3_recovery_duration_v2.png", "upper left")):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
        for ax, label in zip(axes, REGIMES):
            for model, c, mk in (("duality", "#1f77b4", "o"), ("independent", "#ff7f0e", "^")):
                ax.scatter(theta, main_res[label, model][idx], s=18, alpha=0.55, color=c, marker=mk,
                           label=f"{model.capitalize()} model")
            ax.set_title(label)
            ax.set_xlabel(r"Resilience threshold $\theta_i$")
            ax.grid(True, linestyle="--", alpha=0.4)
        axes[0].set_ylabel(ylab)
        axes[1].legend(loc=loc)
        fig.suptitle(title, fontsize=12)
        fig.tight_layout()
        fig.savefig(out / fname, dpi=200)
        plt.close(fig)


if __name__ == "__main__":
    main()
