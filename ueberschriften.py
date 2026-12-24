"""Holt die Originalüberschriften der verlinkten Artikel; ohne passende bleibt es bei der aus der Adresse gebildeten.

Jeder Artikel wird höchstens einmal abgerufen und das Ergebnis in data/ gemerkt. Die Adressen stammen aus fremden Daten,
deshalb: nur öffentliche Server, nur der Anfang der Seite, feste Zeitgrenzen.
"""

import ipaddress
import json
import os
import re
import socket
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import requests

from fetch import DATA_DIR

BUDGET = 60  # Sekunden für alle Abrufe eines Laufs; der Rest folgt beim nächsten
MAX_BYTES = 400_000
# Wie lange ein Ergebnis gilt: Überschrift gefunden / Seite ohne passende Überschrift oder gesperrt / gerade nicht erreichbar
KEEP, REFUSED, RETRY = 3 * 86400, 12 * 3600, 3000
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; headline-preview/1.0)", "Accept": "text/html,application/xhtml+xml", "Accept-Language": "*"}


class _Head(HTMLParser):
    """Sammelt og:title, twitter:title und <title>."""

    def __init__(self) -> None:
        super().__init__()
        self.found: dict[str, str] = {}
        self.inside = False

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        key = (a.get("property") or a.get("name") or "").lower()
        if tag == "meta" and key in ("og:title", "twitter:title") and a.get("content"):
            self.found.setdefault(key, a["content"])
        self.inside = tag == "title" and "title" not in self.found

    def handle_endtag(self, tag: str) -> None:
        self.inside = False

    def handle_data(self, data: str) -> None:
        if self.inside:
            self.found["title"] = self.found.get("title", "") + data


def _public(url: str) -> bool:
    """Nur gewöhnliche Webadressen auf öffentlichen Servern, nichts im eigenen Netz."""
    try:
        u = urlsplit(url)
        if u.scheme not in ("http", "https") or not u.hostname or u.port not in (None, 80, 443) or u.username:
            return False
        found = socket.getaddrinfo(u.hostname, u.port or 443, type=socket.SOCK_STREAM)
        return bool(found) and all(ipaddress.ip_address(a[4][0]).is_global for a in found)
    except (ValueError, OSError):
        return False


def _page(url: str) -> str:
    """Anfang der Seite als Text; leer, wenn der Server sie nicht herausgibt."""
    end = time.monotonic() + 10
    for _ in range(5):  # Weiterleitungen einzeln prüfen
        if not _public(url):
            return ""
        with requests.get(url, headers=HEADERS, timeout=(4, 6), stream=True, allow_redirects=False) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["location"])
                continue
            if r.status_code >= 500 or r.status_code == 429:
                r.raise_for_status()
            if r.status_code != 200 or "html" not in r.headers.get("content-type", ""):
                return ""
            raw = b""
            for part in r.iter_content(16384):
                raw += part
                if len(raw) > MAX_BYTES or time.monotonic() > end:
                    break
            named = re.search(rb"""charset=["']?([\w-]+)""", r.headers["content-type"].encode() + raw[:4096])
            try:
                return raw.decode(named[1].decode() if named else "utf-8", "replace")
            except LookupError:
                return raw.decode("utf-8", "replace")
    return ""


def _words(text: str) -> set[str]:
    """Wörter ohne Akzente, Umlaute sowohl als „u“ als auch als „ue“."""
    low = text.lower()
    both = low + " " + low.translate({ord("ä"): "ae", ord("ö"): "oe", ord("ü"): "ue", ord("ß"): "ss"})
    plain = unicodedata.normalize("NFKD", both.replace("’", "").replace("'", ""))
    return set(re.findall(r"[a-z0-9]{3,}", "".join(c for c in plain if not unicodedata.combining(c))))


def headline(html: str, slug_title: str) -> str | None:
    """Überschrift aus der Seite, wenn sie zur Adresse passt; Name der Zeitung am Ende fällt weg."""
    p = _Head()
    p.feed(html)
    want = _words(slug_title)
    for key in ("og:title", "twitter:title", "title"):
        text = "".join(c for c in p.found.get(key, "") if c.isprintable() or c.isspace())
        text = " ".join(text.split()).rstrip("|·• ")
        while (m := re.search(r"^(.{15,}\S)\s+(?:[|·•»]|[-–—]{1,2})\s+([^|]{2,60})$", text)) and not len(_words(m[2]) & want) >= 2:
            text = m[1]
        # og:title nennt die Überschrift des Artikels, da genügt ein gemeinsames Wort; <title> kann auch eine Fehlerseite sein
        common = len(_words(text) & want)
        if 12 <= len(text) <= 220 and (common >= max(2, .4 * len(want)) or key != "title" and common):
            return text
    return None


def _fetch(url: str, slug_title: str, now: float) -> list:
    """[Überschrift oder None, gültig bis]"""
    try:
        found = headline(_page(url), slug_title)
        return [found, now + (KEEP if found else REFUSED)]
    except Exception:  # noqa: BLE001 – was fremde Seiten auch liefern, es darf nie den ganzen Lauf stoppen
        return [None, now + RETRY]


def improve(topics: list[dict]) -> None:
    """Ersetzt "title" durch die Originalüberschrift; die Liste ist nach Wichtigkeit geordnet.

    Gibt der erste Artikel keine her, rückt ein anderer zum selben Thema ("others") samt Ereignis nach.
    """
    cache_file = DATA_DIR / "ueberschriften.json"
    now, end = time.time(), time.monotonic() + BUDGET
    try:
        known = {u: v for u, v in json.loads(cache_file.read_text(encoding="utf-8")).items() if v[1] > now}
    except (OSError, ValueError):
        known = {}

    def work(item: tuple[str, str]) -> bool:
        if time.monotonic() > end:
            return False
        known[item[0]] = _fetch(*item, now)
        return True

    asked, open_ = 0, topics
    with ThreadPoolExecutor(max_workers=24) as pool:
        for step in range(4):
            choice = [(t, ([t] + t["others"])[step]) for t in open_ if step <= len(t["others"])]
            asked += sum(pool.map(work, {a["url"]: a["title"] for _, a in choice if a["url"] not in known}.items()))
            for t, a in choice:
                if title := known.get(a["url"], [None])[0]:
                    t |= {"title": title, "event": a["event"], "done": True}
            open_ = [t for t in open_ if "done" not in t]
    if asked:
        part = cache_file.with_suffix(f".{os.getpid()}.tmp")
        part.write_text(json.dumps(known), encoding="utf-8")
        part.replace(cache_file)
    print(f"  Überschriften: {len(topics) - len(open_)} von {len(topics)} im Original, {asked} Artikel abgerufen")
    for t in topics:
        for key in ("url", "others", "done"):
            t.pop(key, None)
