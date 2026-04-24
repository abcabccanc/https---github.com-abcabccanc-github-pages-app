param(
    [Parameter(Mandatory = $true)]
    [string]$CorrectOwnerId,

    [string]$WrongOwnerId = "",

    [string]$SourceProjectRoot = "C:\Users\ntutl\Documents\Codex\2026-04-21-c-users-ntutl-onedrive-desktop",
    [string]$SqliteDbPath = ""
)

$ErrorActionPreference = "Stop"

$supabaseDir = Join-Path $SourceProjectRoot "supabase"
$generatorScript = Join-Path $supabaseDir "03_generate_import_sql.py"
$importSqlPath = Join-Path $supabaseDir "04_import_vocab_items.sql"
$cleanupSqlPath = Join-Path $supabaseDir "05_cleanup_wrong_owner.sql"

function Find-SqliteDbPath {
    $candidates = @(
        (Join-Path $env:USERPROFILE "OneDrive\Desktop"),
        (Join-Path $env:USERPROFILE "Desktop")
    )

    foreach ($root in $candidates) {
        if (-not (Test-Path -LiteralPath $root)) {
            continue
        }

        $match = Get-ChildItem -LiteralPath $root -Filter "jlpt_n5_ready.db" -Recurse -File -ErrorAction SilentlyContinue |
            Select-Object -First 1 -ExpandProperty FullName

        if ($match) {
            return $match
        }
    }

    throw "Could not find jlpt_n5_ready.db under Desktop or OneDrive\\Desktop. Pass -SqliteDbPath explicitly."
}

if (-not (Test-Path -LiteralPath $generatorScript)) {
    throw "Import SQL generator script not found: $generatorScript"
}

if (-not $SqliteDbPath.Trim()) {
    $SqliteDbPath = Find-SqliteDbPath
}

if (-not (Test-Path -LiteralPath $SqliteDbPath)) {
    throw "SQLite database not found: $SqliteDbPath"
}

$env:SUPABASE_OWNER_ID = $CorrectOwnerId
$env:SQLITE_DB_PATH = $SqliteDbPath
$env:OUTPUT_SQL_PATH = $importSqlPath

Write-Host "Using SQLite DB: $SqliteDbPath"
Write-Host "Regenerating import SQL for the correct owner_id..."
python $generatorScript

if ($LASTEXITCODE -ne 0) {
    throw "03_generate_import_sql.py failed"
}

if ($WrongOwnerId.Trim()) {
    $cleanupSql = @"
begin;

delete from public.vocab_items
where owner_id = '$WrongOwnerId';

commit;
"@

    Set-Content -LiteralPath $cleanupSqlPath -Value $cleanupSql -Encoding UTF8
    Write-Host "Created cleanup SQL for the wrong owner: $cleanupSqlPath"
}
else {
    Write-Host "WrongOwnerId not provided, skipping cleanup SQL generation."
}

Write-Host "Updated import SQL: $importSqlPath"
