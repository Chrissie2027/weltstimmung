# Weltstimmung

Ein druckbares Kunstwerk aus den Weltnachrichten eines Tages.
Datenquelle: [GDELT 2.0 Events](https://www.gdeltproject.org/) – automatisch aus Online-Nachrichten
erkannte Ereignisse, im 15-Minuten-Takt, frei zugänglich. Standard sind alle Sprachen, also englische Quellen und
maschinell übersetzte Meldungen aus vielen anderen. Mit `--nur-englisch` zählen nur die englischsprachigen Quellen, die
USA wiegen dann deutlich schwerer.

Jedes Ereignis wird zu einem Lichtpunkt an seinem Ort – ohne Landkarte, die Welt zeichnet sich von selbst:

- **Farbe** = Tonalität der Berichterstattung: Indigo (Angst) → Azur → Gold (Ruhe) → Orange → Rosa (Hoffnung).
  Standardmäßig *relativ zum Tag*: Gold = Median des Tages, die Enden = 8. bzw. 92. Perzentil.
  So werden regionale Unterschiede sichtbar; die Legende zeigt die zugehörigen Tonalitätswerte.
  Mit `--palette absolut` gilt eine feste Skala (−10 … 0 … +7), mit der man Tage direkt vergleichen kann.
- **Farbmischung** (`--mischung`): `gemittelt` (Standard) färbt überlagertes Licht nach der mittleren Tonalität ein, passend zur
  Legende und zur 3D-Webseite. `addiert` addiert die Farben: bunter, aber dichte Regionen werden rosa, ohne dass das „Hoffnung“ bedeutet.
- **Größe/Helligkeit** = Medienecho (Anzahl der Erwähnungen)
- **Form** = Goldstein-Skala: Konflikt als zerfaserter Stern mit Strahlen, Kooperation als weiches Glühen
- **Lichtbögen** = Verbindungen zwischen den Orten der beiden Akteure eines Ereignisses (z. B. Washington ↔ Peking).
  Ereignisse zwischen denselben Orten werden gebündelt; gezeichnet werden die stärksten Paare (`--boegen 1500`, `0` = aus).
  Farbe = Tonalität, Helligkeit = Medienecho. Bögen wölben sich polwärts und nehmen den kürzeren Weg, auch über die Datumsgrenze.

## Benutzung

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python main.py --date 2026-09-28 --preview   # schnelle Vorschau (2000 px)
.venv/bin/python main.py --date 2026-09-28             # Druck: 60×40 cm, 300 dpi, PNG + PDF
.venv/bin/python main.py --date 2020-03-11 --size 90x60 --dpi 240
.venv/bin/python main.py --date 2026-09-28 --boegen 0          # ohne Verbindungsbögen
.venv/bin/python main.py --date 2026-09-28 --nur-englisch      # nur englische Quellen
```

Verfügbar ab 19.02.2015. Die Rohdaten werden in `data/` zwischengespeichert, die Bilder landen in `out/`
(Zusätze im Namen: `_alle-sprachen` bzw. nichts bei nur englisch, `_gemittelt` bzw. nichts bei addiert).
Das Bild ist für ein Datum reproduzierbar (fester Zufalls-Seed).

## 3D-Webseite

```bash
.venv/bin/python web.py                                # heute bis jetzt → out/weltstimmung_3d.html
.venv/bin/python web.py --date 2026-09-28 2020-03-11   # bestimmte Tage
```

Ohne `--date` enthält die Seite nur den laufenden Tag (UTC). Jeder weitere Aufruf lädt die inzwischen erschienenen
Viertelstunden nach. Kurz nach Mitternacht UTC, solange es noch keine Meldungen gibt, erscheint der Vortag.

Eine einzelne HTML-Datei, die ohne Internet und ohne Server im Browser läuft (WebGL 2). Dieselben Ereignisse
fließen zwischen fünf Formen um: Globus, Innenhimmel, Gezeiten, Schallplatte, Sonnensäule. Der Tag lässt sich in
sechs Minuten abspielen, auf Wunsch mit Klang (Tonhöhe = Tonalität, verstimmt = Konflikt, rein = Kooperation).

- Überlagern sich Punkte, wird ihre *mittlere Tonalität* eingefärbt. Das Druckbild macht es im Standard genauso.
- Die Bögen sind die meistbeachteten Einzelereignisse je Ortspaar, nicht gebündelte Summen wie im Druckbild.
- Die Uhrzeit ist der Zeitpunkt der Meldung in UTC, nicht der des Ereignisses.
- **Meditation** (Knopf oder Taste M): langsamer Flug durch alle fünf Formen ohne Bedienelemente, eine Runde dauert knapp
  sieben Minuten. Die Musik entsteht live im Browser, ohne Aufnahmen oder fremde Kompositionen. T schaltet sie ab, Esc beendet.
- **Anleitung** (Knopf oben links oder Taste H): erklärt Bild, Darstellungen, Bedienung und Daten direkt auf der Seite. Der Text steht in `web_template.html`.
- Tasten: 1–5 Darstellung, Leertaste abspielen, Esc ganzer Tag, F Vollbild, S Quellen (englisch/alle Sprachen), K Weltkarte (Globus, Innenhimmel, Gezeiten), + und − Zoom, 0 ganze Ansicht.
- Die Weltkarte ist anfangs aus. Küsten und Grenzen: [Natural Earth](https://www.naturalearthdata.com/), gemeinfrei.
- Klick auf einen Punkt: Art, Akteure, Ort, Zeit, Tonalität und Link zum Artikel. Liegen mehrere Ereignisse an der
  Stelle, blättert man mit Zurück/Weiter. GDELT ordnet das alles automatisch zu, Fehler kommen vor.
- Maus: ziehen dreht, Mausrad oder Doppelklick zoomt auf den Zeiger, Umschalt + ziehen (oder rechte Taste) verschiebt.

## Online stellen (GitHub Pages)

`.github/workflows/seite.yml` erzeugt die Seite stündlich neu und veröffentlicht sie. Schlägt ein Lauf fehl, bleibt die letzte Fassung online.

1. In `seiten/impressum.html` alle Stellen mit `[AUSFÜLLEN: …]` ersetzen. Vorher bricht `web.py --online` ab.
2. Auf GitHub ein öffentliches Repository anlegen, unter *Settings → Pages → Source* „GitHub Actions“ wählen.
3. Code hochladen (Branch `main`). Weitere Läufe lassen sich unter *Actions* von Hand starten.

Lokal prüfen: `.venv/bin/python web.py --online` schreibt nach `site/`. Suchmaschinen sind ausgeschlossen, bis die Zeile
`<meta name="robots" content="noindex">` in `web_template.html` und `seiten/impressum.html` entfernt wird.
In öffentlichen Repositories schaltet GitHub den Zeitplan nach 60 Tagen ohne Änderungen ab; unter *Actions* wieder einschalten.
