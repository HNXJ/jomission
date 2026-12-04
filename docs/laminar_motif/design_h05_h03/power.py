"""95% t half-widths: plain and Holm-first-step (family 6) for D_u SDs, and the H03 contrast I."""
import math

from scipy.stats import t

for n in (8, 12, 16):
    tp = t.ppf(0.975, n - 1)
    th = t.ppf(1 - 0.05 / 12, n - 1)  # Holm first step, family of 6, two-sided
    row = [f"n={n}", f"t95={tp:.3f}", f"tHolm6={th:.3f}"]
    for sd in (0.14, 0.32, 0.413):
        row.append(f"SD{sd}: hw={tp * sd / math.sqrt(n):.3f} holm={th * sd / math.sqrt(n):.3f}")
    # H03 I: four independent cells, each with paired-difference SD s -> SD(I) = sqrt(2) s
    for name, s in (("r_gm", 0.154), ("m_raw", 0.0087 * math.sqrt(2))):
        row.append(f"I[{name}] hw={tp * math.sqrt(2) * s / math.sqrt(n):.4f}")
    print("  ".join(row))
