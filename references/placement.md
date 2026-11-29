# Placement and publishing

## Where each picked skill goes

| Placement | When |
|---|---|
| Existing plugin | One of the user's plugins owns the area |
| New plugin | Several picks share a subject with no home (name it for the subject, not "my-skills") |
| Fold in | The user already has a skill for this; merge the upstream's better parts into it |
| Loose skill | One personal helper, `~/.claude/skills/<name>/` (no marketplace) |

Then the marketplace, from the profile: **public** or **private**. Rules:

- A private marketplace takes private plugins (private repo). A public marketplace needs a
  public repo.
- Third-party content in a public plugin is publication: show the licence verdicts and get an
  explicit yes before the first push.
- A skill with a copyleft or noncommercial verdict going public: confirm the conditions with
  the user first.

## New plugin layout

```
<Plugin-Name>/
├── .claude-plugin/plugin.json   # name, version, description, author, license, repository
├── skills/<skill>/SKILL.md
├── licenses/                    # upstream licence texts (record writes these)
├── THIRD_PARTY.md / .json       # record writes these
├── README.md                    # skills table, install line, "keeps upstream licences" note
└── LICENSE                      # the plugin's own licence (profile default_licence)
```

## Publish

1. `git init`, commit, `gh repo create <owner>/<Repo> --public|--private --source=. --push`.
2. Register: `python3 scripts/skillpack.py register <marketplace local_path>/.claude-plugin/marketplace.json
   --name <plugin> --repo <owner>/<Repo> --description "..." --tags a,b [--category C]`,
   then commit and push the marketplace repo. Existing plugin: bump its version in both
   `plugin.json` and the marketplace entry instead.
3. Tell the user the install line: `/plugin marketplace update <marketplace>` then
   `/plugin install <plugin>@<marketplace>`. If they use a skills catalogue that indexes
   marketplaces, it picks the plugin up from the manifest.
