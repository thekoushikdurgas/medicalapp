# Reproduces every Phase 2 artefact and the gate evidence. Requires: Python with graphql-core, jsonschema, pyyaml, asyncpg, alembic, sqlalchemy
# and the local PostgreSQL started with scripts\phase2\pg_local.ps1 start.  Usage: powershell -NoProfile -File scripts\phase2\run_all.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$steps = @(
  "scripts\phase2\p2_01_migrations.py",   # alembic revisions 0001..0016 from the schema DSL
  "scripts\phase2\p2_03_api.py",          # GraphQL SDL, operation catalogue, cross-reference checks
  "scripts\phase2\p2_04_contracts.py",    # errors, idempotency, events + JSON Schema, OpenAPI, screen and source maps, API-00 reconciliation
  "scripts\phase2\p2_05_dry_run.py",      # migration dry run on PostgreSQL 16 with behavioural tests (evidence folder)
  "scripts\phase2\p2_02_dictionary.py",   # dictionary, registers, ERDs (marks tables verified by the dry run)
  "scripts\phase2\p2_07_trace.py",        # requirement -> operation -> table trace
  "scripts\phase2\p2_06_docs.py",         # ADR-0115/0116, assumptions, migration plan
  "scripts\phase2\p2_99_validate.py",     # gate validator (51 checks, includes Phase 1 regression)
  "scripts\phase2\p2_08_gate_report.py"   # gate report generated from the stored evidence
)
foreach ($s in $steps) {
  Write-Host "=== python $s"
  & python $s
  if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $s (exit $LASTEXITCODE)"; exit $LASTEXITCODE }
}
Write-Host "=== all Phase 2 steps completed"
