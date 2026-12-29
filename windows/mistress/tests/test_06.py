import unittest,tempfile,zipfile,json,contextlib
from pathlib import Path
from unittest.mock import Mock,patch
import wake,ha_bridge,setup_wake,upgrade06 as u,app,ux
CFG={"lights":{"küchenlicht":"light.kitchen","fernsehlicht":"light.tv"},"apps":{"firefox":{"path":"x","sha256":"y"}}}
def result(text,c=.95):
    return {"text":text,"result":[{"word":w,"conf":c} for w in text.split()]}
class WakeTests(unittest.TestCase):
    def test_exact_prefix(self):
        self.assertEqual(wake.utterance(result("computer licht küche an")),("licht küche an",.95))
        self.assertIsNone(wake.utterance(result("mein computer licht küche an")))
        self.assertIsNone(wake.utterance(result("computer",.5)))
    def test_armed(self):self.assertEqual(wake.utterance(result("licht küche aus"),True),("licht küche aus",.95))
    def test_no_confidence(self):
        self.assertIsNone(wake.utterance({"text":"computer licht"}))
        self.assertIsNone(wake.utterance(result("computer an",float("nan"))))
    def test_light(self):
        self.assertEqual(wake.route("licht küchenlicht an",CFG).value.kind,"light")
        self.assertEqual(wake.route("licht küche an",CFG).value.name,"küchenlicht")
        self.assertFalse(wake.route("küchenlicht aus",CFG).value.value)
    def test_ambiguous_light(self):
        cfg={"lights":{"küche":"light.x","küchelicht":"light.y"},"apps":{}}
        self.assertEqual(wake.route("licht küche an",cfg).kind,"clarify")
    def test_bare_light_no_toggle(self):self.assertEqual(wake.route("licht küche",CFG).kind,"clarify")
    def test_no_unapproved(self):
        for s in ("licht flur aus","starte powershell","schalte alle lichter aus","schalte küchenlicht an und aus","frag chatgpt","format c:","öffne C:\\test.exe"):
            self.assertEqual(wake.route(s,CFG).kind,"clarify")
    def test_think_routes(self):
        for text,kind in [("denk nach wann schlafen","think"),("nachdenken persönlich soll ich schlafen","personal"),("recherchiere quarks","knowledge")]:
            self.assertEqual(wake.route(text,CFG).kind,kind)
    def test_clock(self):self.assertEqual(wake.route("wie spät ist es",CFG),wake.Intent("read","clock"))
    def test_program(self):self.assertEqual(wake.route("öffne firefox",CFG).value.kind,"app")
    def test_stop(self):self.assertEqual(wake.route("ruhe",CFG).kind,"stop")
    def test_mute(self):self.assertEqual(wake.route("mikrofon aus",CFG).kind,"off")
    def test_bounded_queue(self):
        listener=wake.Listener(None,None,None,None)
        for i in range(100):listener.callback(b"12",1,None,False)
        self.assertEqual(listener.audio.qsize(),24);self.assertTrue(listener.overflow.is_set())
    def test_no_light_without_confidence(self):
        o=app.App.__new__(app.App);o.wake_generation=1;o.worker=False;o.win=Mock();o.win.grab_current.return_value=None;o.speech=None;o.ambient_config=Path("x");o.wake_reply=Mock();o.set_text=Mock();o.prompt=Mock();o.busy=Mock();o.run_worker=Mock();o.wake_status=Mock()
        with patch("ambient.load_actions",return_value=CFG):
            o.wake_event(1,"wake_command",("küchenlicht an",.75,b"",16000))
        o.run_worker.assert_not_called();o.wake_reply.assert_called_once()
    def test_stale_command(self):
        o=app.App.__new__(app.App);o.wake_generation=3;o.stop_speech=Mock()
        o.wake_event(2,"wake_command",("ruhe",.95,b"",16000));o.stop_speech.assert_not_called()
    def test_stop_during_speech(self):
        o=app.App.__new__(app.App);o.wake_generation=1;o.ambient_config=Path("x");o.stop_speech=Mock();o.wake_status=Mock()
        with patch("ambient.load_actions",return_value=CFG):
            o.wake_event(1,"wake_command",("ruhe",.95,b"",16000))
        o.stop_speech.assert_called_once()
    def test_external_model_path(self):
        self.assertIn("Mistress-Modelle",str(setup_wake.MODEL_ROOT))
class ArchiveTests(unittest.TestCase):
    def test_zip_path_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"z.zip"
            with zipfile.ZipFile(p,"w") as z:z.writestr(setup_wake.MODEL+"/../../evil","no")
            with self.assertRaises(ValueError):setup_wake.extract(p,Path(d)/"dest")
    def test_zip_valid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"z.zip"
            with zipfile.ZipFile(p,"w") as z:z.writestr(setup_wake.MODEL+"/am/final.mdl","yes")
            setup_wake.extract(p,Path(d)/"dest")
            self.assertTrue((Path(d)/"dest"/setup_wake.MODEL/"am"/"final.mdl").exists())
class BridgeTests(unittest.TestCase):
    def test_no_replay_and_only_status(self):
        event=Mock();bridge=ha_bridge.Bridge({},event);bridge.stop_event=Mock();bridge.stop_event.is_set.side_effect=[False,False,True]
        with patch("ha_bridge.api",side_effect=[{"entity_id":ha_bridge.BUTTON,"state":"old"},[],{"entity_id":ha_bridge.BUTTON,"state":"new"},[]]) as api:
            bridge.run()
        event.assert_called_once_with("ha_stop",None)
        self.assertEqual(api.call_args_list[1].args[2],{"entity_id":ha_bridge.STATUS,"value":"Online"})
class Transaction(unittest.TestCase):
    def test_full_update_rollback(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"App").mkdir();(root/"Config").mkdir()
            baseline=u.read(u.PKG/"BASELINE06.json")
            old=Path(__file__).resolve().parents[2]/"v051"
            if old.exists():
                for n,h in baseline.items():
                    if h:shutil.copy2(old/n,root/n)
            else:
                for n,h in baseline.items():
                    if h:(root/n).write_text("original "+n)
                baseline={n:u.hash_or_none(root/n) for n in baseline}
            cfg={"phase":"installed","volume":1,"ui_version":"0.5.1","files":{n:v for n,v in baseline.items() if v}}
            (root/"Config"/"installation.json").write_text(json.dumps(cfg));(root/"private.db").write_bytes(b"untouched")
            original=u.read
            def fixture(p):return baseline if p.name=="BASELINE06.json" else original(p)
            with contextlib.ExitStack() as st:
                st.enter_context(patch.object(u,"ROOT",root));st.enter_context(patch.object(u.h,"volume",return_value=1));st.enter_context(patch.object(u,"read",fixture));st.enter_context(patch("builtins.input",side_effect=["UPDATE","ROLLBACK"]))
                u.apply();u.verify();u.rollback();self.assertEqual((root/"private.db").read_bytes(),b"untouched")
                for n,v in baseline.items():self.assertEqual(u.hash_or_none(root/n),v)
                self.assertEqual(u.read(root/"Config"/"installation.json"),cfg)
