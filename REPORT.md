
# Report for 17.04.2025

### Reflection Team Member: Simon

In diesem Sprint habe ich

- 2h mit Erik zusammen die Issues aus dem EPIC Project Structure ausformuliert
- Hab mir die tmdb-api angeguckt, wie man die implementieren kann (2h)
- Die API-Integration der tmdb-api über ein Interface implementiert
- Mithilfe diesem habe ich Mock-Daten erstellt (6000) Filme im JSON-Format, dies beides hatte 4h 50min gedauert

### Reflection Team Member: Erik

In diesem Sprint habe ich

- 2h mit Simon zusammen die Issues aus einem EPIC erstellt
- Mich in Flask weitereingearbeitet
- Teile der Flask Projektstruktur erstellt
- UV implementiert als pip alternative
- 4-5h einen Prototypen der Homepage in Figma erstellt

Die Gruppenarbeit sowie der Daily Scrum liefen soweit sehr gut. Doch die Erstellung des Prototypen der Homepage in Figma hat länger gedauert, da wir/ ich keine konkreten Anforderungen an die Homepage hatten, also welche Funktionen, Informationen, etc. wir genau haben wollen. Auch viel mir nicht leicht, mich für einen Designstil zu entscheiden und klare, zusammenhängende Designs zu erstellen.

### Reflection Team Member: Fabian

In diesem Sprint habe ich
-mit Marvin zusammen die Issues aus einem EPIC erstellt  
-mich in die git conventions eingelesen und versucht diese im meinen commits umzusetzen  
-mich in Flask eingearbeitet und ein Tutorial durchgarbeitet  
-flask als Abhängigkeit zu unserem Projekt hinzugefügt  
-eine route zum Seite rendern erstellt (via Blueprint)  
-eine dummy hmtl Seite erstellt um das rendern zu testen  
-eine weitere dummy Seite erstellt, um Funktionen aus Flask zu demonstrieren  
-eine init datei erstellt, von der aus das rendern gestartet wird  

### Reflection Team Member: Marvin

In diesem Sprint habe ich den Docker Container erstellt um damit die
MariaDB Datenbank im Docker Container starten zu können. Außerdem habe
ich den Dockerfile erstellt, damit das Python Programm gebaut wird und
die App auch im Docker Container läuft.
Die Datenbank kann es jetzt über SQLAlchemy erreicht werden.
Die Gruppenarbeit lief soweit gut, der Daily Scrum lief auch gut.

# Report for 24.04.2025

### Reflection Team Member: Marvin

In diesem Sprint habe ich mich weiter um die Datenbank gekümmert,
ich habe den User Table erstellt und habe die Basic UserRepository erstellt. Das hat gut funktioniert.
Der Sprint war produktiv obwohl ich unser Arbeitstempo als etwas langsam betiteln würde.

### Reflection Team Member: Erik

In diesem Sprint habe ich mich weiter um die Figma Prototypen gekümmert, welche bereits einigermaßen fertig sind,
darunter fallen die Homepage, Group Page, Login/ Signup Page, Recommendation Page und die Explore Page.
Des weiteren habe ich angefanen die Figma Prototypen responsive zu machen.
Auch habe ich mich mit der globalen logging implementierung beschäftigt, die implementierung in die verschiedenen Module,
speichern der logs in einer Datei, sowie das rotieren der logs. Das funktioniert bereits sehr gut und durch die Verwendung
von loguru, ist die Ausgabe übersichtlicher also mit der normalen logging library, so können auch backtrace (entire stack trace)
ausgegeben werden, wodurch das Debugging vereinfacht wird. Ich musste mich bei loguru etwas länger einlesen und einarbeiten,
da es hier sehr viele Möglichkeiten gibt, die logs zu konfigurieren. Auch habe ich die pipeline für formatting und linting erstellt,
sowie eine pre commit config erstellt. Dennoch war der Sprint sehr produktiv.

### Reflection Team Member: Simon

In dieser Woche hatte ich das tmdbInterface fertig implementiert und auf den dev branch gemerged. Über die Feiertage war ich
nicht produktiv und muss ein wenig mehr Zeit in den kommenden Wochen investieren. Die Aufteilung fühlt sich so an, als ob
jeder sein eigenes Ding macht, unter anderem, da man seine Issues alleine ausformuliert und bearbeitet hat.

### Reflection Team Member: Fabian

In dieser Woche des Sprints habe ich mich mit dem JWT und dessen Implementierung auseinandergesetzt.
Ich habe mir angeschaut, was ein JWT ist und Tutorials geschaut wie wir diese implementieren können.
Hab mich also erstmal eingearbeitet.
Marvin hat mir geholfen uvx und ruff zum Laufen zu bekommen. Das fand ich sehr nett, dass er sich die Zeit genommen hat mir  
das zu zeigen.
Ansonsten hatte ich leider den Eindruck jeder Arbeitet für sich. Mir fehlt ein gemeinsames Ziel.
Da Osterwoche war und mir ein wenig die Orientierung fehlte, habe ich nicht so viel geschafft wie ich gerne wollte.
Marvin und Erik legen ein ganz schön großes Tempo vor, die beiden haben für mich sehr hohe Ansprüche an das Projekt,
was totla in Ordnung ist, ich mir nur Sorgen mache, dass ich abgehängt werde und/oder nicht viel zum Team beitragen kann.

# Report for 01.05.2025

### Reflection Team Member: Fabian

In dieser Woche habe ich mehr Code geschrieben und das JWT implementiert. Wir haben uns als Team
zusammen gesetzt und darüber gesprochen was nicht läuft, was wir für Ziele haben und was vielleicht unser gemeinsames
Ziel sein könnte. Das hat mich sehr positiv überrascht und ich hab mich gefreut. Erik hat mir gezeigt,
wie JWT noch implementiert werden kann, dass es einfacherere Methoden gibt. Wir haben zusammen in
figma-hmtl Übersetzung reingeschaut und er hat mir geszeigt, was er schon gemacht hat. Das fande ich sehr hilfreich.
Die Woche verlief viel positiver als erwartet, auch wenn ich mit meinen Stunden noch hinterher hänge.

### Reflection Team Member: Marvin

In diesem Sprint habe ich mich weiter um die Implementierung der Datenbank gekümmert, dabei habe ich den Movie und die User Repository
weiter erstellen. Dafür habe ich mich intensiv mit SQLAlchemy und dem erstellen von zwischen Tabellen auseinandergesetzen. Bin mit der
Arbeitseinstellung bisschen unzufrieden aber guter Dinge, dass es besser wird.

### Reflection Team Member: Simon

In diesem Sprint hab ich mich mit dem MovieRecommendation Algorithmus befasst. Hatte auch hier zu wenig Zeit investiert, muss also am WE
gut Zeit investieren. Hatten ein sehr gutes Gespräch darüber, was in letzter Zeit weniger gut lief, als am Anfang. Hatten unsere
individuellen Ziele miteinander besprochen, als auch, von wo wir herkommen, also Gruppenarbeit in SWE1. In diesem Zuge
haben wir uns auf das vorgehen für die nächsten Wochen geeinigt und hoffen, das dies anfängt zu fruchten. Hab dadurch meine
Motivation wiederfinden können, obwohl ich nichtmal wusste, dass sie weg war. Als PO fällt es mir schwer, ja wir arbeiten alle an
unseren Issues und lassen uns nicht ablenken, aber ich hätte wahrscheinlich akribischer nachfragen müssen, ob alles gut läuft. Meine
Kommunikation war nicht vorhanden, es wurde auch generell wenig kommuniziert. Im Gespräch hatten wir das auch angesprochen und
ich gehe optimistisch in die nächste Woche.

### Reflection Team Member: Erik

In diesem SPrint habe ich mich mit der Fertigstellung der Figma Prototypen beschäftigt und diese Responsive gemacht. Ich habe mich des weitern mit der Implementierung eine globalen config für die app beschäftigt, die dotenv wrappt. Ich habe mich des weitern mit der fertigstellung der Pipeline beschäftigt, also implementierung von Packaging, Build und Cleanup. UNd habe schon mit dem transfer von Figma Prototypen zu HTML angefangen. Ich habe also eniges endlich fertig machen können und bin sehr zufrieden damit. Die Gruppenarbeit lief auch sehr gut, wir haben uns wieder zusammengefunden und haben darüber gesprochen, was wir alles gemacht haben und was wir noch machen wollen.

# Report for 08.05.2025

### Reflection Team Member: Fabian

Diese Woche habe ich einige Html seiten erstellt auf der Vorlage von Eriks Home seite
-> Ich habe eine Account-Page, eine Recommendations und eine Explore seite erstellt. Und diese auch alle resposive gestaltet.
Ich hab mit Erik zusammen den JWT weiter implementiert: Nun läuft ein dummy-login in, dabei wird dem User ein JWT
übergeben und dieser in einem cookie gespeichert wird. Es hat richtig Spaß gemacht mit Erik zusammen zu arbeiten und dabei viel zu lernen
Nach wie vor arbeiten Marvin und Erik auf einem super hohen Niveau, es fällt mir manchmal schwer den beidne zu folgen.
Ich habe Erik manchmal abgebremst um mitzukommen. Er ist dabei aber sehr geduldig und erklärt seine Schritte sehr gut.

### Reflection Team Member: Marvin

In diesem Sprint, habe ich mich weiter mit dem MovieRepository beschäftigt. Dabei sind mir paar Fehler in meiner Movie Tabelle aufgefallen. Ansich funktioniert die Arbeit seit unserem letzten Gespräch besser, was mich positiv stimmt. Mit dem TMDBInterface von Simon konnte ich jetzt die meisten MovieRepository logiken umsetzen, worüber ich sehr froh bin.

### Reflection Team Member: Erik

In diesem Sprint habe wir (+Fabian) HTML Seiten, welche wir im letzten Sprint schon angefangen haben, um einiges ergänzt und responsive gemacht, sodass diese auch auf kleinen Bildschirmen gut lesbar sind. Auch habe ich die diese HTML Seiten in SSR kompatible Templates umgewandelt und wiederverwendbare Komponenten erstellt. Was am längsten gedauert hat, war die verknüpfung mit JWT, so werden jetzt access und refresh tokens generiert, welche automatisch aktualisiert werden. Hier musste ich besonders viel recherchieren, damit alles zusammen passt und Seiten dementsprechend gerendert werden. Ich habe sehr viel mit Fabian zusammengearbeitet, da er sich mit mir auch um die HTML Seiten kümmert, was sehr gut funktionierte. Zwar fehlt noch die Schnittstelle zur Datenbank via UserRepository (Password Hashing), aber die Implementierung ist schon vorhanden via beispiel username etc.. Mit der Arbeit nach dem letzten Gespräch schließe ich mich Marvin an, die Stimmung ist sehr gut und die Kommunikation läuft auch.

### Reflection Team Member: Simon

Diese Woche habe ich den User-Recommendation-Algorithmus und die Autodocs implementiert. Zudem habe ich das TMDBInterface angepasst,
sodass es die Models für die Datenbank direkt benutzt und kein Umweg übers JSON-Format stattfindet. Nach dem mergen des Algorithmus
ist uns aufgefallen, dass unser Projekt zerschossen wurde, somit haben wir den merge reversed und ich muss nächste Woche das fixen.
Die Absprache innerhalb der Gruppe hat wie erwartet nach dem letzten Meating am Donnerstag sehr stark verbessert. Ich bin sehr
zufrieden mit unserem Stand der Dinge, dass wir die Zettel im großen und ganzen ohne Wissen vorarbeiten hilft uns sehr, uns auf das
Projekt zu konzentrieren. Ich hab Bock weiter so durchzuziehen, vor allem da wir uns mittlerweile als Team fest eingespielt haben.

# Report for 22.05.2025

### Reflection Team Member: Fabian

In diesem Sprint habe ich meinen Docker und die Verbindung zur DB bei mir auf dem PC etabliert.
Das hat quälend lange gedauert. Hab noch einen Bug für jwt gefixt, das hat auch viel Zeit in anspruch genommen.
Ich hab die group html gebaut: Eine Seite auf der die Gruppen der User angezeigt werden.
Ich habe angefangen den voter-Algorithmus zu implementieren. Das hat Spaß gemacht, leider bin ich nicht fertig geworden.

### Reflection Team Member: Erik

In diesem Spring habe ich mehrere kleinere Sachen gefixt/ verbessert, hab die Datenbank erweitert sowie migriert und migrationsscripts erstellt. Habe die verbindung vom backend mit dem frontend verbessert, so kann man nun sein passwort und profilbild ändern. Auch habe ich die wichtigsten 4xx und 5xx Fehlerseiten erstellt. Test laufen jetzt im precommit check. Configs sind fertig. Absprachen mit dem Team haben auch geklappt, Meetings liefen auch gut. Ich fand die Woche sehr produktiv und habe auch jeden fall viel geschafft und zusammengebracht, so dass vieles jetzt miteinander funktioniert, was sehr befriedigend ist.

### Reflection Team Member: Marvin

In diesem Sprint habe ich mich um die MovieRepository gekümmert, weil dort mit der API ein Fehler aufgetreten war, den ich dann an Simon weitergeleitet habe.
Ansonsten habe ich mich um eher kleine Punkte gekümmert und habe angefangen die Popular Movie Tabelle zu erstellen und den Repository-Teil dazu zuerstellen.

### Reflection Team Member: Simon

In diesem Sprint habe ich die Autodocs, das MovieRecommendationService und das TMDBInterface gefixt bzw. geupdated. Das mit der TMDB API
hat gut Zeit in Anspruch genommen, da diese geupdated wurde, ohne die Dokumentation zu aktualisieren, deswegen war da einiges an try and error nötig.
Den Hinweis dafür hab ich von Marvin bekommen, die Absprachen generell in der Gruppe funktionieren immer besser und es macht viel Spaß mit der Gruppe
am Projekt zu arbeiten.

# Report for 04.06.2025

### Reflection Team Member: Fabian

In diesem Sprint habe ich das VotingRepository implementiert. Marvin hat mir sehr dabei geholfen. Auch
wenn noch lange nicht alle Funktionen im Repository sind und wahrscheinlich auch noch ein paar RequestModels fehlen,
bin ich froh, dass ich das Konnzept dahinter verstanden habe. Das war erstmal ein großer Brocken, die Vorarbeit,
die Marvin geleistet hat zu verstehen und mich da einzuarbeiten. Jetzt grade bin ich noch dabei einige Unit Tests
für das Repository zu schreiben. Alles zusammen hat deutlich länger gedauert als angenommen.

### Reflection Team Member: Marvin

In disem Sprint habe ich die GroupRepository inklusive der Zwischentabellen wie die Tabelle um zu speichern welcher Nutzer in welcher Gruppe ist.
Außerdem habe ich die Unit Tests dazu programmiert. Danach habe ich den user integration test programmiert und einen denkfehler im Group
und Movie Hash gefixt. Dann habe ich angefangen mit dem integration Test für den Movie und dabei habe ich einen Fehler gefunden den ich gerade noch
behebe.

### Reflection Team Member: Simon

in diesem Sprint habe ich implementiert, dass ein User Filme liken kann. Nachdem ich dachte, dass ich damit fertig war, musste ich mich nochmal ransetzen
und den Code ein bisschen ausbessern. Ansonsten hatte ich die Integrationstests geschrieben für das TMDBInterface und das MovieRatingRepository. Hatte leider
letztes Wochenende sehr viel um die Ohren, weswegen ich nicht mehr geschafft habe. Beim Integrationstest für das Interface fiel mir auf,
dass mein API-Key, den ich benutzt habe nur für Lesen ist, musste mir also den richtigen nochmal holen. Für den "Fehler" hab ich eine halbe Stunde gebraucht,
da ich vorerst nicht verstanden hab, warum in der Pipeline kommt, dass der API_KEY invalid ist.

### Reflection Team Member: Erik

In diesem Sprint habe ich angefangen, eines unserer Ziele zu implementieren, PWA funktioniert jetzt. Es hat zwar etwas länger gedauert, da ich kaum Ahnung davon hatte, aber mit ein paar Tutorials und etwas Code funktioniert die App jetzt auch offline (halbwegs). Ich habe außerdem einen Formatter für HTML, JS, CSS, MD, YAML usw. erstellt und die Grundstrukturen der Integrationstests aufgebaut. Das war ebenfalls sehr viel Arbeit, da ich zuvor noch nie Integrationstests geschrieben oder erstellt hatte. Zusätzlich habe ich das User-Repository mit Popularmovies und dem Repository verbunden, sodass nun die aktuellen Lieblingsfilme auf der Homepage angezeigt werden. Zusammengefasst habe ich viel geschafft, aber auch viel gelernt, da ich zahlreiche neue Dinge implementieren konnte.

# Report for 19.06.2025

### Reflection Team Member: Fabian

In diesem Sprint habe ich das Voting aus dem letzen Sprint gefixt und mit großer Hilfe von Marvin erweitert. Das hat serh viel zeit in Anspruch genommen.
Ich bin Marvin sehr dankbar, dass er mich hierbei auch so tatkräftig unterstützt hat. Ich glaube diesen Sprint haben wir alle
viel mehr gemacht, als wir sollten. Unsere 20 std also lange überschritten. Es war stressig aber auch belohnend. Wir haben zusammen
den Usability test geschrieben, ich hab unsere Intentionen noch etwas herauskristallisiert und zum Ende hin, als sich noch einige Funktionen
geändert haben den Test ensprechend angepasst. Wir haben einen Test vor dem Test durchgeführt, um zu gucken, ob alles klappt. Dann haben wir
noch ein paar Fehler gefunden, die Erik schnell ausgebessert hat. Am Montag Abend haben wir unseren Test mit 5 anderen durchgeführt.
Das hat sehr viel Spaß gemacht. Wir haben viel Feedback bekommen. Viel positives Feedback und auch viele konstruktive Kritik.
Ich habe mich gefreut, dass unser Test bestanden wurde und unsere App so Nutzerfreundlich ist und unsere Features alle funktioniert haben.
Ich habe außerdem mit den anderen Zusammen die Ergebnisse ausgewertet und einen Teil der Auswertung geschrieben.  Jetzt geht es darum,
vor der Präsentation noch einige Fehler auszubessern und einige Funktionen angenehmer für den User zu gestalten. Ein abschluss ist also in Sicht.
Yay!  

### Reflection Team Member: Marvin

In diesem Sprint habe ich mich darum gekümmert, die Tabellenstruktur der MariaDB für die Streaming Provider und die Movie Genre anzupassen. Dann habe ich Fabian noch unterstützt beim
Voting Repository. Ansonsten haben wir als Team den Usability Test geplant, durchgeführt und ausgewertet.

### Reflection Team Member: Simon

In diesem Sprint habe ich die Explore Seite mit dem Recommendation Service verbunden. Daraufhin ist mir aufgefallen, dass die Likes nicht richtig angezeigt wurden
und hatte dieses gefixt, bevor ich mich an die Integrationstests setzen musste, da durch meinen Merge die alten übernommen wurden und nicht die geupdateten, warum es
kein MC gab, ist mir bis heute schleierhaft. Bevor wir zusammen den Usability Test geschrieben haben, war es meine Aufgabe mir nochmal die Vorlesung durchzugucken, welche
Usability Tests es gibt und diese den anderen kurz vorzustellen und im gleichen Zuge ein erstes Brainstorming machen, welcher Test sinnvoll ist. Ich bin echt stolz, dass wir
es noch rechtzeitig geschaftt haben, alle Funktionen für den Usability Test fertig zu implementieren, denn wir hatten am Montag relativ kurz vorm Usability Test ein paar Sachen
noch zu fixen, das hat Erik mit Bravour gemeistert, wir anderen konnten nicht groß helfen (Mussten es aber auch nicht). Ansonsten hab ich den Recommendation Service gereworked,
da mir die alte Implementierung nicht mehr gefällt und ich dafür dann Zeit hatte.

### Reflection Team Member: Erik

In diesem Sprint habe ich viel am Frontend gearbeitet. Ich die Gruppen implementiert, die Seite etwas neu gestaltet und noch das Voting im Frontend implementiert. Des weiterem habe ich am Similar Movies Algorithmus gearbeitet. Ich habe viel Zeit investiert, musste mit vielen Fehlern arbeiten und das Voting Frontend mit wenig Zeit implementiert. Usability Test lief sehr gut und ich hab mich gefreut, dass alle das UI gut fanden und die Funktionen alle funktionierten (gabe einge Problem beim Voting, was durch den Zeitdruck kam). Also viele kleine Fehler, UI Bugs, bessere Layouts aund etwas mehr standatisierte HTML/ CSS komponenten.
