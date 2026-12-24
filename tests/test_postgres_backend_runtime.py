"""PostgreSQL adapter must preserve writes and not silently drop private data."""
import unittest
from unittest.mock import patch, Mock
import mebel
import postgres_store

class PostgresBackendRuntimeTests(unittest.TestCase):
    def test_postgres_cms_read(self):
        value={"stats":{"items":[]}}
        with patch.object(mebel,"USE_POSTGRES",True), \
             patch.object(postgres_store,"fetch_content",return_value=(value,True)) as fetch:
            self.assertEqual(mebel._fetch_from_supabase(),(value,True))
            fetch.assert_called_once()

    def test_postgres_cms_write(self):
        with patch.object(mebel,"USE_POSTGRES",True), \
             patch.object(postgres_store,"write_content",return_value=True) as write:
            self.assertTrue(mebel._save_to_supabase({"ok":1}))
            write.assert_called_once_with({"ok":1})

    def test_private_write_fails_closed_when_db_unavailable(self):
        with patch.object(mebel,"USE_POSTGRES",True), \
             patch.object(postgres_store,"write_private",return_value=False) as write, \
             patch.object(mebel,"_private_write_local") as local:
            self.assertFalse(mebel._private_json_put("leads.json",[{"id":"123"}]))
            local.assert_not_called()
            write.assert_called_once()

    def test_private_list_never_merges_stale_local_data(self):
        with patch.object(mebel,"USE_POSTGRES",True), \
             patch.object(postgres_store,"read_private",return_value=[{"id":"db"}]), \
             patch.object(mebel,"_private_read_local",return_value=[{"id":"stale"}]):
            self.assertEqual(mebel._private_json_get("leads.json",[]),[{"id":"db"}])

    def test_private_read_error_does_not_appear_as_empty_data(self):
        with patch.object(mebel,"USE_POSTGRES",True), \
             patch.object(postgres_store,"read_private",side_effect=RuntimeError("read failed")):
            with self.assertRaises(RuntimeError):
                mebel._private_json_get("leads.json",[])

    def test_private_read_prefers_postgres(self):
        with patch.object(mebel,"USE_POSTGRES",True), \
             patch.object(postgres_store,"read_private",return_value=[{"id":"123"}]) as read:
            self.assertEqual(mebel._private_read_cloud("leads.json"),[{"id":"123"}])
            read.assert_called_once_with("leads.json")

    def test_rewrites_historical_public_storage_urls(self):
        old=mebel.SUPABASE_URL+"/storage/v1/object/public/site-images/works/w01.jpg"
        with patch.object(mebel,"USE_POSTGRES",True):
            self.assertEqual(mebel._rewrite_imported_asset_urls('<img src="'+old+'">'),
                             '<img src="/media/site-images/works/w01.jpg">')

    def test_legacy_backend_does_not_rewrite_urls(self):
        old=mebel.SUPABASE_URL+"/storage/v1/object/public/site-images/works/w01.jpg"
        with patch.object(mebel,"USE_POSTGRES",False):
            self.assertEqual(mebel._rewrite_imported_asset_urls(old),old)

if __name__=="__main__":
    unittest.main()
