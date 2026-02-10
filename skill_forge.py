#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║          SkillForge — Skill Creator for AI Coding Agents        ║
║                                                                  ║
║  Create skills for Claude Code, OpenCode, or both platforms      ║
║  Interactive wizard with validation and auto-installation        ║
║                                                                  ║
║  Author: Arkessiah                             ║
╚══════════════════════════════════════════════════════════════════╝

Usage:
    python skill_forge.py                    # Interactive wizard (English)
    python skill_forge.py --lang es          # Interactive wizard (Spanish)
    python skill_forge.py --list             # List installed skills
    python skill_forge.py --list --lang es   # List installed skills (Spanish)
    python skill_forge.py --no-color         # Disable terminal colors
"""

import os
import re
import sys
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, List, Dict

# ──────────────────────────────────────────────────────────────
# Internationalization (i18n)
# ──────────────────────────────────────────────────────────────

STRINGS = {
    "en": {
        # Banner
        "banner_title": "SkillForge — Skill Creator for AI Coding Agents",
        "banner_sub": "Claude Code  ·  OpenCode  ·  Both",

        # Main menu
        "menu_title": "What would you like to do?",
        "menu_1": "Create a new skill",
        "menu_2": "List installed skills",
        "menu_3": "Delete a skill",
        "menu_0": "Exit",
        "goodbye": "Goodbye!",

        # Wizard steps
        "step": "Step {n}/{total}",
        "wizard_start": "── Skill Creation Wizard ──",
        "wizard_complete": "── Skill Created Successfully ──",

        # Field prompts
        "ask_name": "Skill name (lowercase, hyphens, max 64 chars)",
        "ask_name_hint": "Examples: code-reviewer, pdf-processor, git-release",
        "ask_description": "Description (max 1024 chars)",
        "ask_description_hint": "What does this skill do and when should it trigger?",
        "ask_platform": "Target platform",
        "ask_scope": "Installation scope",
        "ask_type": "Skill type",
        "ask_invocation": "Who can invoke this skill?",
        "ask_instructions": "Instructions (what should the AI do?)",
        "ask_instructions_hint": "Write markdown instructions. Enter an empty line to finish.",
        "ask_instructions_hint2": "Tip: Use ## headers and **bold** for clarity.",
        "ask_add_scripts": "Do you want to add script files? (y/N): ",
        "ask_script_name": "Script filename (e.g., extract.py): ",
        "ask_script_content": "Script content (empty line to finish):",
        "ask_add_more_scripts": "Add another script? (y/N): ",
        "ask_add_references": "Do you want to add reference files? (y/N): ",
        "ask_ref_name": "Reference filename (e.g., API_GUIDE.md): ",
        "ask_ref_content": "Reference content (empty line to finish):",
        "ask_add_more_refs": "Add another reference? (y/N): ",
        "ask_allowed_tools": "Allowed tools (comma-separated, or leave empty for all)",
        "ask_allowed_tools_hint": "Examples: Bash, Read, Write, Edit, Glob, Grep, WebFetch",
        "ask_confirm": "Create this skill? (Y/n): ",
        "ask_delete_confirm": "Delete skill '{name}' from {platform} [{scope}]? (y/N): ",

        # Platform / scope / type options
        "platform_claude": "Claude Code only",
        "platform_opencode": "OpenCode only",
        "platform_both": "Both (Claude Code + OpenCode)",
        "scope_global": "Global (available in all projects)",
        "scope_project": "Project (current directory only)",
        "type_reference": "Reference — knowledge Claude applies to your work",
        "type_task": "Task — step-by-step instructions for an action",
        "invocation_both": "Both (user and model can invoke)",
        "invocation_user": "User only (disable model auto-invocation)",
        "invocation_model": "Model only (not shown in user menu)",

        # Validation
        "err_name_empty": "Name cannot be empty.",
        "err_name_length": "Name must be 64 characters or less.",
        "err_name_format": "Name must be lowercase letters, numbers, and hyphens only.",
        "err_name_reserved": "'{name}' is a reserved name.",
        "err_desc_empty": "Description cannot be empty.",
        "err_desc_length": "Description must be 1024 characters or less.",
        "err_instructions_empty": "Instructions cannot be empty.",
        "err_already_exists": "Skill '{name}' already exists at {path}.",
        "err_overwrite": "Overwrite? (y/N): ",

        # Preview
        "preview_title": "── Preview ──",
        "preview_tree": "Directory structure:",
        "preview_content": "SKILL.md content:",
        "preview_install": "Will install to:",

        # Success / info
        "created_at": "Created: {path}",
        "installed_both": "Installed for both Claude Code and OpenCode.",
        "installed_claude": "Installed for Claude Code.",
        "installed_opencode": "Installed for OpenCode.",
        "invoke_hint": "Invoke with: /{name}",

        # List
        "list_title": "Installed Skills",
        "list_empty": "No skills found.",
        "list_header_platform": "Platform",
        "list_header_scope": "Scope",

        # Delete
        "delete_title": "── Delete Skill ──",
        "delete_which": "Enter skill name to delete: ",
        "delete_done": "Deleted: {path}",
        "delete_not_found": "Skill '{name}' not found.",
        "delete_cancelled": "Cancelled.",

        # Misc
        "or_press_enter": "(press Enter for default)",
        "choose": "Choose",
        "enter_number": "Enter number: ",
        "invalid_choice": "Invalid choice. Try again.",
        "line_count": "{n} lines entered",
    },
    "es": {
        "banner_title": "SkillForge — Creador de Skills para Agentes IA",
        "banner_sub": "Claude Code  ·  OpenCode  ·  Ambos",

        "menu_title": "¿Qué quieres hacer?",
        "menu_1": "Crear un nuevo skill",
        "menu_2": "Listar skills instalados",
        "menu_3": "Eliminar un skill",
        "menu_0": "Salir",
        "goodbye": "¡Hasta luego!",

        "step": "Paso {n}/{total}",
        "wizard_start": "── Asistente de Creación de Skills ──",
        "wizard_complete": "── Skill Creado Exitosamente ──",

        "ask_name": "Nombre del skill (minúsculas, guiones, máx 64 chars)",
        "ask_name_hint": "Ejemplos: code-reviewer, pdf-processor, git-release",
        "ask_description": "Descripción (máx 1024 chars)",
        "ask_description_hint": "¿Qué hace este skill y cuándo debería activarse?",
        "ask_platform": "Plataforma destino",
        "ask_scope": "Alcance de instalación",
        "ask_type": "Tipo de skill",
        "ask_invocation": "¿Quién puede invocar este skill?",
        "ask_instructions": "Instrucciones (¿qué debe hacer la IA?)",
        "ask_instructions_hint": "Escribe instrucciones en markdown. Línea vacía para terminar.",
        "ask_instructions_hint2": "Tip: Usa ## encabezados y **negrita** para claridad.",
        "ask_add_scripts": "¿Quieres añadir archivos de script? (s/N): ",
        "ask_script_name": "Nombre del script (ej: extract.py): ",
        "ask_script_content": "Contenido del script (línea vacía para terminar):",
        "ask_add_more_scripts": "¿Añadir otro script? (s/N): ",
        "ask_add_references": "¿Quieres añadir archivos de referencia? (s/N): ",
        "ask_ref_name": "Nombre del archivo (ej: API_GUIDE.md): ",
        "ask_ref_content": "Contenido de la referencia (línea vacía para terminar):",
        "ask_add_more_refs": "¿Añadir otra referencia? (s/N): ",
        "ask_allowed_tools": "Herramientas permitidas (separadas por coma, o vacío para todas)",
        "ask_allowed_tools_hint": "Ejemplos: Bash, Read, Write, Edit, Glob, Grep, WebFetch",
        "ask_confirm": "¿Crear este skill? (S/n): ",
        "ask_delete_confirm": "¿Eliminar skill '{name}' de {platform} [{scope}]? (s/N): ",

        "platform_claude": "Solo Claude Code",
        "platform_opencode": "Solo OpenCode",
        "platform_both": "Ambos (Claude Code + OpenCode)",
        "scope_global": "Global (disponible en todos los proyectos)",
        "scope_project": "Proyecto (solo directorio actual)",
        "type_reference": "Referencia — conocimiento que Claude aplica a tu trabajo",
        "type_task": "Tarea — instrucciones paso a paso para una acción",
        "invocation_both": "Ambos (usuario y modelo pueden invocar)",
        "invocation_user": "Solo usuario (desactiva auto-invocación del modelo)",
        "invocation_model": "Solo modelo (no aparece en menú de usuario)",

        "err_name_empty": "El nombre no puede estar vacío.",
        "err_name_length": "El nombre debe tener 64 caracteres o menos.",
        "err_name_format": "El nombre solo puede tener minúsculas, números y guiones.",
        "err_name_reserved": "'{name}' es un nombre reservado.",
        "err_desc_empty": "La descripción no puede estar vacía.",
        "err_desc_length": "La descripción debe tener 1024 caracteres o menos.",
        "err_instructions_empty": "Las instrucciones no pueden estar vacías.",
        "err_already_exists": "El skill '{name}' ya existe en {path}.",
        "err_overwrite": "¿Sobrescribir? (s/N): ",

        "preview_title": "── Vista previa ──",
        "preview_tree": "Estructura de directorios:",
        "preview_content": "Contenido de SKILL.md:",
        "preview_install": "Se instalará en:",

        "created_at": "Creado: {path}",
        "installed_both": "Instalado para Claude Code y OpenCode.",
        "installed_claude": "Instalado para Claude Code.",
        "installed_opencode": "Instalado para OpenCode.",
        "invoke_hint": "Invocar con: /{name}",

        "list_title": "Skills Instalados",
        "list_empty": "No se encontraron skills.",
        "list_header_platform": "Plataforma",
        "list_header_scope": "Alcance",

        "delete_title": "── Eliminar Skill ──",
        "delete_which": "Nombre del skill a eliminar: ",
        "delete_done": "Eliminado: {path}",
        "delete_not_found": "Skill '{name}' no encontrado.",
        "delete_cancelled": "Cancelado.",

        "or_press_enter": "(pulsa Enter para defecto)",
        "choose": "Elige",
        "enter_number": "Número: ",
        "invalid_choice": "Opción inválida. Intenta de nuevo.",
        "line_count": "{n} líneas introducidas",
    },
}

_LANG = "en"


def t(key: str, **kwargs) -> str:
    """Get translated string for the active language."""
    text = STRINGS.get(_LANG, STRINGS["en"]).get(key, key)
    if kwargs:
        text = text.format(**kwargs)
    return text


def is_yes(answer: str) -> bool:
    """Check if user answer is affirmative (supports en/es)."""
    return answer.strip().lower() in ("y", "yes", "s", "si", "sí")


# ──────────────────────────────────────────────────────────────
# Terminal colors
# ──────────────────────────────────────────────────────────────

class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"

    @staticmethod
    def disable():
        for attr in ["RESET", "BOLD", "DIM", "RED", "GREEN", "YELLOW",
                      "BLUE", "MAGENTA", "CYAN", "WHITE"]:
            setattr(C, attr, "")


# ──────────────────────────────────────────────────────────────
# Path configuration
# ──────────────────────────────────────────────────────────────

HOME = Path.home()

SKILL_PATHS = {
    "claude": {
        "global": HOME / ".claude" / "skills",
        "project": Path(".claude") / "skills",
    },
    "opencode": {
        "global": HOME / ".config" / "opencode" / "skills",
        "project": Path(".opencode") / "skills",
    },
}

RESERVED_NAMES = {"help", "compact", "init", "config", "login", "logout", "clear", "exit", "quit"}

NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$")

LOG_FILE = HOME / ".skillforge.log"


# ──────────────────────────────────────────────────────────────
# Data model
# ──────────────────────────────────────────────────────────────

@dataclass
class SkillSpec:
    """Complete specification for a skill to be created."""
    name: str = ""
    description: str = ""
    instructions: str = ""
    platform: str = "both"          # claude | opencode | both
    scope: str = "global"           # global | project
    skill_type: str = "task"        # reference | task
    invocation: str = "both"        # both | user | model
    allowed_tools: str = ""         # comma-separated or empty
    license: str = ""
    scripts: Dict[str, str] = field(default_factory=dict)      # filename -> content
    references: Dict[str, str] = field(default_factory=dict)    # filename -> content

    def build_frontmatter(self) -> str:
        """Generate YAML frontmatter for the SKILL.md file."""
        lines = ["---"]
        lines.append(f"name: {self.name}")
        lines.append(f"description: {self.description}")

        if self.license:
            lines.append(f"license: {self.license}")

        if self.platform == "both":
            lines.append("compatibility: claude-code, opencode")

        if self.allowed_tools.strip():
            lines.append(f"allowed-tools: \"{self.allowed_tools.strip()}\"")

        if self.invocation == "user":
            lines.append("disable-model-invocation: true")
        elif self.invocation == "model":
            lines.append("user-invocable: false")

        lines.append("---")
        return "\n".join(lines)

    def build_skill_md(self) -> str:
        """Generate the complete SKILL.md content."""
        parts = [self.build_frontmatter(), ""]

        # Add reference hints if references exist
        if self.references:
            parts.append(f"# {self.name}")
            parts.append("")
            parts.append(self.instructions)
            parts.append("")
            parts.append("## Reference Files")
            parts.append("")
            for ref_name in self.references:
                parts.append(f"- See [{ref_name}](references/{ref_name}) for additional details.")
        else:
            parts.append(self.instructions)

        # Add script hints if scripts exist
        if self.scripts:
            parts.append("")
            parts.append("## Available Scripts")
            parts.append("")
            for script_name in self.scripts:
                parts.append(f"- `scripts/{script_name}` — run with: "
                             f"`python3 scripts/{script_name}` or `bash scripts/{script_name}`")

        return "\n".join(parts)

    def get_target_paths(self) -> List[Path]:
        """Return the list of target directories where the skill will be installed."""
        paths = []
        if self.platform in ("claude", "both"):
            paths.append(SKILL_PATHS["claude"][self.scope] / self.name)
        if self.platform in ("opencode", "both"):
            paths.append(SKILL_PATHS["opencode"][self.scope] / self.name)
        return paths

    def preview_tree(self) -> List[str]:
        """Generate a tree representation of the skill directory."""
        lines = [f"{self.name}/"]
        lines.append("├── SKILL.md")
        items = []
        if self.scripts:
            for i, s in enumerate(self.scripts):
                items.append(("scripts/", s))
        if self.references:
            for r in self.references:
                items.append(("references/", r))

        dirs_shown = set()
        for i, (folder, fname) in enumerate(items):
            is_last_item = (i == len(items) - 1)
            connector = "└── " if is_last_item else "├── "
            if folder not in dirs_shown:
                lines.append(f"├── {folder}")
                dirs_shown.add(folder)
            sub_connector = "    └── " if is_last_item else "│   └── " if items.index((folder, fname)) == len([x for x in items if x[0] == folder]) - 1 else "│   ├── "
            lines.append(f"│   ├── {fname}")

        return lines


# ──────────────────────────────────────────────────────────────
# Validation
# ──────────────────────────────────────────────────────────────

def validate_name(name: str) -> Optional[str]:
    """Validate skill name. Returns error message or None if valid."""
    if not name:
        return t("err_name_empty")
    if len(name) > 64:
        return t("err_name_length")
    if not NAME_RE.match(name):
        return t("err_name_format")
    if name in RESERVED_NAMES:
        return t("err_name_reserved", name=name)
    return None


def validate_description(desc: str) -> Optional[str]:
    """Validate skill description. Returns error message or None if valid."""
    if not desc.strip():
        return t("err_desc_empty")
    if len(desc) > 1024:
        return t("err_desc_length")
    return None


# ──────────────────────────────────────────────────────────────
# Input helpers
# ──────────────────────────────────────────────────────────────

def prompt_text(label: str, hint: str = "", default: str = "") -> str:
    """Prompt user for a single-line text input."""
    if hint:
        print(f"    {C.DIM}{hint}{C.RESET}")
    suffix = f" [{default}]" if default else ""
    try:
        value = input(f"  {C.BOLD}{label}{suffix}: {C.RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return value if value else default


def prompt_multiline(label: str, hint: str = "", hint2: str = "") -> str:
    """Prompt user for multi-line text input. Empty line finishes."""
    print(f"\n  {C.BOLD}{label}{C.RESET}")
    if hint:
        print(f"    {C.DIM}{hint}{C.RESET}")
    if hint2:
        print(f"    {C.DIM}{hint2}{C.RESET}")
    print()

    lines = []
    try:
        while True:
            line = input(f"    {C.DIM}│{C.RESET} ")
            if line == "" and lines and lines[-1] == "":
                lines.pop()  # Remove trailing empty line
                break
            lines.append(line)
    except (EOFError, KeyboardInterrupt):
        pass

    print(f"    {C.DIM}{t('line_count', n=len(lines))}{C.RESET}")
    return "\n".join(lines)


def prompt_choice(label: str, options: List[str], default: int = 1) -> int:
    """Prompt user to pick from numbered options. Returns 1-based index."""
    print(f"\n  {C.BOLD}{label}{C.RESET}")
    for i, opt in enumerate(options, 1):
        marker = f"{C.GREEN}*{C.RESET}" if i == default else " "
        print(f"    {marker} {C.WHITE}{i}{C.RESET}) {opt}")

    while True:
        try:
            raw = input(f"\n    {t('enter_number')}{C.DIM}[{default}]{C.RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return default
        if not raw:
            return default
        try:
            choice = int(raw)
            if 1 <= choice <= len(options):
                return choice
        except ValueError:
            pass
        print(f"    {C.RED}{t('invalid_choice')}{C.RESET}")


# ──────────────────────────────────────────────────────────────
# Skill writer — installs skill files to the filesystem
# ──────────────────────────────────────────────────────────────

class SkillWriter:

    @staticmethod
    def log(msg: str):
        """Append entry to the SkillForge log."""
        ts = datetime.now().isoformat()
        with open(LOG_FILE, "a") as f:
            f.write(f"{ts} {msg}\n")

    @classmethod
    def write_skill(cls, spec: SkillSpec) -> List[Path]:
        """Write skill files to all target paths. Returns list of created paths."""
        content = spec.build_skill_md()
        created = []

        for target_dir in spec.get_target_paths():
            # Check if exists
            if target_dir.exists():
                print(f"\n    {C.YELLOW}! {t('err_already_exists', name=spec.name, path=str(target_dir))}{C.RESET}")
                answer = input(f"    {t('err_overwrite')}").strip()
                if not is_yes(answer):
                    continue
                shutil.rmtree(target_dir)

            # Create directory structure
            target_dir.mkdir(parents=True, exist_ok=True)

            # Write SKILL.md
            (target_dir / "SKILL.md").write_text(content, encoding="utf-8")

            # Write scripts
            if spec.scripts:
                scripts_dir = target_dir / "scripts"
                scripts_dir.mkdir(exist_ok=True)
                for fname, fcontent in spec.scripts.items():
                    script_path = scripts_dir / fname
                    script_path.write_text(fcontent, encoding="utf-8")
                    # Make executable if it's a script
                    if fname.endswith((".py", ".sh", ".bash")):
                        script_path.chmod(0o755)

            # Write references
            if spec.references:
                refs_dir = target_dir / "references"
                refs_dir.mkdir(exist_ok=True)
                for fname, fcontent in spec.references.items():
                    (refs_dir / fname).write_text(fcontent, encoding="utf-8")

            cls.log(f"Created skill: {target_dir}")
            created.append(target_dir)

        return created


# ──────────────────────────────────────────────────────────────
# Skill lister — finds and displays installed skills
# ──────────────────────────────────────────────────────────────

class SkillLister:

    @staticmethod
    def find_all() -> List[Dict]:
        """Find all installed skills across all platforms and scopes."""
        results = []
        for platform, scopes in SKILL_PATHS.items():
            for scope, base_path in scopes.items():
                if not base_path.exists():
                    continue
                for d in sorted(base_path.iterdir()):
                    if not d.is_dir():
                        continue
                    skill_md = d / "SKILL.md"
                    if not skill_md.exists():
                        continue
                    try:
                        content = skill_md.read_text(encoding="utf-8")
                    except Exception:
                        continue

                    # Parse frontmatter
                    fm = {}
                    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
                    if match:
                        for line in match.group(1).split("\n"):
                            if ":" in line and not line.strip().endswith(":"):
                                k, _, v = line.partition(":")
                                fm[k.strip()] = v.strip().strip('"').strip("'")

                    # Count files
                    file_count = sum(1 for _ in d.rglob("*") if _.is_file())
                    total_size = sum(f.stat().st_size for f in d.rglob("*") if f.is_file())

                    results.append({
                        "name": fm.get("name", d.name),
                        "description": fm.get("description", ""),
                        "platform": platform,
                        "scope": scope,
                        "path": d,
                        "files": file_count,
                        "size_kb": round(total_size / 1024, 1),
                    })
        return results

    @classmethod
    def display(cls):
        """Display all installed skills in a formatted table."""
        skills = cls.find_all()
        print(f"\n  {C.BOLD}═══ {t('list_title')} ═══{C.RESET}\n")

        if not skills:
            print(f"    {C.DIM}{t('list_empty')}{C.RESET}")
            return

        print(f"    {C.BOLD}{'#':<4} {'Name':<22} {t('list_header_platform'):<14} "
              f"{t('list_header_scope'):<9} {'Files':<7} {'Size':<8} {'Description'}{C.RESET}")
        print(f"    {'─' * 100}")

        for i, s in enumerate(skills, 1):
            plat_color = C.CYAN if s["platform"] == "claude" else C.MAGENTA
            desc = (s["description"][:35] + "...") if len(s["description"]) > 35 else s["description"]
            print(f"    {C.WHITE}{i:<4}{C.RESET} "
                  f"{C.GREEN}{s['name']:<22}{C.RESET} "
                  f"{plat_color}{s['platform']:<14}{C.RESET} "
                  f"{C.DIM}{s['scope']:<9}{C.RESET} "
                  f"{s['files']:<7} "
                  f"{C.YELLOW}{s['size_kb']}KB{C.RESET}{'':>2} "
                  f"{C.DIM}{desc}{C.RESET}")

        print(f"\n    {C.DIM}Total: {len(skills)} skill(s){C.RESET}")
        return skills


# ──────────────────────────────────────────────────────────────
# Skill deleter
# ──────────────────────────────────────────────────────────────

class SkillDeleter:

    @staticmethod
    def delete_interactive():
        """Interactive skill deletion."""
        print(f"\n  {C.BOLD}{t('delete_title')}{C.RESET}\n")
        skills = SkillLister.find_all()
        if not skills:
            print(f"    {C.DIM}{t('list_empty')}{C.RESET}")
            return

        # Show skills
        for i, s in enumerate(skills, 1):
            print(f"    {C.WHITE}{i}{C.RESET}) {C.GREEN}{s['name']}{C.RESET} "
                  f"[{s['platform']} / {s['scope']}] — {C.DIM}{s['path']}{C.RESET}")

        name = input(f"\n  {t('delete_which')}").strip()
        if not name:
            print(f"    {C.DIM}{t('delete_cancelled')}{C.RESET}")
            return

        # Find matching skills (could be in multiple platforms)
        matches = [s for s in skills if s["name"] == name or s["path"].name == name]
        if not matches:
            print(f"    {C.RED}{t('delete_not_found', name=name)}{C.RESET}")
            return

        for s in matches:
            answer = input(f"    {t('ask_delete_confirm', name=s['name'], platform=s['platform'], scope=s['scope'])}")
            if is_yes(answer):
                shutil.rmtree(s["path"])
                SkillWriter.log(f"Deleted skill: {s['path']}")
                print(f"    {C.GREEN}✓ {t('delete_done', path=str(s['path']))}{C.RESET}")
            else:
                print(f"    {C.DIM}{t('delete_cancelled')}{C.RESET}")


# ──────────────────────────────────────────────────────────────
# Creation wizard — interactive step-by-step skill creation
# ──────────────────────────────────────────────────────────────

TOTAL_STEPS = 8


def run_wizard():
    """Run the interactive skill creation wizard."""
    spec = SkillSpec()

    print(f"\n  {C.BOLD}{C.CYAN}{t('wizard_start')}{C.RESET}\n")

    # ── Step 1: Name ──
    print(f"  {C.BLUE}{t('step', n=1, total=TOTAL_STEPS)}{C.RESET}")
    while True:
        name = prompt_text(t("ask_name"), hint=t("ask_name_hint"))
        err = validate_name(name)
        if err:
            print(f"    {C.RED}✗ {err}{C.RESET}")
            continue
        spec.name = name
        break

    # ── Step 2: Description ──
    print(f"\n  {C.BLUE}{t('step', n=2, total=TOTAL_STEPS)}{C.RESET}")
    while True:
        desc = prompt_text(t("ask_description"), hint=t("ask_description_hint"))
        err = validate_description(desc)
        if err:
            print(f"    {C.RED}✗ {err}{C.RESET}")
            continue
        spec.description = desc
        break

    # ── Step 3: Platform ──
    print(f"\n  {C.BLUE}{t('step', n=3, total=TOTAL_STEPS)}{C.RESET}")
    choice = prompt_choice(t("ask_platform"), [
        t("platform_both"),
        t("platform_claude"),
        t("platform_opencode"),
    ], default=1)
    spec.platform = ["both", "claude", "opencode"][choice - 1]

    # ── Step 4: Scope ──
    print(f"\n  {C.BLUE}{t('step', n=4, total=TOTAL_STEPS)}{C.RESET}")
    choice = prompt_choice(t("ask_scope"), [
        t("scope_global"),
        t("scope_project"),
    ], default=1)
    spec.scope = ["global", "project"][choice - 1]

    # ── Step 5: Invocation control ──
    print(f"\n  {C.BLUE}{t('step', n=5, total=TOTAL_STEPS)}{C.RESET}")
    choice = prompt_choice(t("ask_invocation"), [
        t("invocation_both"),
        t("invocation_user"),
        t("invocation_model"),
    ], default=1)
    spec.invocation = ["both", "user", "model"][choice - 1]

    # ── Step 6: Allowed tools (optional) ──
    print(f"\n  {C.BLUE}{t('step', n=6, total=TOTAL_STEPS)}{C.RESET}")
    tools = prompt_text(t("ask_allowed_tools"), hint=t("ask_allowed_tools_hint"))
    spec.allowed_tools = tools

    # ── Step 7: Instructions ──
    print(f"\n  {C.BLUE}{t('step', n=7, total=TOTAL_STEPS)}{C.RESET}")
    while True:
        instructions = prompt_multiline(
            t("ask_instructions"),
            hint=t("ask_instructions_hint"),
            hint2=t("ask_instructions_hint2"),
        )
        if not instructions.strip():
            print(f"    {C.RED}✗ {t('err_instructions_empty')}{C.RESET}")
            continue
        spec.instructions = instructions
        break

    # ── Step 8: Scripts & References (optional) ──
    print(f"\n  {C.BLUE}{t('step', n=8, total=TOTAL_STEPS)}{C.RESET}")

    # Scripts
    add_scripts = input(f"  {t('ask_add_scripts')}").strip()
    if is_yes(add_scripts):
        while True:
            sname = input(f"    {t('ask_script_name')}").strip()
            if not sname:
                break
            print(f"    {t('ask_script_content')}")
            slines = []
            try:
                while True:
                    line = input(f"      {C.DIM}│{C.RESET} ")
                    if line == "" and slines and slines[-1] == "":
                        slines.pop()
                        break
                    slines.append(line)
            except (EOFError, KeyboardInterrupt):
                pass
            spec.scripts[sname] = "\n".join(slines)
            print(f"    {C.GREEN}✓ {sname} ({len(slines)} lines){C.RESET}")

            more = input(f"    {t('ask_add_more_scripts')}").strip()
            if not is_yes(more):
                break

    # References
    add_refs = input(f"\n  {t('ask_add_references')}").strip()
    if is_yes(add_refs):
        while True:
            rname = input(f"    {t('ask_ref_name')}").strip()
            if not rname:
                break
            print(f"    {t('ask_ref_content')}")
            rlines = []
            try:
                while True:
                    line = input(f"      {C.DIM}│{C.RESET} ")
                    if line == "" and rlines and rlines[-1] == "":
                        rlines.pop()
                        break
                    rlines.append(line)
            except (EOFError, KeyboardInterrupt):
                pass
            spec.references[rname] = "\n".join(rlines)
            print(f"    {C.GREEN}✓ {rname} ({len(rlines)} lines){C.RESET}")

            more = input(f"    {t('ask_add_more_refs')}").strip()
            if not is_yes(more):
                break

    # ── Preview ──
    print(f"\n  {C.BOLD}{C.CYAN}{t('preview_title')}{C.RESET}\n")

    # Tree
    print(f"  {C.BOLD}{t('preview_tree')}{C.RESET}")
    for line in spec.preview_tree():
        print(f"    {C.DIM}{line}{C.RESET}")

    # Installation paths
    print(f"\n  {C.BOLD}{t('preview_install')}{C.RESET}")
    for p in spec.get_target_paths():
        print(f"    {C.CYAN}→ {p}{C.RESET}")

    # SKILL.md content
    print(f"\n  {C.BOLD}{t('preview_content')}{C.RESET}")
    content = spec.build_skill_md()
    for line in content.split("\n")[:30]:
        print(f"    {C.DIM}{line}{C.RESET}")
    remaining = content.count("\n") - 30
    if remaining > 0:
        print(f"    {C.DIM}... (+{remaining} lines){C.RESET}")

    # ── Confirm ──
    print()
    confirm = input(f"  {C.BOLD}{t('ask_confirm')}{C.RESET}").strip()
    if confirm and confirm.lower() in ("n", "no"):
        print(f"\n  {C.DIM}{t('delete_cancelled')}{C.RESET}")
        return

    # ── Write ──
    created = SkillWriter.write_skill(spec)

    if created:
        print(f"\n  {C.BOLD}{C.GREEN}{t('wizard_complete')}{C.RESET}\n")
        for p in created:
            print(f"    {C.GREEN}✓ {t('created_at', path=str(p))}{C.RESET}")

        if spec.platform == "both":
            print(f"\n    {C.CYAN}{t('installed_both')}{C.RESET}")
        elif spec.platform == "claude":
            print(f"\n    {C.CYAN}{t('installed_claude')}{C.RESET}")
        else:
            print(f"\n    {C.CYAN}{t('installed_opencode')}{C.RESET}")

        print(f"    {C.DIM}{t('invoke_hint', name=spec.name)}{C.RESET}")


# ──────────────────────────────────────────────────────────────
# Display helpers
# ──────────────────────────────────────────────────────────────

def print_banner():
    print(f"""
{C.CYAN}╔══════════════════════════════════════════════════════════════╗
║      {C.BOLD}{t('banner_title')}{C.RESET}{C.CYAN}  ║
║          {t('banner_sub')}                ║
╚══════════════════════════════════════════════════════════════╝{C.RESET}
""")


# ──────────────────────────────────────────────────────────────
# Interactive main menu
# ──────────────────────────────────────────────────────────────

def interactive_mode():
    """Main interactive menu loop."""
    print_banner()

    while True:
        print(f"\n{C.BOLD}{t('menu_title')}{C.RESET}\n")
        print(f"  {C.WHITE}1{C.RESET}) {t('menu_1')}")
        print(f"  {C.WHITE}2{C.RESET}) {t('menu_2')}")
        print(f"  {C.WHITE}3{C.RESET}) {t('menu_3')}")
        print(f"  {C.WHITE}0{C.RESET}) {t('menu_0')}")

        try:
            ch = input(f"\n{C.BOLD}>{C.RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{C.DIM}{t('goodbye')}{C.RESET}")
            break

        if ch == "1":
            run_wizard()
        elif ch == "2":
            SkillLister.display()
        elif ch == "3":
            SkillDeleter.delete_interactive()
        elif ch == "0":
            print(f"\n{C.DIM}{t('goodbye')}{C.RESET}")
            break


# ──────────────────────────────────────────────────────────────
# CLI entry point
# ──────────────────────────────────────────────────────────────

def main():
    global _LANG

    p = argparse.ArgumentParser(
        description="SkillForge — Create skills for Claude Code, OpenCode, or both",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    # Interactive wizard (English)
  %(prog)s --lang es          # Interactive wizard (Spanish)
  %(prog)s --list             # List all installed skills
  %(prog)s --no-color         # Disable terminal colors
        """
    )

    p.add_argument("--lang", choices=["en", "es"], default="en",
                   help="UI language: en (default) or es")
    p.add_argument("--list", action="store_true",
                   help="List all installed skills and exit")
    p.add_argument("--no-color", action="store_true",
                   help="Disable terminal colors")

    args = p.parse_args()

    _LANG = args.lang

    if args.no_color:
        C.disable()

    if args.list:
        print_banner()
        SkillLister.display()
        return

    interactive_mode()


if __name__ == "__main__":
    main()
