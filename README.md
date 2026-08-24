# My Claude Skills

Meine selbst erstellten Skills für Claude (Cowork / Claude Code).

## Skills

| Skill | Beschreibung |
|---|---|
| [`project-blueprint`](skills/project-blueprint/) | Setzt ein neues Software-Projekt so auf, dass Claude Code es weitgehend selbstständig abarbeiten kann: CLAUDE.md, Phasenplan, User Stories, Parallelitätsplan und `.claude/`-Ordner mit Subagenten und Slash-Commands. |
| [`grill-me`](skills/grill-me/) | Interviewt mich unerbittlich zu einem Plan oder Design, bis ein gemeinsames Verständnis erreicht ist — Frage für Frage, Entscheidungszweig für Entscheidungszweig. |

## Struktur

Jeder Skill liegt in einem eigenen Ordner unter `skills/` und besteht mindestens aus einer `SKILL.md` (mit `name` und `description` im Frontmatter). Optional kommen `references/`, `scripts/` oder `assets/` dazu.

## Verwendung

- **Claude Code (lokal):** Skill-Ordner nach `~/.claude/skills/` kopieren oder symlinken.
- **Claude App / Cowork:** `SKILL.md` (bzw. den Ordner als `.skill`-Zip) über die Skill-Einstellungen hochladen.
