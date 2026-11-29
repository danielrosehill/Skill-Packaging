# Licensing rules

Not legal advice: a conservative reading of common open-source practice. When in doubt,
use mode `inspired` or ask the author.

## Modes

| Mode | What it is | Needs a licence grant? |
|---|---|---|
| `verbatim` | The upstream folder as-is | Yes |
| `adapted` | Upstream text/code, changed | Yes |
| `inspired` | Written from scratch from the idea; no copied or closely paraphrased text or code | No (credit as courtesy) |

## Verdicts (`scripts/skillpack.py licence`)

The script checks the skill folder's own licence file first, then a usable SKILL.md
`license:` field, then the repo root, then `plugin.json`/`package.json`. A per-skill licence
overrides the repo's: big skill repos mix licences.

| Class | Examples | Verbatim / adapted |
|---|---|---|
| permissive | MIT, BSD, Apache-2.0, ISC, CC0, CC-BY, Unlicense | Allowed. Keep copyright + licence text; Apache: mark changes, carry NOTICE; CC-BY: credit, link, mark changes |
| weak-copyleft | MPL-2.0, LGPL | Conditions: copied files keep their licence |
| copyleft | GPL, AGPL, CC-BY-SA | Private: fine. Public: that skill folder must be published under the same licence, stated in the README |
| noncommercial | CC-BY-NC | Conditions: never in a paid or commercial plugin |
| none / proprietary / unknown | no LICENSE, "all rights reserved" | **Blocked.** Use `inspired`, or get the author's permission and record it |

No licence means no permission, even for a private plugin. Public repos on GitHub can be
viewed and forked on GitHub, not copied elsewhere.

## What every copied skill gets

1. Upstream licence text in `licenses/<owner>__<repo>.txt` (`record --licence-file`).
2. A row in `THIRD_PARTY.md` / `THIRD_PARTY.json`: source, pinned commit, licence, mode, changes.
3. A short `## Sources` section at the end of the SKILL.md:
   `Adapted from [<name>](<url pinned to commit>) by <author> (<licence>).`
   For `inspired`: `Inspired by [<name>](<url>) by <author>.`
4. If the plugin README has a skills table, mark third-party rows and link `THIRD_PARTY.md`.

If the plugin's own licence differs from a copied skill's (an MIT plugin holding an Apache or
GPL skill), say so in the README: "Skills listed in THIRD_PARTY.md keep their upstream licences."
