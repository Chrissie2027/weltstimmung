"""Deutsche und englische Ländernamen zu den Ländercodes (FIPS 10-4), die GDELT verwendet."""

import re
import unicodedata

_TEXT = """
AF Afghanistan|AG Algerien|AJ Aserbaidschan|AL Albanien|AM Armenien|AR Argentinien|AS Australien|AU Österreich|BA Bahrain
BE Belgien|BG Bangladesch|BH Belize|BK Bosnien und Herzegowina|BL Bolivien|BM Myanmar|BO Belarus|BR Brasilien|BU Bulgarien
CA Kanada|CB Kambodscha|CE Sri Lanka|CH China|CI Chile|CM Kamerun|CO Kolumbien|CS Costa Rica|CU Kuba|CY Zypern|DA Dänemark
EC Ecuador|EG Ägypten|EI Irland|EN Estland|ES El Salvador|ET Äthiopien|EZ Tschechien|FI Finnland|FR Frankreich
GG Georgien|GH Ghana|GL Grönland|GM Deutschland|GR Griechenland|GT Guatemala|GV Guinea|GY Guyana|HA Haiti|HK Hongkong|HO Honduras
HR Kroatien|HU Ungarn|IC Island|ID Indonesien|IN Indien|IS Israel|IT Italien|JA Japan|JM Jamaika|JO Jordanien|KE Kenia
KG Kirgisistan|KN Nordkorea|KS Südkorea|KU Kuwait|KZ Kasachstan|LG Lettland|LH Litauen|LI Liberia|LU Luxemburg|LY Libyen
MI Malawi|ML Mali|MO Marokko|MP Mauritius|MT Malta|MU Oman|MX Mexiko|MZ Mosambik|NG Niger|NI Nigeria|NO Norwegen|NP Nepal
NU Nicaragua|NZ Neuseeland|OD Südsudan|PA Paraguay|PE Peru|PK Pakistan|PL Polen|PM Panama|PO Portugal|QA Katar|RI Serbien
RO Rumänien|RS Russland|RW Ruanda|SA Saudi-Arabien|SF Südafrika|SG Senegal|SI Slowenien|SN Singapur|SO Somalia|SP Spanien
SU Sudan|SW Schweden|SY Syrien|TH Thailand|TS Tunesien|TW Taiwan|TX Turkmenistan|TZ Tansania|UG Uganda|UK Großbritannien
UV Burkina Faso|UY Uruguay|UZ Usbekistan|VE Venezuela|VM Vietnam|WA Namibia|ZA Sambia|ZI Simbabwe
AA Aruba|AC Antigua und Barbuda|AN Andorra|AO Angola|AY Antarktis|BB Barbados|BC Botsuana|BD Bermuda|BN Benin|BT Bhutan|BX Brunei
BY Burundi|CJ Kaimaninseln|CV Kap Verde|DJ Dschibuti|DO Dominica|EK Äquatorialguinea|ER Eritrea|FJ Fidschi|GB Gabun|GI Gibraltar|GJ Grenada
GK Guernsey|GP Guadeloupe|GQ Guam|IV Elfenbeinküste|JE Jersey|KR Kiribati|LA Laos|LS Liechtenstein|LT Lesotho|MA Madagaskar|MC Macau
MB Martinique|MJ Montenegro|MN Monaco|MR Mauretanien|MY Malaysia|NH Vanuatu|NS Suriname|PP Papua-Neuguinea|PS Palau|PU Guinea-Bissau
RE Réunion|RQ Puerto Rico|SC St. Kitts und Nevis|SL Sierra Leone|TD Trinidad und Tobago|TI Tadschikistan|TN Tonga|TO Togo|TT Osttimor
VC St. Vincent und die Grenadinen|WS Samoa
"""
NAMES = dict(item.strip().split(" ", 1) for line in _TEXT.strip().splitlines() for item in line.split("|"))
# Länder mit Artikel: Name allein, Name nach „aus“
_ARTICLE = {
    "US": ("USA", "den USA"), "UP": ("Ukraine", "der Ukraine"), "TU": ("Türkei", "der Türkei"), "IR": ("Iran", "dem Iran"),
    "IZ": ("Irak", "dem Irak"), "LE": ("Libanon", "dem Libanon"), "YM": ("Jemen", "dem Jemen"), "SZ": ("Schweiz", "der Schweiz"),
    "NL": ("Niederlande", "den Niederlanden"), "RP": ("Philippinen", "den Philippinen"), "AE": ("VAE", "den Emiraten"),
    "LO": ("Slowakei", "der Slowakei"), "WE": ("Westjordanland", "dem Westjordanland"), "GZ": ("Gazastreifen", "dem Gazastreifen"),
    "KV": ("Kosovo", "dem Kosovo"), "MK": ("Nordmazedonien", "Nordmazedonien"), "MD": ("Moldau", "der Republik Moldau"),
    "CG": ("DR Kongo", "der DR Kongo"), "CF": ("Republik Kongo", "der Republik Kongo"), "GA": ("Gambia", "Gambia"),
    "BF": ("Bahamas", "den Bahamas"), "CD": ("Tschad", "dem Tschad"), "CT": ("Zentralafrikanische Republik", "der Zentralafrikanischen Republik"),
    "DR": ("Dominikanische Republik", "der Dominikanischen Republik"), "MG": ("Mongolei", "der Mongolei"), "MV": ("Malediven", "den Malediven"),
    "RM": ("Marshallinseln", "den Marshallinseln"), "SE": ("Seychellen", "den Seychellen"), "VQ": ("Amerikanische Jungferninseln", "den Amerikanischen Jungferninseln"),
    "VT": ("Vatikanstadt", "der Vatikanstadt"),
}
NAMES |= {k: v[0] for k, v in _ARTICLE.items()}


_ENGLISH = """
AF Afghanistan|AG Algeria|AJ Azerbaijan|AL Albania|AM Armenia|AR Argentina|AS Australia|AU Austria|BA Bahrain
BE Belgium|BG Bangladesh|BH Belize|BK Bosnia and Herzegovina|BL Bolivia|BM Myanmar|BO Belarus|BR Brazil|BU Bulgaria
CA Canada|CB Cambodia|CE Sri Lanka|CH China|CI Chile|CM Cameroon|CO Colombia|CS Costa Rica|CU Cuba|CY Cyprus|DA Denmark
EC Ecuador|EG Egypt|EI Ireland|EN Estonia|ES El Salvador|ET Ethiopia|EZ Czechia|FI Finland|FR France
GG Georgia|GH Ghana|GL Greenland|GM Germany|GR Greece|GT Guatemala|GV Guinea|GY Guyana|HA Haiti|HK Hong Kong|HO Honduras
HR Croatia|HU Hungary|IC Iceland|ID Indonesia|IN India|IS Israel|IT Italy|JA Japan|JM Jamaica|JO Jordan|KE Kenya
KG Kyrgyzstan|KN North Korea|KS South Korea|KU Kuwait|KZ Kazakhstan|LG Latvia|LH Lithuania|LI Liberia|LU Luxembourg|LY Libya
MI Malawi|ML Mali|MO Morocco|MP Mauritius|MT Malta|MU Oman|MX Mexico|MZ Mozambique|NG Niger|NI Nigeria|NO Norway|NP Nepal
NU Nicaragua|NZ New Zealand|OD South Sudan|PA Paraguay|PE Peru|PK Pakistan|PL Poland|PM Panama|PO Portugal|QA Qatar|RI Serbia
RO Romania|RS Russia|RW Rwanda|SA Saudi Arabia|SF South Africa|SG Senegal|SI Slovenia|SN Singapore|SO Somalia|SP Spain
SU Sudan|SW Sweden|SY Syria|TH Thailand|TS Tunisia|TW Taiwan|TX Turkmenistan|TZ Tanzania|UG Uganda|UK United Kingdom
UV Burkina Faso|UY Uruguay|UZ Uzbekistan|VE Venezuela|VM Vietnam|WA Namibia|ZA Zambia|ZI Zimbabwe
US USA|UP Ukraine|TU Turkey|IR Iran|IZ Iraq|LE Lebanon|YM Yemen|SZ Switzerland|NL Netherlands|RP Philippines|AE UAE
LO Slovakia|WE West Bank|GZ Gaza Strip|KV Kosovo|MK North Macedonia|MD Moldova|CG DR Congo|CF Republic of the Congo|GA Gambia
AA Aruba|AC Antigua and Barbuda|AN Andorra|AO Angola|AY Antarctica|BB Barbados|BC Botswana|BD Bermuda|BN Benin|BT Bhutan|BX Brunei
BY Burundi|CJ Cayman Islands|CV Cape Verde|DJ Djibouti|DO Dominica|EK Equatorial Guinea|ER Eritrea|FJ Fiji|GB Gabon|GI Gibraltar|GJ Grenada
GK Guernsey|GP Guadeloupe|GQ Guam|IV Ivory Coast|JE Jersey|KR Kiribati|LA Laos|LS Liechtenstein|LT Lesotho|MA Madagascar|MC Macau
MB Martinique|MJ Montenegro|MN Monaco|MR Mauritania|MY Malaysia|NH Vanuatu|NS Suriname|PP Papua New Guinea|PS Palau|PU Guinea-Bissau
RE Réunion|RQ Puerto Rico|SC St Kitts and Nevis|SL Sierra Leone|TD Trinidad and Tobago|TI Tajikistan|TN Tonga|TO Togo|TT Timor-Leste
VC St Vincent and the Grenadines|WS Samoa
BF Bahamas|CD Chad|CT Central African Republic|DR Dominican Republic|MG Mongolia|MV Maldives|RM Marshall Islands|SE Seychelles|VQ US Virgin Islands|VT Vatican City
"""
NAMES_EN = dict(item.strip().split(" ", 1) for line in _ENGLISH.strip().splitlines() for item in line.split("|"))
_THE = {"US", "UK", "NL", "RP", "AE", "WE", "GZ", "CG", "CF", "GA", "BF", "CT", "DR", "MV", "RM", "SE", "VQ", "CJ"}
# GDELT führt manche Länder unter zwei Codes
SAME = {"RB": "RI"}


def slug(code: str) -> str:
    """Kennung für die Adresse der Seite, in beiden Sprachen gleich: „south-korea“."""
    plain = unicodedata.normalize("NFKD", NAMES_EN[code]).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", "-", plain).strip("-")


def from_(code: str) -> str:
    """Englischer Name nach „from“: „the Netherlands“, „Pakistan“."""
    return ("the " if code in _THE else "") + NAMES_EN[code]


def aus(code: str) -> str:
    """Name im Dativ: „der Ukraine“, „Pakistan“."""
    return _ARTICLE[code][1] if code in _ARTICLE else NAMES[code]


def place_name(place: str, country: str, english: bool = False) -> str:
    """„Kabul, Kabol, Afghanistan“ → „Kabul, Afghanistan“ mit deutschem oder englischem Ländernamen."""
    parts = [p.strip() for p in str(place).split(",")]
    land = (NAMES_EN if english else NAMES).get(country, parts[-1])
    if parts[0].lower() in ("gaza", "gaza strip"):
        return "Gaza Strip" if english else "Gazastreifen"
    return land if len(parts) == 1 else f"{parts[0]}, {land}"
