#!/bin/bash
# Hermes Unlimited Memory — Daily Backup Script
# Run via cron to back up memory.db
#
# Usage: ./scripts/backup.sh
# Cron: 0 3 * * * /path/to/hermes-unlimited-memory/scripts/backup.sh

set -euo pipefail

DB_PATH="${HERMES_MEMORY_DB:-$HOME/.hermes/memory.db}"
BACKUP_DIR="${HOME}/.hermes/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/memory_${TIMESTAMP}.db"
RETENTION_DAYS=30

mkdir -p "$BACKUP_DIR"

if [ ! -f "$DB_PATH" ]; then
    echo "❌ Memory DB not found at: $DB_PATH"
    exit 1
fi

# SQLite backup (safe even during writes — WAL mode)
sqlite3 "$DB_PATH" ".backup '$BACKUP_FILE'"

# Compress
gzip -f "$BACKUP_FILE"

# Stats
ORIG_SIZE=$(stat -c%s "$DB_PATH" 2>/dev/null || stat -f%z "$DB_PATH")
BACKUP_SIZE=$(stat -c%s "${BACKUP_FILE}.gz" 2>/dev/null || stat -f%z "${BACKUP_FILE}.gz")
FACT_COUNT=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM facts")
SCOPE_COUNT=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM scopes")

echo "✅ Memory backed up:"
echo "   File:     memory_${TIMESTAMP}.db.gz"
echo "   Size:     $(numfmt --to=iec $ORIG_SIZE 2>/dev/null || echo "${ORIG_SIZE}B") → $(numfmt --to=iec $BACKUP_SIZE 2>/dev/null || echo "${BACKUP_SIZE}B")"
echo "   Facts:    $FACT_COUNT"
echo "   Scopes:   $SCOPE_COUNT"

# Cleanup old backups
find "$BACKUP_DIR" -name "memory_*.db.gz" -mtime +$RETENTION_DAYS -delete
echo "   🧹 Removed backups older than ${RETENTION_DAYS} days"

echo ""
echo "💾 To restore: gunzip -c ${BACKUP_FILE}.gz | sqlite3 $DB_PATH"
