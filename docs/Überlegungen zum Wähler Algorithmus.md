# Wähler Dilemma Algorithmus


Überlegung:
 - Wie viele Filme soll es maximal geben?  
-> Anzahl m:  5 oder 6 (abhängig von der Anzahl der Teilnehmer)

 - Wer darf einen Film vorschlagen?  
-> jeder ( bei Gruppen größer m werden m zufällige Filme gewählt)
 - Wie viele Filme/Serien dürfen gewählt werden?  
-> maximal einer.
 - Wie werden bei Gruppengröße < m die verbleibende Filme "aufgefüllt"?  
-> Zufällig über den gleichen Präferenz-Algo (welcher auch bei Einzelpersonen schon eingesetzt wird)

 - Welches Wahlverfahren soll eingesetzt werden?  
->Borda-Wahl: Jede Stimme erhält Punkt von 1 bis m wobei n die Anzahl der Filme ist 
die Stimme mit den meisten Punkten gewinnt)

 - Wer darf abstimmen?  
-> jeder muss seine Punkte vergeben.


Vorher: Filmauswahl für jede Person einzeln  
filtern basierend auf den Filmen die er/sie schon gesehen hat  
-> Anderer Algorithmus nötig