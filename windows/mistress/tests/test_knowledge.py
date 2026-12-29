import tempfile,unittest, pathlib,json,io
from unittest.mock import patch
from knowledge import Store,kiwix_search,terms,NoRedirect
from knowledge_chat import answer_local
import archives_v02 as archives

class TestKnowledge(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=pathlib.Path(self.temp.name)
        self.s=Store(self.root)
    def tearDown(self):self.temp.cleanup()
    def test_scopes_and_persistence(self):
        self.s.save('public','knowledge','Tschunk','Limetten','fixture')
        self.s.save('private','memory','Tschunk','SECRET','own')
        self.assertEqual(len(self.s.search('Tschunk')),1)
        self.assertEqual(len(Store(self.root).search('Tschunk',True)),2)
        self.assertNotIn('SECRET',str(self.s.search('Tschunk')))
        self.assertTrue((self.root/'private.sqlite3').exists())
    def test_update_delete(self):
        i=self.s.save('private','memory','Alpha','Birne','own')
        self.s.save('private','memory','Beta','Apfel','own',i)
        self.assertFalse(self.s.search('Birne',True))
        self.assertTrue(self.s.search('Apfel',True))
        self.s.remove('private',i)
        self.assertFalse(self.s.search('Apfel',True))
    def test_scope_validation(self):
        with self.assertRaises(ValueError):self.s.save('public','memory','a','b','c')
        with self.assertRaises(ValueError):self.s.save('public','knowledge','a','b','')
        with self.assertRaises(ValueError):self.s.list('elsewhere')
    def test_vocabulary(self):
        self.s.add_vocab('Zorblax');self.assertIn('Zorblax',self.s.hint())
        self.s.remove_vocab('Tschunk')
        self.assertNotIn('Tschunk',Store(self.root).vocabulary())
    def test_export_isolation(self):
        self.s.save('private','memory','SECRET','SECRET','own')
        out=self.root/'public.json';self.s.export('public',out)
        self.assertNotIn('SECRET',out.read_text())
        with self.assertRaises(FileExistsError):self.s.export('public',out)
    def test_safe_terms(self):
        self.assertEqual(terms('Tschunk" OR ***'),['tschunk'])
        self.s.search('Tschunk" OR ***')
    def test_grounded(self):
        self.s.save('public','knowledge','Tschunk','Limetten','https://example.org')
        with patch('knowledge_chat.local_chat',return_value=('Antwort',{})) as m:
            a,_=answer_local('Tschunk',[],self.s)
            self.assertIn('[1] Tschunk',a)
            self.assertIn('Limetten',m.call_args.args[0])
    def test_long_prompt(self):
        self.s.save('public','knowledge','Tschunk','Limetten','fixture')
        q='Tschunk '+('x'*4900)
        with patch('knowledge_chat.local_chat',return_value=('Antwort',{})) as m:
            a,_=answer_local(q,[],self.s)
            self.assertEqual(m.call_args.args[0],q)
            self.assertIn('zu lang',a)
    def test_no_hits(self):
        with patch('knowledge_chat.local_chat',return_value=('Antwort',{})) as m:
            a,_=answer_local('Tschunk',[],self.s)
            self.assertIn('Modellwissen',a)
            self.assertEqual(m.call_args.args[0],'Tschunk')
    def test_kiwix_parse(self):
        raw=b'<rss><channel><item><title>Test</title><description>Text</description><link>/content/book/Test</link></item><item><title>Bad</title><description>Bad</description><link>https://evil.example/</link></item></channel></rss>'
        with patch('knowledge.build_opener') as op:
            op.return_value.open.return_value=io.BytesIO(raw)
            rows=kiwix_search('Tschunk','book')
            self.assertEqual(len(rows),1)
            self.assertIn('127.0.0.1:8080',rows[0]['source'])
            self.assertIn('books.name=book',op.return_value.open.call_args.args[0])
    def test_kiwix_rejections(self):
        with self.assertRaises(ValueError):kiwix_search('x','../bad')
        with self.assertRaises(ValueError):NoRedirect().redirect_request()
        with patch('knowledge.build_opener') as op:
            op.return_value.open.return_value=io.BytesIO(b'<!DOCTYPE test><rss/>')
            with self.assertRaises(ValueError):kiwix_search('x','book')
    def test_archive_collision(self):
        entry=archives.CATALOG[0]
        (self.root/pathlib.Path(entry[1]).name).touch()
        with patch('archives_v02.urllib.request.build_opener') as op:
            with self.assertRaises(ValueError):archives.download(entry,self.root)
            op.assert_not_called()
    def test_archive_space(self):
        with patch('archives_v02.shutil.disk_usage',return_value=type('Disk',(),{'free':0})()),patch('archives_v02.urllib.request.build_opener') as op:
            with self.assertRaises(ValueError):archives.download(archives.CATALOG[0],self.root)
            op.assert_not_called()
    def test_archive_invalid_selection(self):
        with patch('builtins.input',return_value='0'):
            with self.assertRaises(ValueError):archives.main()
if __name__=='__main__':unittest.main()
