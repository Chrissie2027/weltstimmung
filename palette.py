"""Farbverlauf für die Tonalität: Angst/Trauer → Ruhe → Hoffnung."""

import numpy as np

# (Position −1..+1, RGB 0..1) – weiter Farbtonbereich, damit Regionen sich beim Überlagern
# nicht zu einem einheitlichen Lila vermischen
STOPS = [
    (-1.00, (0.22, 0.20, 1.00)),  # Indigo: Angst
    (-0.45, (0.15, 0.62, 1.00)),  # Azur: Sorge
    (0.00, (1.00, 0.84, 0.50)),   # Gold: Ruhe
    (0.45, (1.00, 0.48, 0.22)),   # Orange: Zuversicht
    (1.00, (1.00, 0.22, 0.58)),   # Rosa: Hoffnung
]

# Feste Skala (Tonalitätswerte für −1, 0, +1): vergleichbar über alle Tage
ABSOLUTE = (-10.0, 0.0, 7.0)


def relative_scale(tone: np.ndarray) -> tuple[float, float, float]:
    """Skala relativ zum Tag: Mitte = Median, Enden = 8. bzw. 92. Perzentil."""
    lo, mid, hi = np.percentile(tone, [8, 50, 92])
    return float(lo), float(mid), float(hi)
