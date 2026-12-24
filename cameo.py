"""Kurzbezeichnungen (deutsch und englisch) der CAMEO-Ereignisarten, die GDELT verwendet (Ebene 1 und 2)."""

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
_ENGLISH = """
010 Statement|011 Comment declined|012 Pessimistic comment|013 Optimistic comment|014 Policy option considered
015 Responsibility acknowledged|016 Responsibility denied|017 Symbolic act|018 Empathy expressed|019 Agreement expressed
020 Appeal|021 Appeal for practical cooperation|022 Appeal for diplomatic cooperation|023 Appeal for aid
024 Appeal for political reform|025 Appeal to yield|026 Appeal for talks|027 Appeal to settle a dispute|028 Appeal for mediation
030 Intent to cooperate|031 Intent for practical cooperation|032 Intent for diplomatic cooperation|033 Aid announced
034 Reforms announced|035 Willingness to yield|036 Willingness to hold talks|037 Willingness to settle a dispute
038 Willingness to accept mediation|039 Willingness to mediate
040 Consultation|041 Phone call|042 Visit|043 Visit hosted|044 Meeting at a third location|045 Mediation|046 Negotiation
050 Diplomatic cooperation|051 Praise or endorsement|052 Verbal defence|053 Rallying support|054 Diplomatic recognition
055 Apology|056 Forgiveness|057 Agreement signed
060 Practical cooperation|061 Economic cooperation|062 Military cooperation|063 Judicial cooperation|064 Information exchange
070 Aid provided|071 Economic aid|072 Military aid|073 Humanitarian aid|074 Peacekeeping|075 Asylum granted
080 Yielding|081 Restrictions eased|082 Political restrictions eased|083 Reform demands accepted|084 Release or return
085 Economic sanctions eased|086 International involvement allowed|087 Military de-escalation
090 Investigation|091 Investigation of crime or corruption|092 Human rights investigation|093 Investigation of military action|094 War crimes investigation
100 Demand|110 Disapproval|111 Criticism|112 Accusation|113 Rallying opposition|114 Official complaint|115 Lawsuit|116 Guilty verdict
120 Rejection|121 Cooperation rejected|122 Request for aid rejected|123 Reform demand rejected|124 Refusal to yield
125 Talks rejected|126 Mediation rejected|127 Settlement proposal rejected|128 Rules defied|129 Veto
130 Threat|131 Non-violent threat|132 Threat of restrictions|133 Threat of protest|134 Threat to break off talks|135 Threat to break off mediation
136 Threat to end international involvement|137 Threat of repression|138 Threat of military force|139 Ultimatum
140 Protest|141 Demonstration|142 Hunger strike|143 Strike or boycott|144 Blockade as protest|145 Violent protest
150 Show of force|151 Police on alert|152 Military on alert|153 Police mobilised|154 Armed forces mobilised|155 Cyber forces mobilised
160 Relations reduced|161 Diplomatic relations reduced|162 Aid cut|163 Embargo, boycott or sanctions
164 Negotiations broken off|165 Mediation broken off|166 Expulsion or withdrawal
170 Coercion|171 Property seized or damaged|172 Administrative restrictions|173 Arrest or charges|174 Deportation or expulsion|175 Violent repression|176 Cyberattack
180 Assault|181 Abduction or hostage-taking|182 Physical assault|183 Bombing|184 Human shields|185 Attempted assassination|186 Assassination
190 Military force|191 Blockade|192 Occupation of territory|193 Fighting with small arms|194 Fighting with artillery or tanks|195 Air strike|196 Ceasefire violation
200 Mass violence|201 Mass expulsion|202 Mass killing|203 Ethnic cleansing|204 Use of weapons of mass destruction
"""


def _table(text: str) -> dict[str, str]:
    return dict(item.strip().split(" ", 1) for line in text.strip().splitlines() for item in line.split("|"))


LABELS, LABELS_EN = _table(_TEXT), _table(_ENGLISH)
UNKNOWN = "Unbekannte Ereignisart"
# Deutsch → Englisch: Beide Fassungen der Seite teilen sich die Kartentexte, die englische übersetzt die Art beim Anzeigen
KINDS_EN = {LABELS[k]: LABELS_EN[k] for k in LABELS} | {UNKNOWN: "Unknown type of event"}


def label(code: str) -> str:
    """Bezeichnung zum Code; genauere Codes (0841) fallen auf ihre Obergruppe (084, dann 080) zurück."""
    code = str(code)
    return LABELS.get(code[:3]) or LABELS.get(code[:2] + "0") or UNKNOWN
