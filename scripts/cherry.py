#!/usr/bin/env python3
"""Skill Cherry-Picker helper: fetch, licence check, provenance, marketplace registration.

Stdlib only; needs `git` on PATH. All output is JSON on stdout.

  fetch    <owner/repo | git URL> [--ref REF] [--staging DIR]
           Shallow-clone into a fresh staging dir; print {repo, commit, local_path}.
  licence  <repo_dir> [--skill-dir REL] [--target public|private] [--target-licence SPDX]
           [--mode verbatim|adapted|inspired]
           Detect the licence (skill folder first, then repo root), classify it and give a
           verdict with obligations for the given target and mode.
  record   <plugin_root> --skill NAME --repo OWNER/REPO --path REL --commit SHA
           --licence SPDX --mode MODE [--changes TEXT] [--licence-file PATH] [--copyright TEXT]
           Upsert THIRD_PARTY.json, copy the upstream licence text to licenses/, regenerate
           THIRD_PARTY.md.
  outdated <plugin_root>
           Compare each recorded commit with the upstream HEAD (git ls-remote).
  register <marketplace.json> --name NAME --repo OWNER/REPO --description TEXT
           [--version V] [--category C] [--tags a,b] [--license SPDX]
           Append a plugin entry, mirroring the key order of the existing entries.

Not legal advice: the verdicts encode common open-source practice, conservatively.
"""
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LICENCE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md", "COPYING", "COPYING.md")

# (spdx, class, pattern) checked in order; first match wins.
PATTERNS = [
    ("AGPL-3.0", "copyleft", r"GNU AFFERO GENERAL PUBLIC LICENSE"),
    ("LGPL", "weak-copyleft", r"GNU LESSER GENERAL PUBLIC LICENSE"),
    ("GPL-3.0", "copyleft", r"GNU GENERAL PUBLIC LICENSE\s+Version 3"),
    ("GPL-2.0", "copyleft", r"GNU GENERAL PUBLIC LICENSE\s+Version 2"),
    ("MPL-2.0", "weak-copyleft", r"Mozilla Public License"),
    ("CC-BY-NC", "noncommercial", r"Attribution-NonCommercial|\bCC[- ]BY[- ]NC"),
    ("CC-BY-SA", "copyleft", r"Attribution-ShareAlike|\bCC[- ]BY[- ]SA"),
    ("CC0-1.0", "permissive", r"\bCC0\b|CC0 1\.0 Universal|Creative Commons Zero"),
    ("CC-BY-4.0", "permissive", r"Creative Commons Attribution 4\.0|\bCC[- ]BY[- ]4\.0"),
    ("Apache-2.0", "permissive", r"Apache License,?\s+Version 2\.0|\bApache-2\.0\b"),
    ("MIT", "permissive", r"\bMIT License\b|Permission is hereby granted, free of charge|^\s*MIT\s*$"),
    ("BSD-3-Clause", "permissive", r"Neither the name of|\bBSD-3-Clause\b"),
    ("BSD-2-Clause", "permissive", r"Redistribution and use in source and binary forms|\bBSD-2-Clause\b"),
    ("ISC", "permissive", r"\bISC License\b|Permission to use, copy, modify, and/or distribute"),
    ("Unlicense", "permissive", r"free and unencumbered software released into the public domain"),
    ("0BSD", "permissive", r"\b0BSD\b"),
    ("proprietary", "proprietary", r"\bproprietary\b|all rights reserved|may not (?:copy|use|distribute)"),
]


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def out(obj):
    json.dump(obj, sys.stdout, indent=1, ensure_ascii=False)
    print()


def repo_url(spec):
    if re.match(r"^[\w.-]+/[\w.-]+$", spec):
        return f"https://github.com/{spec}.git", spec
    m = re.search(r"github\.com[/:]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", spec)
    return spec, (m.group(1) if m else spec)


def cmd_fetch(a):
    url, slug = repo_url(a.repo)
    base = Path(a.staging or tempfile.gettempdir()) / "skill-cherry-picker"
    base.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix=slug.replace("/", "__") + "-", dir=base))
    cmd = ["git", "clone", "--quiet", "--depth", "1"] + (["--branch", a.ref] if a.ref else []) + [url, str(dest)]
    try:
        run(cmd)
    except subprocess.CalledProcessError:
        if not a.ref:
            raise
        # --branch can't take a commit SHA: full clone, then checkout.
        shutil.rmtree(dest)
        run(["git", "clone", "--quiet", url, str(dest)])
        run(["git", "checkout", "--quiet", a.ref], cwd=dest)
    skills = sorted(str(p.parent.relative_to(dest)) for p in dest.rglob("SKILL.md"))
    out({"repo": slug, "commit": run(["git", "rev-parse", "HEAD"], cwd=dest),
         "local_path": str(dest), "skills": skills})


def classify(text):
    for spdx, cls, pat in PATTERNS:
        if re.search(pat, text, re.I | re.M):
            return spdx, cls
    return "unknown", "unknown"


def frontmatter_licence(skill_md):
    if not skill_md.is_file():
        return None
    m = re.match(r"---\n(.*?)\n---", skill_md.read_text(errors="replace"), re.S)
    if m:
        lm = re.search(r"^license:\s*(.+)$", m.group(1), re.M)
        if lm:
            return lm.group(1).strip().strip("'\"")
    return None


def find_licence(repo, skill_dir):
    """Most specific first: skill folder licence file, SKILL.md frontmatter, repo root."""
    candidates = []
    if skill_dir:
        sd = repo / skill_dir
        candidates += [sd / f for f in LICENCE_FILES]
        fm = frontmatter_licence(sd / "SKILL.md")
        if fm and not re.search(r"\b(see|terms in|complete terms)\b", fm, re.I):
            spdx, cls = classify(fm)
            if cls != "unknown":
                return {"spdx": spdx, "class": cls, "source": f"{skill_dir}/SKILL.md frontmatter", "text": fm}
    candidates += [repo / f for f in LICENCE_FILES]
    for f in candidates:
        if f.is_file():
            text = f.read_text(errors="replace")
            spdx, cls = classify(text[:4000])
            return {"spdx": spdx, "class": cls, "source": str(f.relative_to(repo)), "text": text,
                    "file": str(f)}
    for manifest in (".claude-plugin/plugin.json", "package.json"):
        p = repo / manifest
        if p.is_file():
            try:
                lic = json.loads(p.read_text()).get("license")
            except ValueError:
                lic = None
            if isinstance(lic, str):
                spdx, cls = classify(lic)
                return {"spdx": spdx if cls != "unknown" else lic, "class": cls, "source": manifest, "text": lic}
    return {"spdx": "none", "class": "none", "source": None, "text": ""}


def verdict(cls, spdx, target, target_licence, mode):
    if mode == "inspired":
        return "allowed", ["Write the skill from scratch from the idea; do not copy or closely paraphrase text or code.",
                           "Credit the original as inspiration (courtesy, not a licence obligation)."]
    obl = ["Keep the upstream copyright notice and licence text (licenses/ folder).",
           "Record source, commit and changes in THIRD_PARTY.md."]
    if cls == "permissive":
        if spdx == "Apache-2.0":
            obl.append("Apache-2.0: state that you changed the files, and carry over any upstream NOTICE file.")
        if spdx.startswith("CC-BY"):
            obl.append("CC-BY: credit the author, link the licence, and indicate changes.")
        return "allowed", obl
    if cls == "weak-copyleft":
        obl.append(f"{spdx}: the copied files stay under {spdx}; keep their licence and mark the folder.")
        return "conditions", obl
    if cls == "copyleft":
        if target == "private":
            obl.append(f"{spdx}: fine for private use; if the plugin is ever published, this skill must be "
                       f"published under {spdx} too.")
            return "conditions", obl
        obl.append(f"{spdx}: this skill folder must be published under {spdx} (keep its licence file in the folder), "
                   f"even though the plugin is {target_licence}. Say so in the README, or use mode 'inspired'.")
        return "conditions", obl
    if cls == "noncommercial":
        obl.append("Non-commercial only: no paid or commercial plugin may include it.")
        return "conditions", obl
    # none / proprietary / unknown: no grant to copy.
    reason = {"none": "No licence found: by default nobody may copy or redistribute it.",
              "proprietary": "Proprietary or all-rights-reserved terms.",
              "unknown": "Licence text not recognised: read it yourself before copying."}[cls]
    return "blocked", [reason, "Use mode 'inspired', or ask the author for permission (record it in THIRD_PARTY.md)."]


def cmd_licence(a):
    repo = Path(a.repo_dir)
    info = find_licence(repo, a.skill_dir)
    copyright_lines = [l.strip() for l in info["text"].splitlines() if re.match(r"\s*(copyright\s+(\(c\)|©|\d{4})|\(c\)\s*\d{4}|©)", l, re.I)][:5]
    v, obl = verdict(info["class"], info["spdx"], a.target, a.target_licence, a.mode)
    out({"spdx": info["spdx"], "class": info["class"], "found_in": info["source"],
         "licence_file": info.get("file"), "copyright": copyright_lines,
         "target": a.target, "mode": a.mode, "verdict": v, "obligations": obl})


def load_tp(root):
    p = root / "THIRD_PARTY.json"
    return json.loads(p.read_text()) if p.is_file() else {"skills": []}


def write_tp(root, data):
    (root / "THIRD_PARTY.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    lines = ["# Third-party sources", "",
             "Skills in this plugin that were copied, adapted from, or inspired by other people's work.",
             "Generated from `THIRD_PARTY.json`; upstream licence texts are in `licenses/`.", "",
             "| Skill | Source | Commit | Licence | Mode | Changes |", "|---|---|---|---|---|---|"]
    for s in sorted(data["skills"], key=lambda s: s["skill"]):
        src = f"[{s['repo']}/{s['path']}](https://github.com/{s['repo']}/tree/{s['commit']}/{s['path']})"
        lic = s["licence"] + (f" ([text]({s['licence_file']}))" if s.get("licence_file") else "")
        lines.append(f"| `{s['skill']}` | {src} | `{s['commit'][:7]}` | {lic} | {s['mode']} | "
                     f"{(s.get('changes') or '-').replace('|', '/')} |")
    cr = sorted({c for s in data["skills"] for c in s.get("copyright", [])})
    if cr:
        lines += ["", "## Upstream copyright notices", ""] + [f"- {c}" for c in cr]
    (root / "THIRD_PARTY.md").write_text("\n".join(lines) + "\n")


def cmd_record(a):
    root = Path(a.plugin_root)
    data = load_tp(root)
    entry = {"skill": a.skill, "repo": a.repo, "path": a.path, "commit": a.commit, "licence": a.licence,
             "mode": a.mode, "changes": a.changes, "imported": dt.date.today().isoformat(),
             "copyright": [c for c in (a.copyright or []) if c]}
    if a.licence_file:
        dest = root / "licenses" / f"{a.repo.replace('/', '__')}.txt"
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(a.licence_file, dest)
        entry["licence_file"] = str(dest.relative_to(root))
    data["skills"] = [s for s in data["skills"] if s["skill"] != a.skill] + [entry]
    write_tp(root, data)
    out({"recorded": entry, "files": ["THIRD_PARTY.json", "THIRD_PARTY.md"] + ([entry["licence_file"]] if a.licence_file else [])})


def cmd_outdated(a):
    data = load_tp(Path(a.plugin_root))
    heads, res = {}, []
    for s in data["skills"]:
        if s["repo"] not in heads:
            try:
                heads[s["repo"]] = run(["git", "ls-remote", repo_url(s["repo"])[0], "HEAD"]).split()[0]
            except (subprocess.CalledProcessError, IndexError):
                heads[s["repo"]] = None
        h = heads[s["repo"]]
        res.append({"skill": s["skill"], "repo": s["repo"], "recorded": s["commit"][:12],
                    "upstream_head": h[:12] if h else None,
                    "status": "unreachable" if not h else ("current" if h == s["commit"] else "upstream-moved")})
    out({"skills": res, "note": "upstream-moved means the repo changed, not necessarily this skill's folder; "
         "diff the path between the two commits before porting anything."})


def cmd_register(a):
    p = Path(a.marketplace_json)
    d = json.loads(p.read_text())
    if any(x.get("name") == a.name for x in d["plugins"]):
        sys.exit(f"{a.name} is already in {p}")
    tmpl = d["plugins"][-1] if d["plugins"] else {}
    e = {"name": a.name, "source": {"source": "github", "repo": a.repo}, "description": a.description,
         "version": a.version, "license": a.license, "tags": [t for t in (a.tags or "").split(",") if t]}
    if a.category:
        e["category"] = a.category
    for k in ("author", "displayName"):
        if k in tmpl and k not in e:
            e[k] = tmpl[k] if k == "author" else a.name.replace("-", " ").title()
    order = list(tmpl.keys()) or list(e.keys())
    entry = {k: e[k] for k in order if k in e} | {k: v for k, v in e.items() if k not in order}
    d["plugins"].append(entry)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    out({"registered": entry, "marketplace": d.get("name"), "file": str(p)})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch"); f.add_argument("repo"); f.add_argument("--ref"); f.add_argument("--staging")
    l = sub.add_parser("licence"); l.add_argument("repo_dir"); l.add_argument("--skill-dir")
    l.add_argument("--target", choices=["public", "private"], default="public")
    l.add_argument("--target-licence", default="MIT")
    l.add_argument("--mode", choices=["verbatim", "adapted", "inspired"], default="adapted")
    r = sub.add_parser("record"); r.add_argument("plugin_root")
    for k in ("--skill", "--repo", "--path", "--commit", "--licence", "--mode"):
        r.add_argument(k, required=True)
    r.add_argument("--changes", default=""); r.add_argument("--licence-file"); r.add_argument("--copyright", action="append")
    o = sub.add_parser("outdated"); o.add_argument("plugin_root")
    g = sub.add_parser("register"); g.add_argument("marketplace_json")
    for k in ("--name", "--repo", "--description"):
        g.add_argument(k, required=True)
    g.add_argument("--version", default="1.0.0"); g.add_argument("--category"); g.add_argument("--tags")
    g.add_argument("--license", default="MIT")
    a = ap.parse_args()
    {"fetch": cmd_fetch, "licence": cmd_licence, "record": cmd_record,
     "outdated": cmd_outdated, "register": cmd_register}[a.cmd](a)


if __name__ == "__main__":
    main()
