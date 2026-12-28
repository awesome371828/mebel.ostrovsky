import pathlib
import unittest
from unittest.mock import patch
import postgres_store as pg

class PostgreSQLMigrationTests(unittest.TestCase):
    def test_asset_path_is_relative_and_encoded(self):
        self.assertEqual(pg.asset_url("site-images","works/x y.jpg"),
                         "/media/site-images/works/x%20y.jpg")
    def test_missing_database_does_not_count_as_success(self):
        with patch.dict("os.environ",{"DATABASE_URL":""}):
            with self.assertRaises(RuntimeError):
                with pg._db():
                    pass
    def test_invalid_asset_does_not_write(self):
        self.assertIsNone(pg.put_asset("site-images","../secret.jpg",b"123","image/jpeg"))
        self.assertIsNone(pg.put_asset("site-images","empty.jpg",b"","image/jpeg"))
    def test_postgres_only(self):
        source=(pathlib.Path(__file__).resolve().parents[1]/"mebel.py").read_text()
        self.assertNotIn("SUPABASE_SERVICE_KEY",source)
        self.assertIn("postgres_store.assert_cutover_ready()",source)
        self.assertIn('if path.startswith("/media/"):',source)

if __name__=="__main__":
    unittest.main()
