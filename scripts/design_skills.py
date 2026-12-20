"""Install and verify the separate upstream design skills used by tfactory."""

import argparse
import hashlib
import json
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY_START = "<!-- tfactory-design:start -->"
POLICY_END = "<!-- tfactory-design:end -->"


def sources(root=ROOT):
    return json.loads((root / "tools/design/UPSTREAM.json").read_text())["sources"]


def skills(root=ROOT):
    return [
        (skill["name"], (root / skill["path"]).parent)
        for source in sources(root)
        for skill in source["skills"]
    ]


def verify(root=ROOT):
    count = 0
    for source in sources(root):
        expected = source["files"]
        local_paths = source["local_paths"]
        if set(local_paths) != set(expected):
            raise SystemExit(f"Source path mapping differs: {source['id']}")
        for relative, expected_hash in expected.items():
            path = root / local_paths[relative]
            if not path.is_file() and not path.is_symlink():
                raise SystemExit(f"Missing upstream file: {path}")
            data = os.readlink(path).encode() if path.is_symlink() else path.read_bytes()
            if hashlib.sha256(data).hexdigest() != expected_hash:
                raise SystemExit(f"Upstream file changed: {path}")
            count += 1
    for name, directory in skills(root):
        if directory != root / "skills" / name:
            raise SystemExit(f"Design skill must live directly in skills/{name}")
        if not (directory / "SKILL.md").is_file():
            raise SystemExit(f"Missing skill: {name}")
    print(f"Design sources: {count} original files verified, {len(skills(root))} skills")


def update_policy_file(path, instruction):
    content = path.read_text() if path.exists() else ""
    block = f"{POLICY_START}\n{instruction}\n{POLICY_END}"
    if POLICY_START in content:
        start = content.index(POLICY_START)
        end = content.index(POLICY_END, start) + len(POLICY_END)
        content = content[:start] + block + content[end:]
    else:
        content = content.rstrip() + ("\n\n" if content.strip() else "") + block + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def install_policy(link, home=None, root=ROOT):
    home = home or Path.home()
    link(root / "DESIGN-STACK.md", home / ".agents/design-stack.md", required=True)
    instruction = (
        "For website or interface design, redesign, styling, UX copy, 3D asset work, or visual review, "
        f"you must read and follow `{home}/.agents/design-stack.md` before starting. "
        "The separate skills and reference library it names are mandatory, even when not named by the user. "
        "Name the skills and chosen design reference in the first design progress update."
    )
    codex_home = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    claude_home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude")
    for path in [home / "AGENTS.md", codex_home / "AGENTS.md", claude_home / "CLAUDE.md"]:
        update_policy_file(path, instruction)
    cursor = home / ".cursor/rules/tfactory-design.mdc"
    cursor.parent.mkdir(parents=True, exist_ok=True)
    cursor.write_text(
        "---\ndescription: Mandatory tfactory design skills\nalwaysApply: true\n---\n\n"
        + instruction + "\n"
    )


def check_installed(home=None, root=ROOT):
    home = home or Path.home()
    locations = [
        home / ".agents/skills",
        Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills",
        Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude") / "skills",
        home / ".cursor/skills",
        home / ".gemini/config/skills",
    ]
    for name, directory in skills(root):
        for location in locations:
            installed = location / name
            if not installed.is_symlink() or installed.resolve() != directory.resolve():
                raise SystemExit(f"Missing or wrong design skill link: {installed}")
    policy = home / ".agents/design-stack.md"
    if not policy.is_file() or policy.resolve() != (root / "DESIGN-STACK.md").resolve():
        raise SystemExit(f"Missing design policy: {policy}")
    for path in [home / "AGENTS.md", locations[1].parent / "AGENTS.md", locations[2].parent / "CLAUDE.md"]:
        if POLICY_START not in path.read_text():
            raise SystemExit(f"Missing mandatory design instruction: {path}")
    cursor = home / ".cursor/rules/tfactory-design.mdc"
    if not cursor.is_file() or "alwaysApply: true" not in cursor.read_text():
        raise SystemExit(f"Missing mandatory Cursor design rule: {cursor}")
    print(f"Design installation: all {len(skills(root))} skills linked for shared, Codex, Claude Code, Cursor, and Gemini use")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", action="store_true", help="Also check active skill links and rules")
    args = parser.parse_args()
    verify()
    if args.installed:
        check_installed()
