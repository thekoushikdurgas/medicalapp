# Phase 3: build a fresh test database from the real migrations and run the backend test suite against it.
# Evidence is written to docs/architecture/phase3-evidence/. Usage: powershell -NoProfile -File scripts\phase3\run_tests.ps1 [pytest args]
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$PytestArgs)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$bin = Join-Path $root ".tools\pgsql\bin"
$evidence = Join-Path $root "docs\architecture\phase3-evidence"
New-Item -ItemType Directory -Force -Path $evidence | Out-Null

& (Join-Path $bin "pg_ctl.exe") -D (Join-Path $root ".tools\pgdata") status *> $null
if ($LASTEXITCODE -ne 0) { & powershell -NoProfile -File (Join-Path $root "scripts\phase2\pg_local.ps1") start > (Join-Path $root ".tools\pg_start.log") 2>&1 }

$pw = (Get-Content (Join-Path $root ".tools\pg_password.txt") -Raw).Trim()
$env:PGPASSWORD = $pw
$psql = Join-Path $bin "psql.exe"
& $psql -h localhost -p 55432 -U postgres -v ON_ERROR_STOP=1 -c "DROP DATABASE IF EXISTS pf_test WITH (FORCE)" | Out-Null
& $psql -h localhost -p 55432 -U postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE pf_test" | Out-Null

$url = "postgresql+asyncpg://postgres:$pw@localhost:55432/pf_test"
$env:DATABASE_URL = $url
$env:TEST_DATABASE_URL = $url
$env:JWT_SECRET = [Convert]::ToBase64String((1..48 | ForEach-Object { [byte](Get-Random -Maximum 256) }))  # random per run, never stored
$env:APP_ENV = "test"

Push-Location (Join-Path $root "backend")
try {
  python -m alembic upgrade head 2>&1 | Tee-Object -FilePath (Join-Path $evidence "01-alembic-upgrade-test-db.txt")
  if ($LASTEXITCODE -ne 0) { throw "alembic upgrade failed" }
  $out = Join-Path $evidence "02-pytest-output.txt"
  python -m pytest -p no:cacheprovider -ra @PytestArgs 2>&1 | Tee-Object -FilePath $out
  $code = $LASTEXITCODE
} finally { Pop-Location; Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue }
exit $code
