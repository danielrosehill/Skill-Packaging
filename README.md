# Skill Packaging

Package agent skills into your own plugin: pick them from other people's plugins and repos, or
gather your own from wherever they've ended up. Every pick is checked against its licence,
pinned to a commit, attributed, and optionally adapted to your needs. The result ships to your
public or private marketplace.

It is meant for building your own collections, usually private, often with tweaks: "someone has
probably written this already; take theirs, change these two things, put it with my others."
Writing your own skill from someone's idea (mode `inspired`) is always an option, and the only
one when a skill has no licence.

## Skills

| Skill | What it does |
|---|---|
| `setup` | Record your marketplaces (public / private), plugin folder, author and default licence |
| `find-skills` | "Has someone done this?": search GitHub, skill directories and your own catalogue for a process; vetted shortlist |
| `cherry-pick` | Fetch → vet → licence check → copy / adapt / write-inspired → record provenance → package → publish |
| `gather-own` | Collect your own scattered skills (loose, per-project, inside other plugins) into one plugin |
| `upstream-check` | What changed upstream since you picked it; port changes by hand; audit attribution |

## Modes

| Mode | Meaning | Licence needed |
|---|---|---|
| `verbatim` | Upstream folder as-is | yes |
| `adapted` | Upstream, changed | yes |
| `inspired` | Written fresh from the idea | no (credited as courtesy) |

Licence verdicts: permissive (MIT, Apache, BSD, CC-BY, …) allowed with notices; copyleft
(GPL, CC-BY-SA) fine privately, same-licence folder if public; non-commercial with conditions;
no licence, proprietary or unrecognised **blocked** (use `inspired` or ask the author). Details:
[`references/licensing.md`](references/licensing.md). Not legal advice.

## What a packaged plugin gets

- `THIRD_PARTY.md` / `THIRD_PARTY.json`: per skill, source, pinned commit, licence, mode, changes
- `licenses/<owner>__<repo>.txt`: upstream licence texts
- a `## Sources` line at the end of each picked SKILL.md
- a marketplace entry in the marketplace you chose

## Script

`scripts/skillpack.py` (stdlib Python, needs `git`; JSON output):

```bash
python3 scripts/skillpack.py fetch anthropics/skills            # shallow clone, pinned commit, skill list
python3 scripts/skillpack.py licence <clone> --skill-dir skills/docx --target private --mode adapted
python3 scripts/skillpack.py record <plugin> --skill docx-tools --repo anthropics/skills \
  --path skills/docx --commit <sha> --licence Apache-2.0 --mode adapted --changes "..." \
  --licence-file <clone>/skills/docx/LICENSE.txt
python3 scripts/skillpack.py outdated <plugin>
python3 scripts/skillpack.py register <marketplace>/.claude-plugin/marketplace.json \
  --name my-plugin --repo me/My-Plugin --description "..."
```

## Install

```
/plugin marketplace add danielrosehill/Claude-Code-Plugins
/plugin install skill-packaging@danielrosehill
```

Then run `setup`. Your settings live in `profile.json` in your data folder, never in the plugin. The
folder follows the [Public Plugin, Private Overlay](https://github.com/danielrosehill/Public-Plugin-Private-Overlay)
standard: your default pattern in `~/.config/plugin-data.env` (else `~/.claude-user-data/skill-packaging/`),
or the **Data folder** option Claude Code shows when you enable the plugin.

## Prior art

- [vercel-labs/skills](https://github.com/vercel-labs/skills) (`npx skills`): installs single skills into many agents. No repackaging or licence handling.
- [skill-vendor/skv](https://github.com/skill-vendor/skv): vendors skills into a repo pinned by commit and checksum. Closest design; no plugin output or attribution.
- [gotalab/skillport](https://github.com/gotalab/skillport), [numman-ali/openskills](https://github.com/numman-ali/openskills): load and serve skills across agents.

Surveyed 2026-11-29; none packaged picked skills into a plugin with licence checks and attribution.

## License

MIT. Skills you pick keep their upstream licences.
