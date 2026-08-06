#!/bin/bash
# On Railway, ATLAS_DB_PATH points to a persistent volume.
# On first deploy (volume empty), copy the seed DB there.
if [ -n "$ATLAS_DB_PATH" ]; then
  if [ ! -f "$ATLAS_DB_PATH" ]; then
    echo "Initialising database at $ATLAS_DB_PATH from seed..."
    mkdir -p "$(dirname "$ATLAS_DB_PATH")"
    cp "$(dirname "$0")/../db/atlas.db" "$ATLAS_DB_PATH"
    echo "Done."
  else
    echo "Database already exists at $ATLAS_DB_PATH — keeping existing data."
  fi
fi

exec gunicorn --chdir scripts api:app --bind "0.0.0.0:${PORT:-8080}" --workers 1 --timeout 120
