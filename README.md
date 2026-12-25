# Weltstimmung

Die Weltnachrichten eines Tages als interaktive 3D-Webseite: https://chrissie2027.github.io/weltstimmung/

Datenquelle: [GDELT 2.0 Events](https://www.gdeltproject.org/) – automatisch aus Online-Nachrichten
erkannte Ereignisse, im 15-Minuten-Takt, frei zugänglich. Standard sind alle Sprachen, also englische Quellen und
maschinell übersetzte Meldungen aus vielen anderen. Mit nur englischsprachigen Quellen wiegen die USA deutlich schwerer.

Jedes Ereignis wird zu einem Lichtpunkt an seinem Ort:

- **Farbe** = Tonalität der Berichterstattung: Indigo (Angst) → Azur → Gold (Ruhe) → Orange → Rosa (Hoffnung).
  Standardmäßig *relativ zum Tag*: Gold = Median des Tages, die Enden = 8. bzw. 92. Perzentil.
  Auf der Seite umschaltbar auf eine feste Skala (−10 … 0 … +7), mit der man Tage direkt vergleichen kann.
  Eine zweite Palette (Blau → Weiß → Orange) ist auch bei Farbsehschwäche gut unterscheidbar, direkt aufrufbar mit `?palette=blau-orange`.
- **Größe/Helligkeit** = Medienecho (Anzahl der Erwähnungen, gedämpft; Einzelheiten in der Anleitung der Seite unter „Gewichtung“)
- **Form** = Goldstein-Skala: Konflikt als Stern mit Strahlen, Kooperation als weiches Glühen
- **Lichtbögen** = Verbindungen zwischen den Orten der beiden Akteure eines Ereignisses (z. B. Washington ↔ Peking).
  Farbe = Tonalität, Helligkeit = Medienecho.

## Benutzung

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python web.py                                # heute bis jetzt → out/weltstimmung_3d.html
.venv/bin/python web.py --date 2026-09-28 2020-03-11   # bestimmte Tage
.venv/bin/python web.py --boegen 0                     # ohne Verbindungsbögen
.venv/bin/python web.py --nur-englisch                 # nur englische Quellen
```

Verfügbar ab 19.02.2015. Die Rohdaten werden in `data/` zwischengespeichert.
Ohne `--date` enthält die Seite nur den laufenden Tag (UTC). Jeder weitere Aufruf lädt die inzwischen erschienenen
Viertelstunden nach. Kurz nach Mitternacht UTC, solange es noch keine Meldungen gibt, erscheint der Vortag.

## Die Seite

Eine einzelne HTML-Datei, die ohne Internet und ohne Server im Browser läuft (WebGL 2). Dieselben Ereignisse
fließen zwischen fünf Formen um: Globus, Innenhimmel, Gezeiten, Schallplatte, Sonnensäule. Der Tag lässt sich in
sechs Minuten abspielen, auf Wunsch mit Klang (Tonhöhe = Tonalität, verstimmt = Konflikt, rein = Kooperation).

- **Einstieg:** erklärt in einem Satz, was man sieht, und dient beim Laden zugleich als Ladeanzeige.
- **Impuls des Tages:** jeden Tag (UTC) eine andere philosophische Frage im Einstieg zum Gedanken „alles ist mit allem verbunden“, dazu die Quelle der Anregung. Die Fragen stehen auf Deutsch
  und Englisch in `impulse.py` und wiederholen sich erst, wenn alle an der Reihe waren.
- **Themen des Tages** (Knopf oder Taste N): worüber besonders viele Medien mit eigenen Texten berichten. `themen.py` gruppiert die
  Artikel nach gemeinsamen Wörtern in ihren Adressen; gleichlautende Texte zählen einmal. `ueberschriften.py` holt dazu
  die Originalüberschrift des verlinkten Artikels (einmal je Artikel, höchstens eine Minute je Lauf, gemerkt in `data/`);
  passt sie nicht zur Adresse oder ist sie nicht erreichbar, bleibt die aus der Adresse gebildete. Ein Klick fliegt zum Ort.
- **Länder:** In der Themenliste (oder mit Taste L) lässt sich ein Land wählen. Seine Ereignisse werden hervorgehoben, dazu kommen mittlere
  Tonalität und Themen von dort. Direkt aufrufbar mit `?land=germany` (Kennung = englischer Name, siehe `laender.py`). Gelistet sind Länder ab 20 Meldungen.
- Überlagern sich Punkte, wird ihre *mittlere Tonalität* eingefärbt.
- Die Bögen sind die meistbeachteten Einzelereignisse je Ortspaar.
- Die Uhrzeit ist der Zeitpunkt der Meldung in UTC, nicht der des Ereignisses.
- **Neue Daten** (nur online): Eine geöffnete Seite fragt alle zehn Minuten `stand.json` ab und zeigt neben dem Datum „Neue Meldungen, jetzt laden“.
  Darstellung, Quellen, Farben und Weltkarte bleiben beim Laden erhalten.
- **Meditation** (Knopf oder Taste M): langsamer Flug durch alle fünf Formen ohne Bedienelemente, eine Runde dauert knapp
  sieben Minuten. Die Musik entsteht live im Browser, ohne Aufnahmen oder fremde Kompositionen. T schaltet sie ab, Esc beendet.
- **Anleitung** (Knopf oben links oder Taste H): erklärt Bild, Darstellungen, Bedienung und Daten direkt auf der Seite. Der Text steht in `web_template.html`.
- Tasten: 1–5 Darstellung, Leertaste abspielen, Esc ganzer Tag, F Vollbild, S Quellen (englisch/alle Sprachen), P Palette, L Land, K Weltkarte (Globus, Innenhimmel, Gezeiten), + und − Zoom, 0 ganze Ansicht.
- Die Weltkarte ist anfangs an. Küsten und Grenzen: [Natural Earth](https://www.naturalearthdata.com/), gemeinfrei.
- Klick auf einen Punkt: Art, Akteure, Ort, Zeit, Tonalität und Link zum Artikel. Liegen mehrere Ereignisse an der
  Stelle, blättert man mit Zurück/Weiter. GDELT ordnet das alles automatisch zu, Fehler kommen vor.
- Maus: ziehen dreht, Mausrad oder Doppelklick zoomt auf den Zeiger, Umschalt + ziehen (oder rechte Taste) verschiebt.

## Englische Fassung

`web.py` erzeugt beide Sprachen aus denselben Daten: online liegt die englische unter `en/`, lokal daneben als `…_en.html`.
Die Texte stehen in `englisch.py` als Paare aus Deutsch und Englisch. Wer in `web_template.html` einen Text ändert, ändert ihn auch dort,
sonst bricht der Bau mit einem Hinweis ab. Ereignisarten stehen in `cameo.py`, Ländernamen in `laender.py`. Das Impressum gibt es nur auf Deutsch.

## Online stellen (GitHub Pages)

`.github/workflows/seite.yml` erzeugt die Seite stündlich neu und veröffentlicht sie. Schlägt ein Lauf fehl, bleibt die letzte Fassung online.
Vorher laufen die Tests, und `pruefen.py` kontrolliert die fertige Seite samt Start im Browser. Hakt die Veröffentlichung
bei GitHub, folgt nach einer Minute ein zweiter Versuch.

1. In `seiten/impressum.html` alle Stellen mit `[AUSFÜLLEN: …]` ersetzen. Vorher bricht `web.py --online` ab.
2. Auf GitHub ein öffentliches Repository anlegen, unter *Settings → Pages → Source* „GitHub Actions“ wählen.
3. Code hochladen (Branch `main`). Weitere Läufe lassen sich unter *Actions* von Hand starten.

Lokal prüfen: `.venv/bin/python web.py --online` schreibt nach `site/`. Kartentexte und Weltkarte liegen dort in einer eigenen
Datei `texte-….js`, die erst nach dem ersten Bild geladen wird. Suchmaschinen sind ausgeschlossen, bis die Zeile
`<meta name="robots" content="noindex">` in `web_template.html` und `seiten/impressum.html` entfernt wird.

**Tests:** `.venv/bin/python -m unittest discover tests` (ohne Internet) und nach `web.py --online` noch `.venv/bin/python pruefen.py`.

**Vorschau beim Teilen:** Titel, Beschreibung und Adresse stehen in `web.py` (`PAGES`, `SITE_URL`), Bild und Symbol in `seiten/`
(`vorschau.jpg`, `vorschau-en.jpg`, `symbol.svg`, `symbol.png`). Das Bild ist fest und wird nicht stündlich erneuert, weil Messenger es lange
zwischenspeichern. Wer es austauscht, gibt ihm am besten einen neuen Namen.

In öffentlichen Repositories schaltet GitHub den Zeitplan nach 60 Tagen ohne Änderungen ab; unter *Actions* wieder einschalten.
