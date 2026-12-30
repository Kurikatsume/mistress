"""Regression cases for fail-closed authorization and 0.8.1 transactions."""
import contextlib,hashlib,json,tempfile,unittest,shutil
from pathlib import Path
from unittest.mock import Mock,MagicMock,patch
import voice_policy as p
import upgrade081 as u
import native_ui
import action_engine
import ha_native
C={"light.example":{"names":("Leselicht",),"room":("Büro",)}}
class Policy(unittest.TestCase):
    def test_exact_agreement(self):
        self.assertEqual(p.agreed_light("leselicht an","Computer, schalte Leselicht ein",C),("light.example","on"))
    def test_unique_room_light(self):
        self.assertEqual(p.light_target("licht büro an",C),("light.example","on"))
        self.assertIsNone(p.light_target("licht büro an",{**C,"light.other":C["light.example"]}))
    def test_missing_polarity(self):
        self.assertIsNone(p.agreed_light("leselicht","leselicht an",C))
    def test_disagree(self):
        self.assertIsNone(p.agreed_light("leselicht an","leselicht aus",C))
    def test_group_and_other_domains(self):
        for phrase in ("alle lichter an","leselicht nicht an","leselicht und lampe an","leselicht","leselicht an und aus"):
            self.assertIsNone(p.light_target(phrase,C))
        self.assertIsNone(p.light_target("leselicht an",{"switch.example":C["light.example"]}))
    def test_alias_collision_across_domains(self):
        self.assertIsNone(p.light_target("leselicht an",{**C,"button.example":C["light.example"]}))
    def test_revocation(self):
        req=Mock()
        with self.assertRaises(ValueError):p.apply_light({},("light.example","on"),{},req)
        req.assert_not_called()
    def test_state_and_no_repeat(self):
        req=Mock(side_effect=[{"entity_id":"light.example","state":"off"},[],{"entity_id":"light.example","state":"off"}])
        self.assertIn("nicht bestätigt",p.apply_light({},("light.example","on"),C,req))
        self.assertEqual(req.call_count,3)
        self.assertEqual(req.call_args_list[1].args[1:],("/api/services/light/turn_on",{"entity_id":"light.example"}))
    def test_unavailable(self):
        req=Mock(return_value={"entity_id":"light.example","state":"unavailable"})
        with self.assertRaises(ValueError):p.apply_light({},("light.example","on"),C,req)
        self.assertEqual(req.call_count,1)
    def test_only_read_when_already_correct(self):
        req=Mock(return_value={"entity_id":"light.example","state":"on"})
        p.apply_light({},("light.example","on"),C,req);self.assertEqual(req.call_count,1)
    def test_screen_confirmation_for_other_wake_command(self):
        o=native_ui.NativeUI();o.worker=False;o.personal_active=False;o.private_knowledge=Mock();o.private_knowledge.get.return_value=False;o.ha_catalog=C;o.run_worker=Mock()
        with patch("native_ui.messagebox.askyesno",return_value=False) as confirm:
            o.native_prompt("aktiviere szene",wake=True,rough="aktiviere szene")
            confirm.assert_called_once();o.run_worker.assert_not_called()
    def test_private_guard_even_for_wake(self):
        o=native_ui.NativeUI();o.worker=False;o.personal_active=True;o.run_worker=Mock()
        with patch("native_ui.messagebox.showinfo"):
            o.native_prompt("leselicht an",wake=True,rough="leselicht an");o.run_worker.assert_not_called()
class Portable(unittest.TestCase):
    def test_in_memory_provider(self):
        opener=MagicMock();response=Mock();response.read.return_value=b'{"message":"API running."}'
        opener.open.return_value.__enter__.return_value=response
        with patch("action_engine.dpapi",side_effect=AssertionError("DPAPI invoked")),patch("action_engine.urllib.request.build_opener",return_value=opener):
            action_engine.api({"url":"https://example.test","http":False},"/api/",token_provider=lambda:"synthetic")
            req=opener.open.call_args.args[0]
            self.assertEqual(req.get_header("Authorization"),"Bearer synthetic")
    def test_http_refused(self):
        with self.assertRaises(ValueError):action_engine.origin("http://192.168.1.2",False)
class Transaction(unittest.TestCase):
    def scenario(self,version,fail=False):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);(root/"App").mkdir();(root/"Config").mkdir()
            base=u.read(u.PKG/"BASELINES081.json")[version]
            source=u.PKG.parent/("v07" if version=="0.7" else "v08")
            # Packaged tests use synthetic source if the original tree is absent.
            real=source.is_dir()
            for n,h in base.items():
                if h is not None:
                    if real:shutil.copy2(source/n,root/n)
                    else:(root/n).write_text("fixture:"+n)
            actual={n:u.hash_or_none(root/n) for n in base}
            if real:self.assertEqual(actual,base)
            cfg={"phase":"installed","volume":1,"ui_version":version,"files":{n:h for n,h in actual.items() if h}}
            (root/"Config"/"installation.json").write_text(json.dumps(cfg));(root/"Config"/"actions.json").write_bytes(b"synthetic secret")
            original=u.read
            def read(f):return {version:actual} if f.name=="BASELINES081.json" and not real else original(f)
            with contextlib.ExitStack() as st:
                st.enter_context(patch.object(u,"ROOT",root));st.enter_context(patch.object(u.h,"volume",return_value=1));st.enter_context(patch.object(u,"read",side_effect=read));st.enter_context(patch("builtins.input",side_effect=["UPDATE","ROLLBACK"]))
                if fail:
                    with patch.object(u,"verify",side_effect=RuntimeError("fixture")):
                        with self.assertRaises(RuntimeError):u.apply()
                else:u.apply();u.verify();u.rollback()
                self.assertEqual(u.read(root/"Config"/"installation.json"),cfg)
                self.assertEqual((root/"Config"/"actions.json").read_bytes(),b"synthetic secret")
                self.assertEqual({n:u.hash_or_none(root/n) for n in actual},actual)
    def test_direct_07(self):self.scenario("0.7")
    def test_direct_08(self):self.scenario("0.8")
    def test_automatic_rollback_after_failure(self):self.scenario("0.8",True)
