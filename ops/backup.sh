#!/bin/sh
set -eu

BACKUP_DIR="${BACKUP_DIR:-./backups}"
POSTGRES_USER="${POSTGRES_USER:-bina}"
POSTGRES_DB="${POSTGRES_DB:-bina}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BACKUP_DIR"

echo "Backing up PostgreSQL..."
docker compose exec -T db pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc > "$BACKUP_DIR/bina-db-$STAMP.dump"

echo "Backing up private uploads..."
docker compose exec -T api tar -czf - -C /app/private_uploads . > "$BACKUP_DIR/bina-uploads-$STAMP.tar.gz"

echo "Backup completed:"
echo "  $BACKUP_DIR/bina-db-$STAMP.dump"
echo "  $BACKUP_DIR/bina-uploads-$STAMP.tar.gz"
echo "Store copies encrypted and off the server. Keep the database and uploads from the same backup run together."
