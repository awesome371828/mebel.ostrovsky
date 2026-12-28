"""PostgreSQL CMS and asset storage; no credentials in source."""
import json
import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar
from urllib.parse import quote

log = logging.getLogger("mebel.postgres")
MAX_BLOB = 16 * 1024 * 1024

class StorageError(RuntimeError):
    pass


_transaction = ContextVar("private_transaction", default=None)


@contextmanager
def _db():
    current = _transaction.get()
    if current is not None:
        yield current
        return
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        raise StorageError("DATABASE_URL is not configured")
    import psycopg
    try:
        with psycopg.connect(url, sslmode="disable", channel_binding="disable",
                             connect_timeout=4, prepare_threshold=None) as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL statement_timeout = 15000")
                yield cur
    except psycopg.Error as exc:
        raise StorageError("PostgreSQL operation failed") from exc


@contextmanager
def private_transaction(name):
    """Serialize a private JSON read/modify/write even across replicas."""
    with _db() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(hashtext('ostrovsky'),hashtext(%s))", (name,))
        token = _transaction.set(cur)
        try:
            yield
        finally:
            _transaction.reset(token)


def prepare():
    with _db() as cur:
        cur.execute("""CREATE TABLE IF NOT EXISTS public.ostrovsky_assets (
            bucket text NOT NULL, name text NOT NULL, mime text NOT NULL,
            body bytea NOT NULL, sha256 text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY(bucket,name))""")
        cur.execute("""CREATE TABLE IF NOT EXISTS public.ostrovsky_private (
            name text PRIMARY KEY, data jsonb NOT NULL,
            updated_at timestamptz NOT NULL DEFAULT now())""")
        cur.execute("""CREATE TABLE IF NOT EXISTS public.ostrovsky_migration_state (
            key text PRIMARY KEY, value jsonb NOT NULL,
            updated_at timestamptz NOT NULL DEFAULT now())""")

def check_imported_content():
    with _db() as cur:
        cur.execute("SELECT data FROM public.site_content WHERE id=%s", (1,))
        row = cur.fetchone()
    if not row:
        raise RuntimeError("Imported site_content row id=1 is missing")
    data = json.loads(row[0]) if isinstance(row[0], str) else row[0]
    if not isinstance(data, dict) or not data:
        raise RuntimeError("Imported CMS content is empty")
    return data

def fetch_content(timeout=3):
    try:
        return check_imported_content(), True
    except Exception:
        log.exception("PostgreSQL CMS read failed")
        return None, False

def write_content(data):
    from psycopg.types.json import Jsonb
    if not isinstance(data, dict) or not data:
        return False
    try:
        with _db() as cur:
            cur.execute("""INSERT INTO public.site_content(id,data) VALUES (%s,%s)
                ON CONFLICT(id) DO UPDATE SET data=EXCLUDED.data""", (1, Jsonb(data)))
        return True
    except Exception:
        log.exception("PostgreSQL CMS save failed")
        return False

def asset_url(bucket,name):
    return "/media/{}/{}".format(quote(bucket,safe=""),quote(name,safe="/"))

def put_asset(bucket,name,body,mime,overwrite=True):
    import hashlib
    if not isinstance(body,bytes) or not body or len(body)>MAX_BLOB:
        return None
    if not bucket or not name or ".." in name.split("/") or name.startswith("/"):
        return None
    query = """INSERT INTO public.ostrovsky_assets(bucket,name,body,mime,sha256)
               VALUES (%s,%s,%s,%s,%s) ON CONFLICT(bucket,name) """
    query += ("""DO UPDATE SET body=EXCLUDED.body,mime=EXCLUDED.mime,
                 sha256=EXCLUDED.sha256,created_at=now()""" if overwrite else "DO NOTHING")
    try:
        with _db() as cur:
            cur.execute(query,(bucket,name,body,mime,hashlib.sha256(body).hexdigest()))
        return name
    except Exception:
        log.exception("PostgreSQL asset save failed")
        return None

def get_asset(bucket,name):
    if not bucket or not name or ".." in name.split("/") or name.startswith("/"):
        return None
    try:
        with _db() as cur:
            cur.execute("SELECT body,mime FROM public.ostrovsky_assets WHERE bucket=%s AND name=%s",(bucket,name))
            row=cur.fetchone()
        return (bytes(row[0]),row[1]) if row else None
    except Exception:
        log.exception("PostgreSQL asset read failed")
        return None

def list_assets(bucket,limit=200):
    try:
        with _db() as cur:
            cur.execute("""SELECT name FROM public.ostrovsky_assets
              WHERE bucket=%s ORDER BY created_at DESC LIMIT %s""",(bucket,min(5000,max(1,int(limit)))))
            return [{"name":name,"url":asset_url(bucket,name)} for (name,) in cur.fetchall()]
    except Exception:
        log.exception("PostgreSQL asset list failed")
        return []

def remove_assets(bucket,names):
    if not names:
        return False
    try:
        with _db() as cur:
            cur.execute("DELETE FROM public.ostrovsky_assets WHERE bucket=%s AND name=ANY(%s)",(bucket,list(names)))
        return True
    except Exception:
        log.exception("PostgreSQL asset delete failed")
        return False

def read_private(name):
    if not name or "/" in name or ".." in name:
        return None
    try:
        with _db() as cur:
            cur.execute("SELECT data FROM public.ostrovsky_private WHERE name=%s",(name,))
            row=cur.fetchone()
        return (json.loads(row[0]) if isinstance(row[0],str) else row[0]) if row else None
    except Exception:
        log.exception("PostgreSQL private read failed")
        # A failed DB read must not be interpreted as an empty lead list.
        raise

def write_private(name,data):
    from psycopg.types.json import Jsonb
    if not name or "/" in name or ".." in name:
        return False
    try:
        with _db() as cur:
            cur.execute("""INSERT INTO public.ostrovsky_private(name,data) VALUES(%s,%s)
              ON CONFLICT(name) DO UPDATE SET data=EXCLUDED.data,updated_at=now()""",(name,Jsonb(data)))
        return True
    except Exception:
        log.exception("PostgreSQL private save failed")
        return False


def assert_cutover_ready():
    """Never use imported DB before media and private objects are verified."""
    data=check_imported_content()
    with _db() as cur:
        cur.execute("SELECT value FROM public.ostrovsky_migration_state WHERE key='verified_assets'")
        row=cur.fetchone()
    if not row:
        raise RuntimeError("Storage migration not verified; refusing PostgreSQL cutover")
    stamp=json.loads(row[0]) if isinstance(row[0],str) else row[0]
    if not isinstance(stamp,dict) or stamp.get("count",0)<1:
        raise RuntimeError("Invalid media verification marker")
    if stamp.get("version")!=2 or "leads.json" not in stamp.get("private",[]):
        raise StorageError("Private records not verified")
    with _db() as cur:
        cur.execute("SELECT name FROM public.ostrovsky_private")
        if set(stamp["private"])-{r[0] for r in cur.fetchall()}:
            raise StorageError("Missing private records")
        cur.execute("SELECT 1 FROM public.ostrovsky_assets WHERE bucket='site-images' AND name='logo/logo-256.jpg'")
        if not cur.fetchone():
            raise StorageError("Missing logo")
        cur.execute("""SELECT 1 FROM storage.objects o
            LEFT JOIN public.ostrovsky_assets a ON a.bucket=o.bucket_id AND a.name=o.name
            WHERE o.bucket_id='site-images' AND a.name IS NULL LIMIT 1""")
        if cur.fetchone():
            raise StorageError("Imported public assets missing")
    return data
