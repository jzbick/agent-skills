# Parallelisierung, Modellwahl und Orchestrierung

Vorlagen und Entscheidungsregeln für `docs/PARALLEL_EXECUTION.md` (Artefakt 4) und `docs/ORCHESTRATION.md` (Artefakt 6).

## Inhalt

- [Warum das überhaupt geht](#warum-das-überhaupt-geht)
- [Vorlage: docs/PARALLEL_EXECUTION.md](#vorlage-docsparallel_executionmd)
- [Abhängigkeitsgraph aufstellen](#abhängigkeitsgraph-aufstellen)
- [Wellenplan bauen](#wellenplan-bauen)
- [Modellwahl je Story](#modellwahl-je-story)
- [Vorlage: docs/ORCHESTRATION.md](#vorlage-docsorchestrationmd)

---

## Warum das überhaupt geht

Parallelität zwischen Agenten scheitert an genau zwei Dingen: gleichzeitige Schreibzugriffe auf dieselbe Datei, und Stories, die auf Schnittstellen warten, die es noch nicht gibt. Beides ist planbar. Der Lane-Schnitt löst das erste, der Abhängigkeitsgraph das zweite.

Alles andere — Worktrees, Branches, Reviewer — ist Mechanik, die auf diesen zwei Entscheidungen aufsetzt.

---

## Vorlage: docs/PARALLEL_EXECUTION.md

````markdown
# Parallelitätsplan: Mehrere Instanzen & Modellwahl

Dieser Plan beantwortet zwei Fragen: **Welche Stories dürfen gleichzeitig laufen**
(ohne dass sich die Instanzen die Dateien zerschießen), und **welches Modell** ist
pro Story das richtige Preis-Leistungs-Verhältnis.

## 1. Grundprinzip: Lanes mit Datei-Besitz

| Lane | Besitzt | Typische Stories |
|---|---|---|
| **A – <Kern>** | `<pfade>` | <…> |
| **B – <Oberfläche>** | `<pfade>` | <…> |
| **C – <Plattform/Tools>** | `<pfade>` | <…> |
| **D – <Doku/Content>** | `<pfade>` | <…> |

**Eiserne Regeln:**
1. `<zentrale Datendatei>` gehört **immer genau einer** aktiven Instanz. Alle anderen lesen nur.
2. Ändert eine Story die **Schnittstellen des Kerns**, ist sie ein Merge-Blocker:
   erst mergen, dann abhängige Lanes weiterlaufen lassen.
3. `USER_STORIES.md`-Checkboxen setzt nur der Mensch beim Merge – das vermeidet
   den häufigsten Trivial-Konflikt.
4. Merge-Kadenz: **mindestens 1× pro Arbeitstag** alle Lanes nach `main`. Lange
   Feature-Branches sind bei parallelen Agenten der Hauptgrund für Merge-Hölle.

**Technisches Setup:** Ein Git-Worktree pro Instanz (`git worktree add ../<projekt>-lane-b lane-b`).
Alle Lanes branchen von `main`, Merges nur durch den Menschen.

**Realistische Empfehlung: 2–3 Instanzen, nicht mehr.** Der Engpass ist der Mensch:
Jede Instanz produziert Diffs, die gereviewt und ausprobiert werden müssen.

## 2. Abhängigkeitsgraph

```mermaid
graph TD
  A001[<PREFIX>-001 Toolchain] --> A010[<PREFIX>-010 Kern]
  A010 --> A011[<PREFIX>-011 …]
```

Ohne eingehende Pfeile und damit **jederzeit parallel einschiebbar**: <Story-IDs
mit dem Grund in Klammern — meist eigene Datei oder reine Doku>.

## 3. Wellenplan für <N> Instanzen

Innerhalb einer Zeile laufen die Lanes gleichzeitig; „→" heißt nacheinander in
derselben Lane. Nach jeder Welle: mergen, Gates laufen lassen, kurz ausprobieren.

| Welle | Lane A | Lane B | Lane C | Merge-Blocker am Ende |
|---|---|---|---|---|
| **0** | <PREFIX>-001 *(solo – sonst nichts!)* | – | – | 001 |
| **1** | … | … | … | … |

**Hinweise zu den heiklen Stellen:**
- **Welle <n>:** <Was hier kollidieren kann und wie der Prompt es abfängt.>

**Mit nur 2 Instanzen:** Lane C auf A und B aufteilen – erst die Merge-Blocker,
dann Tools/Docs als Füllarbeit, während die Kern-Diffs gereviewt werden.

## 4. Modell-Empfehlung pro Story

<Faustregel-Absatz, siehe unten.>

| Story | Modell | Begründung (kurz) |
|---|---|---|
| <PREFIX>-001 <Titel> | Sonnet | <…> |
| **<PREFIX>-0xx <Titel>** | **Opus** | <Fehlerkosten-Aussage> |
| <PREFIX>-0yy <Titel> | Haiku | <mechanisch> |

**Kostenlogik dahinter:** <k> von <n> Stories auf Opus – genau die, deren Bugs
später Tage kosten würden. <m> Doku-Stories auf Haiku. Der Rest Sonnet. Bei engem
Budget: alles auf Sonnet ist vertretbar, **außer** <IDs> – zur Not mit Sonnet
implementieren und den Diff von Opus reviewen lassen.

## 5. Merge-Reihenfolge bei gleichzeitiger Fertigstellung

Kern zuerst (definiert die Schnittstellen), dann Plattform/Tools, dann Oberfläche,
zuletzt Doku/Content. Nach jedem Merge <Gates> auf `main` – erst wenn grün, die
nächste Lane mergen.
````

---

## Abhängigkeitsgraph aufstellen

Frage pro Story nur: **Welche Story muss gemerged sein, bevor diese sinnvoll starten kann?** Nicht „was passt thematisch zusammen" — thematische Nähe erzeugt Scheinabhängigkeiten und drückt die Parallelität grundlos.

Drei Arten von Kanten sind echt:

- **Schnittstelle:** Story B ruft etwas auf, das Story A erst einführt.
- **Datenformat:** Story B liest oder migriert, was Story A schreibt.
- **Fundament:** Story B baut auf einem Mechanismus auf, den A etabliert (Zustandsverwaltung, Konfigurationszugriff, Fehlerbehandlung).

Alles andere ist keine Abhängigkeit. Stories in eigenen, neuen Dateien sind fast immer frei einschiebbar — markiere sie ausdrücklich, sie sind die Puffermasse, mit der sich Wellen füllen lassen.

Der Graph gehört als Mermaid-Block ins Dokument, weil er sich damit im Editor rendern lässt und Fehler sichtbar werden: eine Story ohne eingehende und ausgehende Kanten ist entweder trivial parallelisierbar oder vergessen worden.

---

## Wellenplan bauen

1. Topologische Ebenen aus dem Graphen bilden.
2. Jede Ebene auf die Lanes verteilen, so dass pro Welle **jede Lane höchstens eine Kette** hat. Mehrere Stories in einer Lane heißen: derselbe Worker arbeitet sie nacheinander im selben Worktree ab — richtig, wenn die spätere Story die Änderungen der früheren braucht.
3. Kurze Ketten mit freien Stories auffüllen, damit keine Lane leer läuft.
4. Pro Welle die **Merge-Blocker** benennen: die Stories, die Schnittstellen ändern und vor der nächsten Welle gemerged sein müssen.
5. Wellen, in denen der Engpass physisch wird (echte Geräte, Wartezeiten bei Dritten, Freigaben, Beta mit echten Menschen), ausdrücklich als **nicht orchestrierbar** kennzeichnen. Dort läuft der Mensch mit Einzel-Stories, und der Workflow kennt diese Wellen gar nicht erst.

Faustzahl: 3–4 Stories pro Welle bei drei Lanes. Mehr erzeugt Review-Schulden, weniger verschenkt die Parallelität.

---

## Modellwahl je Story

Die Entscheidungsregel ist **Fehlerkosten**, nicht Aufgabengröße oder Zeilenzahl. Eine kleine Story, die eine Migration schreibt, ist teurer als eine große Story, die ein Formular baut.

**Das große Modell (Opus)** dort, wo ein Fehler nicht durch Nachbessern heilbar ist oder wo Urteilskraft gefragt ist:

- **Datenverlust** — Persistenz, Migrationen, Import/Export, alles, was Nutzerdaten überschreibt
- **Geld** — Zahlungen, Abrechnung, Kontingente, Gutschriften
- **Recht** — Einwilligung, Datenschutz, Aufbewahrung, Zugriffskontrolle
- **Kern-Architektur** — das Fundament, an dem später alles hängt; Querschnittssysteme, in die jede spätere Erweiterung einhakt
- **Zeit- und Nebenläufigkeitslogik** — Offline-Berechnung, Uhr-Manipulation, Idempotenz, Race Conditions: eine Bugklasse, die Tests nur findet, wenn jemand die Randfälle vorher durchdacht hat
- **Analyse und Priorisierung** — wenn aus Daten Entscheidungen abgeleitet werden

**Das mittlere Modell (Sonnet)** ist der Standard: klar spezifizierte Stories mit Tests, UI-Handwerk, Integration hinter fertigen Schnittstellen, Werkzeuge und Skripte.

**Das kleine Modell (Haiku)** für Mechanisches: Checklisten, Doku-Gerüste, Prozessanleitungen, einfache Skripte ohne Logik.

Zwei Verstärker, die wenig kosten: Bei Opus-Stories lohnt der Plan-Modus (erst den Plan reviewen, dann implementieren lassen). Und Sonnet-Diffs lassen sich stichprobenartig von Opus reviewen — deutlich billiger als Opus-Implementierung und fängt die schlimmsten Fehler.

Als Kalibrierung: In einem Projekt mit ~35 Stories landen typischerweise 6–9 auf dem großen Modell und 2–4 auf dem kleinen. Deutlich mehr Opus-Stories heißt meist, dass die Fehlerkosten-Frage zu großzügig beantwortet wurde.

---

## Vorlage: docs/ORCHESTRATION.md

````markdown
# Orchestrierung: Eine Instanz steuert alle Worker

So lässt du die Wellen aus `PARALLEL_EXECUTION.md` von **einer** Instanz autonom
abarbeiten, statt mehrere Terminals zu jonglieren. Die Instanz spawnt pro Lane
einen Worker im isolierten Git-Worktree, lässt jeden Branch von einem Reviewer
prüfen und meldet das Ergebnis. Du übernimmst: Welle starten → Ergebnis lesen →
mergen → ausprobieren → freigeben.

## Was dieses Setup enthält

| Datei | Zweck |
|---|---|
| `.claude/agents/core-worker.md` | Worker für die risiko-kritischen Stories (**Opus**, Worktree-Isolation) |
| `.claude/agents/standard-worker.md` | Worker für Standard-Stories (**Sonnet**, Worktree-Isolation) |
| `.claude/agents/docs-worker.md` | Worker für Doku-Stories (**Haiku**, Worktree-Isolation) |
| `.claude/agents/story-reviewer.md` | Read-only-Reviewer (**Opus**) als Qualitäts-Gate pro Lane |
| `.claude/workflows/implement-wave.js` | Orchestrierungs-Workflow: kennt die Wellen, dispatcht Lanes, reviewt |
| `.claude/settings.json` | Vorab-Freigaben + Deny für push/merge |
| `.claude/commands/implement-story.md` | Slash-Command für Einzel-Stories |

## Einmalige Einrichtung

1. **Dateien ins Repo:** Der komplette `.claude/`-Ordner muss im Repo-Root liegen
   und committet sein. `.claude` ist versteckt – nach dem Kopieren mit
   `ls -la .claude/agents` prüfen, ob wirklich alles angekommen ist.
2. **Voraussetzung prüfen:** Phase 0 muss abgeschlossen sein (<Gates laufen>),
   sonst scheitern alle Worker an der Definition of Done.
3. **Kontrollieren:** `/agents` zeigt die vier Worker; Orchestrator-Session auf
   ein starkes Modell setzen.
4. **Empfehlung:** `git checkout -b wave-<n>-integration` vor jeder Welle, damit
   `main` bis zur Abnahme unberührt bleibt.

## Eine Welle laufen lassen

```
Führe den Workflow .claude/workflows/implement-wave.js mit args {"wave": "3"} aus.
```

Der Workflow startet pro Lane einen Worker im eigenen Worktree; jede Lane
implementiert ihre Story-Kette sequenziell, committet pro Story und meldet ihren
Branch. Danach prüft der Reviewer jeden Branch gegen Akzeptanzkriterien und
`CLAUDE.md`. Am Ende bekommst du pro Lane: Branch, erledigte Stories,
Abweichungen, Review-Verdikt mit Befundliste.

## Nach der Welle: Abnahme-Ritual (15–30 Min)

1. **Review-Befunde lesen.** Lanes mit `verdict: issues` zuerst – Fixes als
   Folgeauftrag an denselben Worker-Typ.
2. **Mergen in fester Reihenfolge:** Kern → Plattform/Tools → Oberfläche → Doku.
   Nach jedem Merge <Gates>.
3. **Selbst ausprobieren.** Das ersetzt kein Agent.
4. **Checkboxen** setzen, Integration-Branch mergen, `git worktree prune`.
5. Erst dann die nächste Welle (Merge-Blocker beachten).

## Grenzen & Stolpersteine

- **Wellen <n>–<m> sind absichtlich nicht im Workflow:** <physische Tätigkeiten>.
- **Welle <k> exklusiv halten:** Die Lane <IDs> besitzt `<zentrale Datei>`.
  Parallel dazu nie einen manuellen Auftrag starten, der sie anfasst.
- **Abgebrochene Läufe** lassen sich innerhalb derselben Session fortsetzen.
  Liegengebliebene Worktrees räumt `git worktree list` + `git worktree remove`.
- **Kosten im Blick:** Eine Welle = <n> Worker-Sessions + Reviews. Die
  Opus-Lanes sind die teuersten – genau dort ist es das Geld wert.
- **Nicht alles auf einmal:** Wellen einzeln fahren. Technisch ginge alles am
  Stück – praktisch verlierst du die Abnahmepunkte, und ein früher
  Architekturfehler pflanzt sich ungeprüft durch alle Stories fort.
````
