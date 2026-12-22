import unittest,time,json
from unittest.mock import Mock
from live import Worker,classify

class LiveTests(unittest.TestCase):
    def setUp(self):
        self.w=w=Worker(':memory:')
        w.scan_after_wake=False
        self.addCleanup(w.db.close)
        w.chat('A','Sarah')
        w.chat('B','Portugal Trip')
        w.activate('A',100)
        w.set('replies',True)
    def route(self,text,now=200,**kw):
        return self.w.route(dict(text=text,stamp=now*1000,**kw),now)
    def test_plain(self):
        self.assertEqual(self.route('Hi'),('A','Hi'))
    def test_switch_and_confirmation(self):
        self.w.activate('B',199)
        self.assertEqual(self.route('Hi'),('B','Hi'))
        self.assertEqual(self.route('Hi',1999),('B','Hi'))
        self.assertIsNone(self.route('Hi',2000)[0])
        code=self.w.get('pending')['code']
        self.w.activate('A',2001)
        self.assertEqual(self.route('/confirm '+code,2002),('B','Hi'))
        self.assertIsNone(self.route('/confirm '+code,2003)[0])
    def test_expired(self):
        self.route('test',1901)
        self.assertIsNone(self.route('/confirm '+self.w.get('pending')['code'],2050)[0])
    def test_commands(self):
        self.route('/lock portugaltrip')
        self.assertEqual(self.route('Hi')[0],'B')
        self.assertEqual(self.route('@sarah Thanks'),('A','Thanks'))
        self.assertIn('Portugal',self.route('/who')[1])
        self.route('/unlock')
        self.assertEqual(self.route('guard')[0],'A')
        self.route('/cancel')
        self.assertIsNone(self.w.get('pending'))
    def test_inline(self):
        self.w.add('ev','B','Incoming','Accepted','original')
        self.w.db.execute("update events set photon='phoneid'")
        self.assertEqual(self.route('hey',parent='phoneid'),('B','hey'))
        self.assertIsNone(self.route('hey',parent='notfound')[0])
    def test_ambiguous_names(self):
        self.w.chat('C','Sarah')
        self.assertEqual(self.route('@sarah2 Hey'),('C','Hey'))
    def test_stale(self):
        self.assertIsNone(self.w.route(dict(text='hey',stamp=0),200)[0])
    def test_no_leak(self):
        self.route('private',101)
        self.assertNotIn('private',json.dumps(self.w.status()))
    def test_protect_media(self):
        c={'msgtype':'m.text','body':'Hello','com.beeper.disappearing_timer':{}}
        self.assertEqual(classify(c,False),('Incoming','Hello'))
        self.assertEqual(classify(c,True)[0],'Notice')
        c['com.beeper.disappearing_timer']={'timer':1}
        self.assertEqual(classify(c,False)[0],'Notice')
        self.assertEqual(classify({'msgtype':'m.audio'},False)[0],'Notice')
    def test_end_to_end_fake(self):
        w=self.w
        w.membership=Mock(return_value='fixture')
        w.set('members:A','fixture')
        w.check=Mock(return_value=True)
        w.join=Mock(return_value=True)
        w.safe=Mock(return_value=True)
        w.phone=Mock()
        w.phone.send.return_value='id'
        w.matrix=Mock()
        w.matrix.send.return_value='receipt'
        w.deliver('1','A','Incoming',{'text':'Hello'},activate=True)
        w.deliver('1','A','Incoming',{'text':'Hello'},activate=True)
        self.assertEqual(w.phone.send.call_count,1)
        e=dict(reply='test',stamp=time.time()*1000,text='@sarah yes')
        w.inbound(e)
        w.inbound(e)
        w.matrix.send.assert_called_once_with('A','yes','phone:test')
        w.membership.return_value='changed'
        w.inbound(dict(e,reply='changed'))
        self.assertEqual(w.matrix.send.call_count,1)
        w.set('paused',True)
        w.inbound(dict(e,reply='test2'))
        self.assertEqual(w.matrix.send.call_count,1)

    def test_durable_recovery(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'test.db'
            w=Worker(path)
            with w.db:
                w.set('since',123)
                w.chat('room','Fixture')
                w.activate('room',200)
                w.add('ig:once','room','Incoming','Accepted')
            w.db.close()
            w=Worker(path)
            self.addCleanup(w.db.close)
            self.assertEqual(w.get('since'),123)
            self.assertEqual(w.get('active'),'room')
            self.assertFalse(w.add('ig:once','room','Incoming','Accepted'))

    def test_scan_local_events(self):
        import sqlite3
        w=self.w
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory=sqlite3.Row
        w.ig=w.mx=db
        w.phone=Mock()
        w.phone.send.return_value='ok'
        w.set('since',time.time()-400)
        db.executescript("""
        create table current_state_events(room_id,type,state_key,membership);
        create table portal(id,receiver,mxid,name,other_user_id,message_request,user_blocked,disappear_timer,disappear_type);
        insert into portal values('p','','!r:relay.localhost','Group','',0,0,0,'');
        create table ghost(id,name);
        insert into ghost values('peer','Alex'),('self','Me');
        create table user_login(id,user_mxid);
        insert into user_login values('self','@relay:relay.localhost');
        create table user_portal(portal_id,portal_receiver,login_id,user_mxid);
        insert into user_portal values('p','','self','@relay:relay.localhost');
        create table event_json(event_id,room_id,json);
        create table disappearing_message(mxid);
        create table redactions(event_id,redacts,received_ts);
        create table events(event_id,sender);
        create table reaction(message_id,message_part_id,mxid,room_id,room_receiver,sender_id,emoji,timestamp);
        create table message(id,part_id,mxid,room_id,room_receiver,sender_id,sender_mxid,timestamp,edit_count);
        """)
        for i,(age,who) in enumerate([(500,'peer'),(170,'peer'),(8,'peer'),(7,'self')]):
            stamp=int((time.time()-age)*1000)
            sender='@instagram_'+who+':relay.localhost'
            db.execute("insert into message values('id'||?,'',?,'p','',?,?,?,0)",(str(i),str(i),who,sender,stamp*1000000))
            evt=dict(type='m.room.message',sender=sender,origin_server_ts=stamp,
                     content={'msgtype':'m.text','body':'Hello','com.beeper.disappearing_timer':{}})
            db.execute("insert into event_json values(?,'!r:relay.localhost',?)",(str(i),json.dumps(evt)))
        db.execute('update portal set message_request=1')
        w.scan()
        w.phone.send.assert_not_called()
        db.execute('update portal set message_request=0')
        w.scan()
        w.scan()
        self.assertEqual([c.args[1]['text'] for c in w.phone.send.call_args_list],
          ['🕓 [Group · Alex · Earlier]\nHello','👥 [Group · Alex]\nHello','↗️ [Group · You]\nHello'])
        self.assertEqual(w.get('active'),'!r:relay.localhost')

        db.execute("update portal set other_user_id='peer'")
        db.execute("insert into reaction values('id3','','rx','p','','peer','👍',?)",(int(time.time()*1e9),))
        w.scan()
        w.scan()
        self.assertEqual(w.phone.send.call_count,4)
        self.assertEqual(w.phone.send.call_args.args[1],dict(target='ok',reaction='👍'))

    def test_tapback(self):
        w=self.w
        w.check=w.safe=w.join=Mock(return_value=True)
        w.membership=Mock(return_value='fixture')
        w.set('members:B','fixture')
        w.phone,w.matrix,w.mx,w.ig=Mock(),Mock(),Mock(),Mock()
        w.mx.execute.return_value.fetchone.return_value=None
        w.phone.send.return_value='bubble'
        w.matrix.react.return_value='receipt'
        w.deliver('ig:original','B','Incoming',{},'original')
        e=dict(reply='tap',parent='bubble',reaction='❤',stamp=time.time()*1000)
        w.inbound(e)
        w.inbound(e)
        w.reconcile()
        self.assertEqual(w.db.execute("select status from events where uid='phone:tap'").fetchone()[0],'Bridged')
        self.assertIn('from reaction',w.ig.execute.call_args.args[0])
        self.assertEqual(w.get('active'),'A')
        w.inbound(dict(e,reply='other',parent='unknown'))
        w.inbound(dict(e,reply='stale',stamp=0))
        w.inbound(dict(e,reply='unsupported',reaction='invalid'))
        w.mx.execute.return_value.fetchone.return_value=(1,)
        w.inbound(dict(e,reply='deleted'))
        w.matrix.react.assert_called_once_with('B','original','❤️','phone:tap')
        w.matrix.send.assert_not_called()

    def test_switch_in_transit(self):
        self.w.activate('B',199)
        self.assertIsNone(self.w.route(dict(text='hey',stamp=198000),200)[0])

    def test_shared_video(self):
        for path in ('reel','p','tv'):
            url=f'https://www.instagram.com/{path}/Ab_C-1/'
            c=dict(msgtype='m.image',external_url=url+'?igsh=tracking')
            kind,text=classify(c,False)
            self.assertEqual(kind,'Incoming')
            self.assertTrue(text.endswith(url))
            self.assertEqual(classify(c,True)[0],'Notice')
        self.assertEqual(classify(dict(msgtype='m.video'),False)[0],'Media')
        self.assertEqual(classify(dict(msgtype='m.image',external_url='https://evil.example/reel/a'),False)[0],'Media')

    def test_interleaved_threads(self):
        from live import Matrix
        w=self.w
        w.check=w.safe=w.join=Mock(return_value=True)
        w.membership=Mock(return_value='fixture')
        w.phone,w.mx=Mock(),Mock()
        w.mx.execute.return_value.fetchone.return_value=None
        w.matrix=Matrix.__new__(Matrix)
        w.matrix.request=Mock(return_value={'event_id':'receipt'})
        for i,room in enumerate(('B','B','A')):
            w.set('members:'+room,'fixture')
            w.phone.send.return_value='bubble'+str(i)
            w.deliver('ig:'+str(i),room,'Incoming',{},'event'+str(i),True)
        for i in (1,0,2):
            for reaction in (False,True):
                event=dict(reply=str(i)+str(reaction),parent='bubble'+str(i),stamp=time.time()*1000,text='yes')
                if reaction:event['reaction']='👍'
                w.inbound(event)
                _,path,data=w.matrix.request.call_args.args
                self.assertIn('/rooms/'+('A' if i==2 else 'B')+'/',path)
                relation=data['m.relates_to']
                self.assertEqual((relation if reaction else relation['m.in_reply_to'])['event_id'],'event'+str(i))
        self.assertEqual(w.get('active'),'A')
        w.mx.execute.return_value.fetchone.return_value=(1,)
        w.inbound(dict(reply='deleted',parent='bubble0',stamp=time.time()*1000,text='no'))
        self.assertEqual(w.matrix.request.call_count,6)
