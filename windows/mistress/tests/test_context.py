import os,sys,unittest,tempfile,shutil
from pathlib import Path
from unittest.mock import patch,Mock
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT/"test-fixture"))
import context_engine as e
from knowledge import Store
import app

class ContextTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.store=Store(self.root)
        self.data=dict(version=1,summary="Die Testfigur mag Origami und Papier.",source="# Reisen\nZug Beispielstadt um zwölf.\n# Teilhabe\nMenschen treffen im Musterpark.",name="Test.md",ctx=4096)
    def tearDown(self):self.temp.cleanup()
    def test_roundtrip(self):
        e.save(self.root,self.data);self.assertEqual(e.load(self.root),self.data)
    def test_bound(self):
        d={**self.data,"summary":"x"*4201}
        with self.assertRaises(ValueError):e.save(self.root,d)
    def test_summary_always(self):
        m,rows,h,b=e.construct(self.data,"Was brauche ich?",[],[])
        self.assertIn("Origami",m[0]["content"]);self.assertIn("Was brauche ich?",m[-1]["content"])
    def test_budget_and_history(self):
        rows=[dict(title="A",text="x"*1500,source="s") for _ in range(20)]
        m,rs,h,b=e.construct(self.data,"Frage",rows,[("alt","Antwort")])
        self.assertLessEqual(sum(len(x["content"])+32 for x in m),b)
        self.assertLess(len(rs),20)
        m,rs,h,b=e.construct(self.data,"Frage",[],[("alt","Antwort")]);self.assertEqual(h,1)
    def test_lexical(self):
        rows,mode=e.pick(self.root,self.data,"Beispielstadt");self.assertIn("Zug",rows[0]["text"])
    def test_semantic_without_overlap(self):
        with patch.object(e,"model_digest",return_value="abc"),patch.object(e,"embed",return_value=[[1.,0.],[0.,1.]]):
            self.assertEqual(e.build_index(self.root,self.data),2)
        with patch.object(e,"model_digest",return_value="abc"),patch.object(e,"embed",return_value=[[0.,1.]]):
            rows,mode=e.pick(self.root,self.data,"Bekanntschaften")
        self.assertIn("Menschen",rows[0]["text"]);self.assertIn("Hybrid",mode)
    def test_stale_index_falls_back(self):
        with patch.object(e,"model_digest",return_value="abc"),patch.object(e,"embed",return_value=[[1.,0.],[0.,1.]]):e.build_index(self.root,self.data)
        with patch.object(e,"embed",side_effect=AssertionError):
            rows,mode=e.pick(self.root,{**self.data,"source":self.data["source"]+" neu"},"Beispielstadt")
        self.assertIn("Beispielstadt",rows[0]["text"]);self.assertIn("veraltet",mode)
    def test_cancel_keeps_cache(self):
        with patch.object(e,"model_digest",return_value="abc"),patch.object(e,"embed",return_value=[[1.,0.],[0.,1.]]):e.build_index(self.root,self.data)
        p=e.vector_path(self.root);old=p.read_bytes()
        with patch.object(e,"model_digest",return_value="abc"):
            with self.assertRaises(ValueError):e.build_index(self.root,self.data,cancel=lambda:True)
        self.assertEqual(p.read_bytes(),old)
    def test_local_request_context_and_private(self):
        self.store.save("private","memory","Beispielstadt","Beispielstadt marker 7391","privat")
        self.store.save("public","knowledge","Beispielstadt","Beispielstadt marker 9999","public")
        def fake(url,*args,**kw):
            self.assertTrue(url.startswith("http://127.0.0.1:11435/"));self.assertTrue(kw["local"])
            if url.endswith("/tags"):return {"models":[{"name":e.MODEL}]}
            payload=args[0];self.assertEqual(payload["options"]["num_ctx"],4096)
            m=str(payload["messages"]);self.assertIn("Origami",m);self.assertIn("7391",m);self.assertNotIn("9999",m)
            return {"message":{"content":"Testantwort"},"prompt_eval_count":666,"eval_count":11}
        with patch.object(e,"http_json",side_effect=fake):
            a,m=e.answer(self.root,self.store,self.data,"Beispielstadt")
        self.assertIn("666",a);self.assertIn("Grundkontext",a);self.assertTrue(m["personal"])
    def test_missing_summary_stops(self):
        with patch.object(e,"http_json",side_effect=AssertionError):
            with self.assertRaises(Exception):e.answer(self.root,self.store,{**self.data,"summary":""},"Frage")
    def test_cloud_and_router_guard(self):
        a=object.__new__(app.App);a.worker=False;a.personal_active=True
        a.ask_personal=Mock();a.set_status=Mock();a.get_prompt=Mock(side_effect=AssertionError)
        a.route_prompt();a.ask_personal.assert_called_once();a.ask_cloud();a.copy_prompt()
    def test_stopped_session_discards_history(self):
        a=object.__new__(app.App);a.personal_active=True;a.personal_history=[("privat","antwort")]
        a.stop_personal();self.assertFalse(a.personal_active);self.assertEqual(a.personal_history,[])
