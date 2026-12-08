#!/usr/bin/env python3
"""Proof gate: checks the before and after proof, builds the comparison images,
and checks they reached Jira and GitHub. Proof cannot be skipped unless the user
says so, and then the skip is written down in SKIPPED-BY-USER.txt.

  proof.py gate before  <KEY> [--dir .scratch]
  proof.py gate after   <KEY> [--dir .scratch] [--allow-identical NAME ...]
  proof.py compare      <KEY> [--dir .scratch]
  proof.py attach       <KEY> [--dir .scratch]      upload the comparison images and logs to the Jira ticket
  proof.py verify       <KEY> --pr <org/repo#number> [--pr ...] [--dir .scratch]

Layout, under <dir>/<KEY>-evidence/:
  before/   screenshots and logs taken while the bug happens (never overwritten)
  after/    the same steps, same file names, after the fix
  compare/  one side-by-side image per step, kept apart by result: changed/ and unchanged/
            (and pending/ while the after shot is missing), plus index.md (Changed first,
            then Unchanged, as expected) and compare.md

Every shot must prove something. Through pair.py, each gate also fails a shot whose
'looking at' line (its purpose) is generic or repeats another step's, whose file name is
not NN-<words>.png with NN the step number, that matches another step's shot in the same
set (before/ or after/, byte for byte or with no change pair.py can see), or that belongs
to no step. Each gate prints a table of its set: step, file, purpose and what changed
since the previous shot. Only a reason recorded with `pair.py item <KEY> N
--allow-duplicate|--allow-generic|--allow-name "<why>"` lets a shot through.

A step whose screen must stay the same says so with `pair.py item <KEY> N --expect no-change
--why-no-change "<why>"`. The after gate then passes an identical before and after shot for
that step and prints NO CHANGE (expected). It fails the step if the screen did change.

A shot under 600x300 or 5,000 bytes fails as too small to be a real screenshot. A
deliberate crop or zoom passes when its step's 'looking at' line says it is a crop or
zoom and a reason is recorded with `pair.py item <KEY> N --allow-small "<why>"`.
A shot that cannot be opened fails, and the gate leaves it out of the comparisons.

Exit code 0 means PASS. Any FAIL line means the work does not move on.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

runtime = Path(__file__).resolve().parents[1] / ".venv"
if __name__ == "__main__" and (runtime / "bin/python").is_file() and Path(sys.prefix) != runtime:
    os.execv(runtime / "bin/python", [str(runtime / "bin/python"), "-I", __file__, *sys.argv[1:]])

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
LOG_EXT = {".txt", ".log"}
MIN_IMAGE_BYTES = 5_000
SIGNATURES = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"RIFF")


def evidence_dir(args):
    return Path(args.dir) / f"{args.key}-evidence"


def repro_file(args):
    return Path(args.dir) / f"{args.key}-repro.md"


class Report:
    def __init__(self):
        self.failures = []
        self.bad_files = []  # pictures check_image failed, so pair.py's line about them is not repeated

    def ok(self, text):
        print(f"ok    {text}")

    def fail(self, text):
        self.failures.append(text)
        print(f"FAIL  {text}")

    def pair_problem(self, text):
        """A FAIL line from pair.py, unless it repeats check_image's verdict on a file that cannot be opened."""
        if not any(text.startswith(f"{p.parent.name}/{p.name} cannot be opened") for p in self.bad_files):
            self.fail(text)

    def finish(self, label):
        if self.failures:
            print(f"\n{label}: FAIL ({len(self.failures)} problem{'s' if len(self.failures) != 1 else ''}). Do not move on. Fix these first.")
            return 1
        print(f"\n{label}: PASS")
        return 0


def skipped_by_user(args):
    note = evidence_dir(args) / "SKIPPED-BY-USER.txt"
    return note.exists() and note.read_text().strip()


def images_in(folder):
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in IMAGE_EXT) if folder.is_dir() else []


def compare_images(args):
    """The comparison pictures in the order a reviewer reads them: changed/, then unchanged/, then
    any flat compare/ pictures from an older run. pending/ (a left half with no after shot yet) is not published."""
    base = evidence_dir(args) / "compare"
    return [p for name in ("changed", "unchanged", None) for p in images_in(base / name if name else base)]


def logs_in(folder):
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in LOG_EXT) if folder.is_dir() else []


def steps_by_file(args):
    """{file name without extension: step} from <KEY>-proof.json, or {} before pair.py init."""
    path = Path(args.dir) / f"{args.key}-proof.json"
    try:
        return {item["step"]: item for item in json.loads(path.read_text()).get("items", [])}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def small_hint(key, item):
    """How a deliberate crop or zoom gets through the size floor."""
    if not item:
        return (f". If it is a deliberate crop or zoom, add it as a step, say so in its 'looking at' line "
                f"and record why with pair.py item {key} <N> --allow-small \"<why>\"")
    if item.get("allow_small"):
        return (f". Step {item['n']} has an --allow-small reason, but its 'looking at' line does not say it is a crop or zoom. "
                f"Say so with pair.py item {key} {item['n']} --looking-at")
    return (f". If it is a deliberate crop or zoom, say so in step {item['n']}'s 'looking at' line "
            f"and record why with pair.py item {key} {item['n']} --allow-small \"<why>\"")


def check_image(path, report, key=None, item=None):
    """True when the picture is a real screenshot. A crop or zoom may be smaller when its step
    allows it (pair.py small_allowed)."""
    small_ok = load_pair().small_allowed(item)
    data = path.read_bytes()
    if len(data) < MIN_IMAGE_BYTES and not small_ok:
        report.bad_files.append(path)
        hint = small_hint(key, item) if data.startswith(SIGNATURES) else ""
        report.fail(f"{path.name} is only {len(data)} bytes, too small to be a real screenshot{hint}")
        return False
    if not data.startswith(SIGNATURES):
        report.bad_files.append(path)
        report.fail(f"{path.name} is not a PNG, JPEG or WebP image")
        return False
    try:
        from PIL import Image

        with Image.open(path) as img:
            img.load()  # fully decode, so a truncated or corrupt file fails here
            if (img.width < 600 or img.height < 300) and not small_ok:
                report.fail(f"{path.name} is {img.width}x{img.height}, too small to be a real screenshot{small_hint(key, item)}")
                return False
            low, high = img.convert("L").getextrema()
            if low == high:
                report.fail(f"{path.name} is one flat colour (blank screenshot)")
                return False
    except ImportError:
        pass
    except Exception as err:  # unreadable image
        report.bad_files.append(path)
        report.fail(f"{path.name} cannot be opened: {err}")
        return False
    return True


def parse_repro(args, report):
    """Returns (result, method_ok, step_files) from <KEY>-repro.md."""
    path = repro_file(args)
    if not path.exists():
        report.fail(f"{path} is missing. Write the repro steps first (reproduce step 1)")
        return None, [], []
    lines = path.read_text().splitlines()
    first = lines[0].strip() if lines else ""
    match = re.match(r"Reproduced:\s*(.+)", first)
    result = match.group(1).strip().lower() if match else None
    head = "\n".join(lines[:10])
    env = re.search(r"^Live environment:\s*(.+)$", head, re.M)
    if not env or "<" in env.group(1):
        report.fail("the repro file has no 'Live environment:' line naming the lane, Docker stack or dev environment")
    else:
        report.ok(f"live environment: {env.group(1).strip()[:90]}")
    method = re.search(r"^Method:\s*(.+)$", head, re.M)
    if not method or "<" in method.group(1):
        report.fail("the repro file has no 'Method:' line (visible Chrome, Docker lane, or a script with the reason)")
    elif re.search(r"headless|script|background", method.group(1), re.I) and "because" not in method.group(1).lower():
        report.fail("Method says a script or headless run but gives no reason. Use visible Chrome or Docker, or write 'because ...'")
    else:
        report.ok(f"method: {method.group(1).strip()[:90]}")
    steps = []
    for line in lines:
        row = re.match(r"^\|\s*(\d+)\s*\|.*\|\s*([^|]+?)\s*\|\s*$", line)
        if row:
            steps.append(row.group(2).strip().strip("`"))
    return result, method, steps


def gate_before(args):
    report = Report()
    if skipped_by_user(args):
        print("Proof was skipped at the user's request:", (evidence_dir(args) / "SKIPPED-BY-USER.txt").read_text().strip())
        return 0
    result, _, steps = parse_repro(args, report)
    if result is None:
        report.fail("the first line of the repro file must be 'Reproduced: yes' (or 'not a bug')")
    elif result in ("yes", "not a bug"):
        report.ok(f"Reproduced: {result}")
    else:
        report.fail(f"Reproduced: {result}. The bug has not happened in the live environment, so nothing moves forward. Say what blocks it and resolve that")
    before = evidence_dir(args) / "before"
    if not steps:
        report.fail("the repro file has no numbered step rows with a proof file name in the last column")
    items = steps_by_file(args)
    for name in steps:
        target = before / name
        if not target.exists():
            report.fail(f"before/{name} is missing")
        elif target.suffix.lower() in IMAGE_EXT and check_image(target, report, args.key, items.get(target.stem)):
            report.ok(f"before/{name}")
    if result == "yes" and not logs_in(before):
        report.fail("before/ has no log file (.txt or .log) for the failing action")
    elif result == "yes":
        report.ok(f"{len(logs_in(before))} log file(s) in before/")
    for problem in load_pair().problems_before(pair_args(args, "before")):
        report.pair_problem(problem)
    show_shots(args, "before")
    return report.finish("before gate")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def gate_after(args):
    report = Report()
    if skipped_by_user(args):
        print("Proof was skipped at the user's request:", (evidence_dir(args) / "SKIPPED-BY-USER.txt").read_text().strip())
        return 0
    print("-- the before side")
    if gate_before(args) != 0:
        report.fail("the before gate does not pass, so there is nothing to compare against")
        return report.finish("after gate")
    print("-- the after side")
    before, after = evidence_dir(args) / "before", evidence_dir(args) / "after"
    allowed = set(args.allow_identical or [])
    items = steps_by_file(args)
    for shot in images_in(before):
        twin = load_pair().find_image(after, shot.stem)
        if twin is None:
            report.fail(f"after/{shot.stem}.* is missing. Take it with the same steps and the same file name")
            continue
        if not check_image(twin, report, args.key, items.get(twin.stem)):
            continue
        step = items.get(twin.stem)
        if digest(shot) == digest(twin) and load_pair().expectation(step) == "no-change":
            report.ok(f"after/{shot.name} (NO CHANGE, expected: {load_pair().no_change_reason(step)})")
        elif digest(shot) == digest(twin) and shot.name not in allowed:
            report.fail(f"after/{shot.name} is identical to the before image, so it proves nothing. Check the fix is running, or pass --allow-identical {shot.name}")
        else:
            report.ok(f"after/{shot.name}")
    if not logs_in(after):
        report.fail("after/ has no log file (.txt or .log) for the same action")
    for problem in load_pair().problems_after(pair_args(args)):
        report.pair_problem(problem)
    show_shots(args, "after")
    return report.finish("after gate")


def show_shots(args, stage):
    """Prints the table of one set's shots, so a reviewer sees at once which shots change nothing."""
    pair = load_pair()
    lines = pair.shot_table(pair_args(args, stage), stage)
    if lines:
        print()
        print("\n".join(lines))
    if stage == "after" and pair.manifest_path(pair_args(args, stage)).exists():
        print()
        print("\n".join(pair.group_lines(pair_args(args, stage), pair.load(pair_args(args, stage)))))


_pair = None


def load_pair():
    """Load pair.py, which sits next to this script in tools/. Loaded once, so every check in
    one gate run shares pair.py's image cache."""
    global _pair
    if _pair is not None:
        return _pair
    for base in (Path(__file__), Path(__file__).resolve()):
        path = base.with_name("pair.py")
        if path.exists():
            spec = importlib.util.spec_from_file_location("pair", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            _pair = module
            return module
    sys.exit("pair.py is missing next to proof.py in tools/")


def pair_args(args, stage="after"):
    return argparse.Namespace(key=args.key, dir=args.dir, stage=stage)


def compare(args):
    """Builds the annotated before and after pictures with the proof skill's pair.py."""
    return load_pair().cmd_render(pair_args(args))


def load_jira():
    path = Path(__file__).with_name("jira-attach.py")
    spec = importlib.util.spec_from_file_location("jira_attach", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def attach(args):
    report = Report()
    root_dir = evidence_dir(args)
    uploads = [(p, p.name) for p in compare_images(args)]  # changed first, then unchanged
    for stage in ("before", "after"):
        uploads += [(p, f"{stage}-{p.name}") for p in logs_in(root_dir / stage)]
    if not uploads:
        report.fail("nothing to attach. Run: proof.py compare " + args.key)
        return report.finish("attach")
    jira = load_jira()
    cfg = jira.settings()
    data = jira.call(cfg, f"/rest/api/3/issue/{args.key}?fields=attachment")
    have = {a["filename"] for a in data["fields"].get("attachment", [])}
    for path, name in uploads:
        if name in have:
            report.ok(f"{name} already on {args.key}")
            continue
        jira.attach(cfg, args.key, path, name=name)
        report.ok(f"attached {name}")
    return report.finish("attach")


def verify(args):
    report = Report()
    if skipped_by_user(args):
        print("Proof was skipped at the user's request:", (evidence_dir(args) / "SKIPPED-BY-USER.txt").read_text().strip())
        return 0
    names = [p.name for p in compare_images(args)]
    if not names:
        report.fail("compare/ has no images. Run: proof.py compare " + args.key)
        return report.finish("publish check")
    print("-- Jira")
    jira = load_jira()
    cfg = jira.settings()
    data = jira.call(cfg, f"/rest/api/3/issue/{args.key}?fields=attachment")
    attached = {a["filename"] for a in data["fields"].get("attachment", [])}
    for name in names:
        report.ok(f"Jira has {name}") if name in attached else report.fail(f"{name} is not attached to {args.key}. Run: jira-attach.py {args.key} <file>")
    print("-- GitHub")
    if not args.pr:
        report.fail("no --pr given. Check every PR: --pr <org/repo#number>")
    for ref in args.pr or []:
        repo, _, number = ref.partition("#")
        body = subprocess.run(
            ["gh", "pr", "view", number, "-R", repo, "--json", "body", "-q", ".body"],
            capture_output=True, text=True,
        )
        if body.returncode != 0:
            report.fail(f"could not read {ref}: {body.stderr.strip()[:100]}")
            continue
        for name in names:
            report.ok(f"{ref} shows {name}") if name in body.stdout else report.fail(f"{ref} does not show {name} in its description")
    return report.finish("publish check")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    gate = sub.add_parser("gate")
    gate.add_argument("stage", choices=["before", "after"])
    gate.add_argument("key")
    gate.add_argument("--dir", default=".scratch")
    gate.add_argument("--allow-identical", nargs="*")
    for name in ("compare", "attach", "verify"):
        sp = sub.add_parser(name)
        sp.add_argument("key")
        sp.add_argument("--dir", default=".scratch")
        if name == "verify":
            sp.add_argument("--pr", action="append")
    args = ap.parse_args()
    if args.cmd == "gate":
        code = gate_before(args) if args.stage == "before" else gate_after(args)
    else:
        code = {"compare": compare, "attach": attach, "verify": verify}[args.cmd](args)
    sys.exit(code)


if __name__ == "__main__":
    main()
