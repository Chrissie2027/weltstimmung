"""Erzeugt eine eigenständige 3D-Webseite (eine HTML-Datei, läuft offline) aus einem oder mehreren Tagen.

Beispiel:  python web.py                                (heute, bis jetzt)
           python web.py --date 2026-09-28 2020-03-11
"""

import argparse
import base64
import gzip
import hashlib
import json
import shutil
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from cameo import KINDS_EN, label
from englisch import translate
from fetch import DATA_DIR, load_day
from impulse import impulse
from laender import NAMES, NAMES_EN, SAME, slug
from palette import ABSOLUTE, STOPS, STOPS_CVD, relative_scale
from themen import countries, mood, topics
from ueberschriften import improve

HERE = Path(__file__).parent
LEGAL = HERE / "seiten" / "impressum.html"
# Vorschau beim Teilen: Messenger verlangen vollständige Adressen, deshalb steht hier die der veröffentlichten Seite
SITE_URL = "https://chrissie2027.github.io/weltstimmung/"
ASSETS = ("vorschau.jpg", "vorschau-en.jpg", "symbol.svg", "symbol.png")
# Je Sprache: Ordner, Kennung, Name, Titel, Beschreibung und Bild der Vorschau, Beschreibung des Bildes
PAGES = {
    "de": ("", "de_DE", "Weltstimmung", "Weltstimmung: die Nachrichten des Tages als Licht",
           "Jeder Lichtpunkt ist ein Ereignis aus den Nachrichten. Die Farbe zeigt, ob negativ oder positiv berichtet wird.",
           "vorschau.jpg", "Globus aus farbigen Lichtpunkten und Lichtbögen vor dunklem Hintergrund"),
    "en": ("en/", "en_GB", "Weltstimmung", "Weltstimmung: the day’s news as light",
           "Every point of light is an event from the news. Its colour shows whether the coverage is negative or positive.",
           "vorschau-en.jpg", "Globe made of coloured points and arcs of light on a dark background"),
}


def head(lang: str) -> str:
    """Kopfzeilen der Onlinefassung: Symbol, Sprachfassungen und Vorschau beim Teilen."""
    folder, locale, site, title, text, image, alt = PAGES[lang]
    root = "../" if folder else ""
    return f"""<link rel="icon" href="{root}symbol.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}symbol.png">
<link rel="canonical" href="{SITE_URL}{folder}">
<link rel="alternate" hreflang="de" href="{SITE_URL}">
<link rel="alternate" hreflang="en" href="{SITE_URL}en/">
<meta property="og:type" content="website">
<meta property="og:locale" content="{locale}">
<meta property="og:site_name" content="{site}">
<meta property="og:url" content="{SITE_URL}{folder}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{text}">
<meta property="og:image" content="{SITE_URL}{image}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">"""


# Streuung in Grad je GDELT-Geotyp: 1=Land, 2/5=Bundesstaat, 3/4=Stadt
JITTER_DEG = {1: 2.2, 2: 0.9, 5: 0.9, 3: 0.12, 4: 0.12}
EVENT = np.dtype([("lon", "<i2"), ("lat", "<i2"), ("t", "<u2"), ("tone", "<i2"),
                  ("gold", "i1"), ("echo", "u1"), ("land", "<u2")])
CODES = sorted(NAMES)  # "land" ist die Stelle in dieser Liste plus 1; 0 = kein bekanntes Land


# Natural Earth, 1:50 Mio., gemeinfrei
MAP_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{}.geojson"
MAP_LAYERS = {"coast": "ne_50m_coastline", "border": "ne_50m_admin_0_boundary_lines_land"}


def pack_map(name: str) -> bytes:
    """Kartenlinien als einzelne Strecken: je zwei Punkte (Länge, Breite) als int16."""
    cache = DATA_DIR / f"{name}.geojson"
    if not cache.exists():
        r = requests.get(MAP_URL.format(name), timeout=60)
        r.raise_for_status()
        r.json()  # nur gültige Dateien speichern
        DATA_DIR.mkdir(exist_ok=True)
        cache.write_bytes(r.content)
    parts = []
    for f in json.loads(cache.read_text(encoding="utf-8"))["features"]:
        g = f["geometry"]
        for line in [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]:
            p = np.asarray(line, float)[:, :2]
            parts.append(np.stack([p[:-1], p[1:]], axis=1).reshape(-1, 2))
    return np.round(np.concatenate(parts) / [180, 90] * 32767).astype("<i2").tobytes()


def _echo(mentions: pd.Series) -> np.ndarray:
    """Medienecho 0..1, logarithmisch; 250 Erwähnungen = 1 (für alle Tage gleich)."""
    return np.clip(np.log1p(mentions.to_numpy()) / np.log1p(250), 0, 1)


def pack_events(df: pd.DataFrame, rng: np.random.Generator) -> bytes:
    n = len(df)
    spread = df.geo_type.map(JITTER_DEG).fillna(0.5).to_numpy()
    dx, dy = rng.normal(0, 1, (2, n)) * spread * 0.6
    lat = np.clip(df.lat.to_numpy() + dy, -89, 89)
    lon = df.lon.to_numpy() + dx / np.cos(np.radians(lat)).clip(0.3)
    lon = (lon + 180) % 360 - 180
    out = np.zeros(n, EVENT)
    out["lon"] = np.round(lon / 180 * 32767)
    out["lat"] = np.round(lat / 90 * 32767)
    # Meldungen kommen in 15-Minuten-Paketen; innerhalb des Pakets zufällig verteilen. Etwas Abstand zu den Rändern,
    # sonst rutscht ein Punkt beim Runden in die vorige Viertelstunde
    out["t"] = np.floor((df.minute.to_numpy() + 0.1 + rng.random(n) * 14.8) / 1440 * 65535)
    out["tone"] = np.round(np.clip(df.tone.to_numpy(), -100, 100) / 100 * 32767)
    out["gold"] = np.round(df.goldstein.fillna(0).to_numpy() / 10 * 127)
    out["echo"] = np.round(_echo(df.mentions) * 255)
    out["land"] = pd.Index(CODES).get_indexer(df.country) + 1
    return out.tobytes()


def pack_arcs(df: pd.DataFrame, count: int) -> bytes:
    """Die meistbeachteten Ereignisse zwischen zwei verschiedenen Orten, je Ortspaar eines."""
    e = df.dropna(subset=["a1_lat", "a1_lon", "a2_lat", "a2_lon"])
    dlon = (e.a2_lon - e.a1_lon + 180) % 360 - 180
    dist = np.hypot(e.a2_lat - e.a1_lat, dlon * np.cos(np.radians((e.a1_lat + e.a2_lat) / 2)))
    e = e.assign(dlon=dlon)[dist > 2.5].sort_values("mentions", ascending=False, kind="stable")
    a = e.a1_lat.round(1).astype(str) + "," + e.a1_lon.round(1).astype(str)
    b = e.a2_lat.round(1).astype(str) + "," + e.a2_lon.round(1).astype(str)
    key = np.where(a <= b, a + "|" + b, b + "|" + a)
    e = e[~pd.Series(key, index=e.index).duplicated()].head(count)
    cols = [np.radians(e.a1_lon), np.radians(e.a1_lat), np.radians(e.a1_lon + e.dlon), np.radians(e.a2_lat),
            (e.minute + 7.5) / 1440, e.tone, _echo(e.mentions)]
    return np.stack([np.asarray(c, np.float32) for c in cols], axis=1).astype("<f4").tobytes()


def pack_details(df: pd.DataFrame) -> bytes:
    """Angaben für die Anzeige beim Anklicken, in der Reihenfolge der Punkte. Texte stehen nur einmal in Listen."""
    out = {}
    columns = {"place": df.place, "url": df.url, "actor1": df.actor1, "actor2": df.actor2, "kind": df.event_code.map(label)}
    for name, col in columns.items():
        codes, values = pd.factorize(col.fillna(""))
        out[name] = {"i": codes.tolist(), "v": list(values)}
    for name in ("mentions", "sources", "geo_type"):
        out[name] = df[name].fillna(0).astype(int).tolist()
    raw = json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode()
    return gzip.compress(raw, 9, mtime=0)


def _b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode()


def _variant(df: pd.DataFrame, arcs: int) -> dict:
    """Kennzahlen und Bögen einer Quellenauswahl; die Punkte selbst teilen sich alle Auswahlen."""
    step = df.groupby(df.minute // 15)
    return {
        "n": len(df), "mean": round(float(df.tone.mean()), 2), "scale": relative_scale(df.tone.to_numpy()),
        "count": step.size().reindex(range(96), fill_value=0).tolist(),
        "tone": step.tone.mean().reindex(range(96)).fillna(0).round(3).tolist(),
        "arcs": _b64(pack_arcs(df, arcs)),
        "topics": topics(df), "mood": mood(df),
    }


def _end(day: date, df: pd.DataFrame) -> float:
    """Wie weit der Tag reicht, 0..1; beim laufenden Tag bis zur letzten geladenen Viertelstunde."""
    return 1 if day < datetime.now(timezone.utc).date() else (int(df.minute.max()) + 15) / 1440


def today(translated: bool) -> date:
    """Der laufende Tag (UTC); kurz nach Mitternacht, solange es noch keine Meldungen gibt, der Vortag."""
    day = datetime.now(timezone.utc).date()
    try:
        load_day(day, translated)
        return day
    except RuntimeError:
        print(f"  Für {day} gibt es noch keine Meldungen, nehme den Vortag")
        return day - timedelta(days=1)


def build_day(day: date, arcs: int, translated: bool) -> dict:
    df = load_day(day, translated)
    if not translated:
        df = df.assign(translated=False)
    # Erst die englischen, dann die übersetzten: „nur englisch“ ist damit einfach der Anfang der Liste
    df = df.sort_values(["translated", "minute"], kind="stable").reset_index(drop=True)
    df["country"] = df.country.replace(SAME)
    english = df[~df.translated]
    parts = [english] + ([df[df.translated]] if translated else [])
    seed = int(day.strftime("%Y%m%d"))
    events = b"".join(pack_events(p, np.random.default_rng(seed + i)) for i, p in enumerate(parts))
    print(f"  {day}: " + " + ".join(f"{len(p)}" for p in parts) + " Ereignisse")
    variants = [english, df] if translated else [english]
    return {
        "date": day.isoformat(), "end": _end(day, df), "impulse": impulse(day), "events": _b64(events), "details": _b64(pack_details(df)),
        "lands": [countries(v) for v in variants],
        "variants": [_variant(v, arcs) for v in variants],
    }


def all_topics(days: list[dict]) -> list[dict]:
    """Alle Themen, die der Welt zuerst, dann die der Länder mit den meisten Meldungen."""
    world = [t for d in days for v in d["variants"] for t in v["topics"]]
    lands = sorted((c for d in days for v in d["lands"] for c in v.values()), key=lambda c: -c["n"])
    return world + [t for c in lands for t in c["topics"]]


def write_page(path: Path, template: str, data: dict, lang: str, other: str) -> None:
    """Eine Sprachfassung schreiben; other ist der Verweis auf die andere."""
    days = [d | {"impulse": d["impulse"][lang], "variants": [v | {"mood": v["mood"][lang], "topics": [t | {"place": t["place"][lang]} for t in v["topics"]]}
                              for v in d["variants"]]} for d in data["days"]]
    data = data | {"days": days, "other": other}
    if data["online"]:
        root = "../" if PAGES[lang][0] else ""
        data |= {"extra": root + data["extra"], "stand": root + "stand.json"}
    if lang == "en":
        data["kinds"] = KINDS_EN
    html = template.replace("<!--ONLINE-->\n", head(lang) + "\n" if data["online"] else "")
    html = html.replace("/*DATA*/null", json.dumps(data).replace("<", "\\u003c"))
    path.parent.mkdir(exist_ok=True)
    path.write_text(html, encoding="utf-8")
    print(f"  → {path} ({path.stat().st_size / 1e6:.1f} MB)")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--date", nargs="+", type=date.fromisoformat,
                   help="ein oder mehrere Tage, JJJJ-MM-TT (Standard: heute, bis jetzt)")
    p.add_argument("--boegen", type=int, default=1500, help="Anzahl der Verbindungsbögen (Standard 1500)")
    p.add_argument("--nur-englisch", action="store_true",
                   help="übersetzte Meldungen weglassen (Standard: alle Sprachen, auf der Seite umschaltbar)")
    p.add_argument("--uebersetzt", action="store_true", help=argparse.SUPPRESS)  # früherer Schalter, jetzt Standard
    p.add_argument("--out", type=Path, default=HERE / "out" / "weltstimmung_3d.html")
    p.add_argument("--online", action="store_true", help="Webauftritt mit Impressum nach site/ schreiben (statt --out)")
    args = p.parse_args()
    if args.online:
        legal = LEGAL.read_text(encoding="utf-8")
        if "[AUSFÜLLEN: " in legal.split("</style>")[-1]:
            p.error(f"In {LEGAL.relative_to(HERE)} fehlen noch Angaben (Stellen mit [AUSFÜLLEN: …]).")
        args.out = HERE / "site" / "index.html"
    days = args.date or [today(not args.nur_englisch)]
    data = {"online": args.online, "absolute": ABSOLUTE, "palettes": [STOPS, STOPS_CVD],
            "map": {k: base64.b64encode(pack_map(v)).decode() for k, v in MAP_LAYERS.items()},
            "days": [build_day(d, args.boegen, not args.nur_englisch) for d in days]}
    improve(all_topics(data["days"]))
    data["lands"] = {"codes": CODES, "names": {c: [NAMES[c], NAMES_EN[c], slug(c)] for c in CODES}, "days": [d.pop("lands") for d in data["days"]]}
    args.out.parent.mkdir(exist_ok=True)
    if args.online:
        # Kartentexte, Länder und Weltkarte braucht erst, wer klickt: eigene Datei, die nach dem ersten Bild geladen wird.
        # Der Name hängt am Inhalt, damit Seite und Texte nie aus verschiedenen Läufen stammen.
        extra = json.dumps({"map": data.pop("map"), "lands": data.pop("lands"), "details": [d.pop("details") for d in data["days"]]})
        data["extra"] = f"texte-{hashlib.sha256(extra.encode()).hexdigest()[:12]}.js"
        for old in args.out.parent.glob("texte-*.js"):
            old.unlink()
        (args.out.parent / data["extra"]).write_text(f"EXTRA({extra})", encoding="utf-8")
    template = (HERE / "web_template.html").read_text(encoding="utf-8")
    english = args.out.parent / "en" / "index.html" if args.online else args.out.with_stem(args.out.stem + "_en")
    write_page(args.out, template, data, "de", "en/" if args.online else english.name)
    write_page(english, translate(template), data, "en", "../" if args.online else args.out.name)
    if args.online:
        # Danach fragen geöffnete Seiten, um auf neue Daten hinzuweisen
        stand = {k: data["days"][0][k] for k in ("date", "end")}
        (args.out.parent / "stand.json").write_text(json.dumps(stand), encoding="utf-8")
        (args.out.parent / LEGAL.name).write_text(legal, encoding="utf-8")
        for name in ASSETS:
            shutil.copyfile(LEGAL.parent / name, args.out.parent / name)


if __name__ == "__main__":
    main()
