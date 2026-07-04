#!/bin/sh
set -e

if [ ! -f /app/data/tracked_ids.json ]; then
    echo "No existing state found at /app/data — seeding from image defaults."
    cp -r /app/data_seed/. /app/data/
fi

exec "$@"
