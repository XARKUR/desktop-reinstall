import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('bookworm_cleanup', ROOT / 'modules/cleanup.py')
cleanup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cleanup)


class BookwormCleanupTests(unittest.TestCase):
    def test_old_suite_profile_rejected_before_accessing_dpkg(self):
        with tempfile.TemporaryDirectory() as directory:
            release = Path(directory) / 'os-release'
            release.write_text('ID=debian\nVERSION_ID="12"\n')
            profile = Path(directory) / 'profile.json'
            profile.write_text(json.dumps({'os_id': 'debian', 'version_id': '13'}))

            def redirect(path):
                return release if str(path) == '/etc/os-release' else Path(path)

            with patch.object(cleanup, 'Path', side_effect=redirect), \
                 patch('sys.argv', ['cleanup.py', '--profile', str(profile)]), \
                 patch.object(cleanup, 'installed') as query:
                with self.assertRaisesRegex(RuntimeError, 'different distribution or release'):
                    cleanup.main()
                query.assert_not_called()

    def test_cleanup_finds_standalone_preinstalled_games(self):
        profile = json.loads((ROOT / 'profiles/debian12.json').read_text())['cleanup']
        installed = ['aisleriot', 'gnome-sudoku', 'gnome-sudoku-extra', 'gnome-clocks',
                     'gnome-calendar', 'firefox-esr', 'gnome-control-center', 'supertux']
        self.assertEqual(cleanup.selection(installed, profile), ['aisleriot', 'gnome-sudoku'])
        self.assertEqual(cleanup.selection(['gnome-games', *installed], profile),
                         ['aisleriot', 'gnome-games', 'gnome-sudoku'])

    def test_bookworm_desktop_programs_and_meta_packages(self):
        profile = json.loads((ROOT / 'profiles/debian12.json').read_text())
        policy = profile['cleanup']
        self.assertIn('eog', profile['tool_packages'])
        candidates = cleanup.selection(['cheese', 'task-desktop', 'eog', 'gnome-calendar', 'gnome-clocks'], policy)
        self.assertEqual(candidates, ['cheese'])
        output = 'Remv gnome [1:43+1]\nRemv cheese [43.0-1]\n'
        self.assertEqual(cleanup.removal_plan(output, candidates, policy), ['gnome', 'cheese'])
        for package in ['task-desktop', 'eog', 'gnome-calendar', 'gnome-clocks']:
            self.assertIn(package, policy['protect'])
            with self.assertRaises(RuntimeError):
                cleanup.removal_plan(output + 'Remv ' + package + '\n', candidates, policy)
