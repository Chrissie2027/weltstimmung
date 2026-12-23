"""Weltstimmung – erzeugt ein druckbares Bild aus den Weltnachrichten eines Tages.

Beispiel:  python main.py --date 2026-09-28 --size 60x40 --dpi 300
           python main.py --date 2026-09-28 --preview
"""

import argparse
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from fetch import load_day
from palette import ABSOLUTE, relative_scale, tone_to_rgb
from render import map_aspect, render

FONTS = Path("/usr/share/fonts/noto")
MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
          "August", "September", "Oktober", "November", "Dezember"]


def _font(name: str, px: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), max(8, int(px)))


def _spaced(text: str) -> str:
    return " ".join(text)


def _num(v: float) -> str:
    return f"{v:+.1f}".replace(".", ",").replace("-", "−")


def sign(img: Image.Image, day: date, n: int, tone: float, scale: tuple[float, float, float], band_top: int) -> None:
    """Typografische Signatur im unteren Band: Titel, Datum, Kennzahlen, Farblegende."""
    w, h = img.size
    s = w / 2000
    draw = ImageDraw.Draw(img)
    ink = (200, 200, 215)
    dim = (120, 122, 145)
    margin = int(90 * s)
    cy = band_top + (h - band_top) // 2

    title = _font("NotoSerif-Light.ttf", 30 * s)
    small = _font("NotoSans-Light.ttf", 15 * s)
    italic = _font("NotoSerif-LightItalic.ttf", 20 * s)

    draw.text((margin, cy - 4 * s), _spaced("WELTSTIMMUNG"), font=title, fill=ink, anchor="ls")
    draw.text((margin, cy + 26 * s), f"{day.day}. {MONTHS[day.month - 1]} {day.year}", font=italic, fill=dim, anchor="ls")

    count = f"{n:,}".replace(",", ".")
    mean = _num(tone)
    stats = f"{count} Ereignisse  ·  mittlere Tonalität {mean}"
    draw.text((w / 2, cy + 6 * s), stats, font=small, fill=dim, anchor="mm")

    # Farblegende: Angst → Ruhe → Hoffnung
    lw, lh = int(300 * s), max(2, int(4 * s))
    lx, ly = w - margin - lw, int(cy - 6 * s)
    # Die Legende ist linear in der normierten Position (−1..+1); darüber die Tonalitätswerte
    lo, mid, hi = scale
    pos = np.linspace(-1, 1, lw)
    ramp = tone_to_rgb(np.where(pos < 0, mid + pos * (mid - lo), mid + pos * (hi - mid)), scale)
    strip = Image.fromarray((np.repeat(ramp[None], lh, axis=0) * 255).astype(np.uint8), "RGB")
    img.paste(strip, (lx, ly))
    tiny = _font("NotoSans-Light.ttf", 12 * s)
    for label, value, px, anchor in (
        ("Angst", lo, lx, "la"),
        ("Ruhe", mid, lx + lw / 2, "ma"),
        ("Hoffnung", hi, lx + lw, "ra"),
    ):
        draw.text((px, ly + lh + 12 * s), label, font=small, fill=dim, anchor=anchor)
        draw.text((px, ly - 8 * s), _num(value), font=tiny, fill=dim, anchor=anchor[0] + "s")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--date", required=True, type=date.fromisoformat, help="Tag im Format JJJJ-MM-TT (ab 2015-02-19)")
    p.add_argument("--size", default="60x40", help="Format in cm, Breite x Höhe (Standard 60x40)")
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--preview", action="store_true", help="kleine Vorschau (2000 px Breite)")
    p.add_argument("--palette", choices=["relativ", "absolut"], default="relativ",
                   help="relativ: Farben spreizen die Stimmung des Tages (Standard); absolut: feste Skala, vergleichbar über Tage")
    p.add_argument("--boegen", type=int, default=1500,
                   help="Anzahl der Verbindungsbögen zwischen den Akteursorten (0 = aus, Standard 1500)")
    p.add_argument("--nur-englisch", action="store_true",
                   help="nur englischsprachige Quellen (Standard: alle Sprachen, maschinell übersetzt)")
    p.add_argument("--uebersetzt", action="store_true", help=argparse.SUPPRESS)  # früherer Schalter, jetzt Standard
    p.add_argument("--mischung", choices=["addiert", "gemittelt"], default="gemittelt",
                   help="wo sich Licht überlagert: die mittlere Tonalität einfärben (Standard) oder Farben addieren")
    p.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
    args = p.parse_args()

    wcm, hcm = (float(v) for v in args.size.lower().split("x"))
    if args.preview:
        width = 2000
    else:
        width = round(wcm / 2.54 * args.dpi)
    height = round(width * hcm / wcm)

    print(f"Lade GDELT-Ereignisse für {args.date} …")
    df = load_day(args.date, not args.nur_englisch)
    print(f"  {len(df)} georeferenzierte Ereignisse")

    # Kartenbereich: Equal-Earth hat Seitenverhältnis ~2.05:1; unten ein Band für die Signatur
    band = int(height * 0.11)
    aspect = map_aspect()
    bw = int(width * 0.92)
    bh = int(bw / aspect)
    if bh > height - band - int(height * 0.08):
        bh = height - band - int(height * 0.08)
        bw = int(bh * aspect)
    box = ((width - bw) // 2, (height - band - bh) // 2 + int(height * 0.02), bw, bh)

    print(f"Rendere {width}×{height} px …")
    seed = int(args.date.strftime("%Y%m%d"))
    scale = relative_scale(df.tone.to_numpy()) if args.palette == "relativ" else ABSOLUTE
    img = render(df, width, height, seed, box, scale, args.boegen, args.mischung == "gemittelt")
    sign(img, args.date, len(df), float(df.tone.mean()), scale, height - band)

    args.out.mkdir(exist_ok=True)
    stem = f"weltstimmung_{args.date:%Y-%m-%d}" + ("" if args.nur_englisch else "_alle-sprachen") + ("_gemittelt" if args.mischung == "gemittelt" else "") + ("_vorschau" if args.preview else "")
    png = args.out / f"{stem}.png"
    img.save(png, dpi=(args.dpi, args.dpi), optimize=False)
    print(f"  → {png}")
    if not args.preview:
        img.save(args.out / f"{stem}.pdf", resolution=args.dpi, quality=95)
        img.resize((2000, round(2000 * height / width)), Image.LANCZOS).save(args.out / f"{stem}_klein.png")
        print(f"  → {args.out / (stem + '.pdf')}")


if __name__ == "__main__":
    main()
