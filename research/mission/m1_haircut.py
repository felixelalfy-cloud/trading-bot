"""17 Dec 2026 (run J): multiple-testing haircut of the live paper sleeves (Harvey, Liu & Zhu 2016 style).
The mission has tested ~150 strategy families (+903 brute-force variants). A t of 2 means little after that many tries.
Inputs = the honest (unseen / out-of-sample) t-stats already measured in earlier notes (sources in the md).
For M tests: Bonferroni t-hurdle, and the haircut Sharpe = Sharpe implied by the Bonferroni-adjusted p-value."""
import numpy as np
from scipy.stats import norm

# name: (honest t, years of the test, source)
S = {
    "mrd (dip-buy, unseen 2005-15)":           (2.06, 10.5, "m1 unseen; 1994-2004 extra unseen weak"),
    "rot (alpha next to MRD, unseen 2006-15)": (2.42, 10.0, "m3_rot_engine"),
    "tme (per-window 2010-26, 3 eras pooled)": ((2.9 + 3.0 + 1.2) / np.sqrt(3), 17.0, "m3_tme_windows"),
    "auct (per-window 2010-26, 3 eras pooled)": ((1.2 + 1.6 + 1.4) / np.sqrt(3), 17.0, "m3_auct_recent"),
    "pead (point-in-time S&P, 3 periods)":     ((0.4 + 0.9 + 1.6) / np.sqrt(3) * 0.6, 22.0, "pead_pit/pead_removed (~0 since 2020)"),
}
out = ["# Multiple-testing haircut of the live sleeves (17 Dec 2026, run J)", "",
       "Two-sided p from the honest t; Bonferroni over M tests. M=1: idea came from the literature with a fixed rule (counts as one test);",
       "M=25: the families that reached an unseen check; M=150: every family the mission tried. Haircut Sharpe = t_adj / sqrt(years).", "",
       "| sleeve | t | years | Sharpe (raw) | p | t-hurdle M=25 | p*25 | Sharpe M=25 | p*150 | Sharpe M=150 |", "|---|---|---|---|---|---|---|---|---|---|"]
for k, (t, y, src) in S.items():
    p = 2 * (1 - norm.cdf(t))
    row = [k, f"{t:.2f}", f"{y:.0f}", f"{t/np.sqrt(y):.2f}", f"{p:.4f}"]
    for M in (25, 150):
        hurdle = norm.ppf(1 - 0.025 / M)
        pa = min(1.0, p * M); ta = norm.ppf(1 - pa / 2) if pa < 1 else 0.0
        if M == 25: row.append(f"{hurdle:.2f}")
        row += [f"{pa:.3f}", f"{ta/np.sqrt(y):.2f}"]
    out.append("| " + " | ".join(row) + " |")
h25, h150 = norm.ppf(1 - 0.025 / 25), norm.ppf(1 - 0.025 / 150)
out += ["", f"Hurdles: t >= {h25:.2f} (M=25), t >= {h150:.2f} (M=150); HLZ suggest ~3.0 for new factors.", "",
        "Verdict:",
        "- tme is the only sleeve that clears even M=150 (t ~4.1 pooled) -> strongest, and it has an outside mechanism (index extension).",
        "- auct and rot clear only M=1..~10: both are literature ideas (Lou-Yan-Zhang auction cycle; time-series momentum), so M=1 is fair,",
        "  but treat them as 'probably real, small'.",
        "- mrd (t 2.06 unseen) does NOT survive a haircut if counted as one of 25+ tries; it was picked from 903 variants, so only the",
        "  unseen test counts and that is one test -> keep as 'plausible', which matches M1 (QQQ-like return, half the drawdown).",
        "- pead ~0 after survivorship -> no evidence; matches the 13 Dec 'expect ~0' line.",
        "- Real-money order of proof stays: tme > auct/rot > mrd > pead. Nothing changes on paper; option D (Felix's real account)",
        "  is a risk-management rule (vol sizing), not an alpha claim, so it needs no haircut."]
open(__file__.replace(".py", ".md"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
