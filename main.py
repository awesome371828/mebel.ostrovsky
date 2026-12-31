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
        if self.headers.get("Content-Length")!="811978":return self.send_error(400)
        self.connection.settimeout(15)
        data=self.rfile.read(811978)
        if hashlib.sha256(data).hexdigest()!="7cf262aef838b576781e5fab3bb2912e3e36031168fa781658818a43350c356c":return self.send_error(403)
        z=zipfile.ZipFile(io.BytesIO(data))
        counts=[]
        with pg._db() as c:
            c.execute("INSERT INTO ostrovsky_migration_state(key,value) VALUES ('logs_1231','true') ON CONFLICT DO NOTHING")
            if not c.rowcount:return self.send_error(409)
            for name,key in [('visitor_log.json','visitor_id'),('audit.json',None)]:
                old=json.loads(z.read(name if key else '.'+name))
                c.execute("SELECT pg_advisory_xact_lock(hashtext('ostrovsky'),hashtext(%s))",(name,))
                c.execute("SELECT data FROM ostrovsky_private WHERE name=%s FOR UPDATE",(name,))
                r=c.fetchone()
                rows=r[0] if r else []
                seen={x[key] for x in rows} if key else set()
                rows.extend([x for x in old if (x[key] not in seen if key else x not in rows)])
                c.execute("INSERT INTO ostrovsky_private(name,data) VALUES(%s,%s) ON CONFLICT(name) DO UPDATE SET data=EXCLUDED.data",(name,Jsonb(rows)))
                counts.append(len(rows))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(str(counts).encode())
HTTPServer(("",int(os.getenv("PORT","8080"))),Restore).serve_forever()
