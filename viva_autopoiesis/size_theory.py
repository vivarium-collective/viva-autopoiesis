"""Two-leaflet model of a vesicle fed by a catalyst held inside.

    dNi/dt = S(N) - k Ni - J          J = f (Ni/phi_i - No/phi_o) phi_i phi_o ... net flip, inner to outer
    dNo/dt =        - k No + J

S(N) = s_max M(N), where M is the share of a free catalyst's rate that survives crowding by the
lumen wall. M is measured with the 3D model on vesicles of fixed size (`MEASURED`), not fitted to
the turnover runs. A size is self-set only where M(N)/N falls with N.
"""
import numpy as np

# T = 1.2, ten catalysts, one seed each; (N, share). Used for the predictions below.
WARM = {708: .069, 1026: .250, 1650: .394, 2674: .586}
# Not in WARM because it was measured as a test and broke the saturating form: at 3658 lipids the model
# predicted .68 and the run gave .448. Product inhibition inside the lumen is missing here, so treat share()
# as unsafe above about 2,700 lipids.
WARM_FAILED = {3658: .448}
# lipids: share of the free-space synthesis rate (pilot, one seed, T = 1.1, ten catalysts)
MEASURED = {650: .030, 1000: .200, 1600: .401}
INNER = .30       # inner-leaflet share at rest (graded m1 vesicles)
FLIP = {(1.6, 1.1): 4.3e-4, (1.5, 1.1): 1.0e-3, (1.6, 1.2): 1.1e-3, (1.7, 1.3): 1.5e-3}  # per inner lipid


def share(N, table=None):
    """M(N): monotone interpolation in lumen radius; saturates at the free-space rate."""
    t = table or MEASURED
    n = np.array(sorted(t), float)
    y = -np.log(1 - np.array([t[k] for k in sorted(t)]))
    # crowding acts over a wall layer: 1 - M ~ exp(-(R - R0)/l), R ~ sqrt(N)
    a, b = np.polyfit(np.sqrt(n), y, 1)
    return np.clip(1 - np.exp(-(a * np.sqrt(N) + b)), 0, 1)


def steady_sizes(ratio, table=None, lo=300, hi=20000):
    """Sizes where s_max M(N) = k N, ratio = s_max/k; returns [(N, stable)]."""
    N = np.linspace(lo, hi, 40000)
    g = ratio * share(N, table) - N
    i = np.where(np.sign(g[1:]) != np.sign(g[:-1]))[0]
    return [(float(N[j]), bool(g[j] > 0)) for j in i]


def smallest_stable(table=None):
    """The size where M(N)/N peaks: below it a vesicle cannot regulate itself."""
    N = np.linspace(300, 20000, 40000)
    return float(N[np.argmax(share(N, table) / N)])


def drift(N, s_max, k, table=None):
    """Predicted dN/dt at size N."""
    return s_max * share(N, table) - k * N


def flip_demand(k):
    """Net inner-to-outer flip per inner lipid needed if all supply enters the inner leaflet."""
    return k * (1 - INNER) / INNER
