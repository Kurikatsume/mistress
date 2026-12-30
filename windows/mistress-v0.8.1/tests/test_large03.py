"""Portable integration tests: no Windows hardware, no network."""
import hashlib, json, os, shutil, sqlite3, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT/"test-fixture"))
import large_docs as d
import profiles_chat as pc
from knowledge import Store

class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.store=Store(self.root/"data");self.p=self.root/"manual.md"
    def tearDown(self):self.temp.cleanup()
    def write(self,body):self.p.write_text(body,encoding="utf-8")
    def load(self,scope="private",**kwargs):return d.import_document(self.store.root,scope,self.p,"Handbuch","Eigenes Archiv",**kwargs)
    def test_import_and_sources(self):
        self.write("# Einführung\n"+"Grundlagen. "*1100+"\n## Netzwerk\nHafenwort 7391\n")
        count,sha=self.load()
        self.assertGreater(count,3);self.assertEqual(sha,hashlib.sha256(self.p.read_bytes()).hexdigest())
        rows=d.search(self.store.root,"private","Hafenwort")
        self.assertIn("7391",rows[0]["text"]);self.assertIn("Netzwerk",rows[0]["title"]);self.assertIn("manual.md | Abschnitt",rows[0]["source"])
        self.assertEqual(d.search(self.store.root,"public","Hafenwort"),[])
    def test_utf8_bom_long_unbroken_line(self):
        text="\ufeff# Kopf\n"+"ä🙂漢"*15000
        self.write(text);self.load()
        with sqlite3.connect(d.database(self.store.root,"private")) as c:
            parts=c.execute("SELECT body FROM passages ORDER BY part").fetchall()
        self.assertEqual("".join(p[0] for p in parts),text[1:])
        self.assertLessEqual(max(map(lambda p:len(p[0]),parts)),d.CHUNK+1)
    def test_duplicate_and_scope(self):
        self.write("Wissen 1234");self.load()
        with self.assertRaises(d.Duplicate):self.load()
        self.load("public")
        self.assertEqual(d.list_page(self.store.root,"private")[1],1)
        self.assertEqual(d.list_page(self.store.root,"public")[1],1)
    def test_cancel_rolls_back(self):
        self.write("Absatz "*100000);cancel=[False]
        def progress(phase,done,total):
            if phase=="Indexierung" and done>30000:cancel[0]=True
        with self.assertRaises(d.Cancelled):self.load(cancel=lambda:cancel[0],progress=progress)
        self.assertEqual(d.list_page(self.store.root,"private")[1],0)
        self.assertEqual(d.search(self.store.root,"private","Absatz"),[])
    def test_invalid_unicode_rolls_back(self):
        self.p.write_bytes(b"Text "*10000+b"\xff")
        with self.assertRaises(UnicodeError):self.load()
        self.assertEqual(d.list_page(self.store.root,"private")[1],0)
    def test_nul_and_empty_rejected(self):
        self.p.write_bytes(b"text\x00")
        with self.assertRaises(ValueError):self.load()
        self.write("  \n")
        with self.assertRaises(ValueError):self.load()
    def test_change_during_import(self):
        self.write("Wissen "*100000);changed=[False]
        def progress(phase,done,total):
            if phase=="Indexierung" and not changed[0]:
                changed[0]=True
                with self.p.open("r+b") as f:f.seek(200000);f.write(b"anders")
        with self.assertRaises(ValueError):self.load(progress=progress)
        self.assertEqual(d.list_page(self.store.root,"private")[1],0)
    def test_size_limit_no_read(self):
        with self.p.open("wb") as f:f.truncate(d.LIMIT+1)
        with self.assertRaisesRegex(ValueError,"1 GiB"):self.load()
        self.assertFalse(d.database(self.store.root,"private").exists())
    def test_space_failure(self):
        self.write("Text")
        with patch.object(d.shutil,"disk_usage",return_value=shutil._ntuple_diskusage(100,99,1)):
            with self.assertRaises(OSError):self.load()
    def test_disable_and_reenable(self):
        self.write("Einmalwort");self.load()
        ident=d.list_page(self.store.root,"private")[0][0][0]
        d.enabled(self.store.root,"private",ident,False)
        self.assertEqual(d.search(self.store.root,"private","Einmalwort"),[])
        d.enabled(self.store.root,"private",ident,True)
        self.assertTrue(d.search(self.store.root,"private","Einmalwort"))
    def test_private_explicit_strict(self):
        self.write("Supermarker 12345");self.load()
        profile={"public":True,"strict":True,"books":[]}
        with patch.object(pc,"local_chat",side_effect=AssertionError):
            a,_=pc.answer_profile("Supermarker",self.store,profile)
            self.assertNotIn("12345",a)
            b,m=pc.answer_profile("Supermarker",self.store,profile,True)
            self.assertIn("12345",b);self.assertEqual(m["output"],0)
    def test_public_profile_switch(self):
        self.write("Mondmarker 123");self.load("public")
        a,_=pc.answer_profile("Mondmarker",self.store,{"public":False,"strict":True,"books":[]})
        self.assertNotIn("123",a)
        a,_=pc.answer_profile("Mondmarker",self.store,{"public":True,"strict":True,"books":[]})
        self.assertIn("123",a)
    def test_old_db_unchanged(self):
        self.store.save("private","memory","Old","Alteswissen","Quelle")
        p=self.store.root/"private.sqlite3";before=p.read_bytes()
        self.write("Neue Datei");self.load()
        self.assertEqual(before,p.read_bytes())
        self.assertTrue(self.store.search("Alteswissen",True))
    def test_real_12mib_import(self):
        with self.p.open("wb") as f:
            for i in range(12):f.write((b"Testing large import word "*50000)[:1024*1024])
            f.write(b"\n## Final\nEndmarker 5271")
        self.assertGreater(self.p.stat().st_size,12*1024**2)
        n,_=self.load()
        self.assertGreater(n,3000)
        self.assertIn("5271",d.search(self.store.root,"private","Endmarker")[0]["text"])
