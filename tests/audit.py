"""Offline characterization of 86a43f3. No boot.sh execution or session writes."""
import ast
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Audit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(HOME=tmp.name, PATH=tmp.name, LC_ALL='C',
                        GSETTINGS_BACKEND='memory', DBUS_SESSION_BUS_ADDRESS='disabled:')
        for tool in ('mkdir', 'cp', 'cat', 'dirname'):
            (self.home / tool).symlink_to('/usr/bin/' + tool)
        for tool in ('systemctl', 'dconf', 'gsettings', 'gnome-extensions'):
            self.stub(tool, 'echo "$0 $*" >> "$HOME/calls"')
        self.stub("grep", "echo picture")

    def stub(self, name, body):
        path = self.home / name
        path.write_text('#!/bin/sh\n' + body + '\n')
        path.chmod(0o700)

    def shell(self, *args, ok=True):
        p = subprocess.run(['/bin/bash', *args], cwd=ROOT, env=self.env,
                           text=True, capture_output=True, timeout=10)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout.strip()

    def test_syntax(self):
        for name in ['install.sh', 'desktop.sh', 'switch.sh', 'boot.sh', 'liu-clock']:
            self.shell('-n', name)
        ast.parse((ROOT / 'enable-glass.py').read_text())
        self.assertEqual(json.loads((ROOT / 'metadata.json').read_text())['shell-version'], ['46'])

    def test_hours(self):
        for h in range(24):
            self.env['HOUR'] = f'{h:02}'
            self.stub('date', 'echo "$HOUR"')
            self.stub('gsettings', 'echo "$4"')
            values = self.shell('switch.sh').splitlines()
            self.assertEqual(values, ['Yaru-blue','default','#a3cdec'] if 7 <= h < 19
                             else ['Yaru-blue-dark','prefer-dark','#152640'])
            # Exercise only the UTC decision, with a private target and mock ln.
            code = (ROOT / 'liu-clock').read_text().replace(
                'dir=/usr/share/plymouth/themes/liu-cats', 'dir="$HOME"')
            self.stub('ln', 'echo "$2"')
            self.assertEqual(self.shell('-c',code), 'day.png' if 7 <= (h+8)%24 < 19 else 'night.png')

    def test_frozen(self):
        import hashlib
        for line in (ROOT/'legacy/SHA256SUMS').read_text().splitlines():
            digest, name=line.split()
            archive=ROOT/'legacy'/(name+'.archive')
            self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), digest)
            for arg in ('','undo','reviewed-vm-only',''):
                self.shell(name,arg,ok=False)
        self.assertFalse((self.home/'calls').exists())

    def test_collision(self):
        import hashlib
        unit=self.home/'.config/systemd/user/liu-cats.timer'
        unit.parent.mkdir(parents=True)
        unit.write_bytes(b'existing')
        link=unit.with_suffix('.service')
        link.symlink_to(unit)
        digest=hashlib.sha256(unit.read_bytes()).digest()
        for _ in range(2):
            self.shell('install.sh',ok=False)
            self.shell('desktop.sh',ok=False)
        self.assertEqual(hashlib.sha256(unit.read_bytes()).digest(),digest)
        self.assertEqual(link.readlink(),unit)


if __name__=='__main__':
    unittest.main(verbosity=2)
