"""Offline unit and dispatch tests for Mistress Router."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from router import *
import app

class RouterTests(unittest.TestCase):
    def test_default_local(self):
        for prompt in ["Hallo", "Erkläre TLS 1.3", "Was ist ChatGPT?", "Erkläre Home Assistant", "Schreibe einen PowerShell-Befehl"]:
            self.assertEqual(classify(prompt).target,"local")
    def test_explicit_cloud_proposal_only(self):
        for prompt in ["Frag ChatGPT: Erkläre TLS", "ChatGPT: Erkläre das", "Mistress, frage OpenAI: Hallo"]:
            self.assertEqual(classify(prompt).target,"cloud")
        for prompt in ["Frag ChatGPT nicht", "ChatGPT: keine Cloud", "Ich möchte ChatGPT nicht verwenden", "Erkläre den Satz 'Frag ChatGPT'"]:
            self.assertEqual(classify(prompt).target,"local")
    def test_read_tools(self):
        for prompt, target in [("Wie spät ist es?", "clock"),("Welches Datum haben wir heute?", "clock"),("Zeige den Speicherplatz","disk"),("Ollama-Status","ollama"),("Welche Modelle laufen gerade?","ollama")]:
            self.assertEqual(classify(prompt).target,target)
    def test_disabled_adapters(self):
        self.assertEqual(classify("Schalte das Licht aus").target,"ha")
        self.assertEqual(classify("CCC: Welche Vorträge laufen?").target,"ccc")
        self.assertIn("kein Gerät",read_tool("ha",Path.home()))
        self.assertIn("keine Anfrage",read_tool("ccc",Path.home()))
    def test_override(self):
        self.assertEqual(classify("ChatGPT: hi",LABELS["local"]).target,"local")
        self.assertEqual(classify("hi",LABELS["cloud"]).target,"cloud")
        self.assertEqual(classify("hi","injected").target,"local")
    def test_direct_tool_no_prompt_argument(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("GiB",read_tool("disk",d))
        self.assertIn("Lokale Zeit",read_tool("clock",Path.home()))
        with self.assertRaises(ValueError): read_tool("powershell.exe",Path.home())
    @patch("router.http_json")
    def test_ollama_readonly(self, http):
        http.side_effect=[{"models":[{"name":"qwen"}]},{"models":[]}]
        self.assertIn("qwen",read_tool("ollama",Path.home()))
        self.assertEqual([x.args[0] for x in http.call_args_list],[LOCAL+"/api/tags",LOCAL+"/api/ps"])
        self.assertTrue(all(x.kwargs["local"] for x in http.call_args_list))
    @patch("router.http_json")
    def test_classification_has_no_side_effects(self,http):
        for label in MODES: classify("Frag ChatGPT: Hallo",label)
        http.assert_not_called()

class DispatchTests(unittest.TestCase):
    def make(self,prompt,mode=AUTO):
        instance=app.App.__new__(app.App)
        instance.worker=False;instance.personal_active=False
        instance.profiles=Mock();instance.profiles.current.return_value=("Freier Router",{"strict":False})
        instance.private_knowledge=Mock();instance.private_knowledge.get.return_value=False
        instance.get_prompt=Mock(return_value=prompt)
        instance.mode=Mock(); instance.mode.get.return_value=mode
        instance.route_text=Mock(); instance.set_status=Mock()
        instance.ask_local=Mock(); instance.ask_cloud=Mock()
        instance.busy=Mock(); instance.events=Mock()
        instance.run_worker=lambda fn:fn()
        return instance
    def test_strict_routes_only_to_evidence(self):
        a=self.make("ChatGPT: Hallo");a.profiles.current.return_value=("Strict",{"strict":True})
        a.route_prompt(automatic=True);a.ask_local.assert_called_once();a.ask_cloud.assert_not_called()
    @patch("app.cloud_chat")
    def test_private_blocks_cloud(self,transport):
        a=self.make("Test");a.private_knowledge.get.return_value=True
        app.App.ask_cloud(a);transport.assert_not_called()
    def test_auto_cloud_never_calls_transport(self):
        a=self.make("ChatGPT: Hallo")
        a.route_prompt(automatic=True)
        a.ask_cloud.assert_not_called()
        a.ask_local.assert_not_called()
        a.route_prompt()
        a.ask_cloud.assert_called_once()
    def test_auto_local(self):
        a=self.make("Hallo")
        a.route_prompt(automatic=True)
        a.ask_local.assert_called_once()
        a.ask_cloud.assert_not_called()
    def test_local_tool_no_llm(self):
        a=self.make("Wie spät ist es?")
        a.route_prompt(automatic=True)
        a.ask_local.assert_not_called()
        a.ask_cloud.assert_not_called()
        self.assertEqual(a.events.put.call_args.args[0][0],"tool_answer")
    @patch("app.messagebox.askyesno",return_value=False)
    @patch("app.cloud_chat")
    def test_cloud_refusal(self,transport,dialog):
        a=self.make("privater Text",LABELS["cloud"])
        app.App.ask_cloud(a)
        transport.assert_not_called()
    @patch("app.messagebox.askyesno",return_value=True)
    @patch("app.cloud_chat",return_value=("ok",{"route":"cloud"}))
    def test_cloud_one_prompt_only(self,transport,dialog):
        a=self.make("nur dieser Text",LABELS["cloud"])
        a.cloud_model="test"; a.key="test"; a.audio_seconds=0
        app.App.ask_cloud(a)
        transport.assert_called_once_with("nur dieser Text","test","test")
        dialog.assert_called_once()
    @patch("app.messagebox.askyesno",return_value=False)
    @patch("app.cloud_chat")
    def test_cloud_every_request_needs_consent(self,transport,dialog):
        a=self.make("Hallo",LABELS["cloud"]); a.cloud_model="test"; a.key="test"
        app.App.ask_cloud(a); app.App.ask_cloud(a)
        self.assertEqual(dialog.call_count,2); transport.assert_not_called()

if __name__=="__main__": unittest.main(verbosity=2)
