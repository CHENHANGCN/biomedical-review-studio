# Biomedical Review Studio v7.1 · Anleitung

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · [Español](es.md) · [Français](fr.md) · **Deutsch** · [Português (Brasil)](pt-BR.md)

[Skill herunterladen](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1.zip) · [Installation in Codex](https://learn.chatgpt.com/docs/build-skills) · [Repository](../../README.md) · [Offline-Anleitung](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1-guide.html)

Dieser Skill unterstützt narrative Übersichtsarbeiten in der Biomedizin. Mit einem Thema beginnen Sie bei Abschnitt 2, mit einem Entwurf bei Abschnitt 3 und mit Gutachten bei Abschnitt 5.

## 1. Installation und erster Test

Entpacken Sie die ZIP-Datei der Version 7.1. Legen Sie den gesamten Ordner `biomedical-review-studio` im Skill-Verzeichnis von Codex ab. Bei einer Installation für Ihr Benutzerkonto sollte `~/.agents/skills/biomedical-review-studio/SKILL.md` vorhanden sein. Unter Windows steht ~ für Ihren Benutzerordner. Falls der Skill fehlt, prüfen Sie, ob zwei gleichnamige Ordner ineinander liegen, und starten Sie Codex neu.

Standardmäßig läuft die Unterhaltung auf Chinesisch. Bei der Überarbeitung bleibt die Sprache der Vorlage erhalten. Neue Manuskripte werden ohne weitere Angaben auf Englisch verfasst. Sie können für Manuskript und Anmerkungen verschiedene Sprachen wählen. Kopieren Sie die gewünschte Anweisung in Codex.

Senden Sie die folgenden beiden Anweisungen nacheinander im selben Chat. Die Zahlen sind erfunden. Sie benötigen weder Dateien noch Internetzugang.

### Ergebnisse vergleichen

```text
$biomedical-review-studio
Formulieren Sie anhand dieser fiktiven Daten zwei Ergebnissätze auf Deutsch und behalten
Sie die Quellenkürzel bei.
[A] Im Januar übermittelten 12 Personen insgesamt 60 zu Hause erhobene
Blutdruckmessungen.
[B] Im Februar übermittelten 18 Personen insgesamt 90 Messungen.
Vergleichen Sie die Gesamtzahl und die mittlere Zahl der Messungen pro meldender Person.
```

> Die Gesamtzahl stieg von 60 auf 90. In beiden Monaten waren es im Schnitt 5 Messungen pro Person.

### Eine Zahl korrigieren

```text
$biomedical-review-studio
Korrektur der fiktiven Quelle [B]. Im Februar stammten die 90 Messungen von 15 Personen.
Überarbeiten Sie die beiden Sätze auf Deutsch. Behalten Sie weiterhin gültige Aussagen
bei und ergänzen Sie keine Blutdruckwerte.
```

> Für Februar ergeben sich jetzt 6 Messungen pro Person bei weiterhin 90 Messungen insgesamt. Die Personen können sich zwischen den Monaten unterscheiden. Blutdruckwerte fehlen.

## 2. Vom Thema zum Text

Ersetzen Sie das Beispiel durch Ihr Thema. Vergleichen Sie die Ansätze und übernehmen Sie die gewählte Frage in den nächsten Schritt. Die Online-Recherche hängt von den verfügbaren Werkzeugen und Zugriffsrechten ab.

### Fragestellung wählen

```text
$biomedical-review-studio
Planen Sie eine deutschsprachige narrative Übersichtsarbeit zur häuslichen
Blutdruckmessung für die Hausarztpraxis.
Vergleichen Sie zwei Fragen. Wer dokumentiert die Messungen dauerhaft? Verbessert eine
Rückmeldung die Blutdruckkontrolle?
Nennen Sie für jede Frage geeignete Vergleichsgruppen, englische Suchanfragen und einen
Befund, der die Einschätzung ändern würde. Schreiben Sie noch keinen Fließtext.
```

### Recherchieren und planen

```text
$biomedical-review-studio
Recherchieren Sie online zur Rückmeldung bei häuslichen Blutdruckmessungen. Vergleichen
Sie aktuelle Übersichten mit Originalarbeiten. Bevorzugen Sie Studien mit gleichem
Messprotokoll und unterschiedlicher Rückmeldung.
Nennen Sie auf Deutsch Quellen, tatsächlich gelesene Abschnitte, widersprechende Befunde
und die überarbeitete Gliederung. Ohne Internetzugang genügt der Suchplan.
```

### Abschnitt schreiben

```text
$biomedical-review-studio
Schreiben Sie ausschließlich anhand der beigefügten Artikel einen deutschen Abschnitt
für die Hausarztpraxis über verschiedene Formen der Rückmeldung.
Trennen Sie die Häufigkeit der Dokumentation von der Blutdruckkontrolle. Erklären Sie
die Zusammenhänge zwischen den Studienbefunden. Belegen Sie Aussagen direkt im Text und
führen Sie Lücken danach gesondert auf.
```

## 3. Überarbeiten, übersetzen und aktualisieren

Fügen Sie den Text und die zitierten Quellen bei. Eine sprachliche Überarbeitung wahrt Sinn, Gliederung und wichtige Einschränkungen. Bei Bedarf können Sie den Auftrag auf Rechtschreibung und Zeichensetzung begrenzen.

### Stil verbessern, ohne zu erweitern

```text
$biomedical-review-studio
Glätten Sie Abschnitt 6.2 in der Originalsprache. Verbinden Sie zusammengehörige Befunde
und fassen Sie wiederholte Vorbehalte zusammen.
Erhalten Sie Zahlen, Quellenangaben und Einschränkungen, die für die Auslegung wichtig
sind. Geben Sie nur die überarbeitete Fassung aus.
```

### Übersetzen

```text
$biomedical-review-studio
Übersetzen Sie den beigefügten Abschnitt ins wissenschaftliche Englisch. Erhalten Sie
Absätze, Einheiten, Verneinungen, Quellenangaben und den Grad der Unsicherheit.
Erläutern Sie mehrdeutige Begriffe anschließend in einer separaten deutschen Anmerkung.
```

### Neue Befunde einarbeiten

```text
$biomedical-review-studio
Lesen Sie den neuen Artikel zusammen mit dem Entwurf. Behalten Sie Umfang und
aussagekräftige Vergleiche bei. Nehmen Sie Erklärungen zurück, deren Grundlage entfallen
ist.
Prüfen Sie Titel, Abstract, Bildlegenden und Fazit. Lassen Sie die Manuskriptsprache
unverändert und erläutern Sie separat auf Deutsch, welcher Befund die Einschätzung
geändert hat.
```

## 4. Quellen und Abbildungen prüfen

Fügen Sie Manuskript, Literaturverzeichnis und verfügbare Originalarbeiten bei. Für die Bildprüfung werden auch die Originalabbildungen und Legenden benötigt. Prüfen Sie nach dem bibliografischen Abgleich die inhaltliche Aussagekraft der Quelle.

### Belege prüfen

```text
$biomedical-review-studio
Prüfen Sie in Abschnitt 3 Satz für Satz die Identität der Quelle, mögliche Korrekturen
oder Rücknahmen und die inhaltliche Stützung der Aussage.
Listen Sie auf Deutsch den Satz, die Fundstelle, Ihre Bewertung und einen
Änderungsvorschlag auf. Unterscheiden Sie zwischen gelesenem Abstract, fehlendem
Volltext und fehlgeschlagener Abfrage. Markieren Sie Nummerierungslücken und
Platzhalter.
```

### Abbildung prüfen

```text
$biomedical-review-studio
Vergleichen Sie jeden Pfeil in Abbildung 2 mit der Legende und dem Text. Wo stellt die
Grafik einen Zusammenhang als Ursache und Wirkung dar?
Nennen Sie auf Deutsch die Quelle und jeweils eine konkrete Korrektur. Wenn nur die
Legende lesbar ist, geben Sie den Prüfumfang an.
```

## 5. Simulierte Begutachtung und Antwort an die Zeitschrift

Teilen Sie nur freigegebene Unterlagen und entfernen Sie Angaben, die Patienten identifizieren könnten. Eine Simulation ersetzt kein Peer-Review der Zeitschrift. Für die tatsächliche Überarbeitung benötigen Sie die Redaktionsentscheidung, die ursprünglichen Kommentare und eine Manuskriptfassung mit stabilen Fundstellen.

### Begutachtung simulieren

```text
$biomedical-review-studio
Lassen Sie vier virtuelle Gutachter dieselbe Fassung mit Abbildungen, Tabellen und
Literaturverzeichnis unabhängig voneinander prüfen.
Verteilen Sie die Schwerpunkte auf Neuheit, Evidenz und Methoden, Mechanismen und
Übertragbarkeit sowie Argumentation und Sprache. Geben Sie auf Deutsch Einzelberichte,
Dissens und Prioritäten aus. Ändern Sie den Text noch nicht.
Sind getrennte Kontexte nicht möglich, kennzeichnen Sie die Ausgabe als Vorprüfung eines
Modells aus vier Perspektiven.
```

### Antwortschreiben verfassen

```text
$biomedical-review-studio
Überarbeiten Sie das englische Manuskript anhand der Entscheidung und der Gutachten.
Prüfen Sie jede Änderung und verfassen Sie ein separates englisches Antwortschreiben zu
jedem Punkt.
Übernehmen Sie die Nummerierung. Zitieren Sie die Änderungen wörtlich mit Fundstelle.
Bei wechselnden Zeilennummern nutzen Sie Abschnittstitel und Absatzanfang.
Nennen Sie dem Autorenteam offene Punkte und Gründe für Widerspruch separat auf Deutsch.
Geben Sie nur tatsächlich erfolgte Änderungen an.
```

---

Kontrollieren Sie vor der Einreichung zentrale Zahlen, Quellen und Zeitschriftenvorgaben. Texte mit offenen Belegen bleiben Entwürfe. Systematische Übersichten und Metaanalysen erfordern eigene Methoden für Suche, Auswahl und Synthese.

---

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · [Español](es.md) · [Français](fr.md) · **Deutsch** · [Português (Brasil)](pt-BR.md)
