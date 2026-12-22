from ports import MATRIX, BRIDGE, DASHBOARD
"""Interactive local client for mautrix-instagram's provisioning API."""
import getpass, http.client, json, sys, warnings
from pathlib import Path
from urllib.parse import quote
import yaml

ROOT=Path(__file__).resolve().parent/'.relay'
warnings.simplefilter('error',getpass.GetPassWarning)

def call(path, fields=None):
    key=yaml.safe_load((ROOT/'config.yaml').read_text())['provisioning']['shared_secret']
    conn=http.client.HTTPConnection('127.0.0.1',BRIDGE,timeout=90)
    try:
        conn.request('GET' if fields is None else 'POST',
                     '/_matrix/provision/v3/'+path+'?user_id=%40relay%3Arelay.localhost',
                     None if fields is None else json.dumps(fields),
                     {'Authorization':'Bearer '+key,'Content-Type':'application/json'})
        res=conn.getresponse()
        if res.status//100 != 2:
            print('Bridge returned HTTP',res.status,'. Check the official Instagram app for a security prompt. Do not retry repeatedly.')
            raise SystemExit(1)
        return json.load(res)
    finally:
        conn.close()

def choose_method(options):
    if not isinstance(options,list) or not options:
        raise SystemExit('No verification methods available. Check Instagram.')
    # Provisioning v3 returns strings. Newer clients can receive value/label pairs.
    options=[{'value':o} if isinstance(o,str) else o for o in options]
    if any(not isinstance(o,dict) or not isinstance(o.get('value'),str)
           or not o['value'].strip() for o in options):
        raise SystemExit('Unsupported verification menu. No method was submitted.')
    print('Choose an Instagram verification method:')
    for i, option in enumerate(options, 1):
        label=option.get('label') or {'totp':'Authenticator app','sms':'Text message',
            'whatsapp':'WhatsApp','email':'Email'}.get(option['value'].lower(),option['value'])
        print(i, ''.join(c for c in str(label) if c.isprintable()))
    while True:
        answer=input('Method number (Return cancels): ').strip()
        if not answer:
            raise SystemExit('Cancelled.')
        if answer in {str(i+1) for i in range(len(options))}:
            return options[int(answer)-1]['value']
        print('Enter a number from the list.')

def hidden_input(label):
    while True:
        value=getpass.getpass(label+' (typing is invisible): ')
        if value:
            return value
        print('No input received. Nothing submitted. Try again or press Control-C to stop.')

def main():
    user=call('whoami')
    print('Instagram bridge reachable. Linked accounts:',len(user['logins']))
    if user['logins'] or '--status' in sys.argv:
        return
    if not sys.stdin.isatty():
        raise SystemExit('An interactive terminal is required.')
    print('SlideThrough · Instagram sign-in on this machine')
    print('Unofficial mautrix-instagram will sign in to Instagram and store its session locally.')
    print('This may trigger an Instagram security challenge. Stop the worker before linking an account.')
    print('Press Control-C to stop. Passwords and codes stay hidden while typing.')
    step=call('login/start/instagram-password',{})
    login=step['login_id']
    asked=False
    for _ in range(5):
        kind=step['type']
        if kind=='complete':
            if call('whoami')['logins']:
                print('Connected. Check the local dashboard.')
                return
            break
        fields={}
        if kind=='user_input':
            for f in step['user_input']['fields']:
                if f['id']=='username':
                    value=input('Instagram username: ').strip()
                elif f['id']=='password' and not asked:
                    value=hidden_input('Instagram password')
                    asked=True
                elif f['id']=='verification_method':
                    value=choose_method(f.get('options'))
                elif f['id']=='verification_code' or f['type']=='2fa_code':
                    print(''.join(c for c in step.get('instructions','') if c.isprintable()))
                    value=hidden_input('Instagram verification code')
                elif f['id']=='retry':
                    raise SystemExit('Instagram inbox unavailable. Check Instagram before retrying.')
                else:
                    raise SystemExit('Additional Instagram verification needed. Check your official app.')
                if not value:
                    raise SystemExit('Cancelled.')
                fields[f['id']]=value
        elif kind=='display_and_wait':
            input('Check your Instagram app for the sign-in you just initiated, then press Return.')
        else:
            break
        path='login/step/'+'/'.join(quote(x,safe='') for x in (login,step['step_id'],kind))
        step=call(path,fields)
        fields.clear()
    raise SystemExit('Sign-in not confirmed. Check Instagram before continuing.')

if __name__=='__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Cancelled.')
    except Exception as exc:
        raise SystemExit('Connection not confirmed ('+type(exc).__name__+'). Return to SlideThrough for help.') from None
