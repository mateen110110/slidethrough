"""Control the installed per-user SlideThrough LaunchAgent without touching account settings."""
import plistlib, shutil, os, json, sqlite3, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABEL = 'local.slidethrough.worker'
DOMAIN = f'gui/{os.getuid()}'
JOB = DOMAIN + '/' + LABEL
PLIST = Path.home()/'Library/LaunchAgents'/(LABEL+'.plist')

def state():
    if not (ROOT/".relay/live.db").exists():return {}
    db = sqlite3.connect((ROOT/'.relay/live.db').as_uri()+'?mode=ro',uri=True,timeout=2)
    try:
        return {k:json.loads(v) for k,v in db.execute(
            "select key,value from settings where key in ('beat','photon','ig','paused','replies')")}
    finally:
        db.close()

def info(s):
    if time.time()-s.get('beat',0)>45:return 'Worker offline or reconnecting'
    if not s.get('ig'):return 'Instagram disconnected'
    if not s.get('photon'):return 'Photon disconnected'
    return 'Connected · '+('Paused' if s.get('paused') else 'Two-way' if s.get('replies') else 'Receive only')

def launch(*args):
    return subprocess.run(['/bin/launchctl',*args],capture_output=True,timeout=20).returncode

def install():
    if sys.platform!='darwin':raise SystemExit('macOS only')
    node=shutil.which('node')
    if not node or not all((ROOT/path).exists() for path in
            ['.relay/live.yaml','.relay/venv/bin/python','.relay/photon.env','photon/node_modules/.bin/photon']):
        raise SystemExit('Finish installation and account setup first.')
    os.umask(0o077)
    PLIST.parent.mkdir(parents=True,exist_ok=True)
    config=dict(Label=LABEL,RunAtLoad=True,KeepAlive=True,ThrottleInterval=30,
        WorkingDirectory=str(ROOT),ProcessType='Background',
        ProgramArguments=[str(ROOT/'.relay/venv/bin/python'),str(ROOT/'supervisor.py')],
        EnvironmentVariables={'PATH':str(Path(node).parent)+':/usr/bin:/bin:/usr/sbin:/sbin','DO_NOT_TRACK':'1'},
        StandardErrorPath=str(ROOT/'.relay/launcher.log'))
    if PLIST.exists() and plistlib.loads(PLIST.read_bytes())!=config:
        raise SystemExit('A different SlideThrough agent already exists.')
    subprocess.run(['/usr/bin/osacompile','-o',str(ROOT/'SlideThrough.app'),
                    str(ROOT/'SlideThrough.applescript')],check=True)
    if not PLIST.exists():
        with PLIST.open('xb') as f:plistlib.dump(config,f)
    return 'Open SlideThrough.app and choose Start / Restart.'

def restart():
    if not PLIST.exists():return 'LaunchAgent missing. Check the SlideThrough installation.'
    if not (ROOT/'photon/node_modules/.bin/photon').exists():return 'Photon CLI missing. Restore the project dependencies.'
    start=time.time()
    if launch('print',JOB):
        code=launch('enable',JOB) or launch('bootstrap',DOMAIN,str(PLIST))
    else:
        code=launch('kickstart','-k',JOB)
    if code:return 'macOS could not start SlideThrough. Check the LaunchAgent.'
    for _ in range(45):
        time.sleep(2)
        s=state()
        if s.get('beat',0)>start and info(s).startswith('Connected'):return info(s)
    return 'Startup not confirmed. '+info(s)+'. Check the dashboard.'

if __name__=='__main__':
    if sys.argv[1:]==['install']:print(install())
    else:print(restart() if sys.argv[1:]==['restart'] else info(state()))
