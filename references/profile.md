# Profile: where picked skills go

Per-user settings live outside the plugin, in `profile.json` in the plugin's data folder: the
user's default pattern from `~/.config/plugin-data.env`, the **Data folder** option in Claude Code,
or `~/.claude-user-data/skill-cherry-picker/`. `scripts/overlay-paths.sh` resolves it.
The `setup` skill writes it. Every other skill reads it first; if it is missing, run `setup`.

```json
{
  "author": {"name": "Jane Doe", "url": "https://github.com/janedoe"},
  "plugins_dir": "~/code/plugins",
  "default_licence": "MIT",
  "github_owner": "janedoe",
  "marketplaces": [
    {"name": "janedoe", "visibility": "public",
     "repo": "janedoe/agent-plugins", "local_path": "~/code/agent-plugins"},
    {"name": "janedoe-private", "visibility": "private",
     "repo": "janedoe/agent-plugins-private", "local_path": "~/code/agent-plugins-private"}
  ],
  "skill_sources": ["~/.claude/skills", "~/code/plugins"],
  "catalogue_search": "optional: name of a skills catalogue tool to search before the web"
}
```

- `visibility` decides the default repo visibility for a new plugin registered there, and the
  licence verdict target (`--target public|private`).
- A user with one marketplace has one entry. A user with none: offer to create one (a repo
  holding `.claude-plugin/marketplace.json`), or keep picked skills as loose skills.
- `skill_sources` is where `gather-own` looks, besides the defaults.
