"""Deutsche Kurzbezeichnungen der CAMEO-Ereignisarten, die GDELT verwendet (Ebene 1 und 2)."""

_TEXT = """
010 Erklärung|011 Kommentar abgelehnt|012 Pessimistische Äußerung|013 Optimistische Äußerung|014 Politische Option erwogen
015 Verantwortung eingeräumt|016 Verantwortung bestritten|017 Symbolische Handlung|018 Anteilnahme|019 Zustimmung
020 Appell|021 Aufruf zu praktischer Zusammenarbeit|022 Aufruf zu diplomatischer Zusammenarbeit|023 Bitte um Hilfe
024 Aufruf zu politischen Reformen|025 Aufruf zum Einlenken|026 Aufruf zu Gesprächen|027 Aufruf zur Beilegung eines Streits|028 Aufruf zur Vermittlung
030 Absicht zur Zusammenarbeit|031 Absicht zu praktischer Zusammenarbeit|032 Absicht zu diplomatischer Zusammenarbeit|033 Hilfe angekündigt
034 Reformen angekündigt|035 Bereitschaft zum Einlenken|036 Bereitschaft zu Gesprächen|037 Bereitschaft zur Beilegung eines Streits
038 Bereitschaft, Vermittlung anzunehmen|039 Bereitschaft zu vermitteln
040 Beratung|041 Telefongespräch|042 Besuch|043 Besuch empfangen|044 Treffen an einem dritten Ort|045 Vermittlung|046 Verhandlung
050 Diplomatische Zusammenarbeit|051 Lob oder Unterstützung|052 Verteidigung mit Worten|053 Werben um Unterstützung|054 Diplomatische Anerkennung
055 Entschuldigung|056 Vergebung|057 Abkommen unterzeichnet
060 Praktische Zusammenarbeit|061 Wirtschaftliche Zusammenarbeit|062 Militärische Zusammenarbeit|063 Zusammenarbeit der Justiz|064 Austausch von Informationen
070 Hilfe geleistet|071 Wirtschaftshilfe|072 Militärhilfe|073 Humanitäre Hilfe|074 Friedenssicherung|075 Asyl gewährt
080 Einlenken|081 Auflagen gelockert|082 Politische Einschränkungen gelockert|083 Reformforderungen nachgegeben|084 Freilassung oder Rückgabe
085 Wirtschaftssanktionen gelockert|086 Internationale Beteiligung zugelassen|087 Militärische Entspannung
090 Untersuchung|091 Ermittlung zu Kriminalität oder Korruption|092 Untersuchung zu Menschenrechten|093 Untersuchung eines Militäreinsatzes|094 Untersuchung zu Kriegsverbrechen
100 Forderung|110 Missbilligung|111 Kritik|112 Vorwurf|113 Mobilisierung von Widerstand|114 Offizielle Beschwerde|115 Klage vor Gericht|116 Schuldspruch
120 Ablehnung|121 Zusammenarbeit abgelehnt|122 Bitte um Hilfe abgelehnt|123 Reformforderung abgelehnt|124 Einlenken verweigert
125 Gespräche abgelehnt|126 Vermittlung abgelehnt|127 Vorschlag zur Einigung abgelehnt|128 Verstoß gegen Regeln|129 Veto
130 Drohung|131 Drohung ohne Gewalt|132 Drohung mit Auflagen|133 Drohung mit Protest|134 Drohung, Gespräche abzubrechen|135 Drohung, Vermittlung abzubrechen
136 Drohung, internationale Beteiligung zu beenden|137 Drohung mit Repression|138 Drohung mit Militär|139 Ultimatum
140 Protest|141 Demonstration|142 Hungerstreik|143 Streik oder Boykott|144 Blockade als Protest|145 Gewaltsamer Protest
150 Machtdemonstration|151 Polizei in Bereitschaft|152 Militär in Bereitschaft|153 Polizei mobilisiert|154 Streitkräfte mobilisiert|155 Cyberkräfte mobilisiert
160 Beziehungen eingeschränkt|161 Diplomatische Beziehungen eingeschränkt|162 Hilfe gekürzt|163 Embargo, Boykott oder Sanktionen
164 Verhandlungen abgebrochen|165 Vermittlung abgebrochen|166 Ausweisung oder Rückzug
170 Zwang|171 Eigentum beschlagnahmt oder beschädigt|172 Behördliche Auflagen|173 Festnahme oder Anklage|174 Abschiebung oder Ausweisung|175 Gewaltsame Repression|176 Cyberangriff
180 Gewalttat|181 Entführung oder Geiselnahme|182 Körperlicher Angriff|183 Bombenanschlag|184 Menschliche Schutzschilde|185 Versuchtes Attentat|186 Attentat
190 Militärische Gewalt|191 Blockade|192 Besetzung von Gebiet|193 Kampf mit leichten Waffen|194 Kampf mit Artillerie oder Panzern|195 Luftangriff|196 Bruch einer Waffenruhe
200 Massengewalt|201 Massenvertreibung|202 Massentötung|203 Ethnische Säuberung|204 Einsatz von Massenvernichtungswaffen
"""
LABELS = dict(item.strip().split(" ", 1) for line in _TEXT.strip().splitlines() for item in line.split("|"))


def label(code: str) -> str:
    """Bezeichnung zum Code; genauere Codes (0841) fallen auf ihre Obergruppe (084, dann 080) zurück."""
    code = str(code)
    return LABELS.get(code[:3]) or LABELS.get(code[:2] + "0") or "Unbekannte Ereignisart"
