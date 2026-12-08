# Mandatory tfactory design stack

Use this stack for website and interface design, redesign, styling, UX copy, 3D asset work, and visual review. It has five separate skill entries. Four are original upstream skills, and one opens the unchanged reference library. This policy connects them without replacing or rewriting the originals.

Before starting design work, read the five `SKILL.md` files below and the reference library's index. Use each source at its stage. The user's brief, product facts, existing design system, and host tool instructions stay authoritative. Default to minimal layouts and plain copy, as the user requested.

| Source | Required use | Skill entry |
|---|---|---|
| Taste | Design direction, layout, copy, and implementation of websites. For a narrow change, apply its relevant guidance within the existing product system. | [design-taste-frontend](skills/design-taste-frontend/SKILL.md) |
| awesome-design-md | Before choosing a visual direction, read the index and at least one relevant `DESIGN.md`. Record which reference informed the work. Reuse an existing project system when present. | [awesome-design-md](skills/awesome-design-md/SKILL.md), [library](tools/design/awesome-design-md/README.md) |
| img2threejs | Follow its staged reconstruction and evidence gates when the requested design includes image-to-3D or procedural Three.js assets. Assess applicability on every design task. | [img2threejs](skills/img2threejs/SKILL.md) |
| Impeccable design polish | Audit and polish the existing result before completing a build. On review-only requests, audit and report within that scope. | [impeccable-design-polish](skills/impeccable-design-polish/SKILL.md) |
| Playwright CLI | Verify web layouts, interaction states, keyboard use, responsive behaviour, and the console before calling a web design complete. Apply its verification method through the browser tools the host permits. | [playwright-cli](skills/playwright-cli/SKILL.md) |

## Apply the stack

1. Read the brief and existing project rules. Inspect the actual UI, reusable components, theme, content, and assets. Choose a relevant library reference before making visual decisions. Name the skills being applied and the selected reference in the first design progress update.
2. Use Taste and the chosen reference to plan and implement within the requested scope. Preserve known product facts. Keep copy concrete, useful, and free of unsupported claims. Apply the installed Unslop rules to written copy.
3. For a requested 3D asset, use img2threejs and its local state, spec, pass, and evidence gates. A task without 3D records img2threejs as not applicable. Adding an unrequested 3D feature is outside the task.
4. Run Impeccable design polish on the result. Fix issues within an authorised build. Review-only work reports findings without edits. Plan-only work records this pass as pending because there is no built result yet.
5. Verify the running web result using the Playwright skill's checks and permitted browser tools. For browser work in T3 Code, follow the host's preview-tool priority. For native apps, use the host's device tools. Do not change browser or device tools to bypass host rules. A missing runtime or unavailable browser is an unverified check, never a pass.
6. In the task's existing notes or final report, record all five sources as used, pending, blocked, or not applicable, with a concrete reason and evidence. Include the chosen `DESIGN.md`, the polish findings, and verification results. Keep tfactory's existing proof and QA checks.

The stack is mandatory within the user's requested scope. Plan-only, copy-only, review-only, and static screens do not require new functionality to exercise a specialist skill. Respect reduced motion and accessibility while following the requested minimal direction.

## Installed locations

All five skill entries live directly in `skills/<skill-name>/SKILL.md`. The four upstream skills keep their original contents and supporting folders. The local `awesome-design-md` entry is a short entry point, because upstream supplies no `SKILL.md`. Its reference files stay separate under `tools/design/awesome-design-md/`. The library, source licences, installation records, and file mappings live under `tools/design/`. `tools/design/UPSTREAM.json` pins source commits and records original-file hashes. Keep tfactory-specific policy in this file.

The shared skill links are:

- `~/.agents/skills/awesome-design-md`
- `~/.agents/skills/design-taste-frontend`
- `~/.agents/skills/img2threejs`
- `~/.agents/skills/impeccable-design-polish`
- `~/.agents/skills/playwright-cli`

Claude Code, Codex, and Cursor each link to those same originals. `~/.agents/design-stack.md` points to this policy.

## Runtime checks

The Playwright CLI dependency is installed in `tools/design/` with its version pinned in the package lock. `playwright-cli` is linked into `~/.local/bin`. Taste needs Node.js 22 or newer and Chrome, Edge, or Chromium. img2threejs's core gates use Python 3.10 or newer and the standard library. Its optional domain plugins have their own access and setup requirements and are installed only for work that needs them.

Run `make install` to install skills, rules, and dependencies on another machine. Run `python3 scripts/install.py --links-only` to repair links after moving the checkout without reinstalling dependencies. Run `make check` to verify source hashes, active skill links, CLI availability, and tfactory's existing checks.
