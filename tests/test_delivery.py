import os
import unittest
from contextlib import nullcontext
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor

import mebel as app
import postgres_store as pg


class Delivery(unittest.TestCase):
    def test_failed_read_cannot_replace_leads(self):
        with patch.object(pg,"private_transaction",return_value=nullcontext()), \
             patch.object(pg,"read_private",side_effect=pg.StorageError), \
             patch.object(pg,"write_private") as save:
            with self.assertRaises(pg.StorageError):
                app._add_lead("Test","70000000000","test","/")
            save.assert_not_called()

    def test_missing_lead_record_is_not_an_empty_list(self):
        with patch.object(pg,"read_private",return_value=None):
            with self.assertRaises(ValueError):
                app._load_leads()

    def test_duplicate_and_history(self):
        rows=[{"id":i} for i in range(510)]
        def save(_, items):
            rows[:]=items
            return True
        with patch.object(pg,"private_transaction",return_value=nullcontext()), \
             patch.object(pg,"read_private",return_value=rows),patch.object(pg,"write_private",save):
            for _ in range(2):
                app._add_lead("Test","70000000000","test","/",extra={"request_id":"a"*32})
            self.assertEqual(len(rows),511)

    def test_limits_and_links(self):
        with patch.object(app,"_submission_windows",{}):
            for _ in range(12):
                self.assertTrue(app._allow_submission("test","/api/lead"))
            self.assertFalse(app._allow_submission("test","/api/lead"))
        self.assertFalse(app._safe_attachment("javascript:alert(1)"))
        self.assertTrue(app._safe_attachment("/media/site-images/lead-example.png"))
        self.assertTrue(app._csv_cell(" =SUM(1)").startswith("'"))

    def test_social_image(self):
        self.assertTrue(app._normalize_context(app.DEFAULT_DATA)["seo"]["og_image"].startswith("https://"))


@unittest.skipUnless(os.getenv("OSTROVSKY_TEST_DB"),"Requires disposable PostgreSQL 17")
class Integration(unittest.TestCase):
    def test_cutover_and_concurrent_writes(self):
        from scripts import migrate_media as migration
        with patch.dict(os.environ,DATABASE_URL=os.environ["OSTROVSKY_TEST_DB"],
                        SUPABASE_MIGRATION_URL="https://example.invalid",SUPABASE_MIGRATION_SERVICE_KEY="dummy"):
            with pg._db() as cur:
                cur.execute("CREATE TABLE public.site_content(id integer PRIMARY KEY,data jsonb)")
                cur.execute("""INSERT INTO public.site_content VALUES(1,'{"test":true}')""")
                cur.execute("CREATE SCHEMA storage")
                cur.execute("CREATE TABLE storage.objects(bucket_id text,name text)")
            pg.prepare()
            with self.assertRaises(RuntimeError):
                pg.assert_cutover_ready()
            inventory=[("site-images","logo/logo-256.jpg",True),("site-backups","leads.json",False)]
            import io
            with patch.object(migration,"inventory",return_value=inventory), \
                 patch.object(migration,"source_inventory",return_value=set(inventory)), \
                 patch.object(migration,"get_source",side_effect=lambda b,k,n,p,t:(b"image" if p else b"[]","image/jpeg")), \
                 patch.object(migration.urllib.request,"urlopen",side_effect=lambda *a,**k:io.BytesIO(b'[{"data":{"test":true}}]')):
                self.assertEqual(migration.run(True,True,True)["verified"],2)
            self.assertEqual(pg.assert_cutover_ready(),{"test":True})
            self.assertEqual(pg.get_asset("site-images","logo/logo-256.jpg")[0],b"image")
            def submit(i):
                return app._add_lead("Test","70000000000","test","/",extra={"request_id":str(i%5)})
            with ThreadPoolExecutor(5) as pool:
                list(pool.map(submit,range(10)))
            self.assertEqual(len(app._get_leads()),5)


class HTTPChecks(unittest.TestCase):
    def test_handler(self):
        import gzip
        import re
        import threading
        import http.client
        server=app.ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.shutdown)
        def request(path,body=None):
            conn=http.client.HTTPConnection(*server.server_address,timeout=4)
            try:
                conn.request("GET" if body is None else "POST",path,body,{"Accept-Encoding":"gzip"})
                response=conn.getresponse()
                data=response.read()
                if response.getheader("Content-Encoding")=="gzip":
                    data=gzip.decompress(data)
                return response,data
            finally:
                conn.close()
        with patch.object(app,"load_data",return_value=app.DEFAULT_DATA), \
             patch.object(app,"_visitor_log_visit"),patch.object(app,"_submission_windows",{}), \
             patch.object(app,"_login_fails",{}):
            self.assertEqual(request("/healthz")[0].status,200)
            self.assertEqual(request("/admin/api/leads")[0].status,403)
            self.assertEqual(request("/admin/login")[0].status,200)
            self.assertEqual(request("/api/lead",b"{}")[0].status,400)
            css,data=request("/atelier.css")
            self.assertEqual(css.getheader("Content-Encoding"),"gzip")
            self.assertIn(b"#projectQuiz",data)
            response,body=request("/")
            self.assertEqual(response.status,200)
            doc=body.decode()
            ids=set(re.findall(r'id="([^"]+)"',doc))
            self.assertTrue(set(re.findall(r'href="#([a-z-]+)"',doc))<=ids)
            self.assertIn('rel="preload" as="image"',doc)
            self.assertIn(app.MAX_URL,doc)
            self.assertNotIn(".supabase.co",doc)
            with patch.object(app,"_auth_user",return_value=(None,"Ошибка")) as auth:
                for _ in range(9):
                    request("/admin/login",b"login=test&password=test")
                self.assertEqual(auth.call_count,8)
