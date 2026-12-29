import time
import unittest
from unittest.mock import patch
import relay_control as control

class ControlTests(unittest.TestCase):
    def test_stale(self):
        self.assertIn('offline',control.info(dict(beat=time.time()-60,ig=True,photon=True)))
    def test_restart(self):
        with patch.object(control,'PLIST'),patch.object(control,'ROOT'),patch.object(control,'launch',return_value=0) as run,patch.object(control,'state',return_value=dict(beat=time.time()+1,ig=True,photon=True,paused=True)),patch.object(control.time,'sleep'):
            self.assertEqual(control.restart(),'Connected · Paused')
            run.assert_called_with('kickstart','-k',control.JOB)
    def test_bootstrap(self):
        with patch.object(control,'PLIST'),patch.object(control,'ROOT'),patch.object(control,'launch',side_effect=[1,0,0]) as run,patch.object(control,'state',return_value=dict(beat=time.time()+1,ig=True,photon=True)),patch.object(control.time,'sleep'):
            self.assertEqual(control.restart(),'Connected · Receive only')
            run.assert_called_with('bootstrap',control.DOMAIN,str(control.PLIST))
