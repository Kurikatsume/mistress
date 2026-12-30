import unittest,tempfile,json,shutil,contextlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,MagicMock,patch
import reliable_voice as r,action_engine as a,wake,app,upgrade081 as u
CFG={"lights":{"küchenlicht":"light.kitchen"},"switches":{"leselampe":"switch.reading"},"sensors":{"temperatur küche":"sensor.temp"},"apps":{},"url":"https://example.test","token":"dummy","http":False}
class Voice(unittest.TestCase):
    def test_examples(self):
        for phrase,kind,value in [
            ("Computer, Licht Küche an","light",True),
            ("Schalte das Licht in der Küche aus","light",False),
            ("Küche dreißig Prozent","dim",30),
            ("Dimme Küchenlicht auf fünfunddreißig Prozent","dim",35),
            ("Steckdose Leselampe an","switch",True),
            ("Status von Temperatur Küche","sensor",None),
            ("Ist Küchenlicht an?","state",None),
            ("Mistress, schalte Küchenlicht aus","light",False)]:
            with self.subTest(phrase=phrase):
                result=r.command(phrase,CFG);self.assertEqual((result.kind,result.value),(kind,value))
    def test_refusals(self):
        for phrase in ("Licht Küche","Küche nicht an","Licht Flur an","Küche an und aus","alle Lichter an","dimme Küche auf 101 Prozent","Küche 0 Prozent","Computer, öffne Powershell","Licht Küche an; cmd"):
            self.assertIsNone(r.command(phrase,CFG),phrase)
    def test_ambiguous(self):
        cfg={**CFG,"lights":{"küche":"light.x","küchenlicht":"light.y"}}
        self.assertIsNone(r.command("Licht Küche an",cfg))
        self.assertEqual(wake.route("Licht Küche an",cfg).kind,"clarify")
    def test_gate_independent(self):
        result={"text":"computer licht küche an","result":[{"conf":.95},{"conf":.35},{"conf":.4},{"conf":.5}]}
        self.assertEqual(wake.utterance(result,wake_gate_only=True),("licht küche an",.95))
        self.assertIsNone(wake.utterance({"text":"mein computer","result":[{"conf":.99},{"conf":.99}]},wake_gate_only=True))
    def test_decode_local(self):
        model=Mock();model.transcribe.return_value=([SimpleNamespace(text="Computer, Licht Küche aus.",avg_logprob=-.2,no_speech_prob=.05)],None)
        text,ok=r.decode(model,b"fake",CFG)
        self.assertTrue(ok);self.assertEqual(r.command(text,CFG).value,False)
        args=model.transcribe.call_args.kwargs
        self.assertEqual(args["language"],"de");self.assertIn("küchenlicht",args["initial_prompt"]);self.assertNotIn("schalte",args["initial_prompt"])
    def test_decode_quality(self):
        for prob,nospeech in [(-1.1,.1),(-.1,.9),(float("nan"),.01)]:
            model=Mock();model.transcribe.return_value=([SimpleNamespace(text="Küche an",avg_logprob=prob,no_speech_prob=nospeech)],None)
            self.assertFalse(r.decode(model,b"fake",CFG)[1])
    def test_connection_read_only(self):
        def req(cfg,path):
            if path=="/api/":return {"message":"API running."}
            return {"entity_id":path.split("/")[-1],"state":"on"}
        request=Mock(side_effect=req)
        self.assertIn("verbunden",r.connection_test(CFG,request));self.assertEqual(request.call_count,4)
        self.assertTrue(all("/services/" not in x.args[1] for x in request.call_args_list))
    def test_fake_api_switch_and_sensor(self):
        request=Mock(side_effect=[{"entity_id":"switch.reading","state":"off"},[],{"entity_id":"switch.reading","state":"on"}])
        self.assertIn("bestätigt",a.execute(r.command("Leselampe an",CFG),CFG,request))
        self.assertEqual(request.call_args_list[1].args[1],"/api/services/switch/turn_on")
        request=Mock(return_value={"entity_id":"sensor.temp","state":"21","attributes":{"unit_of_measurement":"°C"}})
        self.assertEqual(a.execute(r.command("Status von Temperatur Küche",CFG),CFG,request),"temperatur küche: 21 °C")
        self.assertEqual(request.call_count,1)
    def test_extended_grant_server_bound(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"actions.json"
            a.save(p,{**CFG,"extended_origin":"https://other.example"})
            self.assertEqual(a.load(p)["switches"],{})
            a.save(p,{**CFG,"extended_origin":CFG["url"]})
            self.assertEqual(a.load(p)["switches"],CFG["switches"])
    def test_ordinary_knowledge_question_not_blocked(self):
        self.assertFalse(r.device_like("Was ist sichtbares Licht?",CFG))
        self.assertTrue(r.device_like("Mach die Lampe im Flur aus",CFG))
    def test_switch_unverified_no_retry(self):
        response={"entity_id":"switch.reading","state":"off"}
        request=Mock(return_value=response)
        with patch("action_engine.time.sleep"):
            self.assertIn("NICHT bestätigt",a.execute(r.command("Leselampe an",CFG),CFG,request))
        self.assertEqual(sum("/services/" in x.args[1] for x in request.call_args_list),1)
    def test_local_token_transport(self):
        import base64,urllib.error
        cfg={**CFG,"token":base64.b64encode(b"cipher").decode()}
        opener=MagicMock();reply=opener.open.return_value.__enter__.return_value
        reply.read.return_value=b'{"message":"API running."}'
        with patch("action_engine.dpapi",return_value=b"secret-fixture"),patch("action_engine.urllib.request.build_opener",return_value=opener):
            self.assertEqual(a.api(cfg,"/api/")["message"],"API running.")
            req=opener.open.call_args.args[0]
            self.assertEqual(req.get_header("Authorization"),"Bearer secret-fixture")
            self.assertEqual(req.full_url,"https://example.test/api/")
            opener.open.side_effect=urllib.error.HTTPError(req.full_url,401,"unauthorized",None,None)
            with self.assertRaisesRegex(RuntimeError,"Token ungültig"):a.api(cfg,"/api/")
    def test_wake_route_without_ollama(self):
        ob=app.App.__new__(app.App);ob.wake_generation=1;ob.closing=False;ob.ambient_config=Path("unused");ob.busy=Mock();ob.set_text=Mock();ob.prompt=Mock();ob.wake_reply=Mock();ob.set_status=Mock();ob.route_text=Mock();ob.events=Mock();ob.ollama=Mock();ob.ollama.ensure.side_effect=AssertionError("Ollama invoked")
        ob.run_worker=lambda fn:fn()
        ob.ha_catalog={};ob.native_prompt=Mock()
        with patch("ambient.load_actions",return_value=CFG):
            ob.wake_decoded((1,"licht kuche","Computer, Licht Küche an",True))
            ob.native_prompt.assert_called_once_with("Computer, Licht Küche an",wake=True,rough="licht kuche")
            ob.wake_decoded((1,"küchenlicht aus","Licht Küche an",True))
            ob.wake_decoded((1,"licht küche an","Küche an",False))
            ob.wake_decoded((2,"licht küche an","Küche an",True))
            self.assertEqual(ob.native_prompt.call_count,1)
        ob.ollama.ensure.assert_not_called()
    def test_manual_without_ollama(self):
        ob=app.App.__new__(app.App);ob.worker=False;ob.personal_active=False;ob.private_knowledge=Mock();ob.private_knowledge.get.return_value=False;ob.chosen_purpose=app.PURPOSES[1];ob.get_prompt=lambda:"Licht Küche an";ob.ask_local=Mock(side_effect=AssertionError("LLM invoked"));ob.native_prompt=Mock()
        with patch("app.load_actions",return_value=CFG):ob.route_prompt(automatic=True)
        ob.native_prompt.assert_called_once_with();ob.ask_local.assert_not_called()
class Transaction(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"App").mkdir();(root/"Config").mkdir()
            baseline=u.read(u.PKG/"BASELINES081.json")["0.7"]
            old=Path(__file__).resolve().parents[2]/"v07"
            # Synthetic installation on machines without source fixture; exact original files in development workspace.
            for n,h in baseline.items():
                if h:
                    if (old/n).is_file():shutil.copy2(old/n,root/n)
                    else:(root/n).write_text("fixture "+n)
            baseline={n:u.hash_or_none(root/n) for n in baseline}
            cfg={"phase":"installed","volume":1,"ui_version":"0.7","files":{n:v for n,v in baseline.items() if v}}
            (root/"Config"/"installation.json").write_text(json.dumps(cfg));(root/"Config"/"actions.json").write_bytes(b"private credential fixture");(root/"private.db").write_bytes(b"untouched")
            original=u.read
            def fixture(p):return {"0.7":baseline} if p.name=="BASELINES081.json" else original(p)
            with contextlib.ExitStack() as st:
                st.enter_context(patch.object(u,"ROOT",root));st.enter_context(patch.object(u.h,"volume",return_value=1));st.enter_context(patch.object(u,"read",fixture));st.enter_context(patch("builtins.input",side_effect=["UPDATE","ROLLBACK"]))
                u.apply();u.verify();u.rollback()
                self.assertEqual((root/"private.db").read_bytes(),b"untouched");self.assertEqual((root/"Config"/"actions.json").read_bytes(),b"private credential fixture")
                for n,v in baseline.items():self.assertEqual(u.hash_or_none(root/n),v)
                self.assertEqual(u.read(root/"Config"/"installation.json"),cfg)
