import unittest, socket, threading, json, struct, hashlib, base64
from unittest.mock import Mock,patch
import ha_native as n
CFG={"url":"https://example.test","token":"dummy","http":False}
def fixture():
    exposure={"exposed_entities":{"light.kitchen":{"conversation":True},"light.secret":{"conversation":False},"button.test":{"conversation":True},"script.movie":{"conversation":True},"scene.evening":{"conversation":True},"switch.cloud":{"cloud.alexa":True},"sensor.not_explicit":{},"light.disabled":{"conversation":True},"light.missing":{"conversation":True}}}
    entities=[{"entity_id":"light.kitchen","name":"Küchenlicht","aliases":["Deckenlicht"],"device_id":"dev"},{"entity_id":"light.disabled","disabled_by":"user"}]
    areas=[{"area_id":"k","name":"Küche","aliases":["Kochbereich"]}]
    devices=[{"id":"dev","area_id":"k"}]
    states=[{"entity_id":e,"state":"off","attributes":{"friendly_name":e}} for e in exposure["exposed_entities"] if e!="light.missing"]
    return exposure,entities,areas,devices,states
class Native(unittest.TestCase):
    def setUp(self):self.catalog=n.build_catalog(*fixture())
    def test_import_only_assist(self):
        self.assertEqual(set(self.catalog),{"light.kitchen","button.test","script.movie","scene.evening"})
        self.assertIn("Deckenlicht",self.catalog["light.kitchen"]["names"])
        self.assertEqual(self.catalog["light.kitchen"]["room"],("Küche","Kochbereich"))
        self.assertNotIn("secret",n.vocabulary(self.catalog))
    def test_permissions_schema(self):
        with self.assertRaises(n.NativeError):n.build_catalog({},[],[],[],[])
    def test_agent_discovery_refuses_cloud(self):
        for agents,ok in [([{"id":"conversation.home_assistant"}],True),([{"id":"homeassistant"}],True),([{"id":"conversation.openai"}],False)]:
            ws=Mock();ws.call.side_effect=[{"agents":agents},*fixture()]
            conn=Mock();conn.return_value.__enter__=Mock(return_value=ws);conn.return_value.__exit__=Mock(return_value=False)
            if ok:
                self.assertEqual(n.discover(CFG,conn).agent_id,agents[0]["id"])
                self.assertEqual([x.args[0] for x in ws.call.call_args_list],["conversation/agent/list","homeassistant/expose_entity/list","config/entity_registry/list","config/area_registry/list","config/device_registry/list","get_states"])
            else:
                with self.assertRaises(n.NativeError):n.discover(CFG,conn)
                self.assertEqual(ws.call.call_count,1)
    def test_action_and_verify(self):
        response={"response":{"response_type":"action_done","speech":{"plain":{"speech":"Okay"}},"data":{"success":[{"id":"light.kitchen"},{"id":"light.secret"}],"failed":[]}}}
        req=Mock(side_effect=[response,{"entity_id":"light.kitchen","state":"on"}])
        result=n.execute(CFG,"Computer, Licht Küche an",self.catalog,req)
        self.assertIn("Sollzustand bestätigt",result)
        self.assertEqual(req.call_args_list[0].args[1:],("/api/conversation/process",{"text":"Licht Küche an","language":"de","agent_id":"conversation.home_assistant"}))
        self.assertEqual(req.call_count,2)
    def test_no_retry(self):
        req=Mock(side_effect=RuntimeError("timeout"))
        with self.assertRaises(RuntimeError):n.execute(CFG,"Licht Küche an",self.catalog,req)
        self.assertEqual(req.call_count,1)
    def test_no_exposure_no_post(self):
        req=Mock()
        with self.assertRaises(n.NativeError):n.execute(CFG,"Licht Küche an",{},req)
        req.assert_not_called()
    def test_missing_action(self):
        req=Mock()
        with self.assertRaises(n.NativeError):n.execute(CFG,"Licht Küche",self.catalog,req)
        req.assert_not_called()
    def test_button(self):
        self.catalog["button.test"]["names"]=("Filmknopf",)
        req=Mock(side_effect=[{"entity_id":"button.test","state":"unknown"},[],{"entity_id":"button.test","state":"2026-01-01T00:00:00"}])
        self.assertIn("Zustandszeitpunkt geändert",n.execute(CFG,"Drücke Filmknopf",self.catalog,req))
        self.assertEqual(req.call_args_list[1].args[1:],("/api/services/button/press",{"entity_id":"button.test"}))
        self.catalog["script.movie"]["names"]=("Filmknopf",)
        req=Mock()
        with self.assertRaises(n.NativeError):n.execute(CFG,"Drücke Filmknopf",self.catalog,req)
        req.assert_not_called()
    def test_revoked_button_no_direct_service(self):
        req=Mock(return_value={"response":{"response_type":"error"}})
        n.execute(CFG,"Drücke Filmknopf",self.catalog,req)
        self.assertEqual(req.call_args.args[1],"/api/conversation/process")
    def test_error_no_fallback(self):
        req=Mock(return_value={"response":{"response_type":"error","speech":{"plain":{"speech":"nicht gefunden"}}}})
        self.assertIn("nicht gefunden",n.execute(CFG,"Aktiviere Filmszene",self.catalog,req))
        self.assertEqual(req.call_count,1)
    def test_route_and_pc_only(self):
        self.assertTrue(n.is_ha_prompt("Computer, Licht Küche an",self.catalog))
        self.assertTrue(n.is_ha_prompt("Deckenlicht aus",self.catalog))
        self.assertFalse(n.is_ha_prompt("Was ist sichtbares Licht?",self.catalog))
        self.assertEqual(n.pc_only({"lights":{"legacy":"light.x"},"apps":{"foo":{}}})["lights"],{})
    def test_websocket_fragment_ping_mask(self):
        a,b=socket.socketpair();a.settimeout(2);b.settimeout(2)
        ws=n.WS(CFG);ws.sock=a;ws.reader=a.makefile("rb")
        try:
            b.sendall(b'\x01\x05{"x":'+b'\x89\x01!'+b'\x80\x02' + b'1}')
            self.assertEqual(ws.receive(),{"x":1})
            head=b.recv(2);self.assertEqual(head,b'\x8a\x81')
            mask=b.recv(4);self.assertEqual(b.recv(1)[0]^mask[0],ord("!"))
        finally:ws.__exit__();b.close()
    def test_websocket_reject_server_mask(self):
        a,b=socket.socketpair();ws=n.WS(CFG);ws.sock=a;ws.reader=a.makefile("rb")
        try:
            b.sendall(b'\x81\x80')
            with self.assertRaises(n.NativeError):ws.receive()
        finally:ws.__exit__();b.close()

    def test_websocket_auth_handshake(self):
        client,server=socket.socketpair();client.settimeout(2);server.settimeout(2)
        errors=[]
        def serve():
            try:
                f=server.makefile("rb")
                line=f.readline();self.assertEqual(line,b"GET /api/websocket HTTP/1.1\r\n")
                headers={}
                while True:
                    line=f.readline()
                    if line==b"\r\n":break
                    key,value=line.decode().split(":",1);headers[key.lower()]=value.strip()
                accept=base64.b64encode(hashlib.sha1((headers["sec-websocket-key"]+"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
                server.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: "+accept+"\r\n\r\n").encode())
                def send(o):
                    data=json.dumps(o).encode();server.sendall(bytes([129,len(data)])+data)
                def receive():
                    first,length=f.read(2);self.assertEqual(first,129);self.assertTrue(length&128)
                    mask=f.read(4);data=f.read(length&127)
                    return json.loads(bytes(v^mask[i%4] for i,v in enumerate(data)))
                send({"type":"auth_required"})
                self.assertEqual(receive(),{"type":"auth","access_token":"fake-token"})
                send({"type":"auth_ok"})
                self.assertEqual(receive(),{"id":1,"type":"get_states"})
                send({"id":1,"type":"result","success":True,"result":[]})
                f.close()
            except BaseException as e:errors.append(e)
            finally:server.close()
        worker=threading.Thread(target=serve);worker.start()
        cfg={"url":"http://192.168.1.2:8123","http":True,"token":base64.b64encode(b"cipher").decode()}
        with patch("ha_native.socket.create_connection",return_value=client),patch("ha_native.dpapi",return_value=b"fake-token"):
            with n.WS(cfg) as ws:self.assertEqual(ws.call("get_states"),[])
        worker.join(3);self.assertFalse(worker.is_alive());self.assertEqual(errors,[])
