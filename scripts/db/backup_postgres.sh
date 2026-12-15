#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/var/backups/pharmacy_fantasy}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT_FILE="${BACKUP_DIR}/pharmacy_fantasy_${TIMESTAMP}.dump"

if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "ERROR: DATABASE_URL must be set" >&2
  exit 1
fi

mkdir -p "${BACKUP_DIR}"

pg_dump --format=custom --no-owner --no-privileges --file="${OUT_FILE}" "${DATABASE_URL}"

if [[ -n "${BACKUP_GPG_PASSPHRASE:-}" ]]; then
  gpg --batch --yes --passphrase-fd 0 --symmetric --cipher-algo AES256 "${OUT_FILE}" <<< "${BACKUP_GPG_PASSPHRASE}"
  rm -f "${OUT_FILE}"
  OUT_FILE="${OUT_FILE}.gpg"
fi

sha256sum "${OUT_FILE}" > "${OUT_FILE}.sha256"
find "${BACKUP_DIR}" -type f \( -name "*.dump*" \) -mtime +"${RETENTION_DAYS}" -delete

echo "Backup complete: ${OUT_FILE}"
