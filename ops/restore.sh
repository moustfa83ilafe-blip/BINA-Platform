#!/bin/sh
set -eu

if [ "${CONFIRM_RESTORE:-}" != "YES" ]; then
  echo "Restore replaces current database contents and files."
  echo "Set CONFIRM_RESTORE=YES after verifying the backup and stopping application writes."
  exit 2
fi
if [ "$#" -ne 2 ]; then
  echo "Usage: CONFIRM_RESTORE=YES $0 <database.dump> <uploads.tar.gz>"
  exit 2
fi
DB_BACKUP="$1"
UPLOAD_BACKUP="$2"
[ -f "$DB_BACKUP" ] || { echo "Database backup not found"; exit 2; }
[ -f "$UPLOAD_BACKUP" ] || { echo "Uploads backup not found"; exit 2; }

POSTGRES_USER="${POSTGRES_USER:-bina}"
POSTGRES_DB="${POSTGRES_DB:-bina}"

echo "Stopping public web traffic..."
docker compose stop web

echo "Restoring private uploads..."
docker compose exec -T api sh -c 'mkdir -p /app/private_uploads && find /app/private_uploads -mindepth 1 -maxdepth 1 -exec rm -rf {} + && tar -xzf - -C /app/private_uploads' < "$UPLOAD_BACKUP"

echo "Stopping API before database restore..."
docker compose stop api

echo "Restoring PostgreSQL database..."
docker compose exec -T db pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner < "$DB_BACKUP"

echo "Starting services..."
docker compose up -d api web
echo "Restore completed. Verify /api/v1/health/ready and sign in before reopening traffic."
