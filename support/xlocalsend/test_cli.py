#!/usr/bin/env python3
"""Safety checks that do not launch apps or contact the network."""
import json, os, plistlib, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

CLI=Path(__file__).with_name('xlocalsend.py')
class CliSafety(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='xlocalsend-cli-')
        self.home=Path(self.temp.name)
        self.env={**os.environ,'HOME':str(self.home),'PYTHONDONTWRITEBYTECODE':'1'}
    def tearDown(self): self.temp.cleanup()
    def cli(self,*args): return subprocess.run([sys.executable,str(CLI),*args],env=self.env,text=True,capture_output=True)
    def test_install_preserves_existing_support_directory(self):
        support=self.home/'Library/Application Support/X-LocalSend'; support.mkdir(parents=True)
        sentinel=support/'keep';sentinel.write_text('keep')
        result=self.cli('install')
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(sentinel.read_text(),'keep')
        self.assertFalse((self.home/'Applications/X-LocalSend.app').exists())
    def test_fresh_install_does_not_create_login_job(self):
        root=self.home/'source'; tool=root/'support/xlocalsend'; tool.mkdir(parents=True)
        shutil.copy2(CLI,tool/'xlocalsend.py'); (tool/'guard.swift').touch()
        (root/'app/build/macos/Build/Products/Release/X-LocalSend.app').mkdir(parents=True)
        fakebin=self.home/'bin';fakebin.mkdir()
        for name,body in {'codesign':'exit 0','xcrun':'exit 0','ditto':'mkdir -p "$2"'}.items():
            cmd=fakebin/name;cmd.write_text('#!/bin/sh\n'+body+'\n');cmd.chmod(0o755)
        env={**self.env,'PATH':str(fakebin)+os.pathsep+os.environ['PATH']}
        result=subprocess.run([sys.executable,str(tool/'xlocalsend.py'),'install'],env=env,text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue((self.home/'Library/Application Support/X-LocalSend/local.xlocalsend.receiver.pending.plist').is_file())
        self.assertFalse((self.home/'Library/LaunchAgents/local.xlocalsend.receiver.plist').exists())
    def test_stop_rejects_an_unrelated_job(self):
        plist=self.home/'Library/LaunchAgents/local.xlocalsend.receiver.plist';plist.parent.mkdir(parents=True)
        plist.write_bytes(plistlib.dumps({'Label':'local.xlocalsend.receiver','ProgramArguments':['/unrelated/program']}))
        result=self.cli('stop')
        self.assertNotEqual(result.returncode,0)
        self.assertIn('Unexpected service definition',result.stderr)
    def test_start_rejects_mismatched_configuration_before_launch(self):
        support=self.home/'Library/Application Support/X-LocalSend';support.mkdir(parents=True)
        (support/'receive.json').write_text(json.dumps({'port':15004}))
        app_support=self.home/'Library/Containers/org.xlocalsend.app/Data/Library/Application Support/org.xlocalsend.app'; app_support.mkdir(parents=True)
        (app_support/'receive.json').write_text(json.dumps({'port':53317}))
        pending=support/'local.xlocalsend.receiver.pending.plist';pending.touch()
        plist=self.home/'Library/LaunchAgents/local.xlocalsend.receiver.plist'
        result=self.cli('start')
        self.assertNotEqual(result.returncode,0)
        self.assertIn('Configuration copies differ',result.stderr)
        self.assertFalse(plist.exists())

    def test_status_recognizes_receiver_launched_in_the_tray(self):
        app = self.home / 'Applications/X-LocalSend.app'
        executable = app / 'Contents/MacOS/X-LocalSend'
        support = self.home / 'Library/Application Support/X-LocalSend'
        support.mkdir(parents=True)
        (support / 'receive.json').write_text(json.dumps({'appPath': str(app), 'port': 53317}))
        plist = self.home / 'Library/LaunchAgents/local.xlocalsend.receiver.plist'
        plist.parent.mkdir(parents=True)
        plist.write_bytes(plistlib.dumps({
            'Label': 'local.xlocalsend.receiver',
            'ProgramArguments': [str(support / 'guard'), str(support / 'receive.json')],
        }))
        fakebin = self.home / 'bin'
        fakebin.mkdir()
        commands = {
            'launchctl': '#!/bin/sh\nexit 0\n',
            'lsof': '#!/bin/sh\nprintf "321\\n"\n',
            'pgrep': f'#!{sys.executable}\nimport os, re, sys\n'
                     'if re.fullmatch(sys.argv[2], os.environ["TEST_COMMAND_LINE"]):\n'
                     '    print(321)\n'
                     'else:\n'
                     '    sys.exit(1)\n',
        }
        for name, body in commands.items():
            command = fakebin / name
            command.write_text(body)
            command.chmod(0o755)
        self.env['PATH'] = str(fakebin) + os.pathsep + os.environ['PATH']
        for command_line, expected in ((str(executable), 0), (f'{executable} --hidden', 0),
                                       (f'{executable}-other --hidden', 1)):
            with self.subTest(command_line=command_line):
                self.env['TEST_COMMAND_LINE'] = command_line
                result = self.cli('status')
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected:
                    self.assertIn('Receiver listener is not owned by the configured app.', result.stderr)
                else:
                    self.assertIn('Receiver listening on port 53317; pid 321', result.stdout)

if __name__=='__main__':unittest.main()
