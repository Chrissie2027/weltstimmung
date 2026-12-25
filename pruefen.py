"""Prüft die fertige Seite in site/, bevor sie veröffentlicht wird. Findet es einen Fehler, bleibt die alte Fassung online.

Beispiel:  python web.py --online && python pruefen.py
"""

import base64
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from web import ASSETS, EVENT, PAGES, SITE_URL

BROWSERS = ("google-chrome", "chromium", "chromium-browser")


def check(ok: bool, message: str) -> None:
    if not ok:
        sys.exit(f"FEHLER: {message}")


def check_files(site: Path) -> dict:
    """Dateien, Kopfzeilen und Daten beider Sprachen; gibt die Daten der deutschen Seite zurück."""
    for name in ("index.html", "en/index.html", "impressum.html", "stand.json", *ASSETS):
        check((site / name).is_file() and (site / name).stat().st_size > 0, f"{name} fehlt oder ist leer")
    data, english = (check_page(site, lang) for lang in ("de", "en"))
    check(data["days"][0]["events"] == english["days"][0]["events"], "Deutsche und englische Seite zeigen verschiedene Daten")
    return data


def check_page(site: Path, lang: str) -> dict:
    folder = site / PAGES[lang][0]
    html = (folder / "index.html").read_text(encoding="utf-8")
    check("<!--ONLINE-->" not in html and "/*DATA*/" not in html, f"Platzhalter nicht ersetzt ({lang})")
    check(f'<html lang="{lang}">' in html, f"falsche Sprache ({lang})")
    check(f'content="{SITE_URL}{PAGES[lang][5]}"' in html, "Vorschaubild fehlt in den Kopfzeilen")
    found = re.search(r"^const DATA = (.*);$", html, re.M)
    check(found is not None, f"keine Daten in der Seite ({lang})")
    data = json.loads(found[1])

    check((folder / data["extra"]).is_file() and (folder / data["stand"]).is_file(), f"Texte oder Stand fehlen ({lang})")
    raw = (folder / data["extra"]).read_text(encoding="utf-8")
    check(raw.startswith("EXTRA(") and raw.endswith(")"), f"{data['extra']} ist unvollständig")
    extra = json.loads(raw[6:-1])
    check(hashlib.sha256(raw[6:-1].encode()).hexdigest()[:12] in data["extra"], "Texte passen nicht zur Seite")
    check(all(extra["map"].get(k) for k in ("coast", "border")), "Weltkarte fehlt")
    check(len(data["days"]) == len(extra["details"]) == 1, "die Seite soll genau einen Tag enthalten")

    lands = extra["lands"]
    day = data["days"][0]
    n = len(base64.b64decode(day["events"])) / EVENT.itemsize
    details = json.loads(gzip.decompress(base64.b64decode(extra["details"][0])))
    check(n > 0 and n == day["variants"][-1]["n"], "Zahl der Ereignisse stimmt nicht")
    check(len(details["mentions"]) == n and len(details["url"]["i"]) == n, "Kartentexte passen nicht zu den Ereignissen")
    stand = json.loads((folder / data["stand"]).read_text(encoding="utf-8"))
    check(stand == {k: day[k] for k in ("date", "end")}, "stand.json passt nicht zur Seite")
    check(len(day["impulse"]) == 2 and all(day["impulse"]), "Impuls des Tages fehlt")
    check(0 < day["end"] <= 1, "Uhrzeit des Datenstands ist ungültig")
    for v in day["variants"]:
        check(sum(v["count"]) == v["n"], "Zeitleiste passt nicht zu den Ereignissen")
        check(all(0 <= t["event"] < v["n"] and t["title"] for t in v["topics"]), "ein Thema zeigt auf kein Ereignis")
    for v, countries in zip(day["variants"], lands["days"][0], strict=True):
        check(all(c in lands["names"] and 0 < e["n"] <= v["n"] and all(0 <= t["event"] < v["n"] for t in e["topics"])
                  for c, e in countries.items()), "Länderdaten passen nicht zu den Ereignissen")
    print(f"  Dateien und Daten in Ordnung ({lang}): {day['date']}, {n:.0f} Ereignisse, {len(day['variants'][-1]['topics'])} Themen")
    return data


def check_age(data: dict) -> None:
    """Alte Daten sind nur ein Hinweis: Liefert GDELT gerade nichts, ist eine ältere Seite besser als keine."""
    day = data["days"][0]
    until = datetime.fromisoformat(day["date"]).replace(tzinfo=timezone.utc) + timedelta(days=day["end"])
    hours = (datetime.now(timezone.utc) - until).total_seconds() / 3600
    if hours > 3:
        print(f"::warning::Die neuesten Meldungen sind {hours:.0f} Stunden alt")


def check_browser(page: Path) -> None:
    """Startet die Seite in Chrome. Der Einstiegsknopf erscheint erst, wenn das erste Bild gezeichnet ist.

    Streikt der Browser selbst, gibt es nur einen Hinweis; ein Fehler ist es, wenn er läuft und die Seite nicht startet.
    """
    browser = next(filter(None, map(shutil.which, BROWSERS)), None)
    if not browser:
        print("::warning::Kein Chrome gefunden, Seite nicht im Browser geprüft")
        return
    problem = ""
    for _ in range(2):  # ein Aussetzer des Browsers soll die Veröffentlichung nicht verhindern
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            try:
                dom = subprocess.run(
                    [browser, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-first-run",
                     f"--user-data-dir={profile}", "--window-size=400,300", "--virtual-time-budget=3000", "--dump-dom",
                     page.resolve().as_uri()],
                    capture_output=True, text=True, timeout=90).stdout
            except subprocess.TimeoutExpired:
                continue
        if re.search(r'<button id="gotour">', dom):
            print(f"  {page} startet im Browser")
            return
        if 'id="gotour"' not in dom:
            continue
        message = re.search(r'<div id="err"[^>]*>(.+?)</div>', dom, re.S)
        problem = message[1][:500] if message else "der Einstieg erscheint nicht"
    check(not problem, f"{page} startet nicht im Browser: {problem}")
    print("::warning::Chrome hat nicht geantwortet, eine Seite nicht im Browser geprüft")


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "site"
    check_age(check_files(folder))
    with ThreadPoolExecutor() as pool:
        list(pool.map(check_browser, (folder / PAGES[lang][0] / "index.html" for lang in PAGES)))
