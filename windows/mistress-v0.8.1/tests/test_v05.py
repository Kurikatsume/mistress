import unittest,tempfile,sqlite3,sys
from pathlib import Path
from unittest.mock import Mock,patch
import action_engine as a
import app,engine,legacy_helpers as i
class ActionTests(unittest.TestCase):
    def setUp(self):self.cfg={"lights":{"fernsehlicht":"light.tv"},"apps":{"editor":{"path":"x","sha256":"y"}}}
    def test_on(self):self.assertEqual(a.parse("Mistress, schalte das Fernsehlicht an!",self.cfg),a.Action("light","fernsehlicht",True))
    def test_dim(self):self.assertEqual(a.parse("Dimme Fernsehlicht auf 35 Prozent",self.cfg).value,35)
    def test_no_arbitrary(self):
        for p in ["schalte alle lichter aus","schalte fernsehlicht an und aus","schalte fernsehlicht nicht an","starte powershell","dimme fernsehlicht auf 900 %","öffne C:\\test.exe","schalte fernsehlicht an; cmd"]:
            self.assertIsNone(a.parse(p,self.cfg))
    def test_app(self):self.assertEqual(a.parse("Öffne Editor",self.cfg).kind,"app")
    def test_origin(self):
        self.assertEqual(a.origin("https://home.example:8443/"),"https://home.example:8443")
        self.assertEqual(a.origin("http://192.168.1.2:8123",True),"http://192.168.1.2:8123")
        for u in ["http://192.168.1.2","https://u:p@home.example","https://home.example/API","https://home.example/?x","http://8.8.8.8"]:
            with self.assertRaises(ValueError):a.origin(u)
    def test_confirmed(self):
        get=lambda state:{"entity_id":"light.tv","state":state}
        r=Mock(side_effect=[get("off"),[],get("on")])
        self.assertIn("bestätigt",a.execute(a.Action("light","fernsehlicht",True),self.cfg,r))
        self.assertEqual(r.call_args_list[1].args[1:],("/api/services/light/turn_on",{"entity_id":"light.tv"}))
    def test_unavailable_no_write(self):
        r=Mock(return_value={"entity_id":"light.tv","state":"unavailable"})
        with self.assertRaises(ValueError):a.execute(a.Action("light","fernsehlicht",True),self.cfg,r)
        self.assertEqual(r.call_count,1)
    @patch("action_engine.time.sleep")
    def test_no_retry_write(self,_):
        r=Mock(return_value={"entity_id":"light.tv","state":"off"})
        self.assertIn("NICHT bestätigt",a.execute(a.Action("light","fernsehlicht",True),self.cfg,r))
        self.assertEqual(sum("/services/" in c.args[1] for c in r.call_args_list),1)
    def test_no_unsafe_entity(self):
        self.cfg["lights"]["fernsehlicht"]="switch.heater"
        with self.assertRaises(ValueError):a.execute(a.Action("light","fernsehlicht",True),self.cfg,Mock())
    def test_speech_stop_only_owned(self):
        ob=app.App.__new__(app.App);ob.speech_seq=1;pr=Mock();pr.poll.return_value=None;ob.speech=pr
        ob.stop_speech();pr.terminate.assert_called_once();self.assertIsNone(ob.speech);self.assertEqual(ob.speech_seq,2)
    def test_close_while_speaking(self):
        ob=app.App.__new__(app.App);ob.stream=None;ob.worker=True;ob.win=Mock();ob.win.grab_current.return_value=None;ob.ollama=Mock();ob.stop_speech=Mock()
        ob.close();ob.stop_speech.assert_called_once();ob.win.destroy.assert_called_once()
    def test_ollama_close_does_not_find_other_processes(self):
        ob=engine.Ollama(Path("x"),Path("ollama"));ob.proc=Mock();ob.proc.poll.return_value=None;ob.close();ob.proc.terminate.assert_called_once()
class MigrationTests(unittest.TestCase):
    def test_copy_hash_and_preserve(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);src=root/"source";src.write_bytes(b"abc");rec=[]
            i.copy_verified(src,root/"nested"/"copy",rec)
            self.assertEqual(rec[0]["sha256"],i.digest(src));self.assertEqual(src.read_bytes(),b"abc")
            with self.assertRaises(RuntimeError):i.copy_verified(src,root/"nested"/"copy",rec)
    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"a").write_text("a")
            try:(p/"b").symlink_to(p/"a")
            except OSError:self.skipTest("Symlink creation unavailable on this system")
            with self.assertRaises(RuntimeError):list(i.files(p))
    def test_database(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);c=sqlite3.connect(p/"x.db");c.execute("create table a(b)");c.close();i.integrity(p)
            (p/"bad.db").write_bytes(b"bad")
            with self.assertRaises(sqlite3.DatabaseError):i.integrity(p)
    def test_lock(self):
        from runtime_lock import app_lock
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"lock"
            with app_lock(p):
                with self.assertRaises(OSError):
                    with app_lock(p):pass
            with app_lock(p):pass
