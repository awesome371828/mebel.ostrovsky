"""One-time staging task for the separate RelaxDev preview."""
import os, json, hashlib, threading, time, urllib.request, concurrent.futures
from http.server import BaseHTTPRequestHandler, HTTPServer
import migrate_media as m
from psycopg.types.json import Jsonb
pg=m.pg
base=os.environ["SUPABASE_URL"].rstrip("/")
key=os.environ["SUPABASE_SERVICE_KEY"]
if base!="https://hliafkrpvmntpctmqwfu.supabase.co":raise RuntimeError("Unexpected source")
def note(*args):
    print("STAGE",*args,flush=True)
def retry(fn):
    for i in range(6):
        try:return fn()
        except (OSError,ValueError) as exc:
            if i==5 or getattr(exc,"code",0) in (401,403,404):raise
            time.sleep(i+1)
def cms():
    req=urllib.request.Request(base+"/rest/v1/site_content?id=eq.1&select=data",headers={"apikey":key,"Authorization":"Bearer "+key})
    with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)[0]["data"]
def read_object(b,n,p,length,etag):
    import http.client
    if not length or length>pg.MAX_BLOB or len(etag)!=32:
        return retry(lambda:m.get_source(base,b,n,p,key))
    path="/storage/v1/object/"+"authenticated"+"/"+urllib.parse.quote(b,safe="")+"/"+urllib.parse.quote(n,safe="/")
    buf=bytearray()
    for attempt in range(4):
        conn=http.client.HTTPSConnection(urllib.parse.urlparse(base).hostname,timeout=5)
        try:
            while len(buf)<length:
                start=len(buf)
                headers={"apikey":key,"Authorization":"Bearer "+key}
                if attempt:
                    headers["Range"]="bytes=%d-%d"%(start,min(length-1,start+8191))
                conn.request("GET",path,headers=headers)
                res=conn.getresponse()
                if res.status==206 and res.getheader("Content-Range","").startswith("bytes %d-"%start):
                    pass
                elif res.status==200:
                    buf.clear()
                else:raise ValueError("response")
                mime=res.getheader("Content-Type","application/octet-stream").split(";")[0]
                before=len(buf)
                while len(buf)<length:
                    chunk=res.read1(min(32768,length-len(buf)))
                    if not chunk:break
                    buf.extend(chunk)
                if len(buf)==length:return bytes(buf),mime
                if before==len(buf):raise ValueError("no progress")
                res.close()
        except (OSError,http.client.HTTPException,ValueError):
            if attempt==3:break
        finally:conn.close()
    return retry(lambda:m.get_source(base,b,n,p,key))
def stage():
    original=pg.check_imported_content()
    pg.prepare()
    with pg._db() as cur:
        cur.execute("SELECT 1 FROM public.ostrovsky_migration_state WHERE key='verified_assets'")
        if cur.fetchone():return note("already verified")
    imported=set(m.inventory())
    source=retry(cms)
    note("cms",original==source,original.get("_meta",{}).get("rev"),source.get("_meta",{}).get("rev"))
    meta={}
    remote=m.source_inventory(base,key,meta)
    note("inventory",len(remote),"missing",len(remote-imported),"extra",len(imported-remote))
    if not remote or any((b=="site-images" and not p) or (b=="site-backups" and p) for b,n,p in remote):raise ValueError("unexpected source")
    if ("site-images","logo/logo-256.jpg",True) not in remote:raise ValueError("logo")
    if ("site-backups","leads.json",False) not in remote:raise ValueError("leads")
    private={}
    def one(row):
        b,n,p=row
        info=meta[b,n]
        length=int(info.get("size") or 0)
        etag=str(info.get("eTag") or "").strip('"')
        def valid(blob):
            return len(blob)==length and len(etag)==32 and hashlib.md5(blob,usedforsecurity=False).hexdigest()==etag
        stored=pg.get_asset(b,n)
        if stored and valid(stored[0]):
            body,mime=stored
        else:
            body,mime=read_object(b,n,p,length,etag)
            if (length and len(body)!=length) or (len(etag)==32 and not valid(body)):
                note("metadata mismatch",b,length,len(body))
                raise ValueError("metadata conflict")
        if stored and stored[0]!=body:
            if not valid(body):raise ValueError("source not verified")
            with pg._db() as cur:
                cur.execute("SELECT body FROM public.ostrovsky_assets WHERE bucket=%s AND name=%s FOR UPDATE",(b,n))
                if bytes(cur.fetchone()[0])!=stored[0]:raise ValueError("changed")
                cur.execute("INSERT INTO public.ostrovsky_assets(bucket,name,body,mime,sha256) SELECT 'migration-archive',bucket||'/'||name||'/'||sha256,body,mime,sha256 FROM public.ostrovsky_assets WHERE bucket=%s AND name=%s ON CONFLICT DO NOTHING",(b,n))
                cur.execute("UPDATE public.ostrovsky_assets SET body=%s,mime=%s,sha256=%s WHERE bucket=%s AND name=%s",(body,mime,hashlib.sha256(body).hexdigest(),b,n))
        if not pg.put_asset(b,n,body,mime,overwrite=False):raise ValueError("write")
        stored=pg.get_asset(b,n)
        if not stored or hashlib.sha256(stored[0]).digest()!=hashlib.sha256(body).digest():raise ValueError("conflict")
        if b=="site-backups" and not p and n.endswith(".json") and "/" not in n and not n.startswith("rev-"):
            private[n]=json.loads(body)
        return len(body)
    size=0
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        futures=[pool.submit(one,r) for r in sorted(remote)]
        for i,future in enumerate(concurrent.futures.as_completed(futures),1):
            try:size+=future.result()
            except Exception as e:
                note("retry needed",e.__traceback__.tb_next.tb_lineno,i,type(e).__name__,getattr(e,"code",None))
                continue
            if i%10==0:note("processed",i)
    if any(f.exception() for f in futures):return note("incomplete",sum(bool(f.exception()) for f in futures))
    note("verified",len(remote),size,"private",len(private),"leads",len(private["leads.json"]))
    if "/lead-media/" in json.dumps(private):return note("local references")
    if any(not p for b,n,p in imported-remote if b!="site-backups" or not n.startswith("rev-")):return note("private mismatch")
    if any(p for b,n,p in imported-remote):return note("public mismatch")
    if source!=original and not (source.get("_meta",{}).get("rev",0)>original.get("_meta",{}).get("rev",0)):return note("cms conflict")
    available={(b,n) for b,n,p in remote}
    changed=m.rewrite_urls(source,base,available)
    if retry(cms)!=source or m.source_inventory(base,key)!=remote:return note("changed source")
    for n,obj in private.items():
        if json.loads(retry(lambda:m.get_source(base,"site-backups",n,False,key))[0])!=obj:return note("changed records")
    with pg._db() as cur:
        for n,obj in m.rewrite_urls(private,base,available).items():
            cur.execute("INSERT INTO public.ostrovsky_private(name,data) VALUES(%s,%s) ON CONFLICT DO NOTHING",(n,Jsonb(obj)))
            cur.execute("SELECT data FROM public.ostrovsky_private WHERE name=%s FOR UPDATE",(n,))
            if cur.fetchone()[0]!=obj:raise ValueError("conflicting private data")
        for k,v in [("imported_cms",original),("source_cms",source)]:
            cur.execute("INSERT INTO public.ostrovsky_migration_state(key,value) VALUES(%s,%s)",(k,Jsonb(v)))
        cur.execute("UPDATE public.site_content SET data=%s WHERE id=1 AND data=%s",(Jsonb(changed),Jsonb(original)))
        if cur.rowcount!=1:raise ValueError("cms changed")
        digest=hashlib.sha256("\n".join(sorted(b+"/"+n for b,n in available)).encode()).hexdigest()
        cur.execute("INSERT INTO public.ostrovsky_migration_state(key,value) VALUES('verified_assets',%s)",(Jsonb(dict(count=len(remote),version=2,private=sorted(private),sha256=digest)),))
    pg.assert_cutover_ready()
    note("ready",len(remote),len(pg.read_private("leads.json")))
def check():
    try:stage()
    except Exception as exc:
        import traceback
        note("stopped",type(exc).__name__,getattr(exc,"code",None),type(exc.__cause__).__name__,[f.lineno for f in traceback.extract_tb(exc.__traceback__)])
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Maintenance")
threading.Thread(target=check,daemon=True).start()
HTTPServer(("",int(os.getenv("PORT","8080"))),Handler).serve_forever()
