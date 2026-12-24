"""Findet die Themen des Tages: worüber berichten viele voneinander unabhängige Medien?

GDELT kennt keine Überschriften, aber die Adressen der Artikel enthalten sie meist. Artikel, deren Adressen dieselben
zwei kennzeichnenden Wörter enthalten, gelten als ein Thema. Gleichlautende Texte (Zeitungsverbünde, Agenturen) zählen einmal.
"""

import re
from collections import Counter, defaultdict
from itertools import combinations
from urllib.parse import unquote, urlsplit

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


def _slug(url: str) -> str:
    """Der Teil der Adresse mit der Überschrift: das Stück mit den meisten durch Striche getrennten Wörtern."""
    parts = [re.sub(r"\.\w{2,5}$", "", p) for p in unquote(urlsplit(url).path).split("/")]
    words = [[w for w in re.split(r"[-_+. ]+", p) if re.fullmatch(r"[^\W\d_]+|\d{1,4}", w)] for p in parts]
    best = max(words, key=len, default=[])
    return " ".join(best).lower() if len(best) >= 4 else ""


def _domain(url: str) -> str:
    host = (urlsplit(url).hostname or "").split(".")
    n = 3 if len(host) > 2 and len(host[-1]) == 2 and len(host[-2]) <= 3 else 2
    return ".".join(host[-n:])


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


def topics(df: pd.DataFrame, count: int = 8) -> list[dict]:
    """Die meistbeachteten Themen; "event" ist die Zeilennummer eines typischen Ereignisses in df."""
    art = pd.DataFrame({"url": df.url.dropna().unique()})
    art["slug"] = art.url.map(_slug)
    art = art[art.slug != ""]
    art["domain"] = art.url.map(_domain)
    texts = art.drop_duplicates("slug")  # derselbe Text in vielen Zeitungen zählt einmal
    media: dict[tuple, set] = defaultdict(set)
    rows: dict[tuple, set] = defaultdict(set)
    tok = {i: _tokens(s) for i, s in texts.slug.items()}
    for (i, words), dom in zip(tok.items(), texts.domain, strict=True):
        for pair in combinations(sorted(words)[:14], 2):
            if frozenset(pair) in FIXED:
                continue
            media[pair].add(dom)
            rows[pair].add(i)
    ranked = sorted((p for p in media if len(media[p]) >= MIN_MEDIA), key=lambda p: (-len(media[p]), p))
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
        ev = df.iloc[[k for i in ids for k in by_url[texts.url[i]]]]
        known = ev[ev.geo_type != 1]
        place = (known if len(known) else ev).groupby("place").url.nunique().sort_values(ascending=False, kind="stable").index[0]
        here = set(ev[ev.place == place].url)
        rep = max((i for i in ids if texts.url[i] in here),
                  key=lambda i: (texts.url[i] in english, sum(freq[w] for w in tok[i]) / (len(tok[i]) + 3), -i))
        cand = df.iloc[by_url[texts.url[rep]]]
        cand = cand[cand.place == place]
        best = cand.mentions.to_numpy().argmax()
        out.append({"event": int(by_url[texts.url[rep]][(df.place.iloc[by_url[texts.url[rep]]] == place).to_numpy()][best]),
                    "title": _title(texts.slug[rep]), "place": {lang: place_name(place, cand.country.iloc[best], lang == "en") for lang in ("de", "en")},
                    "media": len(media[pair]), "tone": round(float(ev.groupby("url").tone.first().mean()), 1)})
        used |= ids
        used_words.append(core)
    return out
