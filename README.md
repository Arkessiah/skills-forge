# SkillForge

**Skill Creator for AI Coding Agents v1.0**

An interactive CLI wizard that creates properly structured skills for **Claude Code**, **OpenCode**, or **both** — and installs them directly into the correct directories.

---

## Overview

Creating skills manually means remembering YAML frontmatter rules, validation constraints, directory structures, and platform-specific paths. SkillForge handles all of that through a guided 8-step wizard.

**What it does:**
- Walks you through name, description, platform, scope, invocation control, allowed tools, and instructions
- Optionally adds scripts (`scripts/`) and reference files (`references/`)
- Validates everything (name format, length limits, reserved words)
- Shows a full preview before writing
- Installs directly to the correct filesystem paths
- Handles overwrites with confirmation
- Lists and deletes installed skills

**Supported platforms:** Claude Code, OpenCode, or both simultaneously.

---

## Quick Start

```bash
python skill_forge.py              # English wizard
python skill_forge.py --lang es    # Spanish wizard
```

---

## The 8-Step Wizard

| Step | Field | Details |
|------|-------|---------|
| 1 | **Name** | Lowercase, hyphens, max 64 chars. Becomes the `/slash-command` |
| 2 | **Description** | Max 1024 chars. Tells the AI when to trigger the skill |
| 3 | **Platform** | Claude Code only / OpenCode only / Both |
| 4 | **Scope** | Global (all projects) or Project (current directory) |
| 5 | **Invocation** | Both / User-only / Model-only |
| 6 | **Allowed tools** | Restrict to specific tools (Bash, Read, etc.) or leave empty for all |
| 7 | **Instructions** | Markdown content — the actual skill prompt |
| 8 | **Scripts & References** | Optional bundled files |

---

## Commands

```bash
python skill_forge.py                # Interactive wizard (English)
python skill_forge.py --lang es      # Interactive wizard (Spanish)
python skill_forge.py --list         # List all installed skills
python skill_forge.py --no-color     # Disable terminal colors
```

---

## Installation Paths

| Platform | Scope | Path |
|----------|-------|------|
| Claude Code | Global | `~/.claude/skills/<name>/SKILL.md` |
| Claude Code | Project | `.claude/skills/<name>/SKILL.md` |
| OpenCode | Global | `~/.config/opencode/skills/<name>/SKILL.md` |
| OpenCode | Project | `.opencode/skills/<name>/SKILL.md` |

---

## Generated Structure

A skill with scripts and references creates:

```
my-skill/
├── SKILL.md              ← Frontmatter + instructions
├── scripts/
│   └── extract.py        ← Executable (chmod 755)
└── references/
    └── FORMAT_GUIDE.md   ← Reference documentation
```

---

## Validation Rules

| Field | Rule |
|-------|------|
| `name` | Max 64 chars, lowercase + numbers + hyphens only, no reserved words |
| `description` | Max 1024 chars, cannot be empty |
| `instructions` | Cannot be empty |
| Reserved names | `help`, `compact`, `init`, `config`, `login`, `logout`, `clear`, `exit`, `quit` |

---

## Frontmatter Fields Generated

| Field | When |
|-------|------|
| `name` | Always |
| `description` | Always |
| `compatibility` | When platform = "both" |
| `license` | When provided |
| `allowed-tools` | When specific tools are specified |
| `disable-model-invocation` | When invocation = "user only" |
| `user-invocable` | When invocation = "model only" |

---

## Features

- **Overwrite protection** — asks before replacing existing skills
- **Script permissions** — `.py` and `.sh` files get `chmod 755` automatically
- **Reference linking** — SKILL.md auto-includes links to reference files
- **Script hints** — SKILL.md auto-includes run commands for scripts
- **Log file** — all actions logged to `~/.skillforge.log`
- **Delete mode** — remove skills from any platform interactively

---

## Requirements

- Python 3.8+
- No external dependencies

---

## Disclaimer

This tool has been tested on the author's machine and works as expected. However, **use it at your own risk**. The author assumes no responsibility for any data loss, file corruption, or unintended modifications. Always review the preview before confirming skill creation.

---

## License

MIT

---

*Built by Arkessiah*
