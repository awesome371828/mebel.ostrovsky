#!/usr/bin/env python3
"""Read-only PostgreSQL preflight. Never prints credentials."""
import json
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import postgres_store

def main():
    report={"database_configured":bool(os.getenv("DATABASE_URL")),"checks":{}}
    try:
        data=postgres_store.check_imported_content()
        report["checks"]["cms"]={"ok":True,"sections":len(data)}
    except Exception as exc:
        report["checks"]["cms"]={"ok":False,"error_type":type(exc).__name__}
    try:
        with postgres_store._db() as cur:
            cur.execute("SELECT to_regclass('storage.objects')")
            report["checks"]["storage_metadata"]={"ok":cur.fetchone()[0] is not None}
    except Exception as exc:
        report["checks"]["storage_metadata"]={"ok":False,"error_type":type(exc).__name__}
    print(json.dumps(report,ensure_ascii=False))
    return 0 if all(x.get("ok") for x in report["checks"].values()) else 1

if __name__=="__main__":
    sys.exit(main())
