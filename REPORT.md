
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

In diesem Sprint habe ich mich weiter um die Figma Prototypen gekümmert, welche bereits einigermaßen fertig sind, darunter fallen die Homepage, Group Page, Login/ Signup Page, Recommendation Page und die Explore Page. Des weiteren habe ich angefanen die Figma Prototypen responsive zu machen.
Auch habe ich mich mit der globalen logging implementierung beschäftigt, die implementierung in die verschiedenen Module, speichern der logs in einer Datei, sowie das rotieren der logs. Das funktioniert bereits sehr gut und durch die Verwendung von loguru, ist die Ausgabe übersichtlicher also mit der normalen logging library, so können auch backtrace (entire stack trace) ausgegeben werden, wodurch das Debugging vereinfacht wird. Ich musste mich bei loguru etwas länger einlesen und einarbeiten, da es hier sehr viele Möglichkeiten gibt, die logs zu konfigurieren. Auch habe ich die pipeline für formatting und linting erstellt, sowie eine pre commit config erstellt. Dennoch war der Sprint sehr produktiv.

# Report for 01.05.2025

### Reflection Team Member: Marvin

In diesem Sprint habe ich mich weiter um die Implementierung der Datenbank gekümmert, dabei habe ich den Movie und die User Repository
weiter erstellen. Dafür habe ich mich intensiv mit SQLAlchemy und dem erstellen von zwischen Tabellen auseinandergesetzen. Bin mit der
Arbeitseinstellung bisschen unzufrieden aber guter Dinge, dass es besser wird.
