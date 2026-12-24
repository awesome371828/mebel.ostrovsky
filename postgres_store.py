"""PostgreSQL CMS and asset storage; no credentials in source."""
import json
import logging
import os
from contextlib import contextmanager
from urllib.parse import quote

log = logging.getLogger("mebel.postgres")
MAX_BLOB = 16 * 1024 * 1024

@contextmanager
def _db():
    import psycopg
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("DATABASE_URL is not configured")
    with psycopg.connect(url, sslmode="disable", connect_timeout=4) as conn:
        with conn.cursor() as cur:
            yield cur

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


def mark_assets_ready(count,sha):
    from psycopg.types.json import Jsonb
    with _db() as cur:
        cur.execute("""INSERT INTO public.ostrovsky_migration_state(key,value)
          VALUES('verified_assets',%s)
          ON CONFLICT(key) DO UPDATE SET value=EXCLUDED.value,updated_at=now()""",
          (Jsonb({"count":int(count),"sha256":str(sha)}),))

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
    with _db() as cur:
        cur.execute("SELECT COUNT(*) FROM public.ostrovsky_assets")
        current_count=cur.fetchone()[0]
    if current_count < stamp["count"]:
        raise RuntimeError("Verified media objects are missing; refusing cutover")
    return data
