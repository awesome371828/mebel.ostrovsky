import sys, os, json, urllib.request, hashlib
sys.path.insert(0,"scripts")
import migrate_media as m
from http.server import BaseHTTPRequestHandler,HTTPServer
base=os.environ["SUPABASE_URL"].rstrip("/")
key=os.environ["SUPABASE_SERVICE_KEY"]
assert base=="https://hliafkrpvmntpctmqwfu.supabase.co"
def check():
    req=urllib.request.Request(base+"/rest/v1/site_content?id=eq.1&select=rev:data-%3E_meta-%3E%3Erev",headers={"apikey":key,"Authorization":"Bearer "+key})
    source=None
    try:
        with urllib.request.urlopen(req,timeout=8) as res: source=json.load(res)[0]["rev"]
    except Exception as e: print("REV",type(e).__name__,getattr(e,"code",None),flush=True)
    print("REVISION",source,flush=True)
    meta={}
    objs=m.source_inventory(base,key,meta)
    with m.pg._db() as cur:
        cur.execute("SELECT value FROM ostrovsky_migration_state WHERE key='source_cms'")
        same=str(cur.fetchone()[0]["_meta"]["rev"])==str(source)
        cur.execute("SELECT bucket,name,md5(body) FROM ostrovsky_assets WHERE bucket IN ('site-images','site-backups')")
        files={(b,n):h for b,n,h in cur.fetchall()}
    print('LIST',same,len(objs),len(files),flush=True)
    changes=0
    for b,n,p in objs:
        tag=str(meta[b,n].get("eTag","")).strip('"')
        if len(tag)!=32:tag=hashlib.md5(m.get_source(base,b,n,p,key)[0],usedforsecurity=False).hexdigest()
        if files.get((b,n))!=tag:changes+=1
    print("FINAL CHECK",same,len(objs),len(files),changes,flush=True)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Maintenance")
import threading
def verify():
    for _ in range(5):
        try:
            check()
            return
        except Exception as exc: print("CHECK FAILED",type(exc).__name__,flush=True)
threading.Thread(target=verify,daemon=True).start()
HTTPServer(("",int(os.getenv("PORT","8080"))),Handler).serve_forever()
