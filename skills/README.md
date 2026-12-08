# tfactory skills

Each skill is a direct child of this folder and has its own `SKILL.md`. The design entries use the same discovery and installation path as tfactory's other skills.

| Design skill | Entry point | Supporting material |
|---|---|---|
| `awesome-design-md` | [SKILL.md](awesome-design-md/SKILL.md) | [84 original reference documents](../tools/design/awesome-design-md/README.md) |
| `design-taste-frontend` | [SKILL.md](design-taste-frontend/SKILL.md) | Original assets, scripts, and references in the skill folder |
| `img2threejs` | [SKILL.md](img2threejs/SKILL.md) | Original gates, scripts, contracts, and references in the skill folder |
| `impeccable-design-polish` | [SKILL.md](impeccable-design-polish/SKILL.md) | Original upstream skill |
| `playwright-cli` | [SKILL.md](playwright-cli/SKILL.md) | Original references in the skill folder; CLI dependency under `tools/design/` |

The four upstream skills remain unchanged. `awesome-design-md` is a local skill entry for the unchanged upstream reference library, which has no original `SKILL.md`.

[The mandatory design policy](../DESIGN-STACK.md) requires the stack within each task's scope. Agents must name the skills and reference being applied in their design progress update and report actual use and verification at completion.

[The source manifest](../tools/design/UPSTREAM.json) records the source commits, original paths, current local paths, and hashes of all 2,190 original files. Licences and historical installation records are under `tools/design/`.

`make install` installs all skills from this folder for Claude Code, Codex, and Cursor. `python3 scripts/install.py --links-only` refreshes their links and mandatory rules without reinstalling dependencies. `make check` verifies original-file hashes, skill links, CLI availability, and the existing tfactory checks.

See [the main README](../README.md) for tfactory's delivery workflow and the other skills.
