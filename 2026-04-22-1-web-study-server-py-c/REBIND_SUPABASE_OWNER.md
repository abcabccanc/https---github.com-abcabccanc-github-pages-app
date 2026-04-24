# Supabase Owner Rebind

This workflow keeps the existing schema and import scripts, and only rebinds the migrated rows to the correct Supabase Auth user.

## What you need

- The correct `SUPABASE_OWNER_ID`
- The wrong `SUPABASE_OWNER_ID` if you want a cleanup SQL file
- Your original SQLite database file `jlpt_n5_ready.db`

## 1. Regenerate import SQL for the correct owner

Run this in PowerShell:

```powershell
cd C:\Users\ntutl\Documents\Codex\2026-04-22-1-web-study-server-py-c

.\rebind_supabase_owner.ps1 `
  -CorrectOwnerId 'correct-user-uuid' `
  -WrongOwnerId 'wrong-user-uuid'
```

If auto-discovery cannot find the SQLite file, pass it explicitly:

```powershell
.\rebind_supabase_owner.ps1 `
  -CorrectOwnerId 'correct-user-uuid' `
  -WrongOwnerId 'wrong-user-uuid' `
  -SqliteDbPath 'C:\Users\ntutl\OneDrive\Desktop\...\jlpt_n5_ready.db'
```

This updates:

- `C:\Users\ntutl\Documents\Codex\2026-04-21-c-users-ntutl-onedrive-desktop\supabase\04_import_vocab_items.sql`
- `C:\Users\ntutl\Documents\Codex\2026-04-21-c-users-ntutl-onedrive-desktop\supabase\05_cleanup_wrong_owner.sql` if `WrongOwnerId` is provided

## 2. Remove rows from the wrong owner

In Supabase SQL Editor, run:

- `05_cleanup_wrong_owner.sql`

Skip this step if you want to keep the wrong-owner rows temporarily.

## 3. Import rows for the correct owner

In Supabase SQL Editor, run:

- `04_import_vocab_items.sql`

## 4. Verify

Use this query:

```sql
select owner_id, count(*)
from public.vocab_items
group by owner_id
order by count(*) desc;
```

If everything is correct, the 619 migrated rows should appear under the correct `owner_id`.

## Notes

- You usually do not need to rerun `01_init_schema.sql` unless you changed to a different Supabase project.
- You only need to update `rork_max_prompt_filled.txt` if the project URL or anon key changed.
