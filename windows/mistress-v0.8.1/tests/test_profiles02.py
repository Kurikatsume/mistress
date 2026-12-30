import copy, json, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET
import profiles as p
import profiles_chat as c
from knowledge import Store
import archives_v02 as ar

class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.store=Store(self.root/"db")
        self.store.save("public","knowledge","Tschunk","Tschunk: Testlimette 7391","public-test")
        self.store.save("private","memory","Tschunk","Tschunk: PRIVAT 9821","private-test")
    def tearDown(self):self.temp.cleanup()
    def test_persistence(self):
        m=p.Profiles(self.root/"profiles.json");d=m.load()
        d["profiles"]["Systemadministration"]["books"]=["unix"];d["active"]="Systemadministration";m.save(d)
        self.assertEqual(p.Profiles(m.path).current()[1]["books"],["unix"])
        self.assertEqual(p.Profiles(m.path).load()["profiles"]["Allgemein"]["books"],[])
    def test_bad_profile(self):
        m=p.default();m["profiles"]["Allgemein"]["books"]=["../../evil"]
        with self.assertRaises(ValueError):p.validate(m)
    def test_corrupt_config_not_reset(self):
        path=self.root/"p.json";path.write_text("{",encoding="utf-8")
        with self.assertRaises(ValueError):p.Profiles(path)
        self.assertEqual(path.read_text(),"{")
    def test_strict_no_model(self):
        with patch.object(c,"local_chat",side_effect=AssertionError("Model forbidden")):
            out,m=c.answer_profile("Tschunk?",self.store,{"public":True,"books":[],"strict":True})
        self.assertIn("7391",out);self.assertNotIn("9821",out);self.assertIn("public-test",out);self.assertEqual(m["output"],0)
    def test_strict_no_hit(self):
        with patch.object(c,"local_chat",side_effect=AssertionError):
            out,_=c.answer_profile("xyzabc",self.store,{"public":False,"books":[],"strict":True})
        self.assertIn("Keine passenden Belege",out)
    def test_private_does_not_query_kiwix(self):
        with patch.object(c,"search_book",side_effect=AssertionError):
            out,_=c.answer_profile("Tschunk",self.store,{"public":False,"books":["wiki"],"strict":True},True)
        self.assertIn("9821",out);self.assertNotIn("7391",out)
    def test_only_selected_and_missing_archive(self):
        with patch.object(c,"search_book",side_effect=[[],OSError()]) as f:
            out,_=c.answer_profile("Tschunk",self.store,{"public":False,"books":["a","b"],"strict":True})
        self.assertEqual([x.args[1] for x in f.call_args_list],["a","b"]);self.assertIn("Nicht erreichbar",out)
    def test_scoped_xml(self):
        root=ET.fromstring("""<rss><channel>
        <item><title>Tschunk</title><description>Text</description><link>/content/ok/A</link></item>
        <item><title>bad</title><description>Text</description><link>/content/other/A</link></item>
        <item><title>bad</title><description>Text</description><link>https://evil.example/content/ok/A</link></item>
        </channel></rss>""")
        with patch.object(c,"xml_get",return_value=root) as f:
            rows=c.search_book("Tschunk","ok")
        self.assertEqual(len(rows),1);self.assertIn("books.name=ok",f.call_args[0][0])
    def test_catalog_exact_ids(self):
        root=ET.fromstring('<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Wiki</title><link href="/content/wiki"/></entry><entry><title>Evil</title><link href="https://example.com/content/evil"/></entry></feed>')
        with patch.object(c,"xml_get",return_value=root):self.assertEqual(c.available_books(),{"wiki":"Wiki"})
    def test_model_context_current_only(self):
        with patch.object(c,"local_chat",return_value=("Antwort",{"route":"local"})) as f:
            result,_=c.answer_profile("Tschunk",self.store,{"public":True,"books":[],"strict":False})
        self.assertEqual(f.call_args.args[1],[]);self.assertIn("7391",f.call_args.args[0]);self.assertNotIn("9821",f.call_args.args[0]);self.assertIn("KI-Zusammenfassung",result)
    def test_model_no_hit_label(self):
        with patch.object(c,"local_chat",return_value=("Antwort",{})):
            result,_=c.answer_profile("xyz",self.store,{"public":False,"books":[],"strict":False})
        self.assertIn("Modellwissen",result)
    def test_catalog_count(self):
        self.assertGreaterEqual(len(ar.CATALOG),20)
        self.assertEqual(len({x[1] for x in ar.CATALOG}),len(ar.CATALOG))
    def test_no_overwrite(self):
        item=ar.CATALOG[0];(self.root/Path(item[1]).name).write_bytes(b"old")
        with self.assertRaises(ValueError):ar.download(item,self.root)
        self.assertEqual((self.root/Path(item[1]).name).read_bytes(),b"old")
