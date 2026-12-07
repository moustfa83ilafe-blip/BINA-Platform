#!/bin/sh
set -eu

BACKUP_DIR="${BACKUP_DIR:-./backups}"
POSTGRES_USER="${POSTGRES_USER:-bina}"
POSTGRES_DB="${POSTGRES_DB:-bina}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BACKUP_DIR"

DB_TMP="$BACKUP_DIR/.bina-db-$STAMP.dump.tmp"
UPLOAD_TMP="$BACKUP_DIR/.bina-uploads-$STAMP.tar.gz.tmp"
restore_web() {
  rm -f "$DB_TMP" "$UPLOAD_TMP"
  docker compose start web >/dev/null 2>&1 || true
}
trap restore_web EXIT HUP INT TERM

echo "Temporarily stopping public web traffic for a consistent database/files snapshot..."
docker compose stop web

echo "Backing up PostgreSQL..."
docker compose exec -T db pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc > "$DB_TMP"

echo "Backing up private uploads..."
docker compose exec -T api tar -czf - -C /app/private_uploads . > "$UPLOAD_TMP"

mv "$DB_TMP" "$BACKUP_DIR/bina-db-$STAMP.dump"
mv "$UPLOAD_TMP" "$BACKUP_DIR/bina-uploads-$STAMP.tar.gz"

echo "Restarting public web traffic..."
docker compose start web
trap - EXIT HUP INT TERM

echo "Backup completed:"
echo "  $BACKUP_DIR/bina-db-$STAMP.dump"
echo "  $BACKUP_DIR/bina-uploads-$STAMP.tar.gz"
echo "The public web service was briefly paused. Store copies encrypted off-server and keep both files from the same timestamp together."
