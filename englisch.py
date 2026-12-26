"""Englische Fassung der Seite: ersetzt die deutschen Texte der Vorlage beim Erzeugen.

Jeder Eintrag muss in web_template.html vorkommen. Wer dort einen Text ändert, ändert ihn auch hier,
sonst bricht translate() ab. In JavaScript-Texten den typografischen Apostroph ’ verwenden.
"""

TEXTS = {
    '<html lang="de">': '<html lang="en">',
    "Die Nachrichten des Tages als Lichtpunkte auf einem drehbaren Globus. Die Farbe zeigt, ob negativ oder positiv berichtet wird. Stündlich aktualisiert.":
        "The day’s news as points of light on a globe you can turn. Colour shows whether the coverage is negative or positive. Updated hourly.",
    '<a class="other" lang="en" hreflang="en" href="en/">English</a>': '<a class="other" lang="de" hreflang="de" href="../">Deutsch</a>',
    # Einstieg und Bedienelemente
    'aria-label="Einstieg"': 'aria-label="Introduction"',
    "Jeder Lichtpunkt ist ein Ereignis aus den Nachrichten eines Tages. Die Farbe zeigt, ob negativ oder positiv darüber berichtet wird.":
        "Every point of light is an event from one day’s news. Its colour shows whether the coverage is negative or positive.",
    "Die Nachrichten des Tages werden geladen …": "Loading the day’s news …",
    '<p class="d">Wie weit kommen diese Nachrichten im All? <a href="https://chrissie2027.github.io/starspace/" hreflang="de" style="color:#ffd680;white-space:nowrap">Wie klein wir sind</a></p>':
        '<p class="d">How far does this news travel into space? <a href="https://chrissie2027.github.io/starspace/" hreflang="de" style="color:#ffd680;white-space:nowrap">See for yourself (in German)</a></p>',
    ">Die Nachrichten im All</h3>": ">The news in space</h3>",
    'Das Schwesterprojekt <a href="https://chrissie2027.github.io/starspace/" hreflang="de" style="color:#ffd680">Wie klein wir sind</a> zeigt, wie weit die Meldungen des Tages mit Lichtgeschwindigkeit ins All gekommen wären, von der Erde bis zum Rand des Universums.':
        'The sister project <a href="https://chrissie2027.github.io/starspace/" hreflang="de" style="color:#ffd680">Wie klein wir sind</a> (in German) shows how far the day’s news would have travelled into space at the speed of light, from Earth to the edge of the universe.',
    ">Impuls des Tages<": ">Question of the day<",
    "'Angeregt von: '": "'Inspired by: '",
    ">Tag erleben<": ">Watch the day<",
    ">Selbst erkunden<": ">Explore freely<",
    "Diese Seite braucht JavaScript.": "This page needs JavaScript.",
    "Dreidimensionale Darstellung der Nachrichtenereignisse": "Three-dimensional view of news events",
    "Neue Meldungen, jetzt laden": "New reports, load now",
    ">Themen</button>": ">Topics</button>",
    ">Anleitung</button>": ">Guide</button>",
    'title="Taste Esc"': 'title="Esc key"',
    'title="Taste ': 'title="Key ',
    "b.title='Taste '": "b.title='Key '",
    "(Taste 0)": "(key 0)",
    "(Taste P)": "(key P)",
    'aria-label="Darstellungen"': 'aria-label="Views"',
    'aria-label="Themen des Tages"': 'aria-label="Topics of the day"',
    'aria-label="Angaben zum Ereignis"': 'aria-label="Event details"',
    'aria-label="Hineinzoomen"': 'aria-label="Zoom in"',
    'aria-label="Herauszoomen"': 'aria-label="Zoom out"',
    'title="Ganze Ansicht ': 'title="Full view ',
    ">Tag abspielen</button>": ">Play the day</button>",
    ">Klang aus</button>": ">Sound off</button>",
    "Höhe: Zahl der Meldungen. Farbe: Abweichung vom Tagesmittel, dreifach verstärkt.":
        "Height: number of reports. Colour: deviation from the day’s average, amplified three times.",
    'aria-label="Uhrzeit"': 'aria-label="Time of day"',
    "<span>Angst</span><span>Ruhe</span><span>Hoffnung</span>": "<span>Fear</span><span>Calm</span><span>Hope</span>",
    ">Weltkarte aus</button>": ">World map off</button>",
    "Blau–Orange ist auch bei Farbsehschwäche gut zu unterscheiden": "Blue–orange is easy to tell apart with colour vision deficiency too",
    ">Vollbild</button>": ">Full screen</button>",
    ">Beenden (Esc)</button>": ">Exit (Esc)</button>",
    'href="impressum.html" hidden>Impressum und Datenschutz<': 'href="../impressum.html" hreflang="de" hidden>Legal notice and privacy (in German)<',
    # Anleitung
    "Was du hier siehst": "What you are looking at",
    ">Erklärung</button>": ">About</button>",
    ">Bedienung</button>": ">Controls</button>",
    ">Tasten</button>": ">Keys</button>",
    ">Schließen</button>": ">Close</button>",
    'aria-label="Erklärung und Bedienungsanleitung"': 'aria-label="Explanation and instructions"',
    "Die Nachrichten eines Tages als Licht": "One day’s news as light",
    "Jeder Lichtpunkt ist ein Ereignis, über das an diesem Tag irgendwo auf der Welt berichtet wurde: ein Treffen, ein Protest, ein Angriff, eine Hilfszusage. Er sitzt an dem Ort, an dem es laut Meldung geschah. Schaltest du die Weltkarte aus, erkennst du die Umrisse der Kontinente trotzdem: Sie entstehen aus den Nachrichten selbst.":
        "Every point of light is an event reported somewhere in the world on this day: a meeting, a protest, an attack, a promise of aid. It sits where the report says it happened. Even with the world map switched off you can make out the continents: their outlines emerge from the news itself.",
    "Farbe: der Ton der Berichte": "Colour: the tone of the coverage",
    "Die Farbe zeigt, ob die Artikel eher negative oder eher positive Wörter verwenden. „Angst“, „Ruhe“ und „Hoffnung“ sind unsere Namen für diese Skala. Gemessen wird der Wortlaut der Berichte, nicht das Gefühl der Menschen vor Ort.":
        "Colour shows whether the articles use more negative or more positive words. “Fear”, “calm” and “hope” are our names for this scale. It measures the wording of the reports, not how people on the ground feel.",
    "Normalerweise gelten die Farben <em>relativ zum Tag</em>: ": "By default, colours are <em>relative to the day</em>: ",
    '<span id="midcolor">Gold</span> ist der mittlere Wert des Tages, die Enden sind die besonders negativen und besonders positiven Berichte. Um Tage miteinander zu vergleichen, schalte unten rechts auf die <em>feste Skala</em> um. Wo sich viele Punkte überlagern, siehst du die Farbe ihres Durchschnitts.':
        '<span id="midcolor">Gold</span> is the day’s middle value, the ends are the most negative and most positive reports. To compare different days, switch to the <em>fixed scale</em> at the bottom right. Where many points overlap, you see the colour of their average.',
    "Größe und Helligkeit: das Medienecho": "Size and brightness: media attention",
    "Je öfter ein Ereignis erwähnt wurde, desto größer und heller leuchtet es. Genaueres steht unter „Gewichtung“.":
        "The more often an event was mentioned, the larger and brighter it glows. See “Weighting” for details.",
    "Form: Konflikt oder Kooperation": "Shape: conflict or cooperation",
    "Konflikt: Stern mit Strahlen": "Conflict: star with rays",
    "Kooperation: weiches Glühen": "Cooperation: soft glow",
    "Die Strahlen erkennst du erst bei größeren Punkten oder wenn du heranzoomst.": "The rays only become visible on larger points or when you zoom in.",
    "Bögen: wer mit wem": "Arcs: who with whom",
    "Ein Bogen verbindet die Orte der beiden Beteiligten eines Ereignisses, zum Beispiel Washington und Peking. Gezeichnet werden nur die meistbeachteten Verbindungen.":
        "An arc connects the locations of the two parties to an event, for example Washington and Beijing. Only the connections with the most coverage are drawn.",
    "Die fünf Darstellungen": "The five views",
    "Alle fünf zeigen dieselben Ereignisse, nur anders angeordnet. Ein Klick auf den Namen öffnet die Darstellung.":
        "All five show the same events, just arranged differently. Click a name to open that view.",
    '<h3 id="h-bedienung">Bedienung</h3>': '<h3 id="h-bedienung">Controls</h3>',
    "<h4>Themen des Tages</h4>": "<h4>Topics of the day</h4>",
    "„Themen“ oben links zeigt, worüber besonders viele Medien mit eigenen Texten berichten. Ein Klick dreht den Globus zum Ort und öffnet ein Ereignis daraus. Die Überschriften stammen aus den Artikeln und stehen in deren Sprache. Wo keine zu bekommen war, ist sie aus der Adresse des Artikels gebildet und klingt etwas holprig. Manchmal passt ein Ort oder eine Zuordnung nicht genau.":
        "“Topics” at the top left shows what the largest number of media outlets are covering with articles of their own. Clicking a topic turns the globe to the place and opens one of its events. Headlines come from the articles and are in their language. Where none was available, it is built from the article’s web address and reads a little clumsily. A place or match is sometimes slightly off.",
    "Ansicht bewegen": "Moving the view",
    "<dt>Drehen</dt><dd>Mit der Maus oder einem Finger ziehen.</dd>": "<dt>Rotate</dt><dd>Drag with the mouse or one finger.</dd>",
    "<dt>Zoomen</dt><dd>Mausrad, Doppelklick, zwei Finger oder + und − am rechten Rand. Die Zahl darunter zeigt die Vergrößerung, ein Klick darauf bringt die ganze Ansicht zurück.</dd>":
        "<dt>Zoom</dt><dd>Mouse wheel, double-click, two fingers, or + and − on the right. The number below shows the magnification, click it to return to the full view.</dd>",
    "<dt>Verschieben</dt><dd>Umschalttaste halten und ziehen oder mit der rechten Maustaste ziehen. Im Innenhimmel geht das nicht, weil du dort fest in der Mitte stehst.</dd>":
        "<dt>Pan</dt><dd>Hold Shift and drag, or drag with the right mouse button. This does not work in Inner Sky, where you stand fixed at the centre.</dd>",
    "Eine Meldung ansehen": "Looking at a report",
    "Klicke auf einen Punkt. Es öffnet sich eine Karte mit Art des Ereignisses, Beteiligten, Ort, Zeit und einem Link zum Artikel. Liegen mehrere Ereignisse an derselben Stelle, blätterst du mit „Zurück“ und „Weiter“. Für den Artikel brauchst du Internet, für alles andere nicht.":
        "Click a point. A card opens with the type of event, the parties involved, place, time and a link to the article. If several events share the same spot, use “Previous” and “Next”. You need an internet connection for the article, but not for anything else.",
    "<dt>Tonalität</dt><dd>Unter null überwiegen negative Wörter, über null positive.</dd>":
        "<dt>Tone</dt><dd>Below zero, negative words prevail; above zero, positive ones.</dd>",
    "<dt>Wirkung</dt><dd>Von −10 (schwerer Konflikt) bis +10 (enge Kooperation). Der Wert hängt an der Art des Ereignisses, nicht am Einzelfall.</dd>":
        "<dt>Impact</dt><dd>From −10 (severe conflict) to +10 (close cooperation). The value depends on the type of event, not on the individual case.</dd>",
    "<dt>Erwähnungen</dt><dd>Wie oft das Ereignis in den Artikeln der ersten Viertelstunde vorkam.</dd>": "<dt>Mentions</dt><dd>How often the event appeared in the articles of the first quarter of an hour.</dd>",
    "<dt>Quellen</dt><dd>Wie viele verschiedene Quellen es erwähnten.</dd>": "<dt>Sources</dt><dd>How many different sources mentioned it.</dd>",
    "<h4>Den Tag abspielen</h4>": "<h4>Playing the day</h4>",
    "„Tag abspielen“ lässt die Meldungen in der Reihenfolge ihres Eintreffens aufleuchten, 24 Stunden in sechs Minuten. Nach ein paar Sekunden ohne Eingabe treten die meisten Bedienelemente zurück, eine Mausbewegung holt sie wieder.":
        "“Play the day” lights up the reports in the order they came in, 24 hours in six minutes. After a few seconds without input most controls fade away, move the mouse to bring them back.",
    "In der Zeitleiste unten steht jeder Balken für eine Viertelstunde: Die Höhe zeigt die Zahl der Meldungen, die Farbe die Abweichung vom Tagesmittel, dreifach verstärkt. Klicke oder ziehe darin, um zu einer Uhrzeit zu springen. <kbd>Esc</kbd> zeigt wieder den ganzen Tag.":
        "Each bar in the timeline at the bottom stands for a quarter of an hour: its height shows the number of reports, its colour the deviation from the day’s average, amplified three times. Click or drag in it to jump to a time. <kbd>Esc</kbd> shows the whole day again.",
    "Klang und Meditation": "Sound and meditation",
    "<dt>Klang</dt><dd>Vertont den ablaufenden Tag. Hohe Töne stehen für positive, tiefe für negative Berichte. Konflikte klingen verstimmt, Kooperation klingt rein.</dd>":
        "<dt>Sound</dt><dd>Turns the unfolding day into music. High notes stand for positive reports, low notes for negative ones. Conflict sounds out of tune, cooperation sounds pure.</dd>",
    "Ein langsamer Flug durch alle fünf Darstellungen mit ruhiger Musik, ohne Bedienelemente. Eine Runde dauert knapp sieben Minuten. <kbd>Esc</kbd> beendet sie, auf dem Handy tippst du auf den Bildschirm und dann auf „Beenden“.":
        "A slow flight through all five views with calm music and no controls. One round takes just under seven minutes. <kbd>Esc</kbd> ends it; on a phone, tap the screen and then “Exit”.",
    "<h4>Auswahl</h4>": "<h4>Options</h4>",
    '<dt class="multi">Datum</dt><dd class="multi">Oben links wechselst du zwischen den enthaltenen Tagen.</dd>':
        '<dt class="multi">Date</dt><dd class="multi">Switch between the included days at the top left.</dd>',
    "<dt>Quellen</dt><dd>Alle Sprachen oder nur englischsprachige Quellen. Bei nur englischen wiegen die USA deutlich schwerer.</dd>":
        "<dt>Sources</dt><dd>All languages or English-language sources only. With English only, the USA carries much more weight.</dd>",
    "<dt>Farben</dt><dd>Relativ zum Tag oder feste Skala.</dd>": "<dt>Colours</dt><dd>Relative to the day or on a fixed scale.</dd>",
    "<dd>Blau–Orange lässt sich auch bei Farbsehschwäche gut unterscheiden. Die Wahl steht in der Adresse der Seite. Setzt du danach ein Lesezeichen, bleibt sie erhalten.</dd>":
        "<dd>Blue–orange is easy to tell apart with colour vision deficiency too. Your choice is kept in the page address, so a bookmark set afterwards will remember it.</dd>",
    "<dt>Weltkarte</dt><dd>Blendet Küsten und Grenzen ein oder aus, bei Globus, Innenhimmel und Gezeiten.</dd>":
        "<dt>World map</dt><dd>Shows or hides coastlines and borders in Globe, Inner Sky and Tides.</dd>",
    '<h3 id="h-tasten">Tasten</h3>': '<h3 id="h-tasten">Keys</h3>',
    "</kbd> bis <kbd>5</kbd></dt><dd>Darstellung wählen<": "</kbd> to <kbd>5</kbd></dt><dd>Choose a view<",
    "<kbd>Leertaste</kbd></dt><dd>Tag abspielen oder anhalten<": "<kbd>Space</kbd></dt><dd>Play or pause the day<",
    "Karte oder Themenliste schließen, sonst zurück zu ganzer Welt und ganzem Tag": "Close the card or topic list, otherwise back to the whole world and day",
    "Näher, weiter weg, ganze Ansicht": "Closer, further away, full view",
    "<dd>Weltkarte ein oder aus</dd>": "<dd>World map on or off</dd>",
    "<dd>Themen des Tages ein oder aus</dd>": "<dd>Topics of the day on or off</dd>",
    "<dd>Quellen umschalten</dd>": "<dd>Switch sources</dd>",
    "<dd>Palette umschalten</dd>": "<dd>Switch palette</dd>",
    "<dd>Vollbild</dd>": "<dd>Full screen</dd>",
    "<dd>Meditation starten oder beenden</dd>": "<dd>Start or end meditation</dd>",
    "<dd>Musik in der Meditation ein oder aus</dd>": "<dd>Meditation music on or off</dd>",
    "<dd>Diese Anleitung öffnen oder schließen</dd>": "<dd>Open or close this guide</dd>",
    # Gewichtung
    '>Gewichtung</button>': '>Weighting</button>',
    ">Wie gewichtet wird<": ">How things are weighted<",
    "Kein Medium zählt von sich aus mehr als ein anderes. Weder Größe noch Ruf noch Land einer Redaktion gehen in die Rechnung ein. Gezählt wird nur, wie oft und von wie vielen berichtet wird.":
        "No outlet counts for more than another in itself. The size, reputation or country of a newsroom plays no part. All that counts is how often something is reported, and by how many.",
    ">Ein Punkt: Erwähnungen<": ">A point: mentions<",
    "Jeder Punkt steht für ein Ereignis, nicht für einen Artikel. Ein Artikel kann mehrere Ereignisse enthalten, und mehrere Artikel können dasselbe Ereignis nennen. Größe und Helligkeit hängen an der Zahl der Erwähnungen. GDELT zählt sie nur in der Viertelstunde, in der das Ereignis zum ersten Mal auftaucht. Nennt ein Artikel es mehrmals, zählt das mit. Was später noch berichtet wird, erhöht die Zahl nicht mehr.":
        "Each point stands for an event, not for an article. One article can contain several events, and several articles can mention the same event. Size and brightness depend on the number of mentions. GDELT counts them only in the quarter of an hour in which the event first appears. If one article mentions it several times, each mention counts. Anything reported later no longer raises the number.",
    "Die Wirkung wächst gedämpft, sonst würden wenige Ereignisse alles überstrahlen. Verglichen mit einem Ereignis, das einmal erwähnt wurde, gilt ungefähr:":
        "The effect is dampened as it grows, otherwise a few events would outshine everything else. Compared with an event mentioned once, roughly:",
    "<dt>10 Erwähnungen</dt><dd>gut doppelt so hell und groß</dd>":
        "<dt>10 mentions</dt><dd>a little over twice as bright and large</dd>",
    "<dt>50 Erwähnungen</dt><dd>knapp fünfmal so hell, gut viermal so groß</dd>":
        "<dt>50 mentions</dt><dd>nearly five times as bright, over four times as large</dd>",
    "<dt>250 und mehr</dt><dd>knapp neunmal so hell, gut siebenmal so groß. Mehr geht nicht.</dd>":
        "<dt>250 or more</dt><dd>nearly nine times as bright, over seven times as large. This is the maximum.</dd>",
    ">Die meisten Ereignisse haben höchstens zehn Erwähnungen.<": ">Most events have ten mentions or fewer.<",
    ">Farbe und Mittelwerte<": ">Colour and averages<",
    "Die Tonalität eines Ereignisses ist der Durchschnitt der Artikel, die es in dieser Viertelstunde nennen. Wo sich Punkte überlagern, bestimmen helle Punkte die Mischfarbe stärker. Bei den Zahlen ist es anders: Im Tagesmittel und im Mittel eines Landes zählt jedes Ereignis gleich viel, ob oft oder nur einmal erwähnt.":
        "The tone of an event is the average of the articles that mention it in that quarter of an hour. Where points overlap, bright ones shape the mixed colour more. The figures work differently: in the average for the day or for a country, every event counts the same, whether mentioned often or just once.",
    ">Themen: verschiedene Medien<": ">Topics: different outlets<",
    "In der Themenliste zählen nicht die Erwähnungen, sondern wie viele verschiedene Medien mit eigenem Text berichten. Artikel gehören zu einem Thema, wenn ihre Adressen dieselben zwei kennzeichnenden Wörter enthalten. Trägt derselbe Text überall dieselbe Überschrift in der Adresse, etwa bei einer Agenturmeldung, zählt er nur einmal. Weltweit braucht ein Thema mindestens sechs Medien, in einem Land drei. Findet sich dort zu wenig, füllen einzelne Berichte die Liste auf.":
        "The topic list does not count mentions but how many different outlets report with a text of their own. Articles belong to one topic if their web addresses share the same two distinctive words. If the same text carries the same headline in its address everywhere, such as an agency report, it counts only once. Worldwide a topic needs at least six outlets, within a country three. If too little is found there, single reports fill the list.",
    ">Bögen und Klang<": ">Arcs and sound<",
    "Gezeichnet werden bis zu 1.500 Bögen mit den meisten Erwähnungen, je Ortspaar nur einer. Im Klang ertönen aus jeder Viertelstunde die zwei meisterwähnten Ereignisse an verschiedenen Orten.":
        "Up to 1,500 arcs with the most mentions are drawn, only one for each pair of places. In the sound, the two most mentioned events at different places are heard for each quarter of an hour.",
    ">Was das Bild verzerrt<": ">What distorts the picture<",
    "Wo es viele Online-Medien gibt, entstehen mehr Punkte. Eine helle Gegend heißt deshalb: Hier wird viel berichtet. Sie heißt nicht, dass dort mehr geschieht oder dass es wichtiger ist. Das gleichen wir nicht aus.":
        "Places with many online outlets produce more points. A bright region therefore means that much is reported there. It does not mean that more happens there or that it matters more. We do not correct for this.",
    "Woher die Daten stammen": "Where the data comes from",
    "<p>Die Ereignisse kommen von <a": "<p>The events come from <a",
    ", einem frei zugänglichen Projekt, das Online-Nachrichten aus aller Welt automatisch auswertet. Beim Lesen solltest du drei Dinge im Kopf behalten:":
        ", a freely accessible project that automatically analyses online news from around the world. Keep three things in mind:",
    "<dt>Es gibt Fehler</dt><dd>Ein Computer ordnet Ort, Beteiligte und Art zu. Manches landet am falschen Platz. Im Zweifel hilft der verlinkte Artikel.</dd>":
        "<dt>There are errors</dt><dd>A computer assigns the place, parties and type. Some events end up in the wrong spot. If in doubt, check the linked article.</dd>",
    "<dt>Orte sind ungefähr</dt><dd>Die Punkte sind leicht gestreut, damit sie nicht aufeinanderliegen. Ist nur das Land bekannt, liegt der Punkt zufällig in dessen Umgebung.</dd>":
        "<dt>Places are approximate</dt><dd>Points are scattered slightly so they do not sit on top of each other. If only the country is known, the point is placed at random around it.</dd>",
    "<dt>Zeit der Meldung</dt><dd>Die Uhrzeit sagt, wann berichtet wurde, nicht wann es geschah. Sie gilt in UTC: In Deutschland ist es im Winter eine, im Sommer zwei Stunden später.</dd>":
        "<dt>Time of the report</dt><dd>The time tells you when something was reported, not when it happened. It is given in UTC, which matches UK time in winter and is one hour behind it in summer.</dd>",
    "Küsten und Grenzen: Natural Earth, gemeinfrei.": "Coastlines and borders: Natural Earth, public domain.",
    # Darstellungen
    "name:'Globus', text:'Die Erde aus Nachrichten. Je größer das Medienecho, desto weiter ragt ein Ereignis aus der Kugel.'":
        "name:'Globe', text:'The Earth made of news. The more media attention an event gets, the further it rises above the sphere.'",
    "name:'Innenhimmel', text:'Du stehst im Mittelpunkt der Erde und schaust nach außen. Die Nachrichten werden zum Sternenhimmel, die Orte zu Sternbildern.'":
        "name:'Inner Sky', text:'You stand at the centre of the Earth, looking out. The news becomes a starry sky, places become constellations.'",
    "name:'Gezeiten', text:'Hoffnungsvoll berichtete Ereignisse steigen auf, angstvolle sinken ab. Viel beachtete bewegen sich am weitesten.'":
        "name:'Tides', text:'Events reported with hope rise, those reported with fear sink. The ones with the most attention move the furthest.'",
    "name:'Schallplatte', text:'Der Tag als Platte mit 96 Rillen, eine für jede Viertelstunde. Außen beginnt er um 0 Uhr, innen endet er um 24 Uhr. Eine Umdrehung führt einmal um die Erde.'":
        "name:'Vinyl', text:'The day as a record with 96 grooves, one for every quarter of an hour. It starts at 00:00 on the outside and ends at 24:00 on the inside. One turn takes you once around the Earth.'",
    "name:'Sonnensäule', text:'Die Zeit läuft von unten nach oben. Jedes Ereignis steht dort, wo die Sonne an seinem Ort gerade stand: vorne ist Mittag, hinten Mitternacht.'":
        "name:'Sun Column', text:'Time runs from bottom to top. Each event stands where the sun was at its location: noon is at the front, midnight at the back.'",
    "'Hoffnung steigt'": "'Hope rises'", "'Angst sinkt'": "'Fear sinks'",
    "'0 Uhr'": "'00:00'", "'24 Uhr'": "'24:00'", "'0 Uhr UTC'": "'00:00 UTC'", "'24 Uhr UTC'": "'24:00 UTC'",
    "'Mittag'": "'Noon'", "'Mitternacht'": "'Midnight'",
    # Zahlen und Datum
    "['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']":
        "['January','February','March','April','May','June','July','August','September','October','November','December']",
    ".replace('.',',')": "",
    "'de-DE'": "'en-GB'",
    "${+t}. ${MONTHS": "${+t} ${MONTHS",
    # Meldungen und wechselnde Beschriftungen
    "Dieser Browser stellt kein WebGL 2 bereit. Bitte Hardwarebeschleunigung einschalten oder einen anderen Browser verwenden.":
        "This browser does not provide WebGL 2. Please turn on hardware acceleration or use a different browser.",
    "Die Grafikkarte unterstützt die nötigen Farbpuffer nicht.": "The graphics card does not support the required colour buffers.",
    "'Palette: Blau–Orange':'Palette: Standard'": "'Palette: blue–orange':'Palette: standard'",
    "'Weiß':'Gold'": "'White':'Gold'",
    "' Ein Klick auf einen Punkt zeigt die Meldung.'": "' Click a point to see the report.'",
    "'Anhalten'": "'Pause'", "'Weiterspielen'": "'Resume'", "'Tag abspielen'": "'Play the day'",
    "'Farben: relativ zum Tag':'Farben: feste Skala'": "'Colours: relative to day':'Colours: fixed scale'",
    "'Quellen: alle Sprachen':'Quellen: nur englische'": "'Sources: all languages':'Sources: English only'",
    "'Weltkarte an':'Weltkarte aus'": "'World map on':'World map off'",
    " neue Meldungen, Tonalität ": " new reports, tone ",
    "`Heute bis ": "`Today until ", "'Ganzer Tag'": "'Whole day'",
    " Ereignisse, mittlere Tonalität ": " events, average tone ",
    "'Themen schließen'": "'Close topics'",
    "'Das bewegt die Welt heute':'Das bewegte die Welt'": "'What moves the world today':'What moved the world'",
    "Noch gibt es zu wenige Meldungen für eine Themenliste.": "There are not enough reports for a topic list yet.",
    "Die Überschriften stammen aus den Artikeln und stehen in deren Sprache. Wo keine zu bekommen war, ist sie aus der Adresse gebildet.":
        "Headlines come from the articles and are in their language. Where none was available, it is built from the web address.",
    "`Gerade siehst du den ": "`You are looking at ",
    " mit ${day.n": " with ${day.n",
    " Ereignissen${lang?' aus Quellen in allen Sprachen':' aus englischsprachigen Quellen'}": " events${lang?' from sources in all languages':' from English-language sources'}",
    " Der Tag läuft noch, die Seite zeigt den Stand bei ihrer Erstellung.": " The day is still in progress, the page shows the state at the time it was built.",
    " Gibt es neuere Meldungen, erscheint oben links neben dem Datum ein Hinweis zum Laden.": " When newer reports are available, a prompt to load them appears next to the date at the top left.",
    # Länder
    'aria-label="Land wählen"': 'aria-label="Choose a country"', "'Land wählen'": "'Choose a country'",
    "'Oder ein Land wählen …'": "'Or choose a country …'", "'Ganze Welt'": "'Whole world'", "landName(land):'Themen'": "landName(land):'Topics'",
    "'1 Medium':`${n} Medien`": "'1 media outlet':`${n} media outlets`", "}, Tonalität ${num(t.tone)}`": "}, tone ${num(t.tone)}`",
    " Meldungen über Ereignisse in diesem Land, mittlere Tonalität ": " reports about events in this country, average tone ",
    "'Das klingt ähnlich wie im weltweiten Mittel'": "'That sounds similar to the worldwide average'",
    "'Das klingt positiver als im weltweiten Mittel'": "'That sounds more positive than the worldwide average'",
    "'Das klingt negativer als im weltweiten Mittel'": "'That sounds more negative than the worldwide average'",
    "Heute gibt es dazu keine lesbaren Überschriften. Klicke auf die Punkte, um die Meldungen zu sehen.": "There are no readable headlines for it today. Click the points to see the reports.",
    "Automatisch zugeordnet: Manche Meldung erwähnt das Land nur am Rand.": "Assigned automatically: some reports mention the country only in passing.",
    "`Berichtet von: ${outlets(tp.media)}. Ein Ereignis daraus:`": "`Reported by: ${outlets(tp.media)}. One event from it:`",
    "'Mehr aus diesem Land: '": "'More from this country: '",
    "Ein Land ansehen": "Looking at a country",
    "Wähle in der Themenliste oben ein Land. Der Globus dreht sich dorthin, seine Ereignisse leuchten hervor, und die Liste zeigt, worüber von dort berichtet wird. „Ganze Welt“ führt zurück. Das gewählte Land steht in der Adresse der Seite, du kannst den Link also weitergeben.":
        "Choose a country at the top of the topic list. The globe turns to it, its events stand out, and the list shows what is being reported from there. “Whole world” takes you back. The chosen country is kept in the page address, so you can share the link.",
    "<dd>Land wählen</dd>": "<dd>Choose a country</dd>",
    "'Klang an':'Klang aus'": "'Sound on':'Sound off'",
    "'Musik an':'Musik aus'": "'Music on':'Music off'",
    # Ereigniskarte
    "'Angaben werden geladen …'": "'Loading details …'",
    "'Seite neu laden'": "'Reload page'",
    "Die Angaben zu diesem Ereignis konnten nicht geladen werden. Vielleicht gibt es inzwischen einen neueren Stand der Seite.":
        "The details of this event could not be loaded. There may be a newer version of the page by now.",
    "'Schließen'": "'Close'",
    "`Thema des Tages in ${tp.media} Medien. Ein Ereignis daraus:`": "`Topic of the day in ${tp.media} media outlets. One event from it:`",
    "'Ort unbekannt'": "'Place unknown'",
    "Nur das Land ist bekannt, der Punkt ist zufällig gestreut.": "Only the country is known, the point is placed at random.",
    "Artikel in einer anderen Sprache, von GDELT maschinell übersetzt.": "Article in another language, machine-translated by GDELT.",
    "'Gemeldet'": "'Reported'", "['Tonalität',": "['Tone',", "['Wirkung',": "['Impact',", "'Konflikt '": "'conflict '", "'Kooperation '": "'cooperation '",
    "['Erwähnungen',": "['Mentions',", "['Quellen',": "['Sources',",
    "'Artikel öffnen: '": "'Open article: '", "'Quelle: '": "'Source: '", "'Kein Artikel verlinkt'": "'No article linked'",
    "Automatisch zugeordnet, Angaben können falsch sein.": "Assigned automatically, details may be wrong.",
    "'Zurück'": "'Previous'", "'Weiter'": "'Next'",
    "} von ${found": "} of ${found", ")} hier`": ")} here`",
}


def translate(html: str) -> str:
    """Vorlage auf Englisch; lange Texte zuerst, damit kurze Einträge nicht mitten in ihnen ersetzen."""
    for german in sorted(TEXTS, key=len, reverse=True):
        if german not in html:
            raise ValueError(f"englisch.py passt nicht mehr zu web_template.html, dort fehlt: {german[:90]}")
        html = html.replace(german, TEXTS[german])
    return html
