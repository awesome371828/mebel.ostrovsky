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
