from ports import MATRIX, BRIDGE, DASHBOARD
"""Local supervisor for SlideThrough's loopback services, including recovery after login."""
import os, socket, time, subprocess, sys, signal, fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parent
HOME=ROOT/'.relay'
os.umask(0o077)
lock=open(HOME/'supervisor.lock','w')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def ready(port):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(('127.0.0.1',port))==0
def stop(*_):
    raise SystemExit
signal.signal(signal.SIGTERM,stop)
for port in (MATRIX,BRIDGE,DASHBOARD):
    if ready(port):raise SystemExit(f'Port {port} already in use')
jobs={}
nextstart={}
def ensure(key,cmd,cwd,port=None):
    if key in jobs and jobs[key].poll() is None:return
    if port and ready(port):return
    if time.time()<nextstart.get(key,0):return
    nextstart[key]=time.time()+30
    with open(HOME/'worker.log','a') as out:
        jobs[key]=subprocess.Popen(cmd,cwd=cwd,stdin=subprocess.DEVNULL,
              stdout=out if key=='relay' else subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    while True:
        ensure('dashboard',[sys.executable,'dashboard.py'],ROOT,DASHBOARD)
        ensure('matrix',[sys.executable,'-m','synapse.app.homeserver','-c','homeserver.yaml'],HOME,MATRIX)
        if ready(MATRIX):
            ensure('instagram',['./ig','-n','-c','live.yaml'],HOME,BRIDGE)
            if ready(BRIDGE):ensure('relay',[sys.executable,'-u','live.py'],ROOT)
        time.sleep(5)
finally:
    for p in reversed(list(jobs.values())):
        if p.poll() is None:p.terminate()
