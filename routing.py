"""Persistent live routing. Local simulation has no access to this database."""
import json, re, secrets, sqlite3, time, unicodedata
from pathlib import Path

HOME=Path(__file__).resolve().parent/'.relay'
def clean(s):
    return ' '.join(''.join(c for c in s or '' if c.isprintable() and c not in '[]').split())[:65]

class Router:
    def __init__(self,path=HOME/'live.db'):
        self.db=sqlite3.connect(path,timeout=10)
        self.db.row_factory=sqlite3.Row
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA secure_delete=ON;
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
        CREATE TABLE IF NOT EXISTS chats(room TEXT PRIMARY KEY,alias TEXT UNIQUE,name TEXT,updated REAL);
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,uid TEXT UNIQUE,room TEXT,kind TEXT,
          status TEXT,stamp REAL,photon TEXT,receipt TEXT,source TEXT);
        CREATE INDEX IF NOT EXISTS mapped ON events(photon);
        """)
    def get(self,k,default=None):
        row=self.db.execute('select value from settings where key=?',(k,)).fetchone()
        return json.loads(row[0]) if row else default
    def set(self,k,v):
        self.db.execute('insert or replace into settings values(?,?)',(k,json.dumps(v)))
    def add(self,uid,room,kind,status,source=None):
        return self.db.execute('insert or ignore into events(uid,room,kind,status,stamp,source) values(?,?,?,?,?,?)',
                               (uid,room,kind,status,time.time(),source)).rowcount
    def chat(self,room,name):
        if not self.alias(room):
            base=re.sub('[^a-z0-9]+','',unicodedata.normalize('NFKD',name).lower())[:22] or 'chat'
            alias=base
            i=1
            while self.resolve(alias):
                i+=1
                alias=base+str(i)
            self.db.execute('insert into chats values(?,?,?,?)',(room,alias,name,time.time()))
        self.db.execute('update chats set name=?,updated=? where room=?',(name,time.time(),room))
    def resolve(self,alias):
        r=self.db.execute('select room from chats where alias=?',(alias.lower().lstrip('@'),)).fetchone()
        return r[0] if r else None
    def alias(self,room):
        r=self.db.execute('select alias from chats where room=?',(room,)).fetchone()
        return r[0] if r else None
    def describe(self,room):
        r=self.db.execute('select name,alias from chats where room=?',(room,)).fetchone()
        return f"{r[0]} (@{r[1]})" if r else 'none'
    def activate(self,room,now):
        if self.get('active')!=room:
            self.set('switch',now)
        self.set('active',room)
        self.set('last',now)
    def original(self,parent):
        if not parent:return None
        rows=self.db.execute("""select room,coalesce(source,case when kind='Media' and uid like 'media:%'
                then substr(uid,7) end) from events where photon=? and status='Accepted'
                and kind in ('Incoming','Earlier','Media','Mirrored')
            union all select room,receipt from events where uid=? and kind='Reply' and status='Bridged'
            limit 2""",(parent,'phone:'+parent)).fetchall()
        return rows[0] if len(rows)==1 and rows[0][1] else None
    def route(self,event,now):
        """Return (destination, text). A missing destination is a notice to the owner."""
        msg=event['text'].strip()
        parent=event.get('parent')
        locked=self.get('lock')
        room=locked or self.get('active')
        pending=self.get('pending')
        if pending and pending['expires']<now:
            self.set('pending',None)
            pending=None
        if not msg or len(msg)>1000 or msg.startswith('!'):
            return None,'Reply blocked. Use plain text up to 1,000 characters.'
        if not 0<=now-event['stamp']/1000+3<=123:
            return None,'Delayed reply held back. Send again using @alias.'
        cmd,_,arg=msg.partition(' ')
        cmd=cmd.lower()
        arg=arg.strip()
        explicit=False
        if cmd.startswith('/'):
            if cmd=='/who':return None,'🎯 Reply target: '+self.describe(room)
            if cmd=='/recent':
                return None,'\n'.join('💬 '+self.describe(r[0]) for r in self.db.execute('select room from chats order by updated desc limit 15')) or '📭 No chats yet.'
            if cmd=='/cancel':
                self.set('pending',None)
                return None,'Cancelled.'
            if cmd=='/lock' or cmd=='/unlock':
                lock=self.resolve(arg) if cmd=='/lock' else None
                if cmd=='/lock' and not lock:return None,'Unknown alias. Try /recent.'
                self.set('lock',lock)
                self.set('pending',None)
                self.set('switch',now)
                return None,('🔒 Locked to ' if lock else '🔓 Unlocked. Target: ')+self.describe(lock or self.get('active'))
            if cmd=='/confirm' and pending and secrets.compare_digest(arg.encode(),pending['code'].encode()):
                self.set('pending',None)
                return pending['room'],pending['body']
            return None,'No action taken. Try /who, /recent, /lock alias, /unlock or /cancel.'
        if parent:
            row=self.original(parent)
            if not row or cmd.startswith('@'):return None,'Ambiguous inline reply. Send a fresh message with @alias.'
            room=row[0]
            explicit=True
        elif cmd.startswith('@'):
            room=self.resolve(cmd)
            if not room or not arg or arg.startswith(('!','/')):return None,'Use an alias from /recent followed by your message.'
            msg=arg
            explicit=True
        if not room:return None,'No active conversation. Try /recent.'
        if not explicit:
            if pending:return None,'Confirm or /cancel the previous reply first.'
            if (not locked and (now-self.get('last',0)>1800 or
                                event['stamp']/1000<self.get('switch',0))):
                code=secrets.token_hex(4)
                self.set('pending',dict(code=code,room=room,body=msg,expires=now+120))
                return None,'⏳ Send to '+self.describe(room)+'? Reply /confirm '+code+' within 2 minutes or /cancel.'
        self.set('pending',None)
        return room,msg
    def status(self):
        now=time.time()
        with self.db:
            pending=self.get('pending')
            return dict(online=now-self.get('beat',0)<45,instagram=self.get('ig',False),
                photon=self.get('photon',False),paused=self.get('paused',False),replies=self.get('replies',False),
                locked=bool(self.get('lock')),target=self.describe(self.get('lock') or self.get('active')),
                held=self.describe(pending['room']) if pending and pending['expires']>now else None,
                since=self.get('since'),beat=self.get('beat'),warning=self.get('warning'),
                chats=[dict(r) for r in self.db.execute('select name,alias,updated from chats order by updated desc')],
                events=[dict(r) for r in self.db.execute('select e.kind,e.status,e.stamp,c.name,c.alias from events e left join chats c using(room) order by seq desc limit 50')])
