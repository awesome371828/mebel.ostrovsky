"""PostgreSQL adapter must preserve writes and not silently drop private data."""
import unittest
from unittest.mock import patch, Mock
import mebel
import postgres_store

class PostgresBackendRuntimeTests(unittest.TestCase):
    def test_postgres_cms_read(self):
        value={"stats":{"items":[]}}
        with patch.object(postgres_store,"fetch_content",return_value=(value,True)) as fetch:
            self.assertEqual(mebel._fetch_content(),(value,True))
            fetch.assert_called_once()

    def test_postgres_cms_write(self):
        with patch.object(postgres_store,"write_content",return_value=True) as write:
            self.assertTrue(mebel._save_content({"ok":1}))
            write.assert_called_once_with({"ok":1})

    def test_private_write_fails_closed_when_db_unavailable(self):
        with patch.object(postgres_store,"write_private",return_value=False) as write:
            self.assertFalse(mebel._private_json_put("leads.json",[{"id":"123"}]))
            write.assert_called_once()

    def test_private_list_never_merges_stale_local_data(self):
        with patch.object(postgres_store,"read_private",return_value=[{"id":"db"}]):
            self.assertEqual(mebel._private_json_get("leads.json",[]),[{"id":"db"}])

    def test_private_read_error_does_not_appear_as_empty_data(self):
        with patch.object(postgres_store,"read_private",side_effect=RuntimeError("read failed")):
            with self.assertRaises(RuntimeError):
                mebel._private_json_get("leads.json",[])

    def test_rewrites_historical_public_storage_urls(self):
        old="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w01.jpg"
        self.assertEqual(mebel._rewrite_imported_asset_urls(old),"/media/site-images/works/w01.jpg")

    def test_unknown_origin_unchanged(self):
        old="https://example.org/storage/v1/object/public/site-images/works/w01.jpg"
        self.assertEqual(mebel._rewrite_imported_asset_urls(old),old)
