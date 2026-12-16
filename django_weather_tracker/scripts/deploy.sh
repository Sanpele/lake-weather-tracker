#!/bin/bash
# Run by the post-receive hook on PythonAnywhere after it checks out the code.
# Stops at the first failure, so the web app is only reloaded after a good deploy.
# See docs/deploy.md.
set -eo pipefail

app="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
wsgi_file="${WSGI_FILE:-/var/www/hpseven_pythonanywhere_com_wsgi.py}"

step() {
    echo "==> $1"
}

step "Activating the lake virtualenv"
# Inside an if, set -e can't trip on virtualenvwrapper's own commands,
# but a failed workon still stops the deploy
if ! { source virtualenvwrapper.sh && workon lake; }; then
    echo "Could not activate the lake virtualenv" >&2
    exit 1
fi

step "Installing requirements"
pip install -r "$app/requirements.txt"

step "Backing up the database"
python -u "$app/manage.py" backup_db

step "Migrating"
python -u "$app/manage.py" migrate

step "Reloading the web app"
touch "$wsgi_file"
