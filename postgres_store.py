"""PostgreSQL data/media storage for Relax Dev. No Supabase credentials required.

Reads the imported public.site_content JSONB row. New media and private backups
live in mebel_objects; binary files are NOT present in a normal Supabase SQL dump.
"""
from __future__ import annotations

import json
import os
import re
from urllib.parse import quote

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

_TABLE_RE = re.compile(r"^[A-Za-z_][A-Za-z_0-9]{0,62}$")
_OBJECTS = "mebel_objects"


def _connect():
    dsn = os.environ.get("DATABASE_URL", "").strip()
    if not dsn:
        raise RuntimeError("DATABASE_URL is not configured")
    # The Relax Dev internal PostgreSQL/PgBouncer endpoint has no TLS.
    return psycopg.connect(dsn, connect_timeout=5, sslmode="disable",
                           prepare_threshold=None)


def _table(name):
    if not _TABLE_RE.fullmatch(name):
        raise ValueError("Invalid content table name")
    return sql.Identifier("public", name)


def fetch_content(table="site_content", row_id=1):
    """Return (JSON content or None, success flag). Never overwrite data on error."""
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql.SQL("SELECT data FROM {} WHERE id = %s").format(_table(table)),
                            (row_id,))
                row = cur.fetchone()
        data = row[0] if row else None
        if isinstance(data, str):
            data = json.loads(data)
        return (data if isinstance(data, dict) else None), True
    except Exception as exc:
        # Never include DSN or exception text in logs.
        print("[postgres] content read failed: " + type(exc).__name__, flush=True)
        return None, False


def save_content(data, table="site_content", row_id=1):
    if not isinstance(data, dict):
        return False
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    sql.SQL("INSERT INTO {} (id, data) VALUES (%s, %s) "
                            "ON CONFLICT (id) DO UPDATE SET data=EXCLUDED.data").format(_table(table)),
                    (row_id, Jsonb(data)),
                )
        return True
    except Exception as exc:
        print("[postgres] content save failed: " + type(exc).__name__, flush=True)
        return False


def _ensure_objects(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS public.mebel_objects (
            bucket text NOT NULL,
            name text NOT NULL,
            body bytea NOT NULL,
            mime text NOT NULL DEFAULT 'application/octet-stream',
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (bucket, name)
        )
    """)


def put_object(bucket, name, body, mime="application/octet-stream", upsert=True):
    try:
        if not bucket or not name or len(name) > 1024:
            return False
        with _connect() as conn:
            with conn.cursor() as cur:
                _ensure_objects(cur)
                if upsert:
                    cur.execute(
                        "INSERT INTO public.mebel_objects(bucket,name,body,mime) VALUES(%s,%s,%s,%s) "
                        "ON CONFLICT (bucket,name) DO UPDATE SET body=EXCLUDED.body,mime=EXCLUDED.mime",
                        (bucket, name, bytes(body), mime))
                else:
                    cur.execute(
                        "INSERT INTO public.mebel_objects(bucket,name,body,mime) VALUES(%s,%s,%s,%s) "
                        "ON CONFLICT DO NOTHING", (bucket, name, bytes(body), mime))
                    if cur.rowcount != 1:
                        return False
        return True
    except Exception as exc:
        print("[postgres] object write failed: " + type(exc).__name__, flush=True)
        return False


def get_object(bucket, name):
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                _ensure_objects(cur)
                cur.execute("SELECT body,mime FROM public.mebel_objects WHERE bucket=%s AND name=%s",
                            (bucket, name))
                row = cur.fetchone()
        return (bytes(row[0]), row[1]) if row else None
    except Exception as exc:
        print("[postgres] object read failed: " + type(exc).__name__, flush=True)
        return None


def list_objects(bucket, limit=200):
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                _ensure_objects(cur)
                cur.execute(
                    "SELECT name,mime,created_at FROM public.mebel_objects WHERE bucket=%s "
                    "ORDER BY created_at DESC LIMIT %s", (bucket, max(1,min(int(limit),5000))))
                rows = cur.fetchall()
        return [{"id": name, "name": name, "mime": mime,
                 "created_at": created.isoformat()} for name,mime,created in rows]
    except Exception as exc:
        print("[postgres] object list failed: " + type(exc).__name__, flush=True)
        return []


def delete_objects(bucket, names):
    if not names:
        return False
    try:
        with _connect() as conn:
            with conn.cursor() as cur:
                _ensure_objects(cur)
                cur.execute("DELETE FROM public.mebel_objects WHERE bucket=%s AND name=ANY(%s)",
                            (bucket,list(names)))
        return True
    except Exception as exc:
        print("[postgres] object delete failed: " + type(exc).__name__, flush=True)
        return False


def public_url(bucket, name):
    return "/media/{}/{}".format(quote(bucket, safe=""),quote(name, safe="/"))
