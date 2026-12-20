import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import design_skills
import install


class DesignInstallTests(unittest.TestCase):
    def test_main_installs_design_skills_from_the_standard_skill_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'checkout'
            home = Path(folder) / 'home'
            names = ['awesome-design-md', 'design-taste-frontend', 'img2threejs',
                     'impeccable-design-polish', 'playwright-cli', 'blueprint']
            for name in names:
                skill = root / 'skills' / name
                skill.mkdir(parents=True)
                (skill / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: Example skill\n---\n')
            (root / 'tools').mkdir()
            (root / 'DESIGN-STACK.md').write_text('The selected design policy.\n')
            with patch.object(install, 'ROOT', root), \
                 patch.object(Path, 'home', return_value=home), \
                 patch.object(install, 'verify'), \
                 patch.object(install, 'run', side_effect=AssertionError('Dependencies ran in links-only mode')), \
                 patch.object(install, 'install_policy', side_effect=lambda link: design_skills.install_policy(link, home=home, root=root)), \
                 patch.object(sys, 'argv', ['install.py', '--links-only']), \
                 patch.dict(os.environ, {'CODEX_HOME': str(home / '.codex'), 'CLAUDE_CONFIG_DIR': str(home / '.claude')}), \
                 contextlib.redirect_stdout(io.StringIO()):
                install.main()
            for location in ['.agents', '.codex', '.claude', '.cursor', '.gemini/config']:
                for name in names:
                    installed = home / location / 'skills' / name
                    self.assertEqual(installed.resolve(), (root / 'skills' / name).resolve())
                    self.assertEqual((installed / 'SKILL.md').read_bytes(), (root / 'skills' / name / 'SKILL.md').read_bytes())

    def test_modified_upstream_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'skills/original'
            source.mkdir(parents=True)
            content = b'---\nname: original\ndescription: An upstream skill\n---\n'
            (source / 'SKILL.md').write_bytes(content)
            manifest = {'sources': [{
                'id': 'example',
                'skills': [{'name': 'original', 'path': 'skills/original/SKILL.md'}],
                'files': {'SKILL.md': hashlib.sha256(content).hexdigest()},
                'local_paths': {'SKILL.md': 'skills/original/SKILL.md'},
            }]}
            (root / 'tools/design').mkdir(parents=True)
            (root / 'tools/design/UPSTREAM.json').write_text(json.dumps(manifest))
            with contextlib.redirect_stdout(io.StringIO()):
                design_skills.verify(root)
            (source / 'SKILL.md').write_bytes(content + b'Changed by accident\n')
            with self.assertRaisesRegex(SystemExit, 'Upstream file changed'):
                design_skills.verify(root)

    def test_policy_install_preserves_user_rules_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder) / 'home'
            root = Path(folder) / 'checkout'
            home.mkdir()
            (home / 'AGENTS.md').write_text('Keep the user\'s existing rule.\n')
            root.mkdir(parents=True)
            (root / 'DESIGN-STACK.md').write_text('The selected design policy.\n')
            with patch.dict(os.environ, {
                'CODEX_HOME': str(home / '.codex'),
                'CLAUDE_CONFIG_DIR': str(home / '.claude'),
            }):
                design_skills.install_policy(install.link, home=home, root=root)
                first = (home / 'AGENTS.md').read_text()
                design_skills.install_policy(install.link, home=home, root=root)
            self.assertEqual((home / 'AGENTS.md').read_text(), first)
            self.assertIn('Keep the user\'s existing rule.', first)
            self.assertEqual(first.count(design_skills.POLICY_START), 1)
            self.assertEqual((home / '.agents/design-stack.md').resolve(), (root / 'DESIGN-STACK.md').resolve())
            self.assertIn('alwaysApply: true', (home / '.cursor/rules/tfactory-design.mdc').read_text())

    def test_links_are_repaired_after_checkout_rename(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            old = base / 'tstack'
            old.mkdir()
            (old / 'SKILL.md').write_text('Original skill\n')
            destination = base / 'registered-skill'
            install.link(old, destination, required=True)
            new = base / 'tfactory'
            old.rename(new)
            self.assertFalse(destination.exists())
            self.assertTrue(install.link(new, destination, required=True, create=False))
            self.assertEqual(os.readlink(destination), str(old))
            install.link(new, destination, required=True)
            self.assertEqual(destination.resolve(), new.resolve())
            self.assertEqual((destination / 'SKILL.md').read_text(), 'Original skill\n')


if __name__ == '__main__':
    unittest.main()
