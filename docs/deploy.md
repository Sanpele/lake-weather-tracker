# Deploying

Deploy by pushing to PythonAnywhere:

```bash
git push pythonanywhere main
```

This runs the `post-receive` hook in the bare repo on the server, at `/home/Hpseven/bare-repos_2/mysite.git/hooks/post-receive`. The hook checks out the pushed code into `/var/www/sites/mysite`, then runs `scripts/deploy.sh` from the backend folder in that checkout. Until #102, the hook accepts the backend folder as either `backend` or `django_weather_tracker`, so the rename in #97 deploys like any other push. The script:

1. Activates the `lake` virtualenv.
2. Installs requirements.
3. Backs up the database. See `docs/deploy-backups.md`.
4. Migrates.
5. Reloads the web app by touching its WSGI file.

The script stops at the first failure. The web app is then not reloaded and keeps running the code it had loaded, even though the new code is already checked out. Each step prints a `==>` line, so the push output shows where it stopped. Fix the problem and push again.

`deploy.sh` is versioned, so each deploy runs the steps from the code being deployed. A broken `deploy.sh` can always be fixed by pushing, because the hook checks out the code before running it.

## The hook

The hook itself is kept in the repo as `scripts/post-receive` in the backend folder, but the server runs its own copy. It only checks out the code and runs `deploy.sh`, so it should rarely change. When it does, install it again.

To install it, deploy once so the server has the new copy. Then, in a PythonAnywhere Bash console:

```bash
cp /var/www/sites/mysite/django_weather_tracker/scripts/post-receive \
  /home/Hpseven/bare-repos_2/mysite.git/hooks/post-receive
chmod +x /home/Hpseven/bare-repos_2/mysite.git/hooks/post-receive
```

Then push a trivial change and check that the output shows every `==>` step through `Reloading the web app`.

## The WSGI file

The web app loads the backend through `/var/www/hpseven_pythonanywhere_com_wsgi.py`, which only exists on the server. Saving it reloads the site. Until #102, its Django section loads whichever backend folder is checked out:

```python
# +++++++++++ DJANGO +++++++++++
import os
import sys

from environs import env

env.read_env("/var/www/sites/mysite/django_weather_tracker.env", recurse=False)

# The backend folder is renamed in #97. Load whichever is checked out, until #102.
site = "/var/www/sites/mysite"
if os.path.isdir(f"{site}/backend/config"):
    path, settings_module = f"{site}/backend", "config.settings"
else:
    path, settings_module = f"{site}/django_weather_tracker", "mysite.settings"
if path not in sys.path:
    sys.path.append(path)
os.environ["DJANGO_SETTINGS_MODULE"] = settings_module

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
```

## The .env file

The server's `.env` lives at the repo root, `/var/www/sites/mysite/.env`. It is git-ignored, so the checkout leaves it alone, and renaming the backend folder doesn't strand it. Django finds it by searching up from its settings, and `scripts/scrape.sh` reads it from there too. Until #102, both also accept a `.env` inside the backend folder.
