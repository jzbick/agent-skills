# Stufe-1-Vorlagen: Konzept und Projektgedächtnis

Die beiden Dokumente, die direkt nach dem Interview entstehen. Alles Weitere
(Phasenplan, Stories, Wellenplan) steht in `dokumente.md` und `parallelisierung.md`
und ist ausdrücklich **Stufe 2** — erst schreiben, wenn das Konzept steht und der
Mensch es freigegeben hat.

Platzhalter in spitzen Klammern ersetzen. Kommentare in `>`-Zitaten erklären, worauf
es ankommt — sie gehören **nicht** ins fertige Dokument.

## Inhalt

- [1. docs/KONZEPT.md](#1-docskonzeptmd)
- [2. CLAUDE.md](#2-claudemd)

---

## 1. docs/KONZEPT.md

Das Ergebnis des Interviews in Schriftform. Es beantwortet drei Fragen: **Was wird
gebaut, wie ist es geschnitten, und woran scheitert es wahrscheinlich?** Zielgröße:
eine bis zwei Bildschirmseiten. Länger heißt fast immer, dass Umsetzungsdetails
hineingerutscht sind, die noch niemand entscheiden kann.

Dieses Dokument ist die Abnahmegrundlage. Der Mensch liest es, korrigiert es, und
erst danach entsteht irgendetwas anderes.

````markdown
# <Projektname> – Konzept

## Worum es geht

<Ein Satz: was gebaut wird und für wen. Dann zwei bis drei Sätze zum Problem,
das es löst, und zur einen Entscheidung, die alles andere prägt — Zielplattform,
Betriebsmodell, Nutzergruppe.>

## Erfolgsdefinition

<Woran erkennst du in drei Monaten, dass es funktioniert hat? Beobachtbar
formulieren, nicht als Gefühl. Diese Sätze werden später zu den Exit-Kriterien
der letzten Phase.>

## Umfang

**Drin:**
- <Fähigkeit 1>
- <Fähigkeit 2>

**Bewusst draußen (vorerst):**
- <Weggelassenes 1> — <Grund in einem Halbsatz>
- <Weggelassenes 2> — <Grund>

> Die Draußen-Liste ist der wertvollere Teil. Ohne sie wächst der Umfang
> unbemerkt, und niemand kann später sagen, ob etwas vergessen oder verworfen wurde.

## Stack & Zielplattform

<Sprache · Framework · Testrunner · Buildtool · Deployment-Ziel.>
<Ein Satz zur Begründung, wo die Wahl nicht offensichtlich ist.>

## Architektur-Leitidee

<Zwei bis vier Sätze: wie das System grob aufgebaut ist und welche Eigenschaft
der Schnitt sicherstellen soll. Fast immer: der Kern ist ohne Oberfläche testbar.>

| Modul | Besitzt | Fasst nie an |
|---|---|---|
| <Kern> | <Domänenlogik, Datenmodelle> | <I/O, UI, Netzwerk> |
| <Oberfläche> | <Views, Assets> | <Domänenlogik, Formeln, Konfigwerte> |
| <Plattform> | <externe Dienste hinter Interfaces, Skripte, CI> | <Domänenlogik> |
| <Doku> | `docs/`, Texte | <Code> |

> Prüfung: Gehört jede Datei genau einem Modul? Wenn eine Datei zwei Modulen
> gehört, ist der Schnitt falsch — nicht die Tabelle.

## Wo Fehler teuer werden

| Risiko | Was passiert im schlimmsten Fall | Konsequenz fürs Vorgehen |
|---|---|---|
| <Datenverlust bei Migration> | <Nutzer verliert Stände> | <Migrationstest als Gate, teures Modell für die Story> |
| <…> | <…> | <…> |

> Diese Tabelle steuert später die Modellwahl und die Gates. Sie ist der
> wichtigste Abschnitt des Konzepts.

## Qualitäts-Gates

<Was grün sein muss, damit etwas als fertig gilt: Tests, Lint, Typecheck,
E2E, Simulation, manuelle Abnahme. Jeweils mit dem konkreten Befehl.>

## Zentrale veränderliche Werte

<Nur wenn es sie gibt: welche Werte sich oft ändern und deshalb in eine
Datendatei gehören statt in den Code — mit dem geplanten Dateipfad.>

## Zeitbudget

<Stunden pro Woche, Wunschhorizont. Bestimmt später Phasenlänge und
wie viele Lanes realistisch sind.>

## Annahmen und offene Fragen

- **Annahme:** <…> — <wie sie geprüft wird>
- **Offen:** <…> — <wann die Entscheidung spätestens fallen muss>
````

---

## 2. CLAUDE.md

Das Projektgedächtnis. Es wird bei **jeder** Session gelesen, also gehört hier nur
hinein, was dauerhaft gilt — kein Projektstatus, keine Aufgabenliste. Zielgröße:
60–100 Zeilen. Wird es länger, wandert Detail in `docs/` und bleibt hier als Verweis.

In Stufe 1 verweist es auf `docs/KONZEPT.md`; die Verweise auf Phasenplan und
Stories kommen erst dazu, wenn diese Dokumente existieren.

````markdown
# CLAUDE.md – <Projektname>

<Zwei bis drei Sätze: was das Projekt ist, für wen, und was das Endziel ist.
Enthält die eine Entscheidung, die alles andere prägt — Zielplattform,
Betriebsmodell, Nutzergruppe.>

**Referenzdokumente:** `docs/KONZEPT.md` (Umfang, Schnitt, Risiken),
<`docs/IMPLEMENTATION_PLAN.md` (Phasen & Exit-Kriterien)>,
<`docs/USER_STORIES.md` (Stories <PREFIX>-xxx mit Akzeptanzkriterien)>,
<`<zentrale Datendatei>` (alle veränderlichen Werte)>.

## Stack & Befehle

<Sprache · Framework · Testrunner · Buildtool · nennenswerte Bibliotheken>

```
npm run dev        # <Hauptarbeitsmodus>
npm test           # <Testrunner>, headless – muss vor jedem Commit grün sein
npm run lint       # <Linter + Formatter-Check>
npm run build      # Produktions-Build
```

> Genau die Befehle, die auch in `.claude/settings.json` freigegeben und in den
> Worker-Anweisungen genannt sind. Abweichungen hier sind ein sicherer Weg zu
> Workern, die an der Definition of Done scheitern.

## Architektur (strikt einhalten)

```
src/<kern>/      <Was hier liegt.> VERBOTEN: <was hier nie importiert wird>.
src/<daten>/     Typisierte Loader für <zentrale Datendatei>.
src/<oberflaeche>/  Liest Kern-Zustand, sendet Kommandos.
                 VERBOTEN: Domänenlogik, Formeln, Konfigurationswerte.
src/<plattform>/ Interfaces (<Dienst1>, <Dienst2>) + Mock- und Echt-Implementierungen.
scripts/         <Hilfsskripte, headless>
```

**Regeln:**
1. **<Regel zu zentralen Werten>** – niemals Zahlen im Code hartkodieren.
2. **<Regel zu Datentypen/Fehlerbehandlung>** – <Begründung in einem Halbsatz>.
3. **<Regel zur Zustandsänderung>** – z. B. UI ändert Zustand nur über `execute(command)`.
4. **<Regel zu Texten/i18n>**, falls das Projekt Nutzertexte hat.
5. **<Regel zu Testbarkeit>** – z. B. Zeit ist injiziert, nie direkt `Date.now()` im Kern.

> Fünf bis sieben Regeln sind das Maximum. Jede Regel muss überprüfbar sein und
> einen konkreten Fehler verhindern, den das Interview zutage gefördert hat.
> Regeln ohne Fehlerbild werden ignoriert und verwässern die anderen.

## Definition of Done

- Alle im Auftrag genannten Kriterien erfüllt <, ab Stufe 2: Akzeptanzkriterien der Story>
- Tests für neue Logik; `npm test` und `npm run lint` grün
- <projektspezifisches Gate, z. B. Simulation, Migrationstest, Lighthouse-Score>
- Keine Architektur-Regel verletzt (besonders Regel <n>–<m>)
- Commit-Message mit Bezug: `feat(<PREFIX>-014): <beschreibung>`

## Ton & Stil

<Nur wenn das Projekt nutzersichtbare Texte hat. Konkret werden: wovon der Humor
handelt und wovon nicht, welche Begriffe tabu sind, eine Stil-Referenzformulierung.>

## Art Direction

<Nur bei visuellen Projekten: Farbwerte mit Hex, Formsprache, Signature-Feedback.>

## Nicht tun

- <Abhängigkeiten/Frameworks, die bewusst draußen bleiben — mit Grund>
- <Muster, das in diesem Projekt verboten ist>
- <Datei, die nur in bestimmten Aufgaben angefasst werden darf>
````
