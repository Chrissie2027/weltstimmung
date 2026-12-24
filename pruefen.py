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
from datetime import datetime, timedelta, timezone
from pathlib import Path

from web import ASSETS, EVENT, SITE_URL

BROWSERS = ("google-chrome", "chromium", "chromium-browser")


def check(ok: bool, message: str) -> None:
    if not ok:
        sys.exit(f"FEHLER: {message}")


def check_files(site: Path) -> dict:
    """Dateien, Kopfzeilen und Daten; gibt die eingebetteten Daten zurück."""
    for name in ("index.html", "impressum.html", "stand.json", *ASSETS):
        check((site / name).is_file() and (site / name).stat().st_size > 0, f"{name} fehlt oder ist leer")
    html = (site / "index.html").read_text(encoding="utf-8")
    check("<!--ONLINE-->" not in html and "/*DATA*/" not in html, "Platzhalter in index.html nicht ersetzt")
    check(f'content="{SITE_URL}vorschau.jpg"' in html, "Vorschaubild fehlt in den Kopfzeilen")
    found = re.search(r"^const DATA = (.*);$", html, re.M)
    check(found is not None, "keine Daten in index.html")
    data = json.loads(found[1])

    raw = (site / data["extra"]).read_text(encoding="utf-8")
    check(raw.startswith("EXTRA(") and raw.endswith(")"), f"{data['extra']} ist unvollständig")
    extra = json.loads(raw[6:-1])
    check(hashlib.sha256(raw[6:-1].encode()).hexdigest()[:12] in data["extra"], "Texte passen nicht zur Seite")
    check(all(extra["map"].get(k) for k in ("coast", "border")), "Weltkarte fehlt")
    check(len(data["days"]) == len(extra["details"]) == 1, "die Seite soll genau einen Tag enthalten")

    day = data["days"][0]
    n = len(base64.b64decode(day["events"])) / EVENT.itemsize
    details = json.loads(gzip.decompress(base64.b64decode(extra["details"][0])))
    check(n > 0 and n == day["variants"][-1]["n"], "Zahl der Ereignisse stimmt nicht")
    check(len(details["mentions"]) == n and len(details["url"]["i"]) == n, "Kartentexte passen nicht zu den Ereignissen")
    stand = json.loads((site / "stand.json").read_text(encoding="utf-8"))
    check(stand == {k: day[k] for k in ("date", "end")}, "stand.json passt nicht zur Seite")
    check(0 < day["end"] <= 1, "Uhrzeit des Datenstands ist ungültig")
    for v in day["variants"]:
        check(sum(v["count"]) == v["n"], "Zeitleiste passt nicht zu den Ereignissen")
        check(all(0 <= t["event"] < v["n"] and t["title"] for t in v["topics"]), "ein Thema zeigt auf kein Ereignis")
    print(f"  Dateien und Daten in Ordnung: {day['date']}, {n:.0f} Ereignisse, {len(day['variants'][-1]['topics'])} Themen")
    return data


def check_age(data: dict) -> None:
    """Alte Daten sind nur ein Hinweis: Liefert GDELT gerade nichts, ist eine ältere Seite besser als keine."""
    day = data["days"][0]
    until = datetime.fromisoformat(day["date"]).replace(tzinfo=timezone.utc) + timedelta(days=day["end"])
    hours = (datetime.now(timezone.utc) - until).total_seconds() / 3600
    if hours > 3:
        print(f"::warning::Die neuesten Meldungen sind {hours:.0f} Stunden alt")


def check_browser(site: Path) -> None:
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
                     (site / "index.html").resolve().as_uri()],
                    capture_output=True, text=True, timeout=90).stdout
            except subprocess.TimeoutExpired:
                continue
        if re.search(r'<button id="gotour">', dom):
            print("  Seite startet im Browser")
            return
        if 'id="gotour"' not in dom:
            continue
        message = re.search(r'<div id="err"[^>]*>(.+?)</div>', dom, re.S)
        problem = message[1][:500] if message else "der Einstieg erscheint nicht"
    check(not problem, f"Seite startet nicht im Browser: {problem}")
    print("::warning::Chrome hat nicht geantwortet, Seite nicht im Browser geprüft")


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "site"
    check_age(check_files(folder))
    check_browser(folder)
