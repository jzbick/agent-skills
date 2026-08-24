# Dokumentvorlagen

Vorlagen für die Artefakte 1–3, 5–8 aus dem Blueprint. Lanes, Wellenplan und Modellwahl (Artefakt 4 und 6) stehen in `parallelisierung.md`.

Platzhalter in spitzen Klammern ersetzen. Kommentare in `>`-Zitaten erklären, worauf es bei dem Abschnitt ankommt — sie gehören **nicht** ins fertige Dokument.

## Inhalt

- [1. CLAUDE.md](#1-claudemd)
- [2. docs/IMPLEMENTATION_PLAN.md](#2-docsimplementation_planmd)
- [3. docs/USER_STORIES.md](#3-docsuser_storiesmd)
- [5. docs/PROJECT_SETUP.md](#5-docsproject_setupmd)
- [7. README.md](#7-readmemd)
- [8. docs/ONBOARDING_CHECKLIST.md](#8-docsonboarding_checklistmd)
- [Beispiel: derselbe Schnitt in drei Domänen](#beispiel-derselbe-schnitt-in-drei-domänen)

---

## 1. CLAUDE.md

Das wichtigste Dokument. Es wird bei **jeder** Session gelesen, also gehört hier nur hinein, was dauerhaft gilt — kein Projektstatus, keine Aufgabenliste. Zielgröße: 60–100 Zeilen. Wird es länger, wandert Detail in `docs/` und bleibt hier als Verweis.

````markdown
# CLAUDE.md – <Projektname>

<Zwei bis drei Sätze: was das Projekt ist, für wen, und was das Endziel ist.
Enthält die eine Entscheidung, die alles andere prägt — Zielplattform,
Betriebsmodell, Nutzergruppe.>

**Referenzdokumente:** `docs/IMPLEMENTATION_PLAN.md` (Phasen & Exit-Kriterien),
`docs/USER_STORIES.md` (Stories <PREFIX>-xxx mit Akzeptanzkriterien),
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
> einen konkreten Fehler verhindern, den du im Interview identifiziert hast.
> Regeln ohne Fehlerbild werden ignoriert und verwässern die anderen.

## Definition of Done (jede Story)

- Akzeptanzkriterien der Story erfüllt (docs/USER_STORIES.md)
- Tests für neue Logik; `npm test` und `npm run lint` grün
- <projektspezifisches Gate, z. B. Simulation, Migrationstest, Lighthouse-Score>
- Keine Architektur-Regel verletzt (besonders Regel <n>–<m>)
- Commit-Message mit Story-ID: `feat(<PREFIX>-014): <beschreibung>`

## Ton & Stil

<Nur wenn das Projekt nutzersichtbare Texte hat. Konkret werden: wovon der Humor
handelt und wovon nicht, welche Begriffe tabu sind, eine Stil-Referenzformulierung.>

## Art Direction

<Nur bei visuellen Projekten: Farbwerte mit Hex, Formsprache, Signature-Feedback.>

## Nicht tun

- <Abhängigkeiten/Frameworks, die bewusst draußen bleiben — mit Grund>
- <Muster, das in diesem Projekt verboten ist>
- <Datei, die nur in bestimmten Stories angefasst werden darf>
````

---

## 2. docs/IMPLEMENTATION_PLAN.md

Übersetzt das Vorhaben in Phasen. Der Wert steckt in den **Exit-Kriterien**: Sie machen „fertig" überprüfbar und verhindern, dass eine Phase halb erledigt verlassen wird.

````markdown
# <Projektname> – Implementierungsplan (Design → Release)

**Stack:** <…> · **Team:** <…> · **Zeitplan:** <N Wochen, X h/Woche>

> **<Grundsatzentscheidung>:** <Die eine Weichenstellung, die den Umfang
> begrenzt, mit Begründung und der Bedingung, unter der sie revidiert wird.>

## Architektur-Leitidee (gilt für alle Phasen)

<Warum der Modulschnitt so ist. Ein Absatz plus Baumdarstellung. Wichtig ist der
Satz, warum diese Trennung die Arbeit mit Agenten produktiv macht — meist:
die Domänenlogik ist ohne Oberfläche testbar.>

**Konsequenz:** <Was bis Phase N möglich ist, ohne dass die schwere Infrastruktur steht.>

## Phase 0 – <Titel> (<Zeitraum>)

**Ziel:** <Ein Satz.>

Deliverables: <Aufzählung im Fließtext.>

Stories: **<PREFIX>-001, <PREFIX>-002**

**Exit-Kriterien**
- [ ] <messbar oder sichtbar überprüfbar>
- [ ] <…>

<Weitere Phasen nach demselben Muster.>

## Phase <N> – <Titel>

…

**Kennzahlen-Gate für <Meilenstein>**
- [ ] <Metrik ≥ Schwelle>
- [ ] <…>

Wird das Gate verfehlt: <Iterationsschleife mit Dauer>, dann erneut messen.
**Nicht** <die nächste teure Aktivität> beginnen, bevor das Gate steht.

## Wöchentlicher Arbeitsrhythmus (empfohlen)

1. **Session-Start:** `docs/USER_STORIES.md` öffnen, nächste Story wählen.
2. **Implementieren lassen:** `/implement-story <PREFIX>-0xx`.
3. **Review:** Diff lesen, Gates prüfen, <selbst ausprobieren>.
4. **Abschluss:** Checkbox setzen, Commit mit Story-ID, Push.
5. **Session-Ende:** Erkenntnisse in `USER_STORIES.md` unter „Backlog-Notizen".
````

**Zu Exit-Kriterien:** Gut ist, was jemand ohne Projektkenntnis nachprüfen kann — ein Befehl, der grün läuft, eine Zahl über einer Schwelle, eine Beobachtung an drei echten Menschen. Schlecht ist alles, was „sauber", „vollständig" oder „gut genug" enthält.

---

## 3. docs/USER_STORIES.md

Die Arbeitsdatei. Hier verbringt der Mensch die meiste Zeit.

````markdown
# <Projektname> – User Stories mit Prompts

Jede Story: **ID · Titel · Story-Satz · Akzeptanzkriterien (AK) · Prompt.**
Workflow: Checkbox `[ ]` → `[x]` wenn fertig; Commits mit Story-ID.
Die Prompts setzen voraus, dass `CLAUDE.md` <und die zentrale Datendatei> im Repo
liegen – der implementierende Agent liest beides selbst. Prompts sind bewusst
ergebnisorientiert: **was** und **woran es gemessen wird**, nicht wie.

> **Tipp:** `/implement-story <PREFIX>-0xx` spart das Kopieren der Prompts.

---

## Epic 1 – <Name> (Phase 0)

### [ ] <PREFIX>-001 · <Titel>
Als <Rolle> möchte ich <Fähigkeit>, damit <Nutzen>.

**AK**
- <beobachtbares Verhalten, einzeln abhakbar>
- <Randfall, der bewusst abgedeckt wird>
- <Gate, das grün sein muss>

**Prompt**
```
Lies CLAUDE.md. <Auftrag in zwei bis vier Sätzen: das Ergebnis, die Randfälle,
die geforderten Tests.> Prüfe am Ende: <konkrete Befehle> müssen fehlerfrei laufen.
```

<Weitere Stories nach demselben Muster, gruppiert nach Epic = Phase.>

---

## Backlog-Notizen

*(Hier nach jeder Session Erkenntnisse, Ideen und neue Story-Kandidaten sammeln –
das ist das Projektgedächtnis zwischen den Sessions.)*

- <Vorab bekannte Post-MVP-Themen aus dem Interview>
````

**Nummernschema:** Zehnerblöcke pro Phase (`001–002` Setup, `010–015` Phase 1, `020–025` Phase 2 …). Das lässt Platz für Einschübe, ohne dass später umnummeriert werden muss — und Umnummerieren zerstört jede Referenz in Commits und Branches.

---

## 5. docs/PROJECT_SETUP.md

Die Bedienungsanleitung für den Menschen.

````markdown
# <Projektname> – Projekt-Setup & Arbeitsweise

Ziel: **Du steuerst per Story, die Agenten implementieren, Tests und Gates sichern die Qualität.**

## 1. Einmalige Einrichtung (ca. 30 Min)

**Voraussetzungen:** <Laufzeitversionen, Werkzeuge, was erst später nötig wird>

```bash
mkdir <projekt> && cd <projekt>
git init
# Dieses Paket ins Repo kopieren: CLAUDE.md, docs/, .claude/ <, data/>
claude
```

**Kickoff-Prompt** (der erste Prompt überhaupt – erledigt <PREFIX>-001):

```
Lies CLAUDE.md, docs/IMPLEMENTATION_PLAN.md und docs/USER_STORIES.md komplett.
Implementiere dann Story <PREFIX>-001 exakt nach ihren Akzeptanzkriterien.
Erstelle danach eine .gitignore für <Stack> und mache einen initialen Commit.
Zeige mir zum Schluss: Ordnerstruktur, verfügbare Skripte und den Testoutput.
```

## 2. Der Arbeitszyklus (jede Session)

1. **Story wählen** – oberste unerledigte Checkbox der aktuellen Phase.
2. **Implementieren lassen** – `/implement-story <PREFIX>-0xx`.
3. **Verifizieren** – Diff ansehen, Gates laufen lassen, <selbst ausprobieren>.
4. **Abschließen** – Checkbox, Commit, Push.
5. **Notieren** – Auffälligkeiten in `USER_STORIES.md → Backlog-Notizen`.

**Faustregeln**

- Eine Story = ein Prompt = ein Commit.
- Passt ein Ergebnis nicht: benenne das verletzte Akzeptanzkriterium, statt flicken zu lassen.
- <projektspezifische Regel, z. B. Zahlenfragen immer über die Simulation klären>
- Bei Architektur-Zweifeln anhängen: „Prüfe deinen Vorschlag gegen die Regeln in CLAUDE.md."
- Größere Refactorings erst planen lassen, dann umsetzen.

## 3. Slash-Commands (`.claude/commands/`)

| Command | Zweck |
|---|---|
| `/implement-story <PREFIX>-0xx` | Liest die Story, implementiert nach AK inkl. Tests, meldet Abweichungen |
| <weitere projektspezifische Commands> |

## 4. Repo-Struktur (Zielbild nach Phase 0)

```
<baum>
```

## 5. Branching & Releases

- `main` ist immer grün (CI erzwingt <Gates>).
- Versionierung: <Schema>. Tags pro Release.

## 6. Zeitbudget-Realität

<Ehrliche Erwartung: wie viele Stories pro Woche in welcher Phase, und wo der
Fortschritt sich verlangsamt, weil physische Wartezeiten oder Fremdsysteme im
Spiel sind. Diese Ehrlichkeit verhindert Frust in der Mitte des Projekts.>
````

---

## 7. README.md

Kurz. Eine Tabelle mit dem Paketinhalt, dann vier Schritte zum Loslegen.

````markdown
# <Projektname> – Projektpaket

Repo-fertiges Starterpaket für <Vorhaben>.

## Inhalt

| Datei | Zweck |
|---|---|
| `CLAUDE.md` | Projektgedächtnis: Architektur, Regeln, Definition of Done |
| `docs/IMPLEMENTATION_PLAN.md` | Phasen mit Exit-Kriterien und Gates |
| `docs/USER_STORIES.md` | <N> Stories mit Akzeptanzkriterien und Prompts |
| `docs/PROJECT_SETUP.md` | Einrichtung, Arbeitszyklus, Faustregeln |
| `docs/PARALLEL_EXECUTION.md` | Lanes, Wellen, Modellwahl je Story |
| `docs/ORCHESTRATION.md` | Eine Instanz steuert alle Worker |
| `.claude/` | Subagenten, Slash-Commands, Orchestrierungs-Workflow, Permissions |

## Loslegen

1. Neues Git-Repo anlegen, dieses Paket hineinkopieren.
2. Claude Code im Projektordner starten.
3. Kickoff-Prompt aus `docs/PROJECT_SETUP.md` Abschnitt 1 einfügen.
4. Danach Story für Story (`/implement-story <PREFIX>-002`) oder wellenweise
   über `.claude/workflows/implement-wave.js`.
````

---

## 8. docs/ONBOARDING_CHECKLIST.md

**Nur anlegen, wenn es echte externe Abhängigkeiten gibt.** Der Zweck ist Vorlaufzeit: Dinge, die Wochen dauern und die niemand automatisieren kann, müssen früh angestoßen werden.

Gliederung nach **Zeitpunkt**, nicht nach Thema — „sofort", „früh wegen Wartezeit", „vor Phase N", „später/optional". Jeder Punkt nennt Kosten, Wartezeit und was er blockiert. Am Ende eine Budget-Tabelle mit einer Pflichtsumme.

````markdown
# Accounts- & Orga-Checkliste (vor Phase <N> erledigen)

Diese Punkte kann kein Agent übernehmen – sie brauchen deine Identität,
Zahlungsdaten oder Behördengänge. Kosten und Fristen Stand <Monat Jahr>; die
Reihenfolge ist so gewählt, dass nichts blockiert.

## Sofort (vor/während Phase 0–1) – kostenlos
- [ ] <Punkt> – <warum jetzt>

## Früh beantragen wegen Wartezeit (ab Phase <N>)
- [ ] <Punkt> (<Kosten>). <Wartezeit und was sie blockiert.>

## Vor Phase <N>
- [ ] <Punkt>

## Budget-Übersicht

| Posten | Kosten |
|---|---|
| <…> | <…> |
| **Pflicht-Summe Jahr 1** | **<…>** |
````

Rechtliche und steuerliche Punkte immer mit dem Hinweis versehen, dass sie keine Beratung ersetzen und einmal fachlich geprüft gehören.

---

## Beispiel: derselbe Schnitt in drei Domänen

Der Lane-Schnitt ist domänenunabhängig, die Benennung nicht. Drei Instanzen desselben Musters:

| | Spiel | SaaS-Webanwendung | Datenpipeline |
|---|---|---|---|
| **Kern** | `src/core` Spiellogik, deterministisch | `src/domain` Geschäftsregeln, ohne Framework | `src/transform` reine Transformationen |
| **Oberfläche** | `src/render` Szene + HUD | `src/web` Routen, Komponenten | `src/report` Ausgabeformate |
| **Plattform** | `src/platform` Ads, IAP, Storage | `src/infra` DB, Auth, Mail, Queue | `src/io` Konnektoren, Objektspeicher |
| **Zentrale Werte** | `data/balancing.json` | `config/limits.json` Kontingente, Preise | `config/pipeline.json` Schwellen, Zeitfenster |
| **Kern-Gate** | Simulation über N Tage | Domänentests + Contract-Tests | Golden-Dataset-Vergleich |
| **Teuerste Stories** | Speicherstand-Migration, Prestige-Reset, Zahlungen | Mandantentrennung, Abrechnung, Rechteprüfung | Idempotenz, Backfill, Schema-Evolution |

Was in allen drei Fällen gleich bleibt: Der Kern ist ohne Oberfläche testbar, veränderliche Werte liegen in einer Datei, und die teuersten Stories sind die, bei denen ein Fehler Daten, Geld oder Rechtssicherheit kostet.
