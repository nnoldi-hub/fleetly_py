#!/bin/bash
# backup_postgres.sh — Rulează în containerul postgres sau dintr-un cron job extern
# Se adaugă în docker-compose ca serviciu "backup" sau ca cron pe host

set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
FILENAME="${BACKUP_DIR}/fleetly_${TIMESTAMP}.sql.gz"
KEEP_DAYS="${KEEP_DAYS:-7}"

mkdir -p "$BACKUP_DIR"

echo "[$(date)] Starting PostgreSQL backup..."
PGPASSWORD="${POSTGRES_PASSWORD}" pg_dump \
  -h "${POSTGRES_HOST:-postgres}" \
  -U "${POSTGRES_USER:-fleetly}" \
  -d "${POSTGRES_DB:-fleetly}" \
  --no-password \
  | gzip > "$FILENAME"

echo "[$(date)] Backup saved: $FILENAME ($(du -sh "$FILENAME" | cut -f1))"

# Șterge backup-urile mai vechi de KEEP_DAYS zile
find "$BACKUP_DIR" -name "fleetly_*.sql.gz" -mtime "+${KEEP_DAYS}" -delete
echo "[$(date)] Old backups cleaned (kept last ${KEEP_DAYS} days)"
