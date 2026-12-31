#!/usr/bin/env python3
"""One-shot Supabase Storage -> PostgreSQL migration.

Source Storage is read-only. Default is dry-run. Does not delete source objects.
Credentials are read from environment and never printed.
Run from the application host while the source project is still available.
"""
import argparse
import hashlib
import json
import mimetypes
import os
import sys
import urllib.parse
import urllib.request
from urllib.error import URLError
from psycopg.types.json import Jsonb
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import postgres_store as pg

def inventory():
    """Imported storage metadata (NOT file bytes). Includes private buckets."""
    with pg._db() as cur:
        cur.execute("""
          SELECT o.bucket_id, o.name, b.public
          FROM storage.objects o JOIN storage.buckets b ON b.id=o.bucket_id
          WHERE o.name IS NOT NULL AND o.name <> ''
          ORDER BY o.bucket_id, o.name
        """)
        return [(str(bucket), str(name), bool(public))
                for bucket,name,public in cur.fetchall()]


def source_inventory(base,key,metadata=None):
    """Enumerate source storage, including nested paths and private buckets.

    A target pg_dump can omit rows after a partial restore. Cross-check source
    inventory before copying so such omissions cannot be silently ignored.
    """
    if not key:
        raise RuntimeError("Source inventory requires SUPABASE_MIGRATION_SERVICE_KEY")
    def request(path,payload=None):
        headers={"Authorization":"Bearer "+key,"apikey":key,
                 "Accept":"application/json"}
        data=None
        if payload is not None:
            data=json.dumps(payload).encode("utf-8")
            headers["Content-Type"]="application/json"
        req=urllib.request.Request(base.rstrip("/")+path,data=data,headers=headers,
                                   method="POST" if data is not None else "GET")
        import time
        for attempt in range(6):
            try:
                with urllib.request.urlopen(req,timeout=10) as response:
                    return json.load(response)
            except OSError as exc:
                if attempt==5 or getattr(exc,"code",0) in (401,403,404):
                    raise
                time.sleep(attempt+1)

    buckets=request("/storage/v1/bucket")
    if not isinstance(buckets,list):
        raise RuntimeError("Source bucket listing unavailable")
    objects=set()
    for bucket in buckets:
        if not isinstance(bucket,dict) or not bucket.get("id"):
            continue
        bid=str(bucket["id"])
        public=bool(bucket.get("public"))
        def visit(prefix,depth=0):
            if depth>16:
                raise RuntimeError("Storage directory depth limit")
            offset=0
            while True:
                result=request("/storage/v1/object/list/"+urllib.parse.quote(bid,safe=""),
                    {"prefix":prefix,"limit":1000,"offset":offset,
                     "sortBy":{"column":"name","order":"asc"}})
                if not isinstance(result,list):
                    raise RuntimeError("Source object listing unavailable")
                for item in result:
                    if not isinstance(item,dict) or not item.get("name"):
                        continue
                    raw=str(item["name"])
                    name=raw if not prefix or raw.startswith(prefix+"/") else prefix+"/"+raw
                    if item.get("id"):
                        objects.add((bid,name,public))
                        if metadata is not None:
                            metadata[(bid,name)] = item.get("metadata") or {}
                    else:
                        visit(name,depth+1)
                if len(result)<1000:
                    break
                offset+=len(result)
        visit("")
    return objects

def get_source(base,bucket,name,is_public,key):
    if not is_public and not key:
        raise RuntimeError("Private Storage objects require SUPABASE_MIGRATION_SERVICE_KEY")
    path=urllib.parse.quote(bucket,safe="")+"/"+urllib.parse.quote(name,safe="/")
    endpoint="public" if is_public else "authenticated"
    url=base.rstrip("/")+"/storage/v1/object/"+endpoint+"/"+path
    headers={"Accept":"*/*"}
    if key:
        headers["Authorization"]="Bearer "+key
        headers["apikey"]=key
    req=urllib.request.Request(url,headers=headers)
    # Retry the complete object on transport errors. Never accept partial bytes.
    import time
    import http.client
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req,timeout=30) as response:
                mime=response.headers.get("Content-Type","application/octet-stream").split(";")[0]
                expected=response.headers.get("Content-Length")
                body=response.read(pg.MAX_BLOB+1)
                if expected is not None and len(body)!=int(expected):
                    raise http.client.IncompleteRead(body)
            if not body or len(body)>pg.MAX_BLOB:
                raise RuntimeError("Invalid asset size")
            return body,mime
        except (OSError,http.client.HTTPException) as exc:
            code=getattr(exc,"code",None)
            if attempt==5 or (code is not None and code not in (408,429,500,502,503,504)):
                raise
            time.sleep(min(2**attempt,15))

def rewrite_urls(obj,source_base,available):
    """Replace only verified Storage URL prefixes, preserving other content."""
    if isinstance(obj,dict):
        return {k:rewrite_urls(v,source_base,available) for k,v in obj.items()}
    if isinstance(obj,list):
        return [rewrite_urls(v,source_base,available) for v in obj]
    if not isinstance(obj,str):
        return obj
    public_prefix=source_base.rstrip("/")+"/storage/v1/object/public/"
    if public_prefix not in obj:
        return obj
    # Find candidate URLs in HTML text as well as ordinary URL values.
    import re
    def transform(match):
        full=match.group(0)
        suffix=full[len(public_prefix):]
        if "/" not in suffix:
            raise RuntimeError("Malformed asset URL in CMS")
        bucket, name=suffix.split("/",1)
        name=urllib.parse.unquote(name)
        key=(urllib.parse.unquote(bucket),name)
        if key not in available:
            raise RuntimeError("Referenced source asset was not copied and verified")
        return pg.asset_url(*key)
    pattern=re.escape(public_prefix)+r"[A-Za-z0-9._~%/-]+"
    return re.sub(pattern,transform,obj)

def run(copy=False,verify=False,rewrite=False):
    base=os.getenv("SUPABASE_MIGRATION_URL","").strip().rstrip("/")
    key=os.getenv("SUPABASE_MIGRATION_SERVICE_KEY","").strip()
    if not base.startswith("https://") or urllib.parse.urlparse(base).hostname is None:
        raise RuntimeError("SUPABASE_MIGRATION_URL must be a valid HTTPS source URL")
    source=inventory()
    if copy:
        remote=source_inventory(base,key)
        if set(source)!=remote:
            raise RuntimeError("Source and imported object inventories differ; aborting")
    if not source:
        raise RuntimeError("Imported storage metadata is empty; migration cannot be verified")
    report={"objects":len(source),"public":sum(bool(p) for _,_,p in source),
            "private":sum(not p for _,_,p in source),"copied":0,"verified":0,
            "rewritten":False,"failures":[]}
    if not copy:
        return report
    if ("site-images", "logo/logo-256.jpg") not in {(b,n) for b,n,p in source if p}:
        raise RuntimeError("Missing public site logo")
    if any((b == "site-images" and not public) or (b == "site-backups" and public)
           for b,n,public in source):
        raise RuntimeError("Unexpected bucket visibility")
    pg.prepare()
    with pg._db() as cur:
        cur.execute("SELECT 1 FROM public.ostrovsky_migration_state WHERE key='verified_assets'")
        if cur.fetchone():
            raise RuntimeError("Cutover already verified. Refusing to overwrite live data.")
    original=pg.check_imported_content()
    def check_cms():
        req=urllib.request.Request(base+"/rest/v1/site_content?id=eq.1&select=data",
            headers={"apikey":key,"Authorization":"Bearer "+key})
        with urllib.request.urlopen(req,timeout=20) as response:
            rows=json.load(response)
        if len(rows)!=1 or rows[0]["data"]!=original:
            raise RuntimeError("CMS differs from source; reconcile the import first")
    check_cms()
    private = {}

    available=set()
    for bucket,name,public in source:
        try:
            body,mime=get_source(base,bucket,name,public,key)
            digest=hashlib.sha256(body).hexdigest()
            existing=pg.get_asset(bucket,name)
            if existing is None or hashlib.sha256(existing[0]).hexdigest()!=digest:
                if pg.put_asset(bucket,name,body,mime) is None:
                    raise RuntimeError("PostgreSQL write failed")
                report["copied"]+=1
            if verify:
                saved=pg.get_asset(bucket,name)
                if saved is None or hashlib.sha256(saved[0]).hexdigest()!=digest:
                    raise RuntimeError("SHA256 verification failed")
                report["verified"]+=1
            available.add((bucket,name))
            if bucket=="site-backups" and not public and name.endswith(".json") and "/" not in name and not name.startswith("rev-"):
                private[name]=json.loads(body.decode("utf-8"))
        except Exception as exc:
            # Do not log paths/headers/exception messages, which could contain secrets.
            report["failures"].append({"index":len(available)+len(report["failures"])+1,
                                       "error_type":type(exc).__name__})
    if report["failures"]:
        raise RuntimeError("Storage copy/verification incomplete: {} failures out of {}"
                           .format(len(report["failures"]),len(source)))
    if rewrite:
        if not verify or len(available)!=len(source):
            raise RuntimeError("URL rewrite requires a complete verified copy")
        check_cms()
        if source_inventory(base,key)!=set(source):
            raise RuntimeError("Source inventory changed during migration")
        for name,obj in private.items():
            body,_=get_source(base,"site-backups",name,False,key)
            if json.loads(body.decode("utf-8"))!=obj:
                raise RuntimeError("Source private records changed during migration")
        if "leads.json" not in private or not isinstance(private["leads.json"],list):
            raise RuntimeError("Missing or invalid lead history")
        private=rewrite_urls(private,base,available)
        if "/lead-media/" in json.dumps(private):
            raise RuntimeError("Reconcile local attachments before cutover")
        changed=rewrite_urls(original,base,available)
        with pg._db() as cur:
            for name,obj in private.items():
                cur.execute("""INSERT INTO public.ostrovsky_private(name,data) VALUES(%s,%s)
                    ON CONFLICT(name) DO NOTHING""",(name,Jsonb(obj)))
                cur.execute("SELECT data FROM public.ostrovsky_private WHERE name=%s FOR UPDATE",(name,))
                if cur.fetchone()[0]!=obj:
                    raise RuntimeError("Conflicting PostgreSQL private records")
            cur.execute("UPDATE public.site_content SET data=%s WHERE id=1 AND data=%s",
                        (Jsonb(changed),Jsonb(original)))
            if cur.rowcount!=1:
                raise RuntimeError("CMS changed during migration; retry without overwriting")
            index=hashlib.sha256("\n".join(sorted(
                bucket+"/"+name for bucket,name in available)).encode("utf-8")).hexdigest()
            cur.execute("""INSERT INTO public.ostrovsky_migration_state(key,value)
                VALUES ('verified_assets',%s)""",(Jsonb({"count":len(available),
                "sha256":index,"private":sorted(private),"version":2}),))
        report["rewritten"]=True
    return report

def main():
    parser=argparse.ArgumentParser(description="Copy and verify Supabase media in PostgreSQL")
    parser.add_argument("--copy",action="store_true",help="Copy all Storage objects into PostgreSQL")
    parser.add_argument("--verify",action="store_true",help="Read back and compare SHA256")
    parser.add_argument("--rewrite",action="store_true",help="Rewrite CMS URLs only after verification")
    args=parser.parse_args()
    if args.rewrite and (not args.copy or not args.verify):
        parser.error("--rewrite requires --copy --verify")
    try:
        report=run(copy=args.copy,verify=args.verify,rewrite=args.rewrite)
        print(json.dumps(report,ensure_ascii=False))
        return 0
    except Exception as exc:
        print(json.dumps({"ok":False,"error_type":type(exc).__name__,
                         "message":"Migration not completed; source data was not deleted"},
                         ensure_ascii=False))
        return 1

if __name__=="__main__":
    sys.exit(main())
