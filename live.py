from ports import MATRIX, BRIDGE, DASHBOARD
"""SlideThrough worker. Loopback Matrix client, durable routing, and private Photon stdio."""
import base64, contextlib, fcntl, json, os, queue, re, subprocess, threading, time
from urllib.parse import quote
import requests
from routing import HOME, Router, clean
import sqlite3

def database(name):
    db=sqlite3.connect((HOME/name).as_uri()+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    return db
from instagram_login import call

TAPBACKS={'❤️','👍','👎','😂','‼️','❓'}
def tapback(value):
    emoji={'❤':'❤️','‼':'‼️'}.get(value,value)
    return emoji if emoji in TAPBACKS else None

ME='@relay:relay.localhost'
BASE=f'http://127.0.0.1:{MATRIX}/_matrix/client/'
def url(value):
    return quote(value,safe='')
def status(msg):
    print(time.strftime('%Y-%m-%d %H:%M:%S'),msg,flush=True)

class Matrix:
    def __init__(self):
        self.http=requests.Session()
        self.http.trust_env=False
        path=HOME/'matrix.token'
        if not path.exists():
            r=self.http.post(BASE+'v3/login',json=dict(type='m.login.password',
                identifier=dict(type='m.id.user',user=ME),password=(HOME/'matrix-local.pass').read_text().strip(),
                device_id='RELAY'),timeout=10,allow_redirects=False)
            r.raise_for_status()
            data=r.json()
            if data['user_id']!=ME:raise ValueError('identity')
            path.write_text(data['access_token'])
        self.http.headers['Authorization']='Bearer '+path.read_text()
        if self.request('GET','v3/account/whoami')['user_id']!=ME:raise ValueError('account')
    def request(self,method,path,body=None):
        resp=self.http.request(method,BASE+path,json=body,allow_redirects=False,timeout=15)
        resp.raise_for_status()
        return resp.json()
    def send(self,room,text,txn,target=None):
        content=dict(msgtype='m.text',body=text)
        if target:
            content['m.relates_to']={'m.in_reply_to':{'event_id':target}}
        return self.request('PUT','v3/rooms/'+url(room)+'/send/m.room.message/'+url(txn),
                            content)['event_id']
    def react(self,room,target,emoji,txn):
        return self.request('PUT','v3/rooms/'+url(room)+'/send/m.reaction/'+url(txn),
            {'m.relates_to':{'rel_type':'m.annotation','event_id':target,'key':emoji}})['event_id']
    def media(self,c):
        match=re.fullmatch('mxc://relay[.]localhost/([a-zA-Z0-9_-]+)',c.get('url',''))
        if not match:return None
        types={'image/jpeg':'jpg','image/png':'png','image/webp':'webp','video/mp4':'mp4','video/quicktime':'mov'}
        with self.http.get(BASE+'v1/media/download/relay.localhost/'+match[1],
                           stream=True,timeout=12,allow_redirects=False) as r:
            mime=r.headers.get('Content-Type','').split(';')[0]
            if r.status_code!=200 or mime not in types:return None
            buf=r.raw.read(12000001)
            if not 0<len(buf)<=12000000:return None
            return dict(data=base64.b64encode(buf).decode(),mime=mime,name='Instagram.'+types[mime])

class Photon:
    def __init__(self):
        self.events=queue.Queue()
        self.proc=subprocess.Popen(['node_modules/.bin/tsx','src/live.ts'],cwd=HOME.parent/'photon',
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
            env={**os.environ,'DO_NOT_TRACK':'1'})
        threading.Thread(target=self.read,daemon=True).start()
        try:
            if not self.events.get(timeout=55).get('ready'):raise ConnectionError()
        except Exception:
            self.close()
            raise
    def read(self):
        try:
            for line in self.proc.stdout:
                if line.startswith(b'RELAY '):
                    self.events.put(json.loads(line[6:]))
        finally:self.events.put({'closed':True})
    def close(self):
        with contextlib.suppress(Exception):
            self.proc.stdin.close()
            self.proc.wait(timeout=3)
        if self.proc.poll() is None:self.proc.terminate()
    def send(self,uid,job):
        self.proc.stdin.write((json.dumps(dict(seq=uid,**job))+'\n').encode())
        self.proc.stdin.flush()
        deferred=[]
        try:
            deadline=time.monotonic()+45
            while True:
                r=self.events.get(timeout=max(0,deadline-time.monotonic()))
                if r.get('closed'):raise ConnectionError()
                if r.get('ack')==uid:return r.get('id')
                deferred.append(r)
        finally:
            for item in deferred:self.events.put(item)

def classify(c,limited):
    if limited or any(('expire' in k or 'view_once' in k or 'disappear' in k)
                       and not(k=='com.beeper.disappearing_timer' and v=={}) for k,v in c.items()):
        return 'Notice','Disappearing message. Open Instagram to view.'
    kind=c.get('msgtype')
    if kind in ('m.image','m.video'):
        # Shared posts often have only a JPEG preview. Drop tracking parameters.
        link=re.fullmatch(r'https://(?:www\.)?instagram\.com/(reel|reels|p|tv)/([A-Za-z0-9_-]+)/?(?:[?#].*)?',
                          str(c.get('external_url','')))
        if link:
            label='📷 Post' if link[1]=='p' else '🎬 Video'
            return 'Incoming',f'{label}\nhttps://www.instagram.com/{link[1]}/{link[2]}/'
    if kind=='m.audio':return 'Notice','Voice note. Open Instagram to listen.'
    if kind in ('m.image','m.video'):return 'Media','Photo' if kind=='m.image' else 'Video'
    if kind=='m.text' and isinstance(c.get('body'),str) and c['body'].strip():
        body=c['body'].split('\n\n',1)[-1] if c['body'].startswith('> ') and 'm.relates_to' in c else c['body']
        return 'Incoming',body
    return 'Notice','Message unavailable. Open Instagram to view.'

class Worker(Router):
    def start(self):
        self.ig=database('instagram.db')
        self.mx=database('homeserver.db')
        self.matrix=Matrix()
        with self.db:
            if not self.get('since'):
                self.set('since',time.time())
                self.set('replies',False)
            self.db.execute("update events set status='Uncertain' where status='Sending'")
            self.set('photon',False)
            self.set('switch',time.time())
        self.check()
        self.scan_after_wake=False
    def check(self):
        logins=call('whoami')['logins']
        ok=len(logins)==1 and logins[0]['state_event']=='CONNECTED'
        with self.db:
            self.set('ig',ok)
            self.set('beat',time.time())
            if self.get('pending') and self.get('pending')['expires']<time.time():self.set('pending',None)
        return ok
    def safe(self,room):
        rows=self.ig.execute("""select p.id from portal p join user_portal u on u.portal_id=p.id
          and u.portal_receiver=p.receiver join user_login l on l.id=u.login_id and l.user_mxid=u.user_mxid
          where p.mxid=? and p.message_request=0 and p.user_blocked=0
          and u.user_mxid=? and coalesce(p.disappear_timer,0)=0 and coalesce(p.disappear_type,'')=''""",(room,ME)).fetchall()
        return len(rows)==1 and room.endswith(':relay.localhost')
    def membership(self,room):
        import hashlib
        ids=sorted(r[0] for r in self.mx.execute("""select state_key from current_state_events
            where room_id=? and type='m.room.member' and membership='join'
            and state_key like '@instagram_%:relay.localhost'""",(room,)))
        return hashlib.sha256(json.dumps(ids).encode()).hexdigest()
    def join(self,room):
        if not self.safe(room):return False
        row=self.mx.execute('select membership from local_current_membership where room_id=? and user_id=?',(room,ME)).fetchone()
        if row and row[0]=='invite':
            return self.matrix.request('POST','v3/join/'+url(room),{})['room_id']==room
        return bool(row and row[0]=='join')
    def deliver(self,uid,room,kind,job,source=None,activate=False):
        with self.db:
            if self.get('paused') or not self.add(uid,room,kind,'Sending',source):return
        mid=self.phone.send(uid,job)
        with self.db:
            self.db.execute('update events set status=?,photon=? where uid=?',('Accepted' if mid else 'Uncertain',mid,uid))
            if mid and activate:
                self.activate(room,time.time())
            if mid and room and kind in ('Incoming','Media','Mirrored','Earlier') and hasattr(self,'mx'):
                self.set('members:'+room,self.membership(room))
            if not mid and 'reaction' not in job:
                self.set('active',None)
                self.set('warning','Photon did not confirm a send. Check Messages before retrying.')
        return mid
    def scan(self):
        cutoff=self.get('since')
        rows=self.ig.execute("""select m.mxid as eid,p.mxid as room,p.name as title,p.other_user_id,
            g.name as author,m.sender_mxid,m.timestamp,m.sender_id=l.id as mine,
            exists(select 1 from disappearing_message x where x.mxid=m.mxid) as limited
            from message m join portal p on m.room_id=p.id and m.room_receiver=p.receiver
            join user_login l on l.user_mxid=? left join ghost g on m.sender_id=g.id
            where m.timestamp>? and m.mxid is not null and p.mxid is not null
            and p.message_request=0 and p.user_blocked=0 and m.edit_count=0
            order by m.timestamp,m.rowid""",(ME,int(cutoff*1e9))).fetchall()
        for r in rows:
            if self.get('paused'):return
            room,eid=r['room'],r['eid']
            uid='ig:'+eid
            if self.db.execute('select 1 from events where uid=? or receipt=?',(uid,eid)).fetchone():continue
            if not self.safe(room) or not r['sender_mxid'].startswith('@instagram_'):continue
            raw=self.mx.execute('select json from event_json where event_id=? and room_id=?',(eid,room)).fetchone()
            if not raw:continue
            event=json.loads(raw[0])
            if event.get('sender')!=r['sender_mxid'] or event.get('type')!='m.room.message' or event.get('origin_server_ts',0)<=cutoff*1000:continue
            if self.mx.execute('select 1 from redactions where redacts=?',(eid,)).fetchone():continue
            c=event.get('content',{})
            title=clean(r['title']) or clean(r['author']) or 'Instagram'
            sender='You' if r['mine'] else clean(r['author']) or 'Member'
            with self.db:self.chat(room,title)
            header=title if r['other_user_id'] and not r['mine'] else title+' · '+sender
            kind,text=classify(c,r['limited'])
            earlier=time.time()-r['timestamp']/1e9>90 or self.scan_after_wake
            if earlier:header+=' · Earlier'
            icon='🕓' if earlier else '↗️' if r['mine'] else '🔔' if kind=='Notice' else '💬' if r['other_user_id'] else '👥'
            media=None
            if kind=='Media':
                with contextlib.suppress(Exception):media=self.matrix.media(c)
                if media and c.get('msgtype')=='m.video' and not media['mime'].startswith('video/'):
                    media=None
                if not media:kind,text='Notice','Open Instagram to view the attachment.'
            active=kind!='Notice' and not earlier and not r['mine']
            if kind!='Notice' and r['mine']:kind='Mirrored'
            elif kind!='Notice' and earlier:kind='Earlier'
            if len(text.encode('utf-16-le'))>5600:
                text=text[:1300]+'… Open Instagram for the rest.'
            if self.deliver(uid,room,kind,dict(text=f'{icon} [{header}]\n{text}'),eid,active) and media:
                self.deliver('media:'+eid,room,'Media',media,eid)
        self.extras(cutoff)
        self.scan_after_wake=False
    def extras(self,cutoff):
        for r in self.ig.execute("""select r.mxid,p.mxid,g.name,r.emoji,p.name,m.mxid,p.other_user_id
         from reaction r left join message m on m.id=r.message_id and m.part_id=r.message_part_id
         and m.room_id=r.room_id and m.room_receiver=r.room_receiver join portal p
         on r.room_id=p.id and r.room_receiver=p.receiver left join ghost g on r.sender_id=g.id
         where r.timestamp>? and r.sender_id not in (select id from user_login)""",(int(cutoff*1e9),)).fetchall():
            if r[0] and r[1] and self.safe(r[1]):
                uid='react:'+r[0]
                if self.db.execute('select 1 from events where uid=?',(uid,)).fetchone():continue
                emoji=tapback(r[3])
                # A group Tapback would hide which member reacted.
                if emoji and r[5] and r[6]:
                    target=self.db.execute("""select case when kind='Reply' then substr(uid,7) else photon end
                        from events where room=? and ((source=? and status='Accepted'
                        and kind in ('Incoming','Earlier','Media','Mirrored')) or
                        (receipt=? and kind='Reply' and status='Bridged')) order by seq desc limit 1""",
                        (r[1],r[5],r[5])).fetchone()
                    if target and target[0]:
                        if self.deliver(uid,r[1],'Reaction',dict(reaction=emoji,target=target[0])):continue
                        uid='fallback:'+uid
                self.deliver(uid,r[1],'Reaction',dict(text=f'💬 [{clean(r[4]) or "Instagram"}] {clean(r[2]) or "Someone"} reacted {clean(r[3]) or "to a message"}.'))
        for r in self.mx.execute("""select a.redacts,e.sender from redactions a join events e using(event_id)
                                    where a.received_ts>?""",(int(cutoff*1000),)).fetchall():
            row=self.db.execute("select room from events where source=? and status='Accepted'",(r[0],)).fetchone()
            if row and r[1].startswith('@instagram_') and self.safe(row[0]):
                self.deliver('unsent:'+r[0],row[0],'Unsent',dict(text=f'↩️ [{self.describe(row[0])}] A message was unsent.'))
    def inbound(self,event):
        uid='phone:'+event['reply']
        with self.db:
            if not self.add(uid,None,'Command','Processed'):return
            if self.get('paused') or not self.get('replies'):
                self.db.execute("update events set status='Blocked' where uid=?",(uid,))
                return
            reacting='reaction' in event
            parent=event.get('parent')
            original=self.original(parent)
            target=original[1] if original else None
            if reacting:
                emoji=tapback(event['reaction'])
                room,text=None,'⚠️ Tapback not sent. Use a standard reaction on a forwarded DM.'
                if original and emoji and -3<=time.time()-event['stamp']/1000<=120:
                    room=original[0]
            else:
                room,text=self.route(event,time.time())
            if room and parent and (not original or original[0]!=room or
                    self.mx.execute('select 1 from redactions where redacts=?',(target,)).fetchone()):
                room,text=None,'⚠️ Original message unavailable. Nothing sent.'
        if not room:
            self.deliver('notice:'+uid,None,'Control',dict(text='[SlideThrough] '+text))
            return
        try:
            valid=(self.check() and self.join(room) and self.safe(room)
                   and not text.lstrip().startswith(('!','/'))
                   and self.get('members:'+room)==self.membership(room))
        except Exception:
            valid=False
        if not valid:
            with self.db:self.db.execute("update events set status='Blocked' where uid=?",(uid,))
            self.deliver('notice:'+uid,None,'Control',dict(text='⚠️ [SlideThrough] Reply not sent. Check connection and destination.'))
            return
        with self.db:
            if self.get('paused') or not self.get('replies'):return
            self.db.execute("update events set room=?,kind=?,status='Sending' where uid=?",(room,'Tapback' if reacting else 'Reply',uid))
        try:
            if reacting:receipt=self.matrix.react(room,target,emoji,uid)
            elif target:receipt=self.matrix.send(room,text,uid,target)
            else:receipt=self.matrix.send(room,text,uid)
        except Exception:
            with self.db:self.db.execute("update events set status='Uncertain' where uid=?",(uid,))
            self.deliver('notice:'+uid,None,'Control',dict(text='⚠️ [SlideThrough] Reply unconfirmed. Check Instagram before retrying.'))
            return
        with self.db:self.db.execute("update events set status='Submitted',receipt=? where uid=?",(receipt,uid))
    def reconcile(self):
        for row in self.db.execute("select uid,receipt,stamp,kind from events where status='Submitted'").fetchall():
            table='reaction' if row[3]=='Tapback' else 'message'
            if self.ig.execute(f'select 1 from {table} where mxid=?',(row[1],)).fetchone():
                state='Bridged'
            elif time.time()-row[2]>90:state='Uncertain'
            else:continue
            with self.db:self.db.execute('update events set status=? where uid=?',(state,row[0]))
            if state=='Uncertain':
                self.deliver('notice:'+row[0],None,'Control',dict(text='⚠️ [SlideThrough] Reply unconfirmed. Check Instagram before retrying.'))
    def loop(self):
        self.phone=Photon()
        try:
            with self.db:
                self.set('photon',True)
                self.set('warning',None)
                self.set('switch',time.time())
            status('Photon ready')
            last=time.time()
            check=scan=0
            while True:
                now=time.time()
                if now-last>60:
                    self.scan_after_wake=True
                    raise ConnectionError('wake')
                last=now
                if now>=check:
                    self.check()
                    check=now+12
                if now>=scan and not self.get('paused'):
                    self.reconcile()
                    self.scan()
                    scan=now+2
                try:item=self.phone.events.get(timeout=1)
                except queue.Empty:continue
                if item.get('closed'):raise ConnectionError()
                if item.get('reply'):self.inbound(item)
        finally:
            self.phone.close()
            with self.db:self.set('photon',False)

def main():
    os.umask(0o077)
    lock=open(HOME/'worker.lock','w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    w=Worker()
    w.start()
    delay=5
    while True:
        try:w.loop()
        except Exception as exc:
            status(type(exc).__name__+' at '+str(last_line(exc)))
            with w.db:
                w.set('warning','Connection interrupted. Reconnecting automatically.')
                w.set('photon',False)
                w.db.execute("update events set status='Uncertain' where status='Sending'")
            time.sleep(delay)
            delay=min(120,delay*2)

def last_line(exc):
    import traceback
    return traceback.extract_tb(exc.__traceback__)[-1].lineno
if __name__=='__main__':main()
