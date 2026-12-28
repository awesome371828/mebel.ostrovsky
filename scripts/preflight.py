import os,json,urllib.request
import migrate_media as m
from http.server import BaseHTTPRequestHandler,HTTPServer
def report():
    base=os.getenv("SUPABASE_URL","").rstrip("/")
    key=os.getenv("SUPABASE_SERVICE_KEY","")
    print("CHECK env",bool(base),bool(key),bool(os.getenv('DATABASE_URL')),flush=True)
    data=m.pg.check_imported_content()
    print("CHECK cms",len(data),flush=True)
    source=set(m.inventory())
    print("CHECK storage",len(source),flush=True)
    if base!="https://hliafkrpvmntpctmqwfu.supabase.co" or not key:return
    import concurrent.futures
    def probe(pair):
        name,path=pair
        try:
            req=urllib.request.Request(base+path,headers={"apikey":key,"Authorization":"Bearer "+key})
            with urllib.request.urlopen(req,timeout=12) as res:
                b=res.read()
                print("CHECK",name,res.status,len(b),flush=True)
                if name=="cmsdata":print("CHECK match",json.loads(b)[0]["data"]==data,flush=True)
                if name=="leads":print("CHECK leads count",len(json.loads(b)),"local",b"/lead-media/" in b,flush=True)
        except Exception as e: print("CHECK",name,type(e).__name__,getattr(e,"code",None),type(getattr(e,"reason",None)).__name__,flush=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(probe,[("cmsdata","/rest/v1/site_content?id=eq.1&select=data"),("buckets","/storage/v1/bucket"),("logo","/storage/v1/object/public/site-images/logo/logo-256.jpg"),("leads","/storage/v1/object/authenticated/site-backups/leads.json")]))
    print("CHECK imported",[(n,("site-backups",n,False) in source) for n in ("leads.json","audit.json","employees.json","admin_2fa.json")],flush=True)
    print("CHECK imported logo",("site-images","logo/logo-256.jpg",True) in source,flush=True)
    remote=m.source_inventory(base,key)
    print("CHECK remote",len(remote),"missing",len(remote-source),"extra",len(source-remote),flush=True)
    req=urllib.request.Request(base+"/rest/v1/site_content?id=eq.1&select=data",headers={"apikey":key,"Authorization":"Bearer "+key})
    with urllib.request.urlopen(req,timeout=20) as r:
        print("CHECK match",json.load(r)[0]["data"]==data,flush=True)
    for n in ["leads.json","admin_2fa.json","employees.json","audit.json"]:
        if ("site-backups",n,False) in remote:
            obj=json.loads(m.get_source(base,"site-backups",n,False,key)[0])
            print("CHECK",n,len(obj),"local", "/lead-media/" in json.dumps(obj),flush=True)
    print("CHECK logo",("site-images","logo/logo-256.jpg",True) in remote,flush=True)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Maintenance")
import threading
def check():
    try:report()
    except Exception as exc:print("CHECK error",type(exc).__name__,getattr(exc,"code",None),type(exc.__cause__).__name__,flush=True)
threading.Thread(target=check,daemon=True).start()
HTTPServer(("",int(os.getenv("PORT","8080"))),Handler).serve_forever()
