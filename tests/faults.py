import errno, os, tempfile, unittest
from unittest.mock import patch

tmp=tempfile.TemporaryDirectory()
os.environ.update(XDG_CONFIG_HOME=tmp.name+'/cfg', XDG_STATE_HOME=tmp.name+'/state',
                  HOME=tmp.name, GSETTINGS_BACKEND='memory')
from engine import core as c
from engine import schedule as s
from liu import legacy
lock=c.init()
key=c.I+'/gtk-theme'
new=dict(c.DEFAULT,mode='day')
def fail(): raise RuntimeError('hook')

class Faults(unittest.TestCase):
    def setUp(self):
        c.put(key,'original')
        c.write(c.CONFIG,c.DEFAULT)

    def test_interrupt_then_replay(self):
        with self.assertRaises(KeyboardInterrupt):
            c.transaction(new,{key:'applied'},lambda: (_ for _ in ()).throw(KeyboardInterrupt()))
        self.assertEqual(c.current([key])[key],'applied')
        c.recover()
        c.recover()
        self.assertEqual(c.current([key])[key],'original')
        self.assertEqual(c.read(c.CONFIG),c.DEFAULT)

    def test_disk_full_after_key(self):
        real=c.write
        def full(p,*args):
            if p==c.CONFIG: raise OSError(errno.ENOSPC,'injected')
            real(p,*args)
        with patch.object(c,'write',full),self.assertRaises(OSError):
            c.transaction(new,{key:'applied'})
        self.assertEqual(c.current([key])[key],'original')
        self.assertEqual(c.read(c.CONFIG),c.DEFAULT)

    def test_rollback_failure(self):
        real=c.put
        def blocked(k,v):
            if v=='original': raise PermissionError
            real(k,v)
        with patch.object(c,'put',blocked),self.assertRaises(PermissionError):
            c.transaction(new,{key:'applied'},fail)
        self.assertTrue((c.STATE/'pending.json').exists())
        c.recover()
        self.assertEqual(c.current([key])[key],'original')

    def test_external_after_write(self):
        def external():
            c.put(key,'later')
            c.write(c.CONFIG,dict(new,profile='visual'))
            fail()
        with self.assertRaises(RuntimeError):
            c.transaction(new,{key:'applied'},external)
        c.recover()
        self.assertEqual(c.current([key])[key],'later')
        self.assertEqual(c.read(c.CONFIG)['profile'],'visual')

    def test_interrupt_after_unit_install(self):
        def interrupted():
            s.schedule(new)
            raise KeyboardInterrupt
        with patch.object(s,'ctl'):
            with self.assertRaises(KeyboardInterrupt):
                c.transaction(new,{key:'applied'},interrupted)
            self.assertTrue(s.INTENT.exists())
            s.recover_units()
            c.recover()
            self.assertFalse((s.UNITDIR/'liu-os.timer').exists())
            self.assertEqual(c.read(c.CONFIG),c.DEFAULT)
            c.transaction(new,{key:'applied'},lambda:s.schedule(new))
            self.assertFalse(s.INTENT.exists())
            s.schedule(new,True)

    def test_unit_link(self):
        s.UNITDIR.mkdir(parents=True,exist_ok=True)
        link=s.UNITDIR/'liu-os.timer'
        link.symlink_to(c.CONFIG)
        before=c.CONFIG.read_bytes()
        try:
            with self.assertRaises(RuntimeError): s.schedule(new)
            self.assertEqual(c.CONFIG.read_bytes(),before)
        finally: link.unlink()

    def test_legacy(self):
        directory=s.UNITDIR/'timers.target.wants'
        directory.mkdir(parents=True,exist_ok=True)
        link=directory/'liu-cats.timer'
        link.symlink_to(c.ROOT/'liu-cats.timer')
        with self.assertRaises(RuntimeError): legacy()
        link.unlink()
        legacy()
        c.transaction(new,{key:'applied'})
        self.assertEqual(c.read(c.STATE/'last.json')['before']['values'][key],'original')

    def test_service_rollback_failure(self):
        with patch.object(s,'ctl',side_effect=RuntimeError('offline')):
            with self.assertRaises(RuntimeError):
                c.transaction(new,{key:'applied'},lambda:s.schedule(new))
        self.assertEqual(c.current([key])[key],'original')
        self.assertTrue(s.INTENT.exists())
        with patch.object(s,'ctl'):
            s.recover_units()
            s.recover_units()
        self.assertFalse((s.UNITDIR/'liu-os.timer').exists())

unittest.main(verbosity=2)
