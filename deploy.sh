#!/bin/sh
set -eu
cd "$(dirname "$0")"

docker compose version
if [ -e .git ]; then
    git pull --ff-only
fi
docker compose up -d --build --wait
docker compose port web 32220
