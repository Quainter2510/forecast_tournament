#!/bin/bash
# Run this script on the server after first git clone / git pull
set -e

echo "=== Building and starting services ==="
docker compose -f docker-compose.prod.yml build --no-cache
docker compose -f docker-compose.prod.yml up -d

echo "=== Waiting for DB to be ready ==="
sleep 5

echo "=== Running migrations ==="
docker compose -f docker-compose.prod.yml exec api alembic upgrade head

echo "=== Done! ==="
echo "Site: http://$(hostname -I | awk '{print $1}')"
