#!/usr/bin/env zsh
set -euo pipefail

MACROS_DIR="${SAYALL_MACROS_DIR:-$HOME/Library/Application Support/Remote Mic/Macros}"
DOMAIN="com.hd838a.RemoteMic"

if [[ $# -lt 1 ]]; then
  echo "Usage: zsh scripts/rollback-preset.sh <backup-dir>"
  echo ""
  echo "Available backups under: $MACROS_DIR"
  ls -1d "$MACROS_DIR"/backup-* 2>/dev/null || echo "  (none found)"
  exit 1
fi

BACKUP_DIR="$1"
if [[ ! -d "$BACKUP_DIR" ]]; then
  echo "Error: backup directory not found: $BACKUP_DIR" >&2
  exit 1
fi

echo "==> Quitting SayAll..."
osascript -e 'tell application "SayAll" to quit' >/dev/null 2>&1 || true
sleep 1

if [[ -f "$BACKUP_DIR/button-profiles.json" ]]; then
  cp "$BACKUP_DIR/button-profiles.json" "$MACROS_DIR/button-profiles.json"
  echo "==> Restored button-profiles.json"
fi

if [[ -f "$BACKUP_DIR/com.hd838a.RemoteMic.plist" ]]; then
  defaults import "$DOMAIN" "$BACKUP_DIR/com.hd838a.RemoteMic.plist"
  echo "==> Restored defaults domain $DOMAIN"
fi

echo "==> Relaunching SayAll..."
open -a SayAll >/dev/null 2>&1 || true
echo "==> Rollback completed."
