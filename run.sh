#!/usr/bin/env bash
# Start the TaskFlow service locally.
set -euo pipefail
export PORT="${PORT:-8080}"
echo "Starting TaskFlow on http://localhost:${PORT}"
python -m app.server
