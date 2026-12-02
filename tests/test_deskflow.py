from pathlib import Path
import unittest
from unittest.mock import patch

import installer

ROOT = Path(__file__).resolve().parents[1]
APP = 'org.deskflow.deskflow'


class DeskflowTests(unittest.TestCase):
    def instance(self, os_id='debian'):
        common = installer.load(ROOT / 'profiles/common.json')
        return installer.Installer({'os_id': os_id}, common, ['deskflow'], ROOT)

    def test_selection(self):
        obj = self.instance()
        self.assertEqual(installer.menu_selection('13'), {'deskflow'})
        self.assertIn('deskflow', installer.select_modules(obj.common))
        self.assertIn('deskflow', installer.select_modules(obj.common, 'apps'))

    def test_arch_uses_native_package(self):
        obj = self.instance('arch')
        with patch.object(obj, 'ensure_packages') as packages, patch.object(obj, 'run') as run:
            obj.execute('deskflow')
        packages.assert_called_once_with(['deskflow'])
        run.assert_not_called()

    def test_debian_preserves_existing_native_installation(self):
        obj = self.instance()
        with patch('installer.shutil.which', return_value='/usr/local/bin/deskflow'), \
             patch.object(obj, 'ensure_packages') as packages, patch.object(obj, 'run') as run:
            obj.execute('deskflow')
        packages.assert_not_called()
        run.assert_not_called()

    def test_existing_flatpak_in_either_installation_is_preserved(self):
        obj = self.instance()
        with patch('installer.shutil.which', return_value=None), \
             patch.object(obj, 'ensure_packages'), patch.object(obj, 'run') as run, \
             patch.object(obj, 'read', return_value=APP + '\n') as read:
            obj.execute('deskflow')
        read.assert_called_once_with(['flatpak', 'list', '--app', '--columns=application'])
        run.assert_not_called()

    def test_clean_install_uses_official_user_flatpakref(self):
        obj = self.instance()
        with patch('installer.shutil.which', return_value=None), \
             patch.object(obj, 'ensure_packages') as packages, patch.object(obj, 'read', return_value=''), \
             patch.object(obj, 'run') as run:
            obj.execute('deskflow')
        packages.assert_called_once_with(['flatpak'])
        run.assert_called_once_with(['flatpak', 'install', '--user', '--assumeyes', '--noninteractive',
                                     '--from', f'https://dl.flathub.org/repo/appstream/{APP}.flatpakref'])
