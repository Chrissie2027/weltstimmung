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


def normalize(tone: np.ndarray, scale: tuple[float, float, float]) -> np.ndarray:
    lo, mid, hi = scale
    return np.clip(np.where(tone < mid, (tone - mid) / (mid - lo), (tone - mid) / (hi - mid)), -1, 1)


def position_to_rgb(t: np.ndarray) -> np.ndarray:
    """Farben zu normierten Positionen −1..+1, Rückgabe (3, ...) float32."""
    xs = [s[0] for s in STOPS]
    return np.stack([np.interp(t, xs, [s[1][c] for s in STOPS]).astype(np.float32) for c in range(3)])


def tone_to_weights(tone: np.ndarray, scale: tuple[float, float, float]) -> np.ndarray:
    """Statt einer Farbe (Position 0..1, 1, 0): aufsummiert ergibt Kanal 0 / Kanal 1 die mittlere Tonalität."""
    t = normalize(np.asarray(tone, dtype=np.float64), scale) * 0.5 + 0.5
    return np.stack([t, np.ones_like(t), np.zeros_like(t)], axis=1).astype(np.float32)


def tone_to_rgb(tone: np.ndarray, scale: tuple[float, float, float] = ABSOLUTE) -> np.ndarray:
    """Bildet Tonalitätswerte auf Farben ab, Rückgabe (n, 3) float32."""
    xs = np.array([s[0] for s in STOPS])
    cols = np.array([s[1] for s in STOPS])
    t = normalize(np.asarray(tone, dtype=np.float64), scale)
    return np.stack([np.interp(t, xs, cols[:, c]) for c in range(3)], axis=1).astype(np.float32)
