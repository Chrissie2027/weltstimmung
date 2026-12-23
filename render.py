"""Rendert die Ereignisse eines Tages als Lichtbild (additive Glows, keine Karte)."""

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import gaussian_filter

from palette import position_to_rgb, tone_to_rgb, tone_to_weights

# Streuung in Grad je GDELT-Geotyp: 1=Land, 2/5=Bundesstaat, 3/4=Stadt
JITTER_DEG = {1: 2.2, 2: 0.9, 5: 0.9, 3: 0.12, 4: 0.12}
LAT_TOP, LAT_BOTTOM = 75, -50  # sichtbarer Ausschnitt (Antarktis bleibt leer)


def equal_earth(lon: np.ndarray, lat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Equal-Earth-Projektion, x in [-1, 1], y in [-0.487, 0.487] (normiert auf halbe Breite)."""
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    m = np.sqrt(3) / 2
    lam, phi = np.radians(lon), np.radians(lat)
    th = np.arcsin(m * np.sin(phi))
    th2 = th * th
    th6 = th2 * th2 * th2
    x = 2 * np.sqrt(3) * lam * np.cos(th) / (3 * (9 * a4 * th6 * th2 + 7 * a3 * th6 + 3 * a2 * th2 + a1))
    y = th * (a4 * th6 * th2 + a3 * th6 + a2 * th2 + a1)
    x_max = 2 * np.sqrt(3) * np.pi / (3 * a1)
    return x / x_max, y / x_max


def map_aspect() -> float:
    """Seitenverhältnis (Breite/Höhe) des sichtbaren Kartenausschnitts."""
    _, top = equal_earth(np.array([0.0]), np.array([LAT_TOP]))
    _, bottom = equal_earth(np.array([0.0]), np.array([LAT_BOTTOM]))
    return float(2 / (top - bottom)[0])


def _blur(img: np.ndarray, sigma: float) -> np.ndarray:
    """Gaußscher Weichzeichner; große Radien werden auf verkleinertem Bild berechnet."""
    if sigma <= 6:
        return gaussian_filter(img, sigma, mode="constant")
    f = max(1, int(sigma / 3))
    h, w = img.shape
    hc, wc = h // f * f, w // f * f
    small = img[:hc, :wc].reshape(hc // f, f, wc // f, f).mean(axis=(1, 3))
    small = gaussian_filter(small, sigma / f, mode="constant")
    return np.asarray(Image.fromarray(small, mode="F").resize((w, h), Image.BILINEAR))


def _splat(h: int, w: int, x: np.ndarray, y: np.ndarray, rgb: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """Akkumuliert gewichtete Farbpunkte in einem (3, h, w)-Puffer."""
    xi, yi = np.round(x).astype(np.int64), np.round(y).astype(np.int64)
    ok = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
    idx = yi[ok] * w + xi[ok]
    out = np.empty((3, h, w), np.float32)
    for c in range(3):
        out[c] = np.bincount(idx, weights=(rgb[ok, c] * weight[ok]), minlength=h * w).reshape(h, w)
    return out


def _arc_pairs(df: pd.DataFrame, max_arcs: int) -> pd.DataFrame:
    """Fasst Ereignisse zwischen zwei verschiedenen Akteursorten zu ungerichteten Ortspaaren zusammen."""
    e = df.dropna(subset=["a1_lat", "a1_lon", "a2_lat", "a2_lon"])
    k1 = (e.a1_lat.round(1).astype(str) + "," + e.a1_lon.round(1).astype(str)).to_numpy()
    k2 = (e.a2_lat.round(1).astype(str) + "," + e.a2_lon.round(1).astype(str)).to_numpy()
    first = k1 <= k2
    e = e.assign(
        key=np.where(first, k1 + "|" + k2, k2 + "|" + k1),
        lat1=np.where(first, e.a1_lat, e.a2_lat), lon1=np.where(first, e.a1_lon, e.a2_lon),
        lat2=np.where(first, e.a2_lat, e.a1_lat), lon2=np.where(first, e.a2_lon, e.a1_lon),
        w=e.mentions.astype(float),
    )
    e = e[e.key.str.split("|").str[0] != e.key.str.split("|").str[1]]
    e = e.assign(wtone=e.tone * e.w, wgold=e.goldstein * e.w)
    g = e.groupby("key").agg(
        lat1=("lat1", "first"), lon1=("lon1", "first"), lat2=("lat2", "first"), lon2=("lon2", "first"),
        w=("w", "sum"), wtone=("wtone", "sum"), wgold=("wgold", "sum"), n=("w", "size"),
    )
    g["tone"] = g.wtone / g.w
    g["goldstein"] = g.wgold / g.w
    dlon = (g.lon2 - g.lon1 + 180) % 360 - 180
    g = g[np.hypot(g.lat2 - g.lat1, dlon * np.cos(np.radians((g.lat1 + g.lat2) / 2))) > 2.5]
    return g.nlargest(max_arcs, "w").reset_index(drop=True)


def _arcs(
    pairs: pd.DataFrame, h: int, w: int, project, scale: tuple[float, float, float], s: float, unit: float, encode
) -> np.ndarray:
    """Zeichnet Ortspaare als angehobene Lichtbögen (kürzerer Weg, bricht an der Datumsgrenze um)."""
    lat1, lon1 = pairs.lat1.to_numpy(), pairs.lon1.to_numpy()
    lat2 = pairs.lat2.to_numpy()
    lon2 = lon1 + (pairs.lon2.to_numpy() - lon1 + 180) % 360 - 180  # kürzerer Weg über die Datumsgrenze
    dlat, dlon = lat2 - lat1, (lon2 - lon1) * np.cos(np.radians((lat1 + lat2) / 2))
    dist = np.hypot(dlat, dlon)  # grob in Grad
    # Anhebung senkrecht zur Verbindung, stets polwärts (wie Flugrouten), mit der Länge wachsend
    nlat, nlon = dlon / dist, -dlat / dist
    flip = np.where(nlat * np.sign((lat1 + lat2) / 2 + 1e-9) < 0, -1, 1)
    lift = dist * 0.22 * flip

    # Abtastung: genug Punkte für eine durchgehende Linie
    n_pts = np.clip((dist / 360 * 2 * unit * 1.6 / (0.6 * s)).astype(int), 24, None)
    idx = np.repeat(np.arange(len(pairs)), n_pts)
    t = np.concatenate([np.linspace(0, 1, k, dtype=np.float32) for k in n_pts])
    bump = 4 * t * (1 - t)
    lat = lat1[idx] + dlat[idx] * t + nlat[idx] * lift[idx] * bump
    lon = lon1[idx] + (lon2 - lon1)[idx] * t + nlon[idx] * lift[idx] * bump / np.cos(np.radians(lat)).clip(0.3)
    lat = np.clip(lat, -80, 80)
    lon = (lon + 180) % 360 - 180
    x, y = project(lon, lat)

    # Helligkeit: Medienecho, weich an- und auslaufend, pro Punkt auf die Bogenlänge normiert
    echo = np.log1p(pairs.w.to_numpy())
    strength = (0.25 + echo / echo.max()) ** 2 * 0.9
    weight = strength[idx] * (0.35 + 0.65 * np.sin(np.pi * t).clip(0) ** 0.6)
    rgb = encode(pairs.tone.to_numpy(), scale)
    return _splat(h, w, x, y, rgb[idx], weight)


def _add_colors(img: np.ndarray, lum: np.ndarray, mapped: np.ndarray, k: float) -> np.ndarray:
    """Additive Farbmischung mit Belichtung."""
    hue = img * (mapped / lum)[None] / np.maximum(img.max(axis=0) / lum, 1)[None]  # Farbe bleibt erhalten
    hue = mapped[None] + (hue - mapped[None]) * 1.6  # Sättigung anheben
    white = 1 - np.exp(-img * k)  # nur die hellsten Kerne laufen ins Weiße
    return np.clip(hue * 0.75 + white * 0.25, 0, 1)


def render(
    df: pd.DataFrame,
    width: int,
    height: int,
    seed: int,
    map_box: tuple[int, int, int, int],
    scale: tuple[float, float, float],
    max_arcs: int = 1500,
    averaged: bool = False,
) -> Image.Image:
    """map_box = (links, oben, breite, höhe) des Kartenbereichs; scale = Tonalität für Angst/Ruhe/Hoffnung.

    averaged: Wo sich Licht überlagert, wird die mittlere Tonalität eingefärbt, statt die Farben zu addieren.
    """
    encode = tone_to_weights if averaged else tone_to_rgb
    rng = np.random.default_rng(seed)
    s = width / 2000  # Maßstab: alle Pixelgrößen sind für 2000 px Breite definiert
    n = len(df)

    # Position mit Streuung je nach Genauigkeit der Ortsangabe
    spread = df.geo_type.map(JITTER_DEG).fillna(0.5).to_numpy()
    dx, dy = rng.normal(0, 1, (2, n)) * spread * 0.6
    lat = np.clip(df.lat.to_numpy() + dy, -89, 89)
    lon = df.lon.to_numpy() + dx / np.cos(np.radians(lat)).clip(0.3)
    lon = (lon + 180) % 360 - 180
    px, py = equal_earth(lon, lat)
    bx, by, bw, bh = map_box
    _, top = equal_earth(np.array([0.0]), np.array([LAT_TOP]))
    unit = bw / 2
    x = bx + (px + 1) * unit
    y = by + (top[0] - py) * unit

    def project(lo: np.ndarray, la: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        qx, qy = equal_earth(lo, la)
        return bx + (qx + 1) * unit, by + (top[0] - qy) * unit

    rgb = encode(df.tone.to_numpy(), scale)
    echo = np.log1p(df.mentions.to_numpy()).astype(np.float32)  # Medienecho
    gold = df.goldstein.to_numpy()

    h, w = height, width
    img = np.zeros((3, h, w), np.float32)

    # 1) Kerne: feine, scharfe Lichtpunkte
    cores = _splat(h, w, x, y, rgb, 0.6 + echo)
    for c in range(3):
        img[c] += _blur(cores[c], 0.6 * s) * 1.0

    # 2) Konflikt: zerfaserte Strahlen (Goldstein < 0)
    conf = np.flatnonzero(gold < -1)
    if len(conf):
        steps = 14
        n_rays = (2 + np.abs(gold[conf]) / 1.6).astype(int)
        ev = np.repeat(conf, n_rays)
        ang = rng.random(len(ev)) * 2 * np.pi
        length = (5 + 2.2 * np.abs(gold[ev])) * (0.6 + 0.5 * echo[ev]) * s * (0.5 + rng.random(len(ev)))
        t = np.linspace(0.15, 1, steps, dtype=np.float32)
        rx = (x[ev, None] + np.cos(ang)[:, None] * length[:, None] * t).ravel()
        ry = (y[ev, None] + np.sin(ang)[:, None] * length[:, None] * t).ravel()
        rw = np.tile((1 - t) ** 1.2 * 0.9, len(ev))
        rays = _splat(h, w, rx, ry, np.repeat(rgb[ev], steps, axis=0), rw)
        for c in range(3):
            img[c] += _blur(rays[c], 0.5 * s)

    # 3) Kooperation: rundes, weiches Glühen (Goldstein > 0)
    coop = gold > 1
    glow_w = np.where(coop, 0.4 + gold / 10, 0.25) * (0.5 + echo)
    glow = _splat(h, w, x, y, rgb, glow_w)
    for c in range(3):
        img[c] += _blur(glow[c], 3.5 * s) * 6.0

    # 4) Nebel: Dichte der Weltereignisse als farbige Wolke
    for c in range(3):
        img[c] += _blur(glow[c], 18 * s) * 12.0 + _blur(glow[c], 70 * s) * 18.0

    # 5) Verbindungen: Lichtbögen zwischen den Orten der beiden Akteure
    if max_arcs and {"a1_lat", "a2_lat"} <= set(df.columns):
        pairs = _arc_pairs(df, max_arcs)
        if len(pairs):
            arcs = _arcs(pairs, h, w, project, scale, s, unit, encode)
            for c in range(3):
                img[c] += _blur(arcs[c], 0.7 * s) * 0.5 + _blur(arcs[c], 4 * s) * 1.5

    # Belichtung automatisch aus der Helligkeitsverteilung
    lum = img[1].copy() if averaged else img.mean(axis=0)
    ref = np.percentile(lum[lum > 1e-6], 99.2)
    k = 2.0 / ref
    lum = np.maximum(lum, 1e-9)
    mapped = 1 - np.exp(-lum * k)
    if averaged:
        color = position_to_rgb(np.clip(img[0] / lum, 0, 1) * 2 - 1)
        hot = (1 - np.exp(-lum * k * 0.3)) ** 2 * 0.6  # nur die hellsten Kerne laufen ins Weiße
        light = color * mapped * (1 - hot) + hot
    else:
        light = _add_colors(img, lum, mapped, k)

    # Hintergrund: tiefes Nachtblau mit leichter Vignette und Filmkorn
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / w) ** 2 + ((yy - h / 2) / h) ** 2)
    base = np.array([0.018, 0.022, 0.050], np.float32)[:, None, None]
    edge = np.array([0.006, 0.007, 0.016], np.float32)[:, None, None]
    bg = base + (edge - base) * np.clip(d * 1.6, 0, 1)
    out = 1 - (1 - bg) * (1 - light)  # "screen"-Überblendung
    out += rng.normal(0, 0.006, (1, h, w)).astype(np.float32)
    out = np.clip(out, 0, 1) ** (1 / 1.1)

    return Image.fromarray((out.transpose(1, 2, 0) * 255 + 0.5).astype(np.uint8), "RGB")
