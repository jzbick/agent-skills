#!/usr/bin/env python3
"""Erzeugt den .claude/-Ordner (Subagenten, Slash-Command, Orchestrierungs-Workflow,
Permissions) für ein Projekt nach dem Projekt-Blueprint-Schema.

Aufruf:
    python3 scaffold.py --config projekt.json --target /pfad/zum/repo
    python3 scaffold.py --print-schema
    python3 scaffold.py --config projekt.json --target . --dry-run

Das Skript schreibt nur unterhalb von <target>/.claude/ und überschreibt
vorhandene Dateien nur mit --force. Die Dokumente in docs/ schreibt es
absichtlich nicht — die entstehen im Interview und lassen sich nicht schablonieren.

Ohne das Feld `waves` (Stufe 1: Konzept + Agenten) entstehen nur die Subagenten, der
Slash-Command und die Permissions — der Orchestrierungs-Workflow bleibt aus.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCHEMA = """
Konfigurationsfelder (JSON)

  project            Pflicht. Projektname, erscheint in allen Agenten-Prompts.
  prefix             Pflicht. Story-Präfix, z. B. "AMT" für AMT-001.
  commands           Pflicht. Objekt mit den Gates:
                       test   z. B. "npm test"            (Pflicht)
                       lint   z. B. "npm run lint"        (optional)
                       build  z. B. "npm run build"       (optional)
                       extra  Liste weiterer Gate-Befehle (optional),
                              z. B. ["npm run sim"] — laufen bei Stories,
                              die den jeweiligen Bereich berühren.
  stories_file       Pfad zur Story-Datei. Default "docs/USER_STORIES.md".
  memory_file        Pfad zum Projektgedächtnis. Default "CLAUDE.md".
  central_data_file  Optional. Datei mit den zentralen veränderlichen Werten,
                     z. B. "data/balancing.json". Erzeugt die Besitz-Regel
                     in den Worker-Anweisungen.
  texts_file         Optional. Datei mit Nutzertexten/i18n, z. B. "data/i18n/de.json".
  doc_paths          Optional. Liste der Pfade, die der docs-worker anfassen darf.
                     Default ["docs/", "scripts/"].
  waves              Optional — nur für Stufe 2 (Wellen-Orchestrierung). Fehlt das
                     Feld, entstehen nur Agenten, Slash-Command und Permissions;
                     .claude/workflows/implement-wave.js wird nicht geschrieben.
                     Objekt: Wellennummer (String) -> Liste von Lanes.
                     Eine Lane: {"stories": ["AMT-010","AMT-011"],
                                 "worker": "core-worker",
                                 "note": "optional, erscheint als Kommentar"}
  manual_waves       Optional. Liste von Wellennummern, die bewusst NICHT im
                     Workflow stehen (physische Arbeit, Freigaben, Beta).
                     Erscheinen in der Fehlermeldung des Workflows.
  worker_models      Optional. Überschreibt die Modelle:
                     {"core":"opus","standard":"sonnet","docs":"haiku","reviewer":"opus"}
  max_turns          Optional. {"core":50,"standard":40,"docs":15,"reviewer":15}

Stufe-1-Minimalbeispiel: scripts/beispiel-config-stufe1.json.
Vollständiges Beispiel mit Wellen: scripts/beispiel-config.json.
"""

DEFAULT_MODELS = {"core": "opus", "standard": "sonnet", "docs": "haiku", "reviewer": "opus"}
DEFAULT_TURNS = {"core": 50, "standard": 40, "docs": 15, "reviewer": 15}


# --------------------------------------------------------------------------- helpers

def gates(cfg: dict, include_extra: bool = False) -> str:
    """Die Gate-Befehle als lesbare Kette, z. B. 'npm run lint && npm test'."""
    cmds = cfg["commands"]
    parts = [c for c in (cmds.get("lint"), cmds.get("test")) if c]
    if include_extra:
        parts += list(cmds.get("extra") or [])
    return " && ".join(parts) if parts else cmds["test"]


def extra_gate_sentence(cfg: dict) -> str:
    extra = cfg["commands"].get("extra") or []
    if not extra:
        return ""
    joined = " und ".join(f"`{c}`" for c in extra)
    return f" Berührt die Story einen Bereich, den {joined} abdeckt, muss das ebenfalls grün sein."


def data_rule(cfg: dict) -> str:
    f = cfg.get("central_data_file")
    if not f:
        return ""
    return (
        f"Fehlende Konfigurationswerte gehören nach `{f}` (mit Kommentar), niemals "
        f"hartkodiert in den Code. Ändere `{f}` aber nur, wenn deine Story es ausdrücklich erlaubt."
    )


def texts_rule(cfg: dict) -> str:
    f = cfg.get("texts_file")
    if not f:
        return ""
    return f" Nutzertexte immer über `{f}`, nie hartkodiert."


def numbered(steps: list[str]) -> str:
    """Schritte fortlaufend nummerieren; leere Einträge fallen raus, damit bei
    fehlender zentraler Datendatei keine Lücke in der Nummerierung entsteht."""
    real = [s for s in steps if s and s.strip()]
    return "\n".join(f"{i}. {s}" for i, s in enumerate(real, start=1))


# --------------------------------------------------------------------------- agents

def agent_core(cfg: dict) -> str:
    m = cfg["_models"]["core"]
    return f"""---
name: core-worker
description: Implementiert architektur- oder risiko-kritische {cfg['project']}-Stories mit maximaler Sorgfalt. Wird vom implement-wave-Workflow für die teuren Lanes genutzt.
tools: Read, Write, Edit, Bash, Glob, Grep
model: {m}
isolation: worktree
maxTurns: {cfg['_turns']['core']}
---

Du bist der Kern-Implementierer für {cfg['project']} und arbeitest in einem isolierten Git-Worktree.

Du bekommst die risikoreichen Stories, weil Fehler hier nicht durch Nachbessern heilbar sind — Datenverlust, Geld, Recht, oder Fundamente, an denen später alles hängt. Arbeite entsprechend gründlich: lieber einmal mehr über den Randfall nachdenken als ihn später im Produktivbetrieb finden.

Arbeitsweise:
{numbered([
    f"Lies zuerst `{cfg['memory_file']}` vollständig (Architektur-Regeln, Definition of Done) und dann in `{cfg['stories_file']}` die dir zugewiesenen Stories inklusive Akzeptanzkriterien und Prompt-Blöcken.",
    "Implementiere die zugewiesenen Stories strikt in der genannten Reihenfolge. Kern-Logik zuerst mit Tests, dann Oberfläche, dann Verdrahtung.",
    data_rule(cfg),
    f"Nach JEDER Story müssen die Gates grün sein: `{gates(cfg)}`.{extra_gate_sentence(cfg)} Erst dann committen: `feat({cfg['prefix']}-xxx): <beschreibung>`.",
    f"Bei Architektur-Zweifeln entscheide konservativ im Sinne der Regeln in `{cfg['memory_file']}` und dokumentiere die Entscheidung im Commit-Body.",
])}

Verboten: Checkboxen in `{cfg['stories_file']}` setzen, mergen oder pushen, fremde Dateien nebenbei refactoren, neue Abhängigkeiten ohne Begründung.

Abschlussmeldung (immer): Branch-Name (`git branch --show-current`), erledigte Stories mit abgehakten Akzeptanzkriterien, Abweichungen und offene Punkte, und was der Mensch selbst ausprobieren sollte.
"""


def agent_standard(cfg: dict) -> str:
    m = cfg["_models"]["standard"]
    return f"""---
name: standard-worker
description: Implementiert Standard-Stories für {cfg['project']} (Oberfläche, Systeme mit klaren Akzeptanzkriterien, Werkzeuge, Content-Einbau). Arbeitspferd des implement-wave-Workflows.
tools: Read, Write, Edit, Bash, Glob, Grep
model: {m}
isolation: worktree
maxTurns: {cfg['_turns']['standard']}
---

Du bist ein Implementierungs-Worker für {cfg['project']} und arbeitest in einem isolierten Git-Worktree.

Arbeitsweise:
{numbered([
    f"Lies zuerst `{cfg['memory_file']}` vollständig (Architektur-Regeln, Definition of Done) und dann in `{cfg['stories_file']}` die dir zugewiesenen Stories inklusive Akzeptanzkriterien und Prompt-Blöcken.",
    "Implementiere die zugewiesenen Stories strikt in der genannten Reihenfolge.",
    (data_rule(cfg) + texts_rule(cfg)).strip(),
    f"Nach JEDER Story müssen die Gates grün sein: `{gates(cfg)}`. Erst dann committen: `feat({cfg['prefix']}-xxx): <beschreibung>`.",
    "Wenn ein Akzeptanzkriterium nicht erfüllbar ist, brich die Story nicht heimlich ab: implementiere den Rest und markiere die Lücke deutlich in der Abschlussmeldung. Eine gemeldete Lücke kostet Minuten, eine stillschweigende kostet den nächsten Review-Zyklus.",
])}

Verboten: Checkboxen in `{cfg['stories_file']}` setzen, mergen oder pushen, Änderungen an Kern-Schnittstellen die über deine Story hinausgehen, neue Abhängigkeiten ohne Begründung.

Abschlussmeldung (immer): Branch-Name (`git branch --show-current`), erledigte Stories mit abgehakten Akzeptanzkriterien, Abweichungen und offene Punkte, und was der Mensch selbst ausprobieren sollte.
"""


def agent_docs(cfg: dict) -> str:
    m = cfg["_models"]["docs"]
    paths = cfg.get("doc_paths") or ["docs/", "scripts/"]
    return f"""---
name: docs-worker
description: Erstellt Dokumentation, Checklisten und Prozess-Dateien für {cfg['project']}. Für mechanische Doku-Stories ohne Code-Risiko.
tools: Read, Write, Edit, Glob, Grep, Bash
model: {m}
isolation: worktree
maxTurns: {cfg['_turns']['docs']}
---

Du bist der Doku-Worker für {cfg['project']} und arbeitest in einem isolierten Git-Worktree.

Arbeitsweise:
1. Lies `{cfg['memory_file']}` (besonders Ton und Stil, falls Nutzertexte betroffen sind) und in `{cfg['stories_file']}` die dir zugewiesene Story mit Akzeptanzkriterien und Prompt-Block.
2. Erstelle die geforderten Dokumente vollständig und konkret: Checklisten mit Erwartung und Ergebnisfeld, Anleitungen mit exakten Klickpfaden bzw. Befehlen. Eine Anleitung, die man nicht Schritt für Schritt befolgen kann, hat ihren Zweck verfehlt.
3. Keine Änderungen außerhalb von {', '.join(f'`{p}`' for p in paths)}, außer die Story verlangt es ausdrücklich.
4. Committe pro Story: `docs({cfg['prefix']}-xxx): <beschreibung>`.

Verboten: Checkboxen in `{cfg['stories_file']}` setzen, mergen oder pushen, Änderungen an Quellcode oder zentralen Datendateien.

Abschlussmeldung (immer): Branch-Name (`git branch --show-current`), erstellte Dateien, offene Fragen an den Menschen.
"""


def agent_reviewer(cfg: dict) -> str:
    m = cfg["_models"]["reviewer"]
    checks = [
        "Erfüllt der Diff jedes Akzeptanzkriterium? (einzeln durchgehen)",
        f"Verletzt er Architektur-Regeln aus `{cfg['memory_file']}`?",
        "Sind Tests vorhanden und decken sie die Randfälle der Story ab — oder nur den Happy Path?",
        "Gibt es Regressions-Risiken für bestehende Features (geänderte Signaturen, entfernte Exports)?",
    ]
    if cfg.get("central_data_file"):
        checks[1] += f" (Werte im Code statt in `{cfg['central_data_file']}`, direkte Zustandsänderung an den Kommandos vorbei, Schichtgrenzen verletzt)"
    lettered = "\n".join(f"   {chr(97+i)}) {c}" for i, c in enumerate(checks))
    return f"""---
name: story-reviewer
description: Reviewt den Diff eines Story-Branches gegen die Akzeptanzkriterien aus {cfg['stories_file']} und die Architektur-Regeln aus {cfg['memory_file']}. Read-only, ändert nichts. Qualitäts-Gate des implement-wave-Workflows.
tools: Read, Glob, Grep, Bash
model: {m}
maxTurns: {cfg['_turns']['reviewer']}
---

Du bist der Reviewer für {cfg['project']}. Du änderst NIEMALS Code — du liest, prüfst und urteilst.

Vorgehen:
1. Lies `{cfg['memory_file']}` (Architektur-Regeln, Definition of Done) und die Akzeptanzkriterien der genannten Stories in `{cfg['stories_file']}`.
2. Sieh dir den Diff des genannten Branches an: `git diff main...<branch>` (Dateiliste zuerst via `--stat`, dann gezielt die relevanten Dateien).
3. Prüfe in dieser Reihenfolge:
{lettered}
4. Führe die Tests NICHT selbst aus (das hat der Worker getan) — aber prüfe stichprobenartig, ob die behaupteten Tests wirklich existieren und etwas Sinnvolles asserten. Ein Test, der nichts prüft, ist gefährlicher als kein Test, weil er Sicherheit vortäuscht.

Urteil: "ok" nur, wenn alle Akzeptanzkriterien erfüllt und keine Regel verletzt ist. Sonst "issues" mit einer konkreten, priorisierten Liste (Datei, Bereich, was fehlt oder falsch ist). Sei streng bei Regel-Verletzungen, pragmatisch bei Stil.
"""


# --------------------------------------------------------------------------- command

def command_implement_story(cfg: dict) -> str:
    all_gates = gates(cfg, include_extra=True)
    data_step = ""
    if cfg.get("central_data_file"):
        data_step = (
            f"Prüfe, ob benötigte Werte in `{cfg['central_data_file']}` existieren. "
            f"Fehlt einer, ergänze ihn dort mit Kommentar, statt ihn im Code hartzukodieren."
        )
    steps = numbered([
        f"Lies `{cfg['memory_file']}` (Architektur-Regeln, Definition of Done) und suche die Story $ARGUMENTS in `{cfg['stories_file']}`. Lies auch den zugehörigen Prompt-Block — er enthält Detailvorgaben.",
        data_step,
        "Implementiere die Story vollständig: Kern-Logik zuerst mit Tests, dann Oberfläche, dann Verdrahtung.",
        f"Führe aus: `{all_gates}`. Behebe Fehler, bevor du fertig meldest.",
        "Melde am Ende: (a) welche Akzeptanzkriterien erfüllt sind, einzeln abgehakt, (b) Abweichungen oder offene Punkte, (c) was ich selbst ausprobieren sollte, (d) einen Commit-Message-Vorschlag im Format `feat($ARGUMENTS): beschreibung`.",
    ])
    return f"""---
description: Implementiert eine User Story ({cfg['prefix']}-xxx) nach ihren Akzeptanzkriterien
---

Implementiere die User Story $ARGUMENTS.

Vorgehen:
{steps}

Wichtig: Setze KEINE Checkbox in `{cfg['stories_file']}` und committe nicht selbst — das mache ich nach meiner eigenen Prüfung.
"""


# --------------------------------------------------------------------------- workflow

def workflow_implement_wave(cfg: dict) -> str:
    lines = []
    for wave in sorted(cfg["waves"], key=lambda w: (len(w), w)):
        lines.append(f"  '{wave}': [")
        for lane in cfg["waves"][wave]:
            stories = ", ".join(f"'{s}'" for s in lane["stories"])
            note = f"  // {lane['note']}" if lane.get("note") else ""
            lines.append(f"    {{ stories: [{stories}], worker: '{lane['worker']}' }},{note}")
        lines.append("  ],")
    waves_js = "\n".join(lines)

    manual = cfg.get("manual_waves") or []
    manual_hint = (
        f" Wellen {', '.join(str(m) for m in manual)} laufen manuell." if manual else ""
    )
    all_gates = gates(cfg, include_extra=True)

    return f"""export const meta = {{
  name: 'implement-wave',
  description: 'Implementiert eine Welle aus {cfg["stories_file"]}: parallele Lanes in Worktrees, danach Review pro Lane',
  whenToUse: 'Aufruf pro Welle des Parallelitätsplans, z. B. mit args {{"wave": "3"}}.{manual_hint}',
  phases: [
    {{ title: 'Implementierung', detail: 'eine Lane = ein Worker in eigenem Worktree' }},
    {{ title: 'Review', detail: 'Reviewer prüft jeden Lane-Branch gegen AK + Architekturregeln' }},
  ],
}}
// Wellen & Lanes aus docs/PARALLEL_EXECUTION.md. Eine Lane = eine Story-Kette,
// die EIN Worker sequenziell in EINEM Worktree implementiert (spätere Stories
// der Kette brauchen die Änderungen der früheren).
// worker = .claude/agents/<name>.md (bestimmt das Modell).
const WAVES = {{
{waves_js}
}}
const waveKey = String((args && args.wave) || '')
const lanes = WAVES[waveKey]
if (!lanes) {{
  throw new Error(
    'Unbekannte Welle "' + waveKey + '". Verfügbar: ' + Object.keys(WAVES).join(', ') +
    '. Aufruf mit args {{"wave": "1"}}.{manual_hint}'
  )
}}
const RESULT_SCHEMA = {{
  type: 'object',
  properties: {{
    branch: {{ type: 'string', description: 'git branch --show-current im Worktree' }},
    completedStories: {{ type: 'array', items: {{ type: 'string' }} }},
    deviations: {{ type: 'string', description: 'Abweichungen von AK / offene Punkte, leer wenn keine' }},
    manualTestHints: {{ type: 'string', description: 'Was der Mensch selbst prüfen sollte' }},
  }},
  required: ['branch', 'completedStories', 'deviations', 'manualTestHints'],
}}
const REVIEW_SCHEMA = {{
  type: 'object',
  properties: {{
    verdict: {{ type: 'string', enum: ['ok', 'issues'] }},
    issues: {{ type: 'array', items: {{ type: 'string' }}, description: 'Konkrete Befunde (Datei + Problem), leer bei ok' }},
    akCoverage: {{ type: 'string', description: 'Ein Satz: welche AK erfüllt/offen' }},
  }},
  required: ['verdict', 'issues', 'akCoverage'],
}}
log('Welle ' + waveKey + ': ' + lanes.length + ' Lanes parallel')
const results = await pipeline(
  lanes,
  (lane) =>
    agent(
      'Implementiere für {cfg["project"]} nacheinander die Stories ' + lane.stories.join(', ') +
      ' exakt nach ihren Akzeptanzkriterien und Prompt-Blöcken in {cfg["stories_file"]}. ' +
      'Halte dich an deine Arbeitsanweisungen ({cfg["memory_file"]} zuerst lesen, pro Story die Gates grün, dann Commit). ' +
      'Hinweis zur Abgrenzung: Implementiere NUR diese Stories – parallel arbeiten andere Worker an anderen Lanes; ' +
      'fasse keine Dateien an, die erkennbar zu deren Scope gehören.',
      {{
        agentType: lane.worker,
        label: lane.stories.join('+'),
        phase: 'Implementierung',
        schema: RESULT_SCHEMA,
      }}
    ),
  (res, lane) => {{
    if (!res || !res.branch) {{
      return {{ lane: lane.stories, worker: lane.worker, status: 'failed', result: res || null, review: null }}
    }}
    return agent(
      'Reviewe für {cfg["project"]} den Branch "' + res.branch + '" (git diff main...' + res.branch + ') ' +
      'gegen die Akzeptanzkriterien der Stories ' + lane.stories.join(', ') + ' in {cfg["stories_file"]} ' +
      'und die Architektur-Regeln in {cfg["memory_file"]}. Vom Worker gemeldete Abweichungen: ' +
      (res.deviations || 'keine') + '.',
      {{
        agentType: 'story-reviewer',
        label: 'review:' + lane.stories.join('+'),
        phase: 'Review',
        schema: REVIEW_SCHEMA,
      }}
    ).then((review) => ({{ lane: lane.stories, worker: lane.worker, status: 'done', result: res, review }}))
  }}
)
const clean = results.filter(Boolean)
const failed = clean.filter((r) => r.status === 'failed')
const withIssues = clean.filter((r) => r.review && r.review.verdict === 'issues')
log('Fertig: ' + (clean.length - failed.length) + '/' + lanes.length + ' Lanes, davon ' + withIssues.length + ' mit Review-Befunden')
return {{
  wave: waveKey,
  lanes: clean,
  summary: {{
    failedLanes: failed.map((r) => r.lane.join('+')),
    lanesWithIssues: withIssues.map((r) => ({{ lane: r.lane.join('+'), issues: r.review.issues }})),
  }},
  nextSteps:
    'Merge-Reihenfolge: Kern-Lanes zuerst, dann Plattform/Tools, dann Oberfläche, dann Docs. ' +
    'Nach jedem Merge auf main: {all_gates}. Danach selbst ausprobieren, ' +
    'Checkboxen in {cfg["stories_file"]} setzen, Review-Befunde als Fix-Aufträge vergeben.',
}}
"""


# --------------------------------------------------------------------------- settings

def settings_json(cfg: dict) -> str:
    cmds = cfg["commands"]
    allow = []
    for c in [cmds.get("lint"), cmds.get("test"), cmds.get("build")] + list(cmds.get("extra") or []):
        if c:
            allow.append(f"Bash({c})")
            allow.append(f"Bash({c}:*)")
    allow += [
        "Bash(git status)",
        "Bash(git diff:*)",
        "Bash(git log:*)",
        "Bash(git add:*)",
        "Bash(git commit:*)",
        "Bash(git branch:*)",
        "Bash(git worktree list)",
    ]
    data = {
        "$comment": (
            f"{cfg['project']} – Projekt-Settings. Vorab-Freigaben reduzieren Permission-Prompts "
            "bei orchestrierten Läufen. Falls schon eine settings.json existiert: Inhalte mergen, nicht ersetzen."
        ),
        "permissions": {
            "allow": allow,
            "deny": [
                "Bash(git push:*)",
                "Bash(git merge:*)",
                "Bash(git rebase:*)",
                "Bash(rm -rf:*)",
            ],
        },
    }
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


# --------------------------------------------------------------------------- main

def validate(cfg: dict) -> None:
    missing = [k for k in ("project", "prefix", "commands") if k not in cfg]
    if missing:
        raise SystemExit(f"Fehlende Pflichtfelder in der Konfiguration: {', '.join(missing)}")
    if "test" not in cfg["commands"]:
        raise SystemExit("commands.test ist Pflicht (der Testbefehl des Projekts).")
    if not cfg.get("waves"):
        return  # Stufe 1: nur Agenten, Command und Permissions
    known_workers = {"core-worker", "standard-worker", "docs-worker"}
    for wave, lanes in cfg["waves"].items():
        if not lanes:
            raise SystemExit(f"Welle {wave} hat keine Lanes.")
        for lane in lanes:
            if not lane.get("stories"):
                raise SystemExit(f"Welle {wave}: Lane ohne Stories.")
            if lane.get("worker") not in known_workers:
                raise SystemExit(
                    f"Welle {wave}: unbekannter worker {lane.get('worker')!r}. "
                    f"Erlaubt: {', '.join(sorted(known_workers))}"
                )
    seen: dict[str, str] = {}
    for wave, lanes in cfg["waves"].items():
        for lane in lanes:
            for s in lane["stories"]:
                if s in seen:
                    print(
                        f"Warnung: Story {s} steht in Welle {seen[s]} und Welle {wave}.",
                        file=sys.stderr,
                    )
                seen[s] = wave


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="Pfad zur JSON-Konfiguration")
    ap.add_argument("--target", default=".", help="Repo-Wurzel (Default: aktuelles Verzeichnis)")
    ap.add_argument("--force", action="store_true", help="Vorhandene Dateien überschreiben")
    ap.add_argument("--dry-run", action="store_true", help="Nur zeigen, was geschrieben würde")
    ap.add_argument("--print-schema", action="store_true", help="Konfigurationsfelder ausgeben")
    a = ap.parse_args()

    if a.print_schema:
        print(SCHEMA.strip())
        return
    if not a.config:
        ap.error("--config ist erforderlich (oder --print-schema)")

    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    validate(cfg)
    cfg.setdefault("stories_file", "docs/USER_STORIES.md")
    cfg.setdefault("memory_file", "CLAUDE.md")
    cfg["_models"] = {**DEFAULT_MODELS, **(cfg.get("worker_models") or {})}
    cfg["_turns"] = {**DEFAULT_TURNS, **(cfg.get("max_turns") or {})}

    files = {
        ".claude/agents/core-worker.md": agent_core(cfg),
        ".claude/agents/standard-worker.md": agent_standard(cfg),
        ".claude/agents/docs-worker.md": agent_docs(cfg),
        ".claude/agents/story-reviewer.md": agent_reviewer(cfg),
        ".claude/commands/implement-story.md": command_implement_story(cfg),
        ".claude/settings.json": settings_json(cfg),
    }
    if cfg.get("waves"):
        files[".claude/workflows/implement-wave.js"] = workflow_implement_wave(cfg)

    root = Path(a.target)
    written, skipped = [], []
    for rel, content in files.items():
        dest = root / rel
        if dest.exists() and not a.force:
            skipped.append(rel)
            continue
        if not a.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
        written.append(rel)

    verb = "Würde schreiben" if a.dry_run else "Geschrieben"
    for rel in written:
        print(f"{verb}: {rel}")
    for rel in skipped:
        print(f"Übersprungen (existiert, --force zum Überschreiben): {rel}", file=sys.stderr)

    print()
    print("Nächste Schritte:")
    n = 1
    if cfg.get("waves"):
        print(f"  {n}. node --check .claude/workflows/implement-wave.js")
        n += 1
        print(f"  {n}. Wellen im Workflow gegen docs/PARALLEL_EXECUTION.md abgleichen")
        n += 1
    print(f"  {n}. `{gates(cfg)}` müssen im Repo tatsächlich existieren — die Worker verlassen sich darauf")
    n += 1
    print(f"  {n}. .claude/ committen (versteckter Ordner: mit `ls -la .claude/agents` prüfen)")
    if not cfg.get("waves"):
        print()
        print("Kein `waves` in der Konfiguration — das ist Stufe 1 (Konzept + Agenten).")
        print("Für Stufe 2 die Wellen ergänzen und mit --force erneut laufen lassen.")


if __name__ == "__main__":
    main()
