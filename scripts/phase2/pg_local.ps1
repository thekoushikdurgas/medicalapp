# Local PostgreSQL 16 for the Phase 2 migration dry run. Binaries live in .tools/pgsql (git-ignored).
# Usage: powershell -File scripts/phase2/pg_local.ps1 start|stop|status|reset
param([string]$Action = "status")
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$bin = Join-Path $root ".tools\pgsql\bin"
$data = Join-Path $root ".tools\pgdata"
$log = Join-Path $root ".tools\pg.log"
$port = 55432
switch ($Action) {
  "start" {
    if (-not (Test-Path (Join-Path $data "PG_VERSION"))) {
      $pw = Join-Path $root ".tools\pgpass.tmp"
      # random throwaway password, kept only in the git-ignored .tools folder
      $secret = [guid]::NewGuid().ToString('N')
      Set-Content -Path $pw -Value $secret -NoNewline
      Set-Content -Path (Join-Path $root ".tools\pg_password.txt") -Value $secret -NoNewline
      & "$bin\initdb.exe" -D $data -U postgres --auth=scram-sha-256 --pwfile=$pw -E UTF8 --locale=C | Out-Null
      Remove-Item $pw -Force
    }
    & "$bin\pg_ctl.exe" -D $data -o "-p $port" -l $log -w start
  }
  "stop" { & "$bin\pg_ctl.exe" -D $data -m fast -w stop }
  "status" { & "$bin\pg_ctl.exe" -D $data status }
  "reset" {
    & "$bin\pg_ctl.exe" -D $data -m immediate stop 2>$null
    if (Test-Path $data) { Remove-Item -Recurse -Force $data }
  }
}
