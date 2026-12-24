# Safe PostgreSQL cutover

Relax Dev reports 41 tables, 408 rows, 14 import warnings. Database imports
do NOT contain Supabase Storage object bytes. Do not delete the source yet.

A PostgreSQL backend is staged behind SITE_BACKEND=postgres and requires
the already-provisioned DATABASE_URL in Relax Dev. The default stays supabase
until verification. No passwords belong in code.

1. Back up the entire Supabase database and both public and private Storage.
2. Review all 14 restore warnings in Relax Dev.
3. Run python scripts/verify_postgres_import.py from the deployed host.
   PostgreSQL cutover will intentionally refuse to start until all objects
   have been verified and a migration marker is recorded.
4. Copy and verify all assets using scripts/migrate_media.py before enabling
   PostgreSQL-only rendering. The source must still be online for this step.
5. Check published pages, CMS edits, leads, employees, backups and attachments.
6. Only then set SITE_BACKEND=postgres and redeploy.
7. Do not delete the Supabase project until a second backup and complete
   post-cutover verification. Source deletion is not automated.

For rollback while source remains intact: restore SITE_BACKEND=supabase and
redeploy. New PostgreSQL writes must be preserved before rollback.
