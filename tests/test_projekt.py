"""Automatische Tests ohne Internet: python -m unittest discover tests"""

import io
import os
import re
import sys
import tempfile
import time
import unittest
import zipfile
from contextlib import redirect_stdout
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import numpy as np
import requests

sys.path.insert(0, str(Path(__file__).parent.parent))
import cameo
import englisch
import fetch
import impulse
import laender
import themen
import ueberschriften
import web

DAY = date(2026, 1, 15)  # abgeschlossener Tag


def line(id_: int, stamp: str, url: str, **other) -> str:
    """Eine Zeile im Format von GDELT (61 Spalten)."""
    values = {"id": id_, "actor1": "BERLIN", "actor2": "PARIS", "is_root": 1, "event_code": "040", "quad_class": 1,
              "goldstein": 1.0, "mentions": 5, "sources": 1, "tone": -1.5, "a1_geo_type": 4, "a1_lat": 52.5, "a1_lon": 13.4,
              "a2_geo_type": 4, "a2_lat": 48.9, "a2_lon": 2.3, "geo_type": 4, "place": "Berlin, Berlin, Germany",
              "country": "GM", "lat": 52.5, "lon": 13.4, "added": stamp, "url": url} | other
    cells = [""] * 61
    for i, name in fetch.COLUMNS.items():
        cells[i] = str(values[name])
    return "\t".join(cells)


def answer(status: int = 200, lines: list[str] | None = None, raw: bytes | None = None) -> requests.Response:
    r = requests.Response()
    r.status_code = status
    if lines is not None:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("a.CSV", "\n".join(lines))
        raw = buf.getvalue()
    r._content = raw or b""
    return r


class WithData(unittest.TestCase):
    """Leerer Zwischenspeicher und ein nachgestelltes GDELT: self.files ordnet Zeitstempeln Antworten zu."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.files: dict[str, requests.Response] = {}
        self.asked: list[str] = []
        for target, name, value in ((fetch, "DATA_DIR", self.dir), (fetch.requests, "get", self.get)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)

    def get(self, url, timeout):
        name = url.rsplit("/", 1)[1]
        key = name[:14] + ("t" if "translation" in name else "")
        self.asked.append(key)
        return self.files.get(key) or answer(404)

    def load(self, day=DAY, translated=False):
        with redirect_stdout(io.StringIO()):
            return fetch.load_day(day, translated)


class Laden(WithData):
    def test_spalten_und_uhrzeit(self):
        self.files["20260115134500"] = answer(lines=[line(1, "20260115134500", "https://a.de/x")])
        df = self.load()
        self.assertEqual(len(df), 1)
        self.assertEqual(df.minute[0], 13 * 60 + 45)
        self.assertEqual((df.place[0], df.event_code[0], df.tone[0]), ("Berlin, Berlin, Germany", "040", -1.5))

    def test_doppelte_und_unbrauchbare_zeilen_fallen_weg(self):
        s = "20260115000000"
        self.files[s] = answer(lines=[line(1, s, "u"), line(1, s, "u"), line(2, s, "u", lat=""), line(3, s, "u", lon=999)])
        self.assertEqual(self.load().id.tolist(), [1])

    def test_kaputte_datei_wird_spaeter_nachgeholt(self):
        good, bad = "20260115000000", "20260115001500"
        self.files = {good: answer(lines=[line(1, good, "u")]), bad: answer(raw=b"kein zip")}
        self.assertEqual(self.load().id.tolist(), [1])
        self.files[bad] = answer(lines=[line(2, bad, "u")])
        self.assertEqual(self.load().id.tolist(), [1, 2])

    def test_beschaedigtes_archiv_bricht_nichts_ab(self):
        good, bad = "20260115000000", "20260115001500"
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("a", "hallo welt " * 500)
        broken = bytearray(raw.getvalue())
        broken[31:33] = b"\xff\xff"  # Anfang der gepackten Daten
        self.files = {good: answer(lines=[line(1, good, "u")]), bad: answer(raw=bytes(broken))}
        self.assertEqual(self.load().id.tolist(), [1])

    def test_verstuemmelte_zahl_kostet_nur_ihre_zeile(self):
        s = "20260115000000"
        self.files[s] = answer(lines=[line(1, s, "u"), line(2, s, "u", lat="-4#.5"), line(3, s, "u", a1_lon="x")])
        self.assertEqual(self.load().id.tolist(), [1, 3])

    def test_fertiger_tag_kommt_aus_dem_zwischenspeicher(self):
        self.files["20260115000000"] = answer(lines=[line(1, "20260115000000", "u")])
        self.load()
        self.asked.clear()
        self.assertEqual(len(self.load()), 1)
        self.assertEqual(self.asked, [])

    def test_laufender_tag_laedt_nur_fehlendes(self):
        day = datetime.now(timezone.utc).date()
        first = f"{day:%Y%m%d}000000"
        self.files[first] = answer(lines=[line(1, first, "u")])
        self.load(day)
        self.asked.clear()
        self.load(day)
        self.assertNotIn(first, self.asked)

    def test_unvollstaendiger_laufender_tag_bleibt_im_zwischenspeicher(self):
        day = datetime.now(timezone.utc).date()
        first = f"{day:%Y%m%d}000000"
        self.files[first] = answer(lines=[line(1, first, "u")])
        with mock.patch.object(fetch, "_download", side_effect=lambda u, real=fetch._download: real(u) if first in u else False), \
                mock.patch.object(fetch, "_file_urls", return_value=fetch._file_urls(day)[:1] * 2 + [f"x/{first[:8]}000001"]):
            self.load(day)
        cache = next(self.dir.glob("events_*.parquet"))
        self.assertLess(time.time() - cache.stat().st_mtime, 86400)  # sonst löscht ihn der Workflow
        self.assertFalse(fetch._finished(cache, day))

    def test_uebersetzte_meldungen(self):
        s = "20260115000000"
        self.files = {s: answer(lines=[line(1, s, "u")]), s + "t": answer(lines=[line(2, s, "v")])}
        self.assertEqual(self.load(translated=True).translated.tolist(), [False, True])

    def test_ohne_daten_verstaendlicher_fehler(self):
        with self.assertRaisesRegex(RuntimeError, "Keine GDELT-Daten"):
            self.load()

    def test_ausfall_ist_kein_leerer_tag(self):
        with mock.patch.object(fetch.requests, "get", side_effect=requests.ConnectionError), self.assertRaises(ConnectionError):
            self.load()


class Themen(WithData):
    def table(self, media: int):
        s = "20260115000000"
        ends = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel"]
        lines = [line(i, s, f"https://zeitung{i}.de/politik/vulkan-island-ausbruch-{e}") for i, e in enumerate(ends[:media])]
        lines += [line(50 + i, s, f"https://kopie{i}.de/gleicher-text-ueber-seltene-orchideen") for i in range(20)]
        self.files[s] = answer(lines=lines)
        return self.load().assign(translated=False)

    def test_thema_aus_genug_medien(self):
        df = self.table(8)
        found = themen.topics(df)
        self.assertEqual(len(found), 1)  # der 20-mal kopierte Text zählt nur einmal
        self.assertEqual(found[0]["media"], 8)
        self.assertIn("vulkan", df.url[found[0]["event"]])
        self.assertEqual(found[0]["place"], {"de": "Berlin, Deutschland", "en": "Berlin, Germany"})

    def test_kaputte_adresse_bricht_nichts_ab(self):
        self.assertEqual((themen._slug("http://[kaputt/a-b-c-d-e"), themen._domain("http://[kaputt/a-b-c-d-e")), ("", ""))

    def test_zu_wenige_medien(self):
        self.assertEqual(themen.topics(self.table(themen.MIN_MEDIA - 1)), [])


class Laender(WithData):
    def test_land_mit_themen_und_einzelnen_berichten(self):
        s = "20260115000000"
        lines = [line(i, s, f"https://zeitung{i}.de/vulkan-island-ausbruch-{e}")
                 for i, e in enumerate(["alpha", "bravo", "charlie", "delta"])]
        lines += [line(10 + i, s, "https://blatt.de/katze-rettet-kleinen-hund") for i in range(16)]
        lines += [line(40 + i, s, "https://blatt.rs/x", country="RB", place="Serbia", lat=44.8, lon=20.5) for i in range(20)]
        lines += [line(70, s, "https://blatt.fr/x", country="FR")]
        self.files[s] = answer(lines=lines)
        with redirect_stdout(io.StringIO()):
            d = web.build_day(DAY, 0, False)
        lands = d["lands"][0]
        self.assertEqual(set(lands), {"GM", "RI"})  # RB zählt als Serbien, Frankreich hat zu wenige Meldungen
        self.assertEqual([(t["title"], t["media"]) for t in lands["GM"]["topics"]][1], ("Katze Rettet Kleinen Hund", 1))
        self.assertEqual((lands["GM"]["n"], lands["GM"]["topics"][0]["media"], lands["RI"]["lat"]), (20, 4, 44.8))
        ev = np.frombuffer(web.base64.b64decode(d["events"]), web.EVENT)
        self.assertEqual(int((ev["land"] == web.CODES.index("RI") + 1).sum()), 20)

    def test_kennungen_sind_eindeutig(self):
        self.assertEqual(len({laender.slug(c) for c in laender.NAMES}), len(laender.NAMES))
        self.assertEqual(laender.slug("KS"), "south-korea")


class Ueberschriften(unittest.TestCase):
    def test_titel_aus_der_seite(self):
        h = ueberschriften.headline
        page = '<meta property="og:title" content="Richterbund greift AfD-Minister wegen B&uuml;roleiter an | Zeitung">'
        self.assertEqual(h(page, "Richterbund Greift Afd Minister Wegen Bueroleiter an"), "Richterbund greift AfD-Minister wegen Büroleiter an")
        self.assertEqual(h("<title>Trump signs farm bill - Daily News</title>", "Trump Signs Farm Bill"), "Trump signs farm bill")
        self.assertEqual(h("<title>US-China: trade truce - what now for farmers</title>", "US China Trade Truce What Now for Farmers"),
                         "US-China: trade truce - what now for farmers")

    def test_fehlerseiten_zaehlen_nicht(self):
        for title in ("Access Denied", "Just a moment...", "This website is unavailable in your location.", "Trump News: the latest headlines"):
            self.assertIsNone(ueberschriften.headline(f"<title>{title}</title>", "Trump Signs Farm Bill"), title)

    def test_nur_oeffentliche_server(self):
        for url in ("http://127.0.0.1/a", "http://169.254.169.254/latest", "http://10.0.0.1/", "http://[::1]/", "ftp://1.1.1.1/", "file:///etc/passwd",
                    "http://1.1.1.1:8080/", "http://user@1.1.1.1/"):
            self.assertFalse(ueberschriften._public(url), url)
        self.assertTrue(ueberschriften._public("https://1.1.1.1/"))

    def test_weiterleitung_ins_eigene_netz_wird_nicht_verfolgt(self):
        r = answer(302)
        r.headers["location"] = "http://127.0.0.1/geheim"
        r.raw = io.BytesIO()
        with mock.patch.object(requests, "get", return_value=r) as get:
            self.assertEqual(ueberschriften._page("http://1.1.1.1/"), "")
        self.assertEqual(get.call_count, 1)

    def test_ausweichartikel_und_merken(self):
        pages = {"a": AttributeError("unerwartet"), "b": '<meta property="og:title" content="Vulkan auf Island bricht aus">', "c": ""}

        def page(url):
            asked.append(url)
            if isinstance(pages[url], Exception):
                raise pages[url]
            return pages[url]

        def topics():
            return [{"event": 1, "url": "a", "title": "Vulkan Island", "others": [{"event": 2, "url": "b", "title": "Island Vulkan"}]},
                    {"event": 3, "url": "c", "title": "Katze Gerettet", "others": []}]

        with tempfile.TemporaryDirectory() as d, mock.patch.object(ueberschriften, "DATA_DIR", Path(d)), \
                mock.patch.object(ueberschriften, "_page", page), redirect_stdout(io.StringIO()):
            for expected in (["a", "c", "b"], []):  # beim zweiten Mal kommt alles aus dem Speicher
                asked, found = [], topics()
                ueberschriften.improve(found)
                self.assertEqual(sorted(asked), sorted(expected))
                self.assertEqual(found, [{"event": 2, "title": "Vulkan auf Island bricht aus"}, {"event": 3, "title": "Katze Gerettet"}])


class Impulse(unittest.TestCase):
    def test_jeden_tag_eine_andere_frage(self):
        n = len(impulse.QUESTIONS)
        days = [impulse.impulse(DAY + timedelta(days=i)) for i in range(n + 1)]
        for lang in ("de", "en"):
            self.assertEqual(len({d[lang][0] for d in days}), n)  # erst nach allen anderen kommt eine Frage wieder
            for a, b in zip(days, days[1:]):
                self.assertNotEqual(a[lang][1], b[lang][1])  # an zwei Tagen hintereinander nie dieselbe Quelle

    def test_fragen_sind_kurz_und_enden_mit_fragezeichen(self):
        for _, german, english in impulse.QUESTIONS:
            for text in (german, english):
                self.assertTrue(text.endswith("?") and len(text) <= 140, text)
        self.assertEqual({q[0] for q in impulse.QUESTIONS}, set(impulse.SOURCES))


class Englisch(unittest.TestCase):
    def test_vorlage_vollstaendig_uebersetzt(self):
        html = englisch.translate((web.HERE / "web_template.html").read_text(encoding="utf-8"))
        html = re.sub(r"(^|\s)//.*", "", html).replace("'Texte nicht erreichbar'", "")  # nur intern, nie sichtbar
        rest = re.findall(r".{0,30}(?:[äöüßÄÖÜ„]|\b(?:der|die|das|und|oder|nicht|Taste|Tag|Meldung(?:en)?|Medien)\b).{0,30}", html)
        self.assertEqual(rest, [])

    def test_geaenderter_text_faellt_auf(self):
        with self.assertRaisesRegex(ValueError, "englisch.py passt nicht mehr"):
            englisch.translate("<html>")

    def test_wortlisten_haben_dieselben_codes(self):
        self.assertEqual(cameo.LABELS.keys(), cameo.LABELS_EN.keys())
        self.assertEqual(len(set(cameo.LABELS.values())), len(cameo.LABELS))  # sonst wäre die Übersetzung mehrdeutig
        self.assertEqual(laender.NAMES.keys(), laender.NAMES_EN.keys())


class Seite(WithData):
    def test_punkte_und_kennzahlen(self):
        s, late = "20260115000000", "20260115234500"
        self.files = {s: answer(lines=[line(1, s, "u", mentions=250)]), late: answer(lines=[line(2, late, "u", lat=90, lon=180)]),
                      s + "t": answer(lines=[line(3, s, "v")])}
        with redirect_stdout(io.StringIO()):
            d = web.build_day(DAY, 1500, True)
        ev = np.frombuffer(web.base64.b64decode(d["events"]), web.EVENT)
        self.assertEqual([v["n"] for v in d["variants"]], [2, 3])
        self.assertEqual(len(ev), 3)
        self.assertEqual(ev["echo"][0], 255)
        self.assertAlmostEqual(ev["lat"][0] / 32767 * 90, 52.5, delta=1)
        self.assertGreaterEqual(ev["t"][1] / 65535, 95 / 96)
        self.assertEqual(d["end"], 1)
        self.assertEqual(sum(d["variants"][1]["count"]), 3)

    def test_punkte_bleiben_in_ihrer_viertelstunde(self):
        class Rand:  # Zufallszahlen an den äußersten Rändern
            def __init__(self, value):
                self.value = value

            def random(self, n):
                return np.full(n, self.value)

            def normal(self, _mean, _sd, shape):
                return np.zeros(shape)

        stamps = [f"20260115{h:02d}{m:02d}00" for h in range(24) for m in (0, 15, 30, 45)]
        self.files = {s: answer(lines=[line(i, s, "u")]) for i, s in enumerate(stamps)}
        df = self.load()
        for value in (0, 1 - 1e-12):
            ev = np.frombuffer(web.pack_events(df, Rand(value)), web.EVENT)
            self.assertEqual(np.floor((ev["t"] / 65535).astype(np.float32) * 96).tolist(), list(range(96)))

    def test_kurz_nach_mitternacht_kommt_der_vortag(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(web.today(False), datetime.now(timezone.utc).date() - timedelta(days=1))


if __name__ == "__main__":
    os.chdir(Path(__file__).parent.parent)
    unittest.main()
