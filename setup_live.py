"""Generate a private local stack, register a fresh Matrix user and check the bridge."""
import argparse, contextlib, os, secrets, shutil, socket, subprocess, sys, time
from pathlib import Path
import requests, yaml

ROOT=Path(__file__).resolve().parent
HOME=ROOT/'.relay'
HOST='127.0.0.1'
DOMAIN='relay.localhost'

def save(name, data):
    (HOME/name).write_text(yaml.safe_dump(data,sort_keys=False))

def run(*args):
    subprocess.run(args,cwd=HOME,check=True)

def configure(binary, matrix, bridge):
    if any((HOME/n).exists() for n in ['config.yaml','live.yaml','ig','homeserver.yaml','registration.yaml','matrix-local.pass','matrix.token','homeserver.db','instagram.db','live.db']):
        raise SystemExit('Existing installation found. Refusing to replace private state.')
    if not binary.is_file() or not os.access(binary,os.X_OK):
        raise SystemExit('Supply a trusted executable for this platform.')
    shutil.copyfile(binary,HOME/'ig')
    (HOME/'ig').chmod(0o700)
    run('./ig','-e')
    cfg=yaml.safe_load((HOME/'config.yaml').read_text())
    if cfg['appservice']['id']!='instagram' or 'disable_view_once' not in cfg['network']:
        raise SystemExit('Expected the Instagram build of mautrix-meta.')
    cfg['network'].update(disable_view_once=True, disable_typing=True)
    cfg['database'].update(type='sqlite3-fk-wal',uri='file:instagram.db?_txlock=immediate')
    cfg['homeserver'].update(domain=DOMAIN,address=f'http://{HOST}:{matrix}')
    cfg['appservice'].update(hostname=HOST,port=bridge,address=f'http://{HOST}:{bridge}',public_address='',ephemeral_events=False)
    cfg['provisioning'].update(shared_secret=secrets.token_hex(32),allow_matrix_auth=False)
    cfg['double_puppet'].update(servers={},secrets={})
    cfg['bridge']['permissions']={'@relay:'+DOMAIN:'admin'}
    cfg['bridge']['portal_create_filter'].update(mode='deny',list=[])
    cfg['backfill'].update(enabled=True,max_initial_messages=0,max_catchup_messages=500,unread_hours_threshold=1000000)
    cfg['backfill']['threads']['max_initial_messages']=0
    cfg['backfill']['queue']['enabled']=False
    cfg['matrix']['delivery_receipts']=False
    save('config.yaml',cfg)
    run('./ig','-g','-r','registration.yaml')
    shutil.copyfile(HOME/'config.yaml',HOME/'live.yaml')
    save('homeserver.yaml',dict(server_name=DOMAIN,report_stats=False,enable_registration=False,
        federation_domain_whitelist=[],trusted_key_servers=[],suppress_key_server_warning=True,
        listeners=[dict(port=matrix,type='http',tls=False,bind_addresses=[HOST],
                        resources=[dict(names=['client'],compress=False)])],
        database=dict(name='sqlite3',args=dict(database='homeserver.db')),
        app_service_config_files=['registration.yaml'],signing_key_path='relay.signing.key',
        macaroon_secret_key=secrets.token_hex(32),registration_shared_secret=secrets.token_hex(32)))
    (HOME/'matrix-local.pass').write_text(secrets.token_urlsafe(32))
    run(sys.executable,'-m','synapse.app.homeserver','-c','homeserver.yaml','--generate-keys')

@contextlib.contextmanager
def service(*args):
    with (HOME/'setup.log').open('a') as log:
        p=subprocess.Popen(args,cwd=HOME,stdout=log,stderr=log)
        try:yield p
        finally:
            p.terminate()
            try:p.wait(10)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()

def wait(p,url,headers=None):
    with requests.Session() as client:
        client.trust_env=False
        for _ in range(90):
            if p.poll() is not None:break
            try:
                r=client.get(url,headers=headers,timeout=2,allow_redirects=False)
                if r.status_code==200:return r.json()
            except requests.RequestException:pass
            time.sleep(.5)
    raise SystemExit('Service unavailable. Inspect the private .relay/setup.log locally.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary',type=Path,nargs='?')
    parser.add_argument('--check',action='store_true',help='Check an existing stopped installation')
    parser.add_argument('--login',action='store_true',help='Link Instagram after local checks')
    args=parser.parse_args()
    if not args.check and not args.binary:parser.error('Supply the Instagram executable or --check')
    os.umask(0o077)
    HOME.mkdir(exist_ok=True,mode=0o700)
    HOME.chmod(0o700)
    from ports import MATRIX,BRIDGE,DASHBOARD
    for port in (MATRIX,BRIDGE,DASHBOARD):
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            try:s.bind((HOST,port))
            except OSError:raise SystemExit(f'Port {port} unavailable. Stop conflicting services first.')
    if not args.check:configure(args.binary,MATRIX,BRIDGE)
    url=f'http://{HOST}:{MATRIX}'
    with service(sys.executable,'-m','synapse.app.homeserver','-c','homeserver.yaml') as hs:
        wait(hs,url+'/_matrix/client/versions')
        run(Path(sys.executable).parent/'register_new_matrix_user','--exists-ok','-u','relay',
            '--no-admin','--password-file','matrix-local.pass','-c','homeserver.yaml',url)
        from live import Matrix
        Matrix()
        with service('./ig','-n','-c','live.yaml') as ig:
            key=yaml.safe_load((HOME/'config.yaml').read_text())['provisioning']['shared_secret']
            result=wait(ig,f'http://{HOST}:{BRIDGE}/_matrix/provision/v3/whoami?user_id=%40relay%3Arelay.localhost',
                        {'Authorization':'Bearer '+key})
            if 'logins' not in result:raise SystemExit('Unexpected provisioning response')
            print('Matrix identity and bridge provisioning verified.')
            if args.login:run(sys.executable,ROOT/'instagram_login.py')
if __name__=='__main__':main()
