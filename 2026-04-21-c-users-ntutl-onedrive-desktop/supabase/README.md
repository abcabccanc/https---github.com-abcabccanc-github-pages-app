# Supabase Setup

## Create project

Use these settings on the Supabase create-project screen:

- `Project name`: any name you like, for example `japanese-study-private`
- `Region`: `Asia-Pacific`
- `Enable Data API`: checked
- `Automatically expose new tables and functions`: unchecked
- `Enable automatic RLS`: checked

## Then run

1. Open the SQL Editor in Supabase.
2. Paste and run `01_init_schema.sql`.
3. Create your own user in Supabase Auth.
4. Copy that user's UUID.
5. Set these environment variables before running the import:

```powershell
$env:SUPABASE_URL='https://YOUR_PROJECT.supabase.co'
$env:SUPABASE_SERVICE_ROLE_KEY='YOUR_SERVICE_ROLE_KEY'
$env:SUPABASE_OWNER_ID='YOUR_AUTH_USER_UUID'
python .\supabase\02_import_sqlite_to_supabase.py
```

## What this schema does

- Stores your vocabulary in `public.vocab_items`
- Keeps one private copy of the data per authenticated user
- Uses RLS so only your own account can read and write your rows
- Preserves the old local SQLite `id` as `legacy_local_id` for migration

## Still needed from you

- Your Supabase project URL
- Your Supabase project anon key
- Your Supabase service role key
- The UUID of the user account you want to own the imported data
