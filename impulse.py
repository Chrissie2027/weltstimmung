"""Impuls des Tages: jeden Tag eine andere philosophische Frage für den Einstieg der Seite, auf Deutsch und Englisch.

Die Fragen sind selbst formuliert, keine Zitate. SOURCES nennt, wer sie angeregt hat.
Neue Fragen einfach an QUESTIONS anhängen: Kennung aus SOURCES, deutsche Frage, englische Frage.
"""

from datetime import date
from math import gcd

# Kennung: Quelle auf Deutsch, Quelle auf Englisch (ohne englische Ausgabe bleibt der deutsche Titel)
SOURCES = {
    "rosa": ("Hartmut Rosa, Resonanz", "Hartmut Rosa, Resonance"),
    "gabriel": ("Markus Gabriel, Moralischer Fortschritt in dunklen Zeiten", "Markus Gabriel, Moral Progress in Dark Times"),
    "huether": ("Gerald Hüther, Würde", "Gerald Hüther, Würde"),
    "arendt": ("Hannah Arendt, Die Freiheit, frei zu sein", "Hannah Arendt, The Freedom to Be Free"),
    "fromm": ("Erich Fromm, Haben oder Sein", "Erich Fromm, To Have or to Be?"),
    "singer": ("Peter Singer, Leben retten!", "Peter Singer, The Life You Can Save"),
    "singer2": ("Peter Singer, Effektiver Altruismus", "Peter Singer, The Most Good You Can Do"),
    "suddendorf": ("Thomas Suddendorf, Der Unterschied", "Thomas Suddendorf, The Gap"),
    "falk": ("Armin Falk, Warum es so schwer ist, ein guter Mensch zu sein", "Armin Falk, Warum es so schwer ist, ein guter Mensch zu sein"),
    "flasspoehler": ("Svenja Flaßpöhler, Sensibel", "Svenja Flaßpöhler, Sensibel"),
    "hacke": ("Axel Hacke, Über den Anstand in schwierigen Zeiten", "Axel Hacke, Über den Anstand in schwierigen Zeiten"),
    "boshammer": ("Susanne Boshammer, Die zweite Chance", "Susanne Boshammer, Die zweite Chance"),
    "callard": ("Agnes Callard, Sokrates", "Agnes Callard, Open Socrates"),
    "sandel": ("Michael J. Sandel, Gerechtigkeit", "Michael J. Sandel, Justice"),
    "rawls": ("John Rawls, nach Michael J. Sandel, Gerechtigkeit", "John Rawls, as told by Michael J. Sandel, Justice"),
    "kant": ("Immanuel Kant, Grundlegung zur Metaphysik der Sitten", "Immanuel Kant, Groundwork of the Metaphysics of Morals"),
    "kant2": ("Immanuel Kant, Kritik der reinen Vernunft", "Immanuel Kant, Critique of Pure Reason"),
    "aristoteles": ("Aristoteles, Nikomachische Ethik", "Aristotle, Nicomachean Ethics"),
    "rousseau": ("Jean-Jacques Rousseau, Der Gesellschaftsvertrag", "Jean-Jacques Rousseau, The Social Contract"),
    "nietzsche": ("Friedrich Nietzsche, Jenseits von Gut und Böse", "Friedrich Nietzsche, Beyond Good and Evil"),
    "foucault": ("Michel Foucault, Überwachen und Strafen", "Michel Foucault, Discipline and Punish"),
    "stoa": ("Anna Schriefl, Stoische Philosophie", "Anna Schriefl, Stoische Philosophie"),
    "pigliucci": ("Massimo Pigliucci, Die Weisheit der Stoiker", "Massimo Pigliucci, How to Be a Stoic"),
    "spinoza": ("Baruch de Spinoza, nach Haag und Wild, Philosophie der Neuzeit", "Baruch Spinoza, as told by Haag and Wild, Philosophie der Neuzeit"),
    "smith": ("Adam Smith, nach Haag und Wild, Philosophie der Neuzeit", "Adam Smith, as told by Haag and Wild, Philosophie der Neuzeit"),
    "schopenhauer": ("Arthur Schopenhauer, nach Manfred Geier, Die Liebe der Philosophen", "Arthur Schopenhauer, as told by Manfred Geier, Die Liebe der Philosophen"),
    "nida": ("Julian Nida-Rümelin und Nathalie Weidenfeld, Digitaler Humanismus", "Julian Nida-Rümelin and Nathalie Weidenfeld, Digital Humanism"),
    "meckel": ("Miriam Meckel und Léa Steinacker, Alles überall auf einmal", "Miriam Meckel and Léa Steinacker, Alles überall auf einmal"),
    "wiebicke": ("Jürgen Wiebicke, Dürfen wir so bleiben, wie wir sind?", "Jürgen Wiebicke, Dürfen wir so bleiben, wie wir sind?"),
    # Aus dem Netz
    "ubuntu": ("Ubuntu, Philosophie aus dem südlichen Afrika", "Ubuntu, philosophy from southern Africa"),
    "king": ("Martin Luther King, Brief aus dem Gefängnis in Birmingham", "Martin Luther King, Letter from Birmingham Jail"),
    "donne": ("John Donne, Meditation XVII", "John Donne, Meditation XVII"),
    "nhathanh": ("Thich Nhat Hanh, Interbeing", "Thich Nhat Hanh, interbeing"),
    "indra": ("Indras Netz, Bild aus dem Huayan-Buddhismus", "Indra’s net, an image from Huayan Buddhism"),
    "humboldt": ("Alexander von Humboldt", "Alexander von Humboldt"),
    "buber": ("Martin Buber, Ich und Du", "Martin Buber, I and Thou"),
    "levinas": ("Emmanuel Levinas", "Emmanuel Levinas"),
}

QUESTIONS = [
    # Verbundenheit
    ("nhathanh", "Wie viele Menschen, Wolken und Bäume stecken in dem Blatt Papier, das vor dir liegt?", "How many people, clouds and trees are in the sheet of paper in front of you?"),
    ("nhathanh", "Was bliebe von dir übrig, wenn man alles abzöge, was du anderen verdankst?", "What would be left of you if everything you owe to others were taken away?"),
    ("nhathanh", "Welcher unbekannte Mensch hat heute dafür gesorgt, dass dein Tag gelingt?", "Which stranger made sure your day could go well today?"),
    ("indra", "Wenn jeder Lichtpunkt alle anderen spiegelt: Was siehst du von dir selbst in einer Nachricht vom anderen Ende der Welt?", "If every point of light reflects all the others, what do you see of yourself in news from the far side of the world?"),
    ("indra", "Was verändert sich im ganzen Netz, wenn ein einziger Knoten heute freundlicher ist?", "What changes in the whole net if a single knot is kinder today?"),
    ("indra", "Gibt es ein Ereignis, das nur einen einzigen Ort betrifft?", "Is there any event that concerns only one place?"),
    ("king", "Welches Unrecht in der Ferne berührt dein Leben, ohne dass du es bemerkst?", "Which distant injustice touches your life without your noticing?"),
    ("king", "Kann es dir wirklich gut gehen, solange es anderen schlecht geht?", "Can you truly be well while others are not?"),
    ("king", "Wer gilt dir als Außenstehender, und wer hat diese Grenze gezogen?", "Whom do you regard as an outsider, and who drew that line?"),
    ("donne", "Was verliert die Welt, wenn irgendwo ein Mensch stirbt, dessen Namen du nie hörst?", "What does the world lose when someone dies whose name you will never hear?"),
    ("donne", "An welchem Festland hängst du, wenn du dich wie eine Insel fühlst?", "Which mainland are you part of when you feel like an island?"),
    ("ubuntu", "Durch wen bist du der Mensch geworden, der du heute bist?", "Through whom did you become the person you are today?"),
    ("ubuntu", "Was wäre, wenn die erste Frage hieße: Wer sind wir? Und erst die zweite: Wer bin ich?", "What if the first question were: who are we? And only the second: who am I?"),
    ("ubuntu", "Wem hast du heute geholfen, mehr Mensch zu sein?", "Whom did you help to be more human today?"),
    ("humboldt", "Was in deinem Alltag hängt an einem Wald, den du nie sehen wirst?", "What in your daily life depends on a forest you will never see?"),
    ("humboldt", "Wenn Natur und Kultur ein einziges Gewebe sind: An welchem Faden ziehst du gerade?", "If nature and culture are one fabric, which thread are you pulling right now?"),
    ("spinoza", "Was änderte sich, wenn du dich als Teil der Natur verstündest und nicht als ihr Gegenüber?", "What would change if you saw yourself as part of nature rather than facing it?"),
    ("spinoza", "Wenn alles, was ist, aus demselben Stoff besteht: Was trennt dich dann von einem Fremden?", "If everything that exists is of one substance, what separates you from a stranger?"),
    ("spinoza", "Wird eine Nachricht leichter zu ertragen, wenn du ihre Ursachen verstehst?", "Does news become easier to bear once you understand its causes?"),
    ("stoa", "Was tätest du heute anders, wenn du dich zuerst als Bürgerin oder Bürger der Welt sähest?", "What would you do differently today if you saw yourself first as a citizen of the world?"),
    ("stoa", "Welche deiner Entscheidungen heute ist gut für dich und zugleich für das Ganze?", "Which of your decisions today is good for you and for the whole?"),
    ("stoa", "Lässt sich im Einklang mit der Welt leben, ohne alles in ihr gutzuheißen?", "Can you live in harmony with the world without approving of everything in it?"),
    # Begegnung und Resonanz
    ("rosa", "Was hat dich heute berührt, und was hast du geantwortet?", "What touched you today, and how did you answer?"),
    ("rosa", "Wann hat dich eine Nachricht zuletzt bewegt, statt dich nur zu informieren?", "When did a piece of news last move you rather than merely inform you?"),
    ("rosa", "Sammelst du Voraussetzungen für ein gutes Leben, oder lebst du es schon?", "Are you collecting the conditions for a good life, or already living it?"),
    ("rosa", "Welcher Teil der Welt ist für dich verstummt?", "Which part of the world has fallen silent for you?"),
    ("rosa", "Wie klänge ein Tag, an dem niemand schneller sein müsste als gestern?", "What would a day sound like if nobody had to be faster than yesterday?"),
    ("rosa", "Bringt dich dein Bildschirm der Welt näher, oder schiebt er sich dazwischen?", "Does your screen bring you closer to the world, or does it come between you?"),
    ("buber", "Wem bist du heute wirklich begegnet, und wen hast du nur benutzt?", "Whom did you truly meet today, and whom did you merely use?"),
    ("buber", "Was entsteht zwischen zwei Menschen, das keiner von beiden allein hat?", "What arises between two people that neither has alone?"),
    ("buber", "Kann aus einer Zahl in den Nachrichten wieder ein Du werden?", "Can a number in the news become a person again?"),
    ("levinas", "Was verlangt ein Gesicht von dir, noch bevor es spricht?", "What does a face ask of you before it speaks?"),
    ("levinas", "Bist du für einen Menschen verantwortlich, nur weil du von ihm weißt?", "Are you responsible for someone simply because you know of them?"),
    ("levinas", "Darf der andere anders bleiben, wenn du ihn verstehst?", "May the other remain other once you understand them?"),
    ("schopenhauer", "Wie viel Nähe wärmt, und ab wann stechen die Stacheln?", "How much closeness warms us, and when do the quills begin to prick?"),
    ("schopenhauer", "Welchen Abstand brauchen Nachbarn, Menschen wie Staaten, um einander zu wärmen?", "What distance do neighbours, people and states alike, need to keep each other warm?"),
    # Würde und Menschlichkeit
    ("huether", "Woran merkst du, dass jemand dich als Mensch sieht und nicht als Mittel?", "How can you tell that someone sees you as a person and not as a tool?"),
    ("huether", "Was verletzt du in dir selbst, wenn du einen anderen herabsetzt?", "What do you injure in yourself when you belittle someone else?"),
    ("huether", "Wie kannst du verbunden sein und trotzdem frei bleiben?", "How can you be connected and still remain free?"),
    ("huether", "Welcher Mensch hat dir einmal gezeigt, wie Würde aussieht?", "Who once showed you what dignity looks like?"),
    ("kant", "Was wäre, wenn alle Menschen heute so handelten wie du?", "What if everyone in the world acted today as you do?"),
    ("kant", "Wessen Arbeit nutzt du täglich, ohne an den Menschen dahinter zu denken?", "Whose work do you rely on every day without thinking of the person behind it?"),
    ("kant", "Welche Regel würdest du aufstellen, wenn sie für dich genauso gälte wie für alle?", "Which rule would you make if it bound you as much as everyone else?"),
    ("kant", "Hat ein Menschenleben einen Preis, und wer rechnet gerade damit?", "Does a human life have a price, and who is calculating with it right now?"),
    ("hacke", "Welche kleine Freundlichkeit hat dir zuletzt den Tag gerettet?", "Which small kindness last saved your day?"),
    ("hacke", "Rücksichtslosigkeit steckt an. Tut Anstand das auch?", "Ruthlessness is contagious. Is decency too?"),
    ("hacke", "Würdest du es auch sagen, wenn der andere vor dir säße?", "Would you still say it if the other person were sitting in front of you?"),
    ("hacke", "Wem hast du heute in der Menge in die Augen gesehen?", "Whose eyes did you meet in the crowd today?"),
    ("suddendorf", "Was denkt der Mensch am anderen Ende der Nachricht gerade über uns?", "What might the person at the other end of the news be thinking about us?"),
    ("suddendorf", "Wir können uns jede Zukunft vorstellen. Welche erzählen wir einander?", "We can imagine any future. Which one do we tell each other?"),
    ("suddendorf", "Was hast du nur verstanden, weil jemand seine Gedanken mit dir geteilt hat?", "What have you understood only because someone shared their thoughts with you?"),
    ("suddendorf", "Freude und Angst erkennen wir in fremden Gesichtern überall auf der Welt. Was folgt daraus?", "We recognise joy and fear in the faces of strangers everywhere. What follows from that?"),
    # Mitgefühl und Verantwortung
    ("singer", "Zählt ein Leben weniger, weil es weiter weg ist?", "Does a life count for less because it is farther away?"),
    ("singer", "Warum rührt uns ein einzelnes Schicksal mehr als tausend?", "Why does one person’s fate move us more than a thousand?"),
    ("singer", "Über welches Leid berichtet heute niemand?", "Which suffering is nobody reporting on today?"),
    ("singer", "Wie weit reicht dein Kreis der Menschen, um die du dich sorgst?", "How far does the circle of people you care about reach?"),
    ("singer2", "Was ist größer: das Gute, das du fühlst, oder das Gute, das du bewirkst?", "Which is greater: the good you feel or the good you do?"),
    ("singer2", "Warum gilt unser Mitgefühl manchen Tieren und anderen nicht?", "Why do we feel compassion for some animals and not for others?"),
    ("singer2", "Macht Geben glücklich, oder geben glückliche Menschen?", "Does giving make people happy, or do happy people give?"),
    ("falk", "Worauf wartest du, wenn alle darauf warten, dass jemand anfängt?", "What are you waiting for when everyone is waiting for someone to begin?"),
    ("falk", "Wie viel Verantwortung bleibt bei dir, wenn sie sich auf Millionen verteilt?", "How much responsibility stays with you when it is shared among millions?"),
    ("falk", "Willst du gut sein oder gut dastehen?", "Do you want to be good or to look good?"),
    ("falk", "Wer könnte heute den ersten Schritt machen, damit aus Vergeltung Vertrauen wird?", "Who could take the first step today so that retaliation turns into trust?"),
    ("flasspoehler", "Macht dich das Leid der Welt empfindsamer oder müder?", "Does the suffering of the world make you more sensitive or more weary?"),
    ("flasspoehler", "Welche Geschichte hat dich gelehrt, mit einem Fremden zu fühlen?", "Which story taught you to feel with a stranger?"),
    ("flasspoehler", "Fühlst du mit, oder lässt du dich nur anstecken?", "Are you feeling with others, or just catching their mood?"),
    ("flasspoehler", "Wie bleibt man berührbar, ohne zu zerbrechen?", "How do you stay open to being touched without breaking?"),
    ("smith", "Wie sähe dein Streit aus, wenn ihn jemand ganz Unbeteiligtes betrachtete?", "How would your quarrel look to someone with no stake in it?"),
    ("smith", "Für wen empfindest du Sympathie, und wer bekommt sie nie?", "For whom do you feel sympathy, and who never receives it?"),
    ("boshammer", "Ist ein Mensch mehr als das Schlimmste, was er getan hat?", "Is a person more than the worst thing they have done?"),
    ("boshammer", "Können Völker einander verzeihen, oder können das nur Menschen?", "Can nations forgive one another, or can only people do that?"),
    ("boshammer", "Wen könntest du heute um Verzeihung bitten?", "Whom could you ask for forgiveness today?"),
    # Gerechtigkeit, Freiheit, Zusammenleben
    ("rawls", "Welche Welt würdest du entwerfen, wenn du nicht wüsstest, wo auf ihr du geboren wirst?", "What world would you design if you did not know where in it you would be born?"),
    ("rawls", "Wie viel von deinem Leben ist Verdienst, und wie viel ist Zufall?", "How much of your life is merit, and how much is chance?"),
    ("sandel", "Was schulden wir einander, nur weil wir dieselbe Welt bewohnen?", "What do we owe one another simply because we share the same world?"),
    ("sandel", "Welches Gut sollte niemand kaufen können?", "Which good should nobody be able to buy?"),
    ("sandel", "Ist eine Welt gerecht, in der es den meisten gut geht und einigen sehr schlecht?", "Is a world just if most people do well and a few do very badly?"),
    ("rousseau", "Gibt es einen Willen, den alle Menschen teilen?", "Is there a will that all human beings share?"),
    ("rousseau", "Welchen Vertrag hätten wir gern mit denen, die nach uns kommen?", "What contract would we like to have with those who come after us?"),
    ("rousseau", "Wann hast du zuletzt gefragt, was gut für alle ist?", "When did you last ask what is good for everyone?"),
    ("arendt", "Was könnte heute neu beginnen, nur weil du damit anfängst?", "What could begin today simply because you start it?"),
    ("arendt", "Bist du frei, solange es andere nicht sind?", "Are you free as long as others are not?"),
    ("arendt", "Wozu nutzt du deine Freiheit, wenn dich niemand hindert?", "What do you use your freedom for when nobody stands in your way?"),
    ("arendt", "Wo entsteht gerade etwas Neues, das noch keine Schlagzeile hat?", "Where is something new beginning that has no headline yet?"),
    ("foucault", "Wie verhältst du dich, wenn du glaubst, dass dich jemand beobachtet?", "How do you behave when you believe someone is watching?"),
    ("foucault", "Welche Regel befolgst du, ohne je gefragt zu haben, wem sie dient?", "Which rule do you follow without ever asking whom it serves?"),
    ("gabriel", "Was halten wir heute für normal, wofür man sich in hundert Jahren schämen wird?", "What do we consider normal today that people will be ashamed of in a hundred years?"),
    ("gabriel", "Worin sind sich alle Menschen einig, auch wenn es nie in den Nachrichten steht?", "What do all people agree on, even if it never makes the news?"),
    ("gabriel", "Welche Einsicht hat uns die letzte Krise geschenkt, und haben wir sie behalten?", "What insight did the last crisis give us, and have we kept it?"),
    # Wahrnehmung, Wahrheit, Nachrichten
    ("kant2", "Siehst du die Welt, oder siehst du deine Brille?", "Do you see the world, or do you see your glasses?"),
    ("nietzsche", "Wie erzählte die andere Seite dieselbe Nachricht?", "How would the other side tell the same story?"),
    ("nietzsche", "Welche deiner Überzeugungen hast du gewählt, und welche hast du geerbt?", "Which of your convictions did you choose, and which did you inherit?"),
    ("callard", "Wobei könntest du dich irren, und wer dürfte es dir sagen?", "What might you be wrong about, and who would be allowed to tell you?"),
    ("callard", "Welche Frage schiebst du auf, weil die Antwort dein Leben ändern könnte?", "Which question are you putting off because the answer might change your life?"),
    ("nida", "Mit wem hast du zuletzt gesprochen, der die Welt ganz anders sieht?", "When did you last talk to someone who sees the world quite differently?"),
    ("meckel", "Wenn Maschinen aus unseren Worten lernen: Was lernen sie gerade über uns?", "If machines learn from our words, what are they learning about us right now?"),
    # Haltung und Alltag
    ("fromm", "Wer bist du, wenn du nichts vorzuweisen hast?", "Who are you when you have nothing to show for yourself?"),
    ("fromm", "Hast du eine Meinung, oder bist du bereit, sie zu verlieren?", "Do you own your opinion, or are you willing to lose it?"),
    ("aristoteles", "Welche kleine Gewohnheit von dir macht die Welt ein wenig heller?", "Which small habit of yours makes the world a little brighter?"),
    ("pigliucci", "Was an den heutigen Nachrichten liegt in deiner Hand, und was darfst du loslassen?", "What in today’s news is in your hands, and what may you let go?"),
    ("wiebicke", "Was würden uns die Tiere fragen, wenn sie heute das Wort hätten?", "What would the animals ask us if they had the floor today?"),
]


def impulse(day: date) -> dict[str, list[str]]:
    """Frage und Quelle zum Datum, je Sprache. Kommt erst wieder, wenn alle anderen an der Reihe waren.

    Die Liste ist nach Themen geordnet; die Schrittweite sorgt dafür, dass das Thema von Tag zu Tag wechselt.
    """
    n = len(QUESTIONS)
    step = next(s for s in range(max(1, round(n * .38)), 2 * n + 2) if gcd(s, n) == 1)
    source, german, english = QUESTIONS[day.toordinal() * step % n]
    return {"de": [german, SOURCES[source][0]], "en": [english, SOURCES[source][1]]}
