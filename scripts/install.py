import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from design_skills import install_policy, verify

ROOT = Path(__file__).resolve().parents[1]
GRAMMARS = "go java javascript python rust tsx typescript".split()


def stale(destination):
    """A link that points nowhere, or to an old location inside this checkout."""
    if not destination.is_symlink():
        return False
    pointed = Path(os.readlink(destination))
    pointed = pointed if pointed.is_absolute() else destination.parent / pointed
    return not destination.exists() or ROOT in pointed.parents and not pointed.exists()


def link(target, destination, *, required=False, create=True):
    if stale(destination):
        if not create:
            return True
        destination.unlink()
    if destination.is_symlink() or destination.exists():
        if destination.resolve() != target.resolve():
            message = f"Keep existing {destination}; it does not point to {target}"
            if required:
                raise SystemExit(message)
            if create:
                print(message, file=sys.stderr)
            return False
    elif create:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.symlink_to(target)
    return True


def run(*command):
    subprocess.run(command, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description="Install tfactory skills and tools")
    parser.add_argument("--links-only", action="store_true", help="Install links and design rules without reinstalling dependencies")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        raise SystemExit("Install Python 3.11 or newer and run make install again.")
    if not args.links_only and not shutil.which("npm"):
        raise SystemExit("Install Node.js with npm and run make install again.")

    home = Path.home()
    shared = home / ".agents/skills"
    agents = [
        Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude") / "skills",
        Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills",
        home / ".cursor/skills",
        home / ".gemini/config/skills",
    ]
    verify()
    skills = [(path.parent.name, path.parent) for path in sorted((ROOT / "skills").glob("*/SKILL.md"))]
    for name, skill in skills:
        link(skill, shared / name, required=True, create=False)
    link(ROOT / "tools", home / ".agents/tools", required=True, create=False)

    python = ROOT / ".venv/bin/python"
    tools = ROOT / "tools"
    if not args.links_only:
        if not python.is_file():
            run(sys.executable, "-m", "venv", ROOT / ".venv")
        run(python, "-m", "pip", "install", "-r", ROOT / "requirements.txt",
            "-e", tools / "crapper", "-e", tools / "mutator")
        run(python, "-c", "import sys; from tree_sitter_language_pack import download; download(sys.argv[1:])", *GRAMMARS)
        run("npm", "ci", "--prefix", tools / "lane")
        run("npm", "ci", "--prefix", tools / "design")

    for name, skill in skills:
        canonical = shared / name
        link(skill, canonical, required=True)
        for agent in agents:
            link(canonical, agent / name)

    install_policy(link)

    link(tools, home / ".agents/tools", required=True)

    bin_dir = home / ".local/bin"
    commands = {
        "crapper": python.with_name("crapper"),
        "mutator": python.with_name("mutator"),
        "harden": ROOT / "tools/harden",
        "lane": ROOT / "tools/lane/lane",
        "playwright-cli": ROOT / "tools/design/node_modules/.bin/playwright-cli",
    }
    for command, target in commands.items():
        link(target, bin_dir / command)
    print(f"Installed {len(skills)} skills for Claude Code, Codex, Cursor and Gemini, and the tools at ~/.agents/tools.")
    if str(bin_dir) not in os.get_exec_path():
        print(f"For short commands, add {bin_dir} to PATH.")


if __name__ == "__main__":
    main()
