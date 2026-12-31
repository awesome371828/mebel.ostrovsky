import sys, os, json, urllib.request, hashlib
sys.path.insert(0,"scripts")
import migrate_media as m
from http.server import BaseHTTPRequestHandler,HTTPServer
base=os.environ["SUPABASE_URL"].rstrip("/")
key=os.environ["SUPABASE_SERVICE_KEY"]
assert base=="https://hliafkrpvmntpctmqwfu.supabase.co"
def check():
    req=urllib.request.Request(base+"/rest/v1/site_content?id=eq.1&select=data",headers={"apikey":key,"Authorization":"Bearer "+key})
    with urllib.request.urlopen(req,timeout=30) as res: source=json.load(res)[0]["data"]
    meta={}
    objs=m.source_inventory(base,key,meta)
    with m.pg._db() as cur:
        cur.execute("SELECT value FROM ostrovsky_migration_state WHERE key='source_cms'")
        same=cur.fetchone()[0]==source
        cur.execute("SELECT bucket,name,md5(body) FROM ostrovsky_assets WHERE bucket IN ('site-images','site-backups')")
        files={(b,n):h for b,n,h in cur.fetchall()}
    changes=0
    print("CMS CHECK",same,len(objs),len(files),flush=True)
    for b,n,p in objs:
        tag=str(meta[b,n].get("eTag","")).strip('"')
        if len(tag)!=32:tag=hashlib.md5(m.get_source(base,b,n,p,key)[0],usedforsecurity=False).hexdigest()
        if files.get((b,n))!=tag:changes+=1
    print("FINAL CHECK",same,len(objs),len(files),changes,flush=True)

import threading,time
def attempt():
    for _ in range(4):
        try:
            check()
            return
        except Exception as exc:
            import traceback
            print("RETRY",type(exc).__name__,[f.lineno for f in traceback.extract_tb(exc.__traceback__)],flush=True)
            time.sleep(2)
threading.Thread(target=attempt,daemon=True).start()
import os, io, hashlib, zipfile, json
from http.server import BaseHTTPRequestHandler, HTTPServer
import postgres_store as pg
from psycopg.types.json import Jsonb
class Restore(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type','text/html')
        self.end_headers()
        self.wfile.write(b"""<input type=file><button onclick="fetch('/',{method:'POST',body:document.querySelector('input').files[0]}).then(r=>r.text()).then(t=>document.querySelector('p').textContent=t)">Restore verified logs</button><p></p>""")
    def do_POST(self):
        if self.headers.get("Content-Length")!="812091":return self.send_error(400)
        self.connection.settimeout(15)
        data=self.rfile.read(811978)
        if hashlib.sha256(data).hexdigest()!="3ee72c203b1963f9eb63dfa3146283ee2c726aa2c276ecc16abf9d213fa454a6":return self.send_error(403)
        z=zipfile.ZipFile(io.BytesIO(data))
        counts=[]
        with pg._db() as c:
            c.execute("INSERT INTO ostrovsky_migration_state(key,value) VALUES ('final_logs_1231','true') ON CONFLICT DO NOTHING")
            if not c.rowcount:return self.send_error(409)
            for name,key in [('visitor_log.json','visitor_id')]:
                old=json.loads(z.read(name if key else '.'+name))
                c.execute("SELECT pg_advisory_xact_lock(hashtext('ostrovsky'),hashtext(%s))",(name,))
                c.execute("SELECT data FROM ostrovsky_private WHERE name=%s FOR UPDATE",(name,))
                r=c.fetchone()
                rows=r[0] if r else []
                seen={x[key] for x in rows} if key else set()
                c.execute("SELECT pg_advisory_xact_lock(hashtext('ostrovsky'),hashtext(%s))",(name,))
                rows.extend([x for x in old if (x[key] not in seen if key else x not in rows)])
                c.execute("INSERT INTO ostrovsky_private(name,data) VALUES(%s,%s) ON CONFLICT(name) DO UPDATE SET data=EXCLUDED.data",(name,Jsonb(rows)))
                counts.append(len(rows))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(str(counts).encode())
HTTPServer(("",int(os.getenv("PORT","8080"))),Restore).serve_forever()
