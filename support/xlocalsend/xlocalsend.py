#!/usr/bin/env python3
"""Install and control the local macOS receiver without replacing existing data."""
import argparse, datetime, json, os, plistlib, re, subprocess, time
from pathlib import Path

BUNDLE = 'org.xlocalsend.app'
LABEL = 'local.xlocalsend.receiver'
HOME = Path.home()
SUPPORT = HOME / 'Library/Application Support/X-LocalSend'
POLICY = SUPPORT / 'receive.json'
PLIST = HOME / 'Library/LaunchAgents' / (LABEL + '.plist')
PENDING_PLIST = SUPPORT / (LABEL + '.pending.plist')
CONTAINER = HOME / 'Library/Containers' / BUNDLE / 'Data'
PREFS = CONTAINER / 'Library/Preferences' / BUNDLE
APP_SUPPORT = CONTAINER / 'Library/Application Support' / BUNDLE
ROOT = Path(__file__).resolve().parents[2]
BUILT = ROOT / 'app/build/macos/Build/Products/Release/X-LocalSend.app'

def run(*cmd, check=True, capture=False):
    return subprocess.run(cmd, check=check, text=True, capture_output=capture)

def running():
    if not POLICY.exists(): return False
    app=Path(json.loads(POLICY.read_text())['appPath'])
    pattern='^'+re.escape(str(app/'Contents/MacOS/X-LocalSend'))+'$'
    return run('pgrep','-f',pattern,check=False,capture=True).returncode == 0

def read_owned_service(path):
    if path.is_symlink(): raise SystemExit('Service definition is a symlink; refusing to operate it.')
    try:
        with path.open('rb') as source: service=plistlib.load(source)
    except (OSError, plistlib.InvalidFileException):
        raise SystemExit('Service definition is missing or invalid.')
    if service.get('Label') != LABEL or service.get('ProgramArguments') != [str(SUPPORT/'guard'),str(POLICY)]:
        raise SystemExit('Unexpected service definition; refusing to operate it.')
    return service

def require_owned_job(domain):
    status=run('launchctl','print',domain+'/'+LABEL,check=False,capture=True)
    expected='program = '+str(SUPPORT/'guard')
    if status.returncode or not any(line.strip()==expected for line in status.stdout.splitlines()):
        raise SystemExit('Loaded service is missing or not owned by X-LocalSend.')

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='action',required=True)
    i=sub.add_parser('install'); i.add_argument('--app',type=Path,default=HOME/'Applications/X-LocalSend.app'); i.add_argument('--port',type=int,default=53317); i.add_argument('--alias',default='X-LocalSend')
    c=sub.add_parser('configure'); c.add_argument('--root',type=Path,default=HOME/'Documents'); c.add_argument('--port',type=int)
    for action in ('update','start','stop','status'): sub.add_parser(action)
    a=p.parse_args()
    if a.action=='install':
        app=a.app.expanduser().absolute()
        if not (1<=a.port<=65535): p.error('port must be 1..65535')
        if any(os.path.lexists(path) for path in (app,SUPPORT,PLIST)): raise SystemExit('Destination or existing X-LocalSend configuration exists; preserve it and resolve manually.')
        if not BUILT.is_dir(): raise SystemExit('Build the app first.')
        run('codesign','--verify','--deep','--strict',str(BUILT))
        app.parent.mkdir(parents=True,exist_ok=True); SUPPORT.mkdir(parents=True,exist_ok=True); PLIST.parent.mkdir(parents=True,exist_ok=True)
        run('ditto',str(BUILT),str(app)); run('xcrun','swiftc','-swift-version','5',str(Path(__file__).with_name('guard.swift')),'-o',str(SUPPORT/'guard'))
        policy={'outputRoot':str(HOME/'Documents'),'openOnComplete':True,'quickSave':'on','minimizeToTray':True,'autoFinish':True,'alias':a.alias,'port':a.port,'appPath':str(app),'bundleId':BUNDLE,'restartDelaySeconds':5,'maxRestartDelaySeconds':60,'readinessTimeoutSeconds':20}
        POLICY.write_text(json.dumps(policy,indent=2)+'\n'); POLICY.chmod(0o600)
        plist={'Label':LABEL,'ProgramArguments':[str(SUPPORT/'guard'),str(POLICY)],'RunAtLoad':True,'KeepAlive':True,'ThrottleInterval':10,'LimitLoadToSessionType':'Aqua','ProcessType':'Interactive','StandardOutPath':str(SUPPORT/'guard.out.log'),'StandardErrorPath':str(SUPPORT/'guard.err.log')}
        PENDING_PLIST.write_bytes(plistlib.dumps(plist)); run('codesign','--verify','--deep','--strict',str(app))
        print(f'Installed {app}. Open it, select Documents in Settings, quit it, then run configure.')
    elif a.action=='update':
        if not POLICY.exists(): raise SystemExit('Install first.')
        if running() or run('launchctl','print',f'gui/{os.getuid()}/'+LABEL,check=False,capture=True).returncode == 0: raise SystemExit('Stop the service and quit the app before updating.')
        app=Path(json.loads(POLICY.read_text())['appPath'])
        for bundle in (BUILT,app):
            if not bundle.is_dir(): raise SystemExit('Built or installed app is missing.')
            with (bundle/'Contents/Info.plist').open('rb') as f: identifier=plistlib.load(f).get('CFBundleIdentifier')
            if identifier!=BUNDLE: raise SystemExit('Unexpected app identity; refusing replacement.')
            run('codesign','--verify','--deep','--strict',str(bundle))
        stamp=datetime.datetime.now().strftime('%Y%m%dat%H%M%S'); backup=app.with_name(app.name+'.backup-'+stamp); stage=app.with_name(app.name+'.staged-'+stamp)
        if backup.exists() or stage.exists(): raise SystemExit('Update staging path already exists; refusing replacement.')
        run('ditto',str(BUILT),str(stage)); run('codesign','--verify','--deep','--strict',str(stage))
        app.rename(backup)
        try: stage.rename(app)
        except OSError:
            backup.rename(app)
            raise
        print('Updated app; previous bundle retained at '+str(backup))
    elif a.action=='configure':
        if not POLICY.exists(): raise SystemExit('Install first.')
        if running() or run('launchctl','print',f'gui/{os.getuid()}/'+LABEL,check=False,capture=True).returncode == 0: raise SystemExit('Stop the service and quit the app before configuring.')
        root=a.root.expanduser().resolve(strict=True); policy=json.loads(POLICY.read_text()); saved=run('defaults','read',str(PREFS),'flutter.ls_destination',check=False,capture=True)
        if saved.returncode or saved.stdout.strip()!=str(root): raise SystemExit(f'Select {root} in the app folder picker first.')
        if a.port is not None:
            if not (1<=a.port<=65535): p.error('port must be 1..65535')
            policy['port']=a.port
        policy['outputRoot']=str(root); APP_SUPPORT.mkdir(parents=True,exist_ok=True)
        data=json.dumps(policy,indent=2)+'\n'
        for dest in (POLICY,APP_SUPPORT/'receive.json'):
            tmp=dest.with_suffix('.tmp'); tmp.write_text(data); tmp.chmod(0o600); tmp.replace(dest)
        for key,kind,value in [('flutter.ls_alias','-string',policy['alias']),('flutter.ls_port','-int',str(policy['port'])),('flutter.ls_quick_save','-string','on'),('flutter.ls_minimize_to_tray','-bool','true'),('flutter.ls_auto_finish','-bool','true'),('flutter.ls_save_to_history','-bool','true')]:run('defaults','write',str(PREFS),key,kind,value)
        print('Configuration saved. Start the service when ready.')
    else:
        if not PLIST.exists() and not PENDING_PLIST.exists():raise SystemExit('Install first.')
        domain=f'gui/{os.getuid()}'
        if a.action=='start':
            if not (APP_SUPPORT/'receive.json').exists():raise SystemExit('Configure first.')
            policy=json.loads(POLICY.read_text())
            if policy != json.loads((APP_SUPPORT/'receive.json').read_text()): raise SystemExit('Configuration copies differ; rerun configure.')
            port=str(policy['port']); app_exe=str(Path(policy['appPath'])/'Contents/MacOS/X-LocalSend')
            owners=run('lsof','-nP','-iTCP:'+port,'-sTCP:LISTEN','-t',check=False,capture=True).stdout.split()
            app_pids=run('pgrep','-f','^'+re.escape(app_exe)+'$',check=False,capture=True).stdout.split()
            if owners and not set(owners).issubset(set(app_pids)): raise SystemExit('Port is already owned by another process.')
            if not PLIST.exists():
                # A pending job is not loaded at login before folder authorization.
                # Exclusive creation avoids replacing another job in a race.
                service=read_owned_service(PENDING_PLIST)
                try:
                    with PLIST.open('xb') as out: plistlib.dump(service,out)
                except FileExistsError:
                    raise SystemExit('Service file already exists; refusing to overwrite it.')
            read_owned_service(PLIST)
            run('launchctl','bootstrap',domain,str(PLIST))
            for _ in range(policy['readinessTimeoutSeconds']):
                time.sleep(1)
                owners=run('lsof','-nP','-iTCP:'+port,'-sTCP:LISTEN','-t',check=False,capture=True).stdout.split()
                app_pids=run('pgrep','-f','^'+re.escape(app_exe)+'$',check=False,capture=True).stdout.split()
                if owners and set(owners).issubset(set(app_pids)):
                    print('Receiver listening on port '+port); break
            else: raise SystemExit('Service loaded, but receiver readiness was not confirmed; inspect '+str(SUPPORT/'guard.err.log'))
        elif a.action=='stop':
            read_owned_service(PLIST)
            require_owned_job(domain)
            run('launchctl','bootout',domain+'/'+LABEL)
            print('Supervisor stopped; the app remains open until you quit it.')
        else:
            read_owned_service(PLIST)
            run('launchctl','print',domain+'/'+LABEL)
            policy=json.loads(POLICY.read_text()); port=str(policy['port'])
            app_exe=str(Path(policy['appPath'])/'Contents/MacOS/X-LocalSend')
            owners=run('lsof','-nP','-iTCP:'+port,'-sTCP:LISTEN','-t',check=False,capture=True).stdout.split()
            app_pids=run('pgrep','-f','^'+re.escape(app_exe)+'$',check=False,capture=True).stdout.split()
            if not owners or not set(owners).issubset(set(app_pids)): raise SystemExit('Receiver listener is not owned by the configured app.')
            print('Receiver listening on port '+port+'; pid '+', '.join(owners))
if __name__=='__main__':main()
