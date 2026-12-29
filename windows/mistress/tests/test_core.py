import unittest, tempfile, pathlib, wave, json, threading
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, HTTPServer
from core import *

class Tests(unittest.TestCase):
    def test_history_bound(self):
        history=[("a"*1200,"b"*1200)]*5
        m=messages_for("hi",history)
        self.assertEqual(len(m),6)
        self.assertEqual(m[-1]["content"],"hi")
    def test_empty_and_long(self):
        for text in ("", " "*3, "a"*5001):
            with self.assertRaises(VoiceError): messages_for(text,[])
    @patch("core.http_json")
    def test_local(self, req):
        req.side_effect=[{"models":[{"name":MODEL}]},{"message":{"content":"Hallo"},"eval_count":15,"prompt_eval_count":42}]
        a,m=local_chat("test",[])
        self.assertEqual((a,m["input"],m["output"]),("Hallo",42,15))
        self.assertTrue(all(c.kwargs["local"] for c in req.call_args_list))
        self.assertEqual(req.call_args.args[1]["options"]["num_ctx"],4096)
    @patch("core.http_json",return_value={"models":[]})
    def test_missing_model(self,req):
        with self.assertRaises(VoiceError): local_chat("hi",[])
        self.assertEqual(req.call_count,1)
    @patch("core.http_json")
    def test_cloud_only_prompt(self,req):
        req.return_value={"output":[{"type":"message","content":[{"type":"output_text","text":"ok"}]}],"usage":{"input_tokens":10,"output_tokens":20}}
        a,m=cloud_chat("nur dieser text","fake","test")
        payload=req.call_args.args[1]
        self.assertEqual(payload["input"],"nur dieser text")
        self.assertFalse(payload["store"]); self.assertNotIn("messages",payload)
        self.assertEqual(m["output"],20)
    @patch("core.http_json")
    def test_cloud_missing_credentials(self,req):
        with self.assertRaises(VoiceError): cloud_chat("test","","model")
        req.assert_not_called()
    def test_metrics_no_content(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"metrics.csv"
            append_metric(p,{"model":MODEL,"route":"local","input":42,"output":15,"prompt":"PRIVATE"})
            append_metric(p,{"model":MODEL,"route":"local","input":7,"output":4})
            self.assertNotIn("PRIVATE",p.read_text())
            self.assertEqual(today_metrics(p)["local"],[2,49,19])
    def test_wav_in_memory(self):
        b=wav_buffer(b"\x00\x00"*16000,16000)
        with wave.open(b,"rb") as w:
            self.assertEqual(w.getnframes(),16000); self.assertEqual(w.getframerate(),16000)
    def test_redirect_block(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(302); self.send_header("Location","http://127.0.0.1:1/"); self.end_headers()
            def log_message(self,*a): pass
        srv=HTTPServer(("127.0.0.1",0),Handler)
        t=threading.Thread(target=srv.serve_forever,daemon=True); t.start()
        try:
            with self.assertRaisesRegex(VoiceError,"Weiterleitung"):
                http_json(f"http://127.0.0.1:{srv.server_port}/",local=True)
        finally: srv.shutdown(); srv.server_close(); t.join()
if __name__=="__main__": unittest.main(verbosity=2)
