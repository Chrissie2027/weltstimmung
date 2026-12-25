"""Findet die Themen des Tages: worüber berichten viele voneinander unabhängige Medien?

GDELT kennt keine Überschriften, aber die Adressen der Artikel enthalten sie meist. Artikel, deren Adressen dieselben
zwei kennzeichnenden Wörter enthalten, gelten als ein Thema. Gleichlautende Texte (Zeitungsverbünde, Agenturen) zählen einmal.
"""

import re
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from urllib.parse import SplitResult, unquote, urlsplit

import numpy as np
import pandas as pd

from laender import NAMES, aus, from_, place_name

MIN_MEDIA = 6  # so viele Medien mit eigenem Text muss ein Thema mindestens haben
STOP = set("""about after again against ahead also amid among another are around back been before behind being best between
both but can could day days did does down during each even every first for from get gets getting give gives goes going good
had has have her here him his how into its just know last latest less like live look made make makes making man many may
men more most much must near need new news next not now off old one only our out over own part people photos pictures
read says said see set she should show shows since some still story take takes than that the their them then there these they
this those three time times today too top two under until update updates video was watch way week were what when where
which while who why will with without woman women work world would year years you your
article articles html index page post posts news-story opinion editorial blog local national international breaking
monday tuesday wednesday thursday friday saturday sunday january february march april june july august september
october november december morning evening night tonight tomorrow yesterday state states city county
sobre para como pero este esta entre desde hasta tras contra dans pour avec sans plus nach über eine einer beim wird sind
della delle degli alla sono anche nella dalla quand cette leur noticias noticia
horoscope lottery powerball crossword wordle recipe obituary obituaries deals coupon""".split())


# Feste Begriffe, die für sich kein Thema sind
FIXED = {frozenset(p.split()) for p in """supreme court|white house|prime minister|data center|data centers|estados unidos|reino unido|united kingdom
united nations|united arab|arab emirates|saudi arabia|south korea|north korea|south africa|high court|foreign minister|vice president
social media|real estate|stock market|climate change|merry christmas|christmas eve|happy christmas|happy holidays|human rights|police officer
police officers|school district|high school|los angeles|san francisco|hong kong|president trump|donald trump|trump administration|casa blanca
health care|health minister|security council|artificial intelligence|general election|middle east|medio oriente|market size|market report
chief minister|press conference|press release|earnings results|quarter results|shares sold|price target""".replace("\n", "|").split("|")}
# Dieselben Länder und Städte in anderen Sprachen
ALIAS = {"ucrania": "ukraine", "ucraina": "ukraine", "rusia": "russia", "russie": "russia", "russland": "russia", "putins": "putin",
         "trumps": "trump", "ukrainian": "ukraine", "russian": "russia", "iranian": "iran", "irans": "iran", "israeli": "israel",
         "israels": "israel", "chinese": "china", "chinas": "china", "pakistani": "pakistan", "pakistans": "pakistan"}


ACRONYMS = set("us uk un eu ai pm nato nasa fbi cia usa uae g7 g20 who imf opec raf bbc ceo gop".split())
SMALL = set("""a an the of in on at to for from by with and or as is are be s t after before into over amid that who
de la el los las del en y por para con que un una se su al le les des du et dans pour der die das und im von zu""".split()) - {"who"}


def _split(url: str) -> SplitResult:
    """Wie urlsplit; eine unlesbare Adresse zählt als leer, statt den ganzen Lauf abzubrechen."""
    try:
        return urlsplit(url)
    except ValueError:
        return SplitResult("", "", "", "", "")


@lru_cache(maxsize=None)
def _slug(url: str) -> str:
    """Der Teil der Adresse mit der Überschrift: das Stück mit den meisten durch Striche getrennten Wörtern."""
    parts = [re.sub(r"\.\w{2,5}$", "", p) for p in unquote(_split(url).path).split("/")]
    words = [[w for w in re.split(r"[-_+. ]+", p) if re.fullmatch(r"[^\W\d_]+|\d{1,4}", w)] for p in parts]
    best = max(words, key=len, default=[])
    return " ".join(best).lower() if len(best) >= 4 else ""


@lru_cache(maxsize=None)
def _domain(url: str) -> str:
    host = (_split(url).hostname or "").split(".")
    n = 3 if len(host) > 2 and len(host[-1]) == 2 and len(host[-2]) <= 3 else 2
    return ".".join(host[-n:])


@lru_cache(maxsize=None)
def _tokens(slug: str) -> frozenset[str]:
    return frozenset(ALIAS.get(w, w) for w in slug.split() if len(w) >= 4 and w not in STOP and not w.isdigit())


def _title(slug: str) -> str:
    """Überschrift aus der Adresse; führendes Datum und angehängte Nummern fallen weg."""
    t = re.sub(r"^(\d{1,4} ){1,3}(?=\D)|( \d{1,2})$", "", slug).strip()
    words = [w.upper() if w in ACRONYMS else w if w in SMALL and i else w[:1].upper() + w[1:] for i, w in enumerate(t.split())]
    return " ".join(words)


def mood(df: pd.DataFrame) -> dict[str, str]:
    """Ein Satz dazu, aus welchen Ländern heute auffallend negativ oder positiv berichtet wird, je Sprache."""
    e = df[df.country.isin(list(NAMES))]
    e = e.assign(domain=e.url.map({u: _domain(u) for u in e.url.dropna().unique()}))
    g = e.groupby("country").agg(n=("tone", "size"), tone=("tone", "mean"), media=("domain", "nunique"))
    g = g[(g.n >= max(100, .004 * len(df))) & (g.media >= 25)]
    mean = df.tone.mean()
    low = list(g[g.tone < mean - 1].sort_values("tone").index[:3])
    high = list(g[g.tone > mean + 1].sort_values("tone", ascending=False).index[:3])
    if not low and not high:
        return {"de": "", "en": ""}

    def names(codes: list, name, word: str) -> str:
        n = [name(c) for c in codes]
        return n[0] if len(n) == 1 else ", ".join(n[:-1]) + f" {word} " + n[-1]

    if low and high:
        return {"de": f"Besonders negativ klingen Meldungen aus {names(low, aus, 'und')}, besonders positiv solche aus {names(high, aus, 'und')}.",
                "en": f"Reports from {names(low, from_, 'and')} sound especially negative, those from {names(high, from_, 'and')} especially positive."}
    return {"de": f"Besonders {'negativ' if low else 'positiv'} klingen Meldungen aus {names(low or high, aus, 'und')}.",
            "en": f"Reports from {names(low or high, from_, 'and')} sound especially {'negative' if low else 'positive'}."}


def _slim(df: pd.DataFrame) -> pd.DataFrame:
    """Nur die nötigen Spalten, Texte als Python-Objekte: Das beschleunigt die vielen kleinen Zugriffe deutlich."""
    text = {c: object for c in ("url", "place", "country")}
    return df[["url", "place", "country", "translated", "geo_type", "tone", "mentions", "lon", "lat"]].astype(text)


def topics(df: pd.DataFrame, count: int = 8, min_media: int = MIN_MEDIA) -> list[dict]:
    """Die meistbeachteten Themen; "event" ist die Zeilennummer eines typischen Ereignisses in df."""
    df = _slim(df)
    art = pd.DataFrame({"url": df.url.dropna().unique()})
    art["slug"] = art.url.map(_slug)
    art = art[art.slug != ""]
    art["domain"] = art.url.map(_domain)
    texts = art.drop_duplicates("slug")  # derselbe Text in vielen Zeitungen zählt einmal
    link = texts.url.to_dict()
    media: dict[tuple, set] = defaultdict(set)
    rows: dict[tuple, set] = defaultdict(set)
    tok = {i: _tokens(s) for i, s in texts.slug.items()}
    often = Counter(w for words in tok.values() for w in words)  # seltenere Wörter können kein Thema bilden
    for (i, words), dom in zip(tok.items(), texts.domain, strict=True):
        for pair in combinations([w for w in sorted(words)[:14] if often[w] >= min_media], 2):
            if frozenset(pair) in FIXED:
                continue
            media[pair].add(dom)
            rows[pair].add(i)
    ranked = sorted((p for p in media if len(media[p]) >= min_media), key=lambda p: (-len(media[p]), p))
    used: set = set()
    used_words: list[set] = []
    out = []
    by_url = df.groupby("url", sort=False).indices
    english = set(df.url[~df.translated])
    for pair in ranked:
        if len(out) >= count:
            break
        ids = rows[pair]
        if len(ids & used) > .3 * len(ids):
            continue
        freq = Counter(w for i in ids for w in tok[i])
        core = {w for w, n in freq.items() if n >= max(3, .25 * len(ids))} | set(pair)
        if any(len(core & u) >= 2 or set(pair) & u for u in used_words):
            used |= ids
            continue
        # typischer Artikel: enthält möglichst viele der häufigen Wörter und wenig anderes
        ev = df.iloc[[k for i in ids for k in by_url[link[i]]]]
        known = ev[ev.geo_type != 1]
        place = (known if len(known) else ev).groupby("place").url.nunique().sort_values(ascending=False, kind="stable").index[0]
        here = set(ev[ev.place == place].url)
        ranking = sorted((i for i in ids if link[i] in here), reverse=True,
                         key=lambda i: (link[i] in english, sum(freq[w] for w in tok[i]) / (len(tok[i]) + 3), -i))

        def article(i: int, place: str = place) -> dict:  # das meistbeachtete Ereignis des Artikels an diesem Ort
            at = by_url[link[i]][(df.place.iloc[by_url[link[i]]] == place).to_numpy()]
            return {"event": int(at[df.mentions.to_numpy()[at].argmax()]), "url": link[i], "title": _title(texts.slug[i])}

        first = article(ranking[0])
        # Ausweichartikel, falls die Überschrift des ersten nicht zu bekommen ist
        others = [article(i) for i in ranking[1:12] if _readable(link[i], link[i] in english) or not _readable(first["url"], first["url"] in english)][:3]
        country = df.country.iloc[first["event"]]
        out.append(first | {
                    "others": others, "place": {lang: place_name(place, country, lang == "en") for lang in ("de", "en")},
                    "media": len(media[pair]), "tone": round(float(ev.groupby("url").tone.first().mean()), 1)})
        used |= ids
        used_words.append(core)
    return out


def _readable(url: str, english: bool) -> bool:
    """Überschrift voraussichtlich auf Englisch oder Deutsch, nach Quelle und Endung der Adresse."""
    return english or _domain(url).rsplit(".", 1)[-1] in ("de", "at", "ch")


def _single_reports(df: pd.DataFrame, count: int, seen: list[frozenset]) -> list[dict]:
    """Viel beachtete einzelne Berichte, für Länder mit zu wenigen gemeinsamen Themen."""
    e = df.assign(slug=df.url.fillna("").map(_slug), row=range(len(df)))
    e = e[(e.slug != "").to_numpy() & np.array([_readable(u, not t) for u, t in zip(e.url.fillna(""), e.translated, strict=True)], bool)]
    e = e.assign(domain=e.url.map(_domain))
    g = e.groupby("slug").agg(media=("domain", "nunique"), mentions=("mentions", "max")).sort_values(["media", "mentions"], ascending=False, kind="stable")
    where = e.groupby("slug").indices
    out = []
    for s, media in g.media.items():
        if len(out) >= count:
            break
        words = _tokens(s)
        if any(len(words & w) >= 2 for w in seen):
            continue
        seen.append(words)
        rows = e.iloc[where[s]]
        best = rows.iloc[rows.mentions.to_numpy().argmax()]
        out.append({"event": int(best.row), "url": best.url, "title": _title(s), "others": [], "media": int(media), "tone": round(float(rows.tone.mean()), 1),
                    "place": {lang: place_name(best.place, best.country, lang == "en") for lang in ("de", "en")}})
    return out


def countries(df: pd.DataFrame, count: int = 6, min_events: int = 20) -> dict[str, dict]:
    """Je Land Zahl und mittlere Tonalität der Meldungen, Lage für den Globus und die wichtigsten Themen."""
    def move(t: dict, rows: np.ndarray) -> dict:  # Zeilennummer im Land → Zeilennummer in df
        return t | {"event": int(rows[t["event"]])}

    df = _slim(df)
    out = {}
    for code, rows in df.groupby("country").indices.items():
        if code not in NAMES or len(rows) < min_events:
            continue
        part = df.iloc[rows].reset_index(drop=True)
        found = topics(part, 2 * count, 3)
        # Lesbare Überschriften zuerst, andere Sprachen nur zum Auffüllen
        good = [t for t in found if _readable(part.url[t["event"]], not part.translated[t["event"]])]
        found = (good + [t for t in found if t not in good][:max(0, 3 - len(good))])[:count]
        if len(found) < 5:
            found += _single_reports(part, 5 - len(found), [_tokens(_slug(part.url[t["event"]])) for t in found])
        known = part[part.geo_type != 1] if (part.geo_type != 1).any() else part
        lon, lat = (float(np.percentile(known[c], 50, method="lower")) for c in ("lon", "lat"))
        # Ausdehnung in Grad: Große Länder brauchen mehr Abstand
        dx = ((known.lon - lon + 180) % 360 - 180).abs() * np.cos(np.radians(lat))
        size = float(np.percentile(np.hypot(dx, known.lat - lat), 85))
        out[code] = {"n": len(part), "tone": round(float(part.tone.mean()), 2), "lon": round(lon, 2), "lat": round(lat, 2),
                     "far": round(min(.8, max(.45, .4 + size / 50)), 2),
                     "topics": [move(t, rows) | {"others": [move(o, rows) for o in t["others"]]} for t in found]}
    return out
