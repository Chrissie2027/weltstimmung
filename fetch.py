"""Lädt die GDELT-2.0-Events eines Tages (96 Viertelstunden-Dateien) und cached sie als Parquet."""

import io
import os
import time
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

# Direkt aus dem Speicher von GDELT: data.gdeltproject.org meldet neue Dateien bis zu einer Stunde lang als fehlend
BASE = "https://storage.googleapis.com/data.gdeltproject.org/gdeltv2"
DATA_DIR = Path(__file__).parent / "data"

# Spaltenindizes im GDELT-2.0-Event-Export (61 Spalten, tab-getrennt)
COLUMNS = {
    0: "id",
    6: "actor1",
    16: "actor2",
    25: "is_root",
    26: "event_code",
    29: "quad_class",
    30: "goldstein",
    31: "mentions",
    32: "sources",
    34: "tone",
    35: "a1_geo_type",
    40: "a1_lat",
    41: "a1_lon",
    43: "a2_geo_type",
    48: "a2_lat",
    49: "a2_lon",
    51: "geo_type",
    52: "place",
    53: "country",
    56: "lat",
    57: "lon",
    59: "added",
    60: "url",
}
DECIMALS = ["goldstein", "tone", "a1_lat", "a1_lon", "a2_lat", "a2_lon", "lat", "lon"]


def _file_urls(day: date, kind: str = "export") -> list[str]:
    stamp = day.strftime("%Y%m%d")
    return [
        f"{BASE}/{stamp}{h:02d}{m:02d}00.{kind}.CSV.zip"
        for h in range(24)
        for m in (0, 15, 30, 45)
    ]


def _download(url: str) -> pd.DataFrame | None | bool:
    """Ereignisse einer Viertelstunde; None = Datei gibt es (noch) nicht, False = Laden fehlgeschlagen."""
    for _ in range(3):
        try:
            r = requests.get(url, timeout=60)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                raw = z.read(z.namelist()[0])
            df = pd.read_csv(
                io.BytesIO(raw),
                sep="\t",
                header=None,
                usecols=list(COLUMNS),
                dtype={6: str, 16: str, 26: str, 52: str, 53: str, 60: str},
                quoting=3,
            ).rename(columns=COLUMNS)
            # Eine verstümmelte Zahl soll nur ihre Zeile kosten, nicht den ganzen Lauf
            df[DECIMALS] = df[DECIMALS].apply(pd.to_numeric, errors="coerce")
            return df
        except (requests.RequestException, zipfile.BadZipFile, zlib.error, EOFError, ValueError, IndexError):  # auch leere oder kaputte Dateien
            continue
    return False


def _complete_from(day: date) -> float:
    """Zeitpunkt, ab dem der Tag (UTC) samt Nachzüglern vorbei ist."""
    return (datetime(day.year, day.month, day.day, tzinfo=timezone.utc) + timedelta(days=1, hours=1)).timestamp()


def _finished(cache: Path, day: date) -> bool:
    """Wurde der Zwischenspeicher erst geschrieben, als der Tag vorbei war?"""
    return cache.stat().st_mtime >= _complete_from(day)


def load_day(day: date, translated: bool = False) -> pd.DataFrame:
    """Gibt alle georeferenzierten Ereignisse des Tages zurück (mit Cache).

    GDELT trennt englischsprachige Quellen und maschinell übersetzte Meldungen aus anderen Sprachen.
    Mit translated=True folgen die übersetzten auf die englischen (Spalte "translated").
    """
    df = _load(day, "export", "")
    if not translated:
        return df
    other = _load(day, "translation.export", "_uebersetzt")
    both = pd.concat([df.assign(translated=False), other.assign(translated=True)], ignore_index=True)
    return both.drop_duplicates("id").reset_index(drop=True)


def _load(day: date, kind: str, suffix: str) -> pd.DataFrame:
    DATA_DIR.mkdir(exist_ok=True)
    cache = DATA_DIR / f"events_{day:%Y%m%d}{suffix}.parquet"
    old = None
    if cache.exists():
        df = pd.read_parquet(cache)
        if set(COLUMNS.values()) <= set(df.columns):
            if _finished(cache, day):
                return df
            old = df
        else:
            print("  Cache ohne neue Spalten – lade neu")

    # Laufender Tag: nur Viertelstunden, die schon vorbei sind und noch fehlen
    now = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    have = set() if old is None else set(old.added.astype(str))
    stamps = [(u, u.rsplit("/", 1)[1][:14]) for u in _file_urls(day, kind)]
    urls = [u for u, stamp in stamps if stamp <= now and stamp not in have]
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(_download, urls))
    failed = sum(r is False for r in results)
    frames = [r for r in results if isinstance(r, pd.DataFrame)]
    if failed:
        print(f"  Achtung: {failed} Dateien nicht erreichbar, der nächste Aufruf versucht es erneut")
    if not frames and old is None:
        if failed:
            raise ConnectionError(f"GDELT ist nicht erreichbar, keine Daten für {day}.")
        raise RuntimeError(f"Keine GDELT-Daten für {day} gefunden (erst ab 2015-02-19 verfügbar).")
    print(f"  {len(frames)}/{len(urls)} Dateien geladen")

    df = pd.concat(([] if old is None else [old]) + frames, ignore_index=True)
    df = df.dropna(subset=["lat", "lon", "tone"])
    df = df[(df.lat.abs() <= 90) & (df.lon.abs() <= 180)]
    df = df.drop_duplicates("id")
    df["minute"] = (df.added // 100 % 100) + (df.added // 10000 % 100) * 60
    df = df.sort_values("added", kind="stable").reset_index(drop=True)
    # Erst fertig schreiben, dann austauschen: So liest niemand eine halbe Datei
    part = cache.with_suffix(f".{os.getpid()}.tmp")
    df.to_parquet(part)
    if failed:
        # Gilt damit als unvollständig. Nicht einfach 0: Der Workflow löscht alte Dateien nach diesem Datum
        stamp = min(time.time(), _complete_from(day) - 1)
        os.utime(part, (stamp, stamp))
    part.replace(cache)
    return df


if __name__ == "__main__":
    import sys

    d = date.fromisoformat(sys.argv[1])
    events = load_day(d)
    print(events.describe())
    print(len(events), "Ereignisse")
