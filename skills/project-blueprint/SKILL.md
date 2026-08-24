---
name: project-blueprint
description: >-
  Setzt ein neues Software-Projekt so auf, dass Claude Code es weitgehend
  selbstständig abarbeiten kann. Führt erst ein kurzes Interview zum Vorhaben und
  schreibt dann das komplette Repo-Paket — CLAUDE.md als Projektgedächtnis,
  Phasenplan mit Exit-Kriterien, durchnummerierte User Stories mit
  Akzeptanzkriterien und fertigen Prompts, Parallelitätsplan mit Lanes, Wellen und
  Modellwahl sowie einen .claude/-Ordner mit Subagenten, Slash-Commands und
  Orchestrierungs-Workflow. Nutze diesen Skill, sobald jemand ein neues Projekt
  oder Repo startet, eine Projektstruktur, einen Implementierungsplan, User
  Stories, ein CLAUDE.md, ein Agenten-Setup oder einen Plan zum parallelen
  Abarbeiten braucht — auch bei Formulierungen wie "neues Projekt aufsetzen",
  "wie fange ich an", "Projektgerüst", "scaffold a new project", "bootstrap a
  repo", "plan out this project", und auch dann, wenn das Wort Skill, Blueprint
  oder Vorlage gar nicht fällt.
---

# Projekt-Blueprint

## Wozu das gut ist

Ein Projekt, das ein Mensch mit Claude Code baut, scheitert selten an der Programmierung. Es scheitert daran, dass unklar ist, was als nächstes dran ist, woran „fertig" gemessen wird, und dass jede Session bei null Kontext anfängt. Dieser Skill erzeugt genau die Artefakte, die das verhindern — und zwar so, dass sie zusammenpassen: Der Phasenplan definiert die Reihenfolge, die Stories die Messlatte, `CLAUDE.md` die Leitplanken, der Parallelitätsplan sagt, was gleichzeitig laufen darf, und der `.claude/`-Ordner macht daraus ausführbare Orchestrierung.

Der rote Faden: **Der Mensch entscheidet und nimmt ab, die Agenten implementieren, Tests und Exit-Kriterien sichern die Qualität.**

## Ablauf

1. **Interview** — verstehen, was gebaut wird und wo die Fehler teuer werden.
2. **Architektur schneiden** — Module so trennen, dass parallele Arbeit ohne Dateikonflikte möglich ist.
3. **Artefakte schreiben** — in fester Reihenfolge, jedes baut auf dem vorherigen auf.
4. **`.claude/` scaffolden** — Subagenten, Commands, Workflow, Permissions.

Arbeite in dieser Reihenfolge. Stories vor dem Phasenplan zu schreiben führt verlässlich zu Stories, die nirgends hingehören.

---

## Schritt 1 — Interview

Frage in **einem** Rutsch, nicht einzeln nacheinander — sonst fühlt es sich wie ein Formular an. Nutze `AskUserQuestion`, wenn verfügbar, sonst eine nummerierte Liste. Leite so viel wie möglich aus dem ab, was schon gesagt wurde, und frage nur die Lücken.

**Pflicht — ohne diese Antworten wird das Paket beliebig:**

1. **Ein-Satz-Ziel und Erfolgsdefinition.** Was wird gebaut, für wen, und woran erkennst du in drei Monaten, dass es funktioniert hat? Die Erfolgsdefinition wird später zu den Gates.
2. **Stack und Zielplattform.** Sprache, Framework, Laufzeitumgebung, Deployment-Ziel.
3. **Zeitbudget.** Stunden pro Woche und Wunschhorizont. Bestimmt Phasenlänge und wie viele Lanes realistisch sind.
4. **Wo sind Fehler teuer?** Datenverlust, Geld, Recht/Compliance, Sicherheit, schwer korrigierbare Architekturentscheidungen. Das steuert direkt die Modellwahl pro Story und ist die wertvollste Frage im ganzen Interview.
5. **Qualitäts-Gates.** Was muss grün sein, bevor etwas als fertig gilt? Unit-Tests, Lint, Typecheck, E2E, Simulation, manuelle Abnahme.

**Nach Bedarf — frag nur, wenn der Kontext es nahelegt:**

6. **Zentrale Parameter.** Gibt es Werte, die sich oft ändern und nirgends hartkodiert sein dürfen (Preise, Limits, Schwellwerte, Feature-Flags)? Wenn ja, entsteht daraus eine zentrale Datendatei plus eine harte Regel in `CLAUDE.md`.
7. **Externe Abhängigkeiten mit Vorlaufzeit.** Accounts, Verträge, Zertifikate, Behörden, Freigaben. Wenn ja, entsteht `docs/ONBOARDING_CHECKLIST.md` — sonst nicht, leere Checklisten sind Ballast.
8. **Ton und Stil.** Nur relevant, wenn das Projekt nach außen sichtbare Texte hat.
9. **Story-Präfix.** Drei Buchstaben aus dem Projektnamen (`AMT-001`, `SHOP-001`). Wenn nicht genannt: selbst vorschlagen.
10. **Sprache der Dokumente.** Standard: die Sprache, in der das Gespräch läuft.

Fasse am Ende in fünf Zeilen zusammen, was du verstanden hast, inklusive der Annahmen, die du selbst getroffen hast — markiert als Annahme. Erst danach schreiben. Ein früh korrigiertes Missverständnis spart mehr Zeit als jede spätere Überarbeitung.

---

## Schritt 2 — Architektur so schneiden, dass Lanes entstehen

Das ist die wichtigste Einzelentscheidung und der Grund, warum das ganze Schema funktioniert. Zerlege das System in Module, die **getrennte Dateien und getrennte Verantwortung** haben, und schreibe für jedes Modul auf, was es besitzt und was es nicht anfassen darf.

Ein bewährter Schnitt für die meisten Projekte:

| Lane | Besitzt typischerweise | Charakter |
|---|---|---|
| **A — Kern** | Domänenlogik, Datenmodelle | Deterministisch, ohne I/O, vollständig testbar |
| **B — Oberfläche** | UI, Views, Assets | Liest Kern-Zustand, sendet Kommandos, enthält keine Logik |
| **C — Plattform/Tools** | Externe Dienste hinter Interfaces, Skripte, CI | Austauschbar, gemockt bis zur Integrationsphase |
| **D — Doku/Content** | `docs/`, Texte, Übersetzungen | Konfliktfrei, gute Füllarbeit |

Zwei Eigenschaften machen den Schnitt tauglich: Der Kern muss **ohne Oberfläche testbar** sein (sonst blockiert jede Logikänderung die UI-Lane), und jede Datei muss **genau einer Lane** gehören. Wenn eine Datei zwei Lanes gehört, ist der Schnitt falsch — nicht der Plan.

Passt der Schnitt nicht zum Projekt (Datenpipeline, CLI-Tool, Bibliothek), erfinde eigene Lanes nach demselben Prinzip: getrennte Ordner, klarer Besitz, Kern zuerst.

---

## Schritt 3 — Artefakte schreiben

Lies `references/dokumente.md` für die vollständigen Vorlagen und `references/parallelisierung.md` für Lanes, Wellenplan und Modellwahl. Schreibe in dieser Reihenfolge, jede Datei nutzt die vorherige als Input:

| # | Datei | Kern |
|---|---|---|
| 1 | `CLAUDE.md` | Projektgedächtnis: Stack, Befehle, Architekturregeln, Definition of Done, Ton, „Nicht tun" |
| 2 | `docs/IMPLEMENTATION_PLAN.md` | Phasen 0…N mit Ziel, Deliverables, **Exit-Kriterien** als Checkboxen |
| 3 | `docs/USER_STORIES.md` | Stories mit ID, Story-Satz, Akzeptanzkriterien, fertigem Prompt, Checkbox |
| 4 | `docs/PARALLEL_EXECUTION.md` | Lanes, Abhängigkeitsgraph, Wellenplan, Modellwahl je Story, Merge-Reihenfolge |
| 5 | `docs/PROJECT_SETUP.md` | Einmalige Einrichtung, Kickoff-Prompt, Arbeitszyklus, Faustregeln, Branching |
| 6 | `docs/ORCHESTRATION.md` | Wie eine Instanz die Worker steuert, Grenzen, Abnahme-Ritual |
| 7 | `README.md` | Inhaltsverzeichnis des Pakets und „Loslegen" in vier Schritten |
| 8 | `docs/ONBOARDING_CHECKLIST.md` | **Nur wenn Frage 7 im Interview ja war** |

Größenordnung zur Orientierung: 25–40 Stories über 6–8 Phasen für ein Projekt von einigen Monaten Teilzeit. Deutlich weniger heißt meist, dass Stories zu grob geschnitten sind — deutlich mehr, dass Trivialitäten zu Stories geworden sind.

### Was eine gute Story ausmacht

Eine Story ist gut geschnitten, wenn sie **in einer Session implementierbar, in einem Commit ablieferbar und in zwei Minuten überprüfbar** ist. Die Akzeptanzkriterien sind der eigentliche Wert: Sie beschreiben beobachtbares Verhalten, nicht Implementierung, und sie müssen einzeln abhakbar sein. „Speichern funktioniert" ist kein Kriterium. „Ein Speicherstand aus Schema-Version 1 wird beim Laden migriert, ein Test deckt das ab" ist eins.

Der mitgelieferte Prompt sagt **was** und **woran es gemessen wird**, nicht wie — der implementierende Agent liest `CLAUDE.md` und entscheidet das Wie selbst. Prompts, die den Lösungsweg vorschreiben, veralten mit der ersten Architekturänderung.

---

## Schritt 4 — `.claude/` scaffolden

`scripts/scaffold.py` erzeugt den kompletten Ordner aus einer kleinen Konfiguration:

```bash
python3 scripts/scaffold.py --config projekt.json --target /pfad/zum/repo
```

Die Konfiguration beschreibt Projektname, Story-Präfix, Befehle für Lint/Test/Build, die Lanes und die Wellen. `scripts/beispiel-config.json` zeigt eine vollständige Instanz; `python3 scripts/scaffold.py --print-schema` gibt die Feldbeschreibung aus.

Erzeugt werden:

- `.claude/agents/` — `core-worker` (Opus, für risikoreiche Stories), `standard-worker` (Sonnet, Arbeitspferd), `docs-worker` (Haiku, Mechanisches), `story-reviewer` (Opus, read-only Qualitäts-Gate)
- `.claude/commands/implement-story.md` — `/implement-story XYZ-012`
- `.claude/workflows/implement-wave.js` — startet pro Lane einen Worker im eigenen Worktree und lässt jeden Branch reviewen
- `.claude/settings.json` — Vorab-Freigaben für Test/Lint/Build und `git add`/`commit`, Deny für `push`/`merge`/`rm -rf`

Prüfe nach dem Lauf `node --check .claude/workflows/implement-wave.js` und ob die Wellen im Workflow zum Wellenplan in `docs/PARALLEL_EXECUTION.md` passen — das Skript kennt die Wellen nur aus der Konfiguration, nicht aus der Doku.

**Wichtig beim Ablegen:** Wenn das Repo auf dem Rechner des Menschen liegt und du über die Geräte-Bridge arbeitest, lehnt `device_commit_files` jeden Pfad unter `.claude/` ab. Nutze dafür `device_bash` (Dateien im Container bauen, als Base64-Tarball übertragen, auf dem Gerät entpacken) und verifiziere anschließend per Prüfsumme.

---

## Prinzipien, die das Schema tragen

Diese Regeln gehören in `CLAUDE.md` und in die Worker-Anweisungen. Sie sind der Grund, warum das Paket funktioniert — nicht Beiwerk.

**Ein Kriterium, keine Meinung.** Fertig ist, was die Akzeptanzkriterien erfüllt und die Gates besteht. Wenn ein Ergebnis nicht passt, benenne das verletzte Kriterium, statt nachbessern zu lassen. Das hält Diskussionen kurz und Diffs klein.

**Exit-Kriterien schlagen Zeitpläne.** Eine Phase endet, wenn ihre Checkboxen gesetzt sind, nicht wenn die Woche um ist. Lieber eine Woche länger im Fundament als drei Phasen später auf schlechtem Fundament.

**Eine Story, ein Prompt, ein Commit.** Sammel-Prompts erzeugen Diffs, die niemand mehr reviewen kann — und ein nicht gereviewter Diff ist der Anfang der Review-Schulden.

**Veränderliche Werte zentral.** Alles, was sich erfahrungsgemäß ändert, gehört in eine Datendatei mit Kommentaren, nicht in den Code. Sonst wird jede Justierung zur Codeänderung mit Testlauf.

**Checkboxen setzt nur der Mensch.** Agenten haken nichts ab und mergen nicht. Das ist die häufigste Quelle trivialer Merge-Konflikte und zugleich der Punkt, an dem menschliche Abnahme stattfindet.

**Modellwahl nach Fehlerkosten, nicht nach Aufgabengröße.** Das teure Modell dort, wo Fehler Daten, Geld, Rechtssicherheit oder die Kern-Architektur kosten und wo Urteilskraft gefragt ist. Standard ist das mittlere Modell. Mechanisches (Checklisten, Doku-Gerüste) läuft auf dem kleinen. Bei knappem Budget: mit dem mittleren implementieren und den Diff vom großen reviewen lassen — das fängt die schlimmsten Fehler zu einem Bruchteil der Kosten.

**Der Engpass ist der Mensch.** Jede Lane produziert einen Diff, der gelesen und ausprobiert werden muss. Zwei bis drei parallele Lanes sind die Obergrenze für eine Person, egal wie viele Agenten technisch möglich wären. Plane lieber weniger Parallelität und dafür tägliche Merges.

**Merge-Reihenfolge ist Teil des Plans.** Kern zuerst (definiert die Schnittstellen), dann Plattform/Tools, dann Oberfläche, zuletzt Doku. Nach jedem Merge die Gates laufen lassen, bevor die nächste Lane drankommt.

---

## Selbstcheck vor der Übergabe

Geh das durch, bevor du das Paket übergibst — jeder Punkt entspricht einem Fehler, der sonst erst Wochen später auffällt:

- Hat jede Story Akzeptanzkriterien, die man einzeln abhaken kann, ohne den Code zu kennen?
- Taucht jede Story im Phasenplan **und** im Wellenplan auf? Verwaiste Stories sind der häufigste Fehler.
- Hat jede Phase Exit-Kriterien, die man messen oder sehen kann?
- Sind die Modellzuordnungen begründet — und ist die Begründung eine Fehlerkosten-Aussage?
- Gehört jede Datei im Lane-Besitz genau einer Lane?
- Stimmen die Befehle in `CLAUDE.md`, `PROJECT_SETUP.md`, den Worker-Anweisungen und `.claude/settings.json` überein?
- Kennt der Kickoff-Prompt in `PROJECT_SETUP.md` die richtige erste Story?

Erwähne beim Übergeben ausdrücklich, welche Annahmen du getroffen hast und welche Stellen der Mensch als erstes prüfen sollte.

## Was danach passiert

Der Mensch legt das Repo an, kopiert das Paket hinein, startet Claude Code und schickt den Kickoff-Prompt. Danach entweder Story für Story per `/implement-story`, oder wellenweise über den Workflow. Nach jeder Welle: Review-Befunde lesen, in der vorgegebenen Reihenfolge mergen, Gates laufen lassen, selbst ausprobieren, Checkboxen setzen.

Erkenntnisse landen unter „Backlog-Notizen" am Ende von `USER_STORIES.md`. Das ist der Gedächtnisspeicher zwischen den Sessions — ohne ihn beginnt jede Session mit Archäologie.
