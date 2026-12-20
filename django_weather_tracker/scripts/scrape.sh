#!/bin/bash
# Run by the scheduled task on PythonAnywhere. See docs/scheduled-scrape.md.
set -euo pipefail

# The .env sits at the repo root, so it outlives renaming the backend folder (#97).
# Until #102, one in the backend folder is still read.
scripts="$(dirname "${BASH_SOURCE[0]}")"
env_file="$scripts/../../.env"
if [[ ! -f "$env_file" ]]; then
    env_file="$scripts/../.env"
fi
scrape_url="${SCRAPE_URL:-https://hpseven.pythonanywhere.com/weather/}"

env_value() {
    local value
    value=$(grep "^$1=" "$env_file" | cut -d= -f2-) || true
    if [[ -z "$value" ]]; then
        echo "$1 is not set in .env" >&2
        return 1
    fi
    echo "$value"
}

# The token goes through stdin to keep it out of the process list
token=$(env_value SCRAPE_TOKEN)
curl -sS --fail --max-time 120 -X POST -H @- "$scrape_url" <<< "Authorization: Bearer $token"
echo

# Only reached after a successful scrape. Healthchecks emails when pings stop.
ping_url=$(env_value HEALTHCHECK_URL)
curl -sS --fail --max-time 10 --retry 3 -o /dev/null "$ping_url"
