from unittest import TestCase
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import instagram_login as login

class LoginTests(TestCase):
    def test_blank_password(self):
        with patch('getpass.getpass',side_effect=['','synthetic']),redirect_stdout(StringIO()) as out:
            self.assertEqual(login.hidden_input('Password'),'synthetic')
        self.assertIn('Nothing submitted',out.getvalue())
        self.assertNotIn('synthetic',out.getvalue())

    def test_interrupt(self):
        with patch('getpass.getpass',side_effect=KeyboardInterrupt),self.assertRaises(KeyboardInterrupt):
            login.hidden_input('Password')

    def test_v3_strings(self):
        with patch('builtins.input',return_value='2'),redirect_stdout(StringIO()) as out:
            self.assertEqual(login.choose_method(['totp','SMS']),'SMS')
        self.assertIn('2 Text message',out.getvalue())
    def test_bad_menu(self):
        for options in [None, [], [None], ['sms',{}], 'sms']:
            with self.assertRaises(SystemExit):
                login.choose_method(options)
    def test_choose(self):
        with patch('builtins.input',side_effect=['0','3','2']), redirect_stdout(StringIO()):
            self.assertEqual(login.choose_method([{'value':'totp'},{'value':'sms','label':'Text'}]),'sms')
    def test_cancel(self):
        with patch('builtins.input',return_value=''),redirect_stdout(StringIO()),self.assertRaises(SystemExit):
            login.choose_method([{'value':'sms'}])
    def test_flow(self):
        def step(key,**kwargs):
            return dict(login_id='demo',type='user_input',step_id=key,user_input={'fields':[dict(id=key,type='select',**kwargs)]})
        responses=[{'logins':[]},step('verification_method',options=['totp','sms']),step('verification_code'),{'type':'complete'},{'logins':['demo']}]
        sent=[]
        def fake(path,fields=None):
            sent.append(dict(fields or {}))
            return responses.pop(0)
        with patch.object(login,'call',fake),patch('sys.stdin.isatty',return_value=True),patch('builtins.input',return_value='1'),patch('getpass.getpass',return_value='synthetic'),redirect_stdout(StringIO()) as out:
            login.main()
        self.assertEqual(sent[2:4],[{'verification_method':'totp'},{'verification_code':'synthetic'}])
        self.assertNotIn('synthetic',out.getvalue())
