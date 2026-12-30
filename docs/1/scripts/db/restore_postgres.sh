#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <backup-file.dump[.gpg]>" >&2
  exit 1
fi

BACKUP_FILE="$1"
TARGET_DATABASE_URL="${TARGET_DATABASE_URL:-}"

if [[ -z "${TARGET_DATABASE_URL}" ]]; then
  echo "ERROR: TARGET_DATABASE_URL must be set (never overwrite primary DB without authorization)" >&2
  exit 1
fi

if [[ ! -f "${BACKUP_FILE}" ]]; then
  echo "ERROR: Backup file not found: ${BACKUP_FILE}" >&2
  exit 1
fi

if [[ -f "${BACKUP_FILE}.sha256" ]]; then
  sha256sum -c "${BACKUP_FILE}.sha256"
fi

WORK_FILE="${BACKUP_FILE}"
CLEANUP_TEMP=0

if [[ "${BACKUP_FILE}" == *.gpg ]]; then
  if [[ -z "${BACKUP_GPG_PASSPHRASE:-}" ]]; then
    echo "ERROR: BACKUP_GPG_PASSPHRASE is required for encrypted backups" >&2
    exit 1
  fi
  WORK_FILE="$(mktemp /tmp/pf_restore_XXXXXX.dump)"
  CLEANUP_TEMP=1
  gpg --batch --yes --passphrase-fd 0 --decrypt --output "${WORK_FILE}" "${BACKUP_FILE}" <<< "${BACKUP_GPG_PASSPHRASE}"
fi

trap 'if [[ "${CLEANUP_TEMP}" -eq 1 && -f "${WORK_FILE}" ]]; then rm -f "${WORK_FILE}"; fi' EXIT

pg_restore --clean --if-exists --no-owner --no-privileges --dbname="${TARGET_DATABASE_URL}" "${WORK_FILE}"
echo "Restore complete into target database."
