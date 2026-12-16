# Database backups on deploy

A push to PythonAnywhere runs the `post-receive` hook in the bare repo on the server. The hook checks out the code, installs requirements, migrates, and reloads the web app. Before it migrates, it runs:

```bash
python manage.py backup_db
```

This runs `pg_dump` with the app's own database settings and writes `~/db_backups/<database>-<UTC time>.dump`. The 10 newest backups are kept, and older ones are deleted. Use `--dir` and `--keep` to change these.

If the dump fails, the command exits with an error and nothing counts as a backup. Earlier backups are left alone. The hook uses `set -e`, so a failed backup stops the deploy before `migrate` runs. The new code is already checked out by then, but the web app isn't reloaded and the database is unchanged. Fix the problem and push again.

The hook lives on the server, not in this repo. The command it calls is in the repo, so a deploy updates it.

## Setup

1. In a PythonAnywhere Bash console, run the backup by hand from the deployed code. Use the same `python` the hook uses for `migrate`:

   ```bash
   cd /var/www/sites/mysite/django_weather_tracker
   python manage.py backup_db
   ```

   It should print `Backed up the database to ...`. If it reports a server version mismatch, the console's `pg_dump` is older than the database server. Check both with `pg_dump --version` and the version on the Databases tab.

2. Edit the hook (`hooks/post-receive` in the bare repo). Add the backup line just before the `migrate` line, and make sure `set -e` is near the top:

   ```bash
   set -e
   ...
   python manage.py backup_db
   python manage.py migrate
   ...
   ```

3. Push a trivial change. The push output should include `Backed up the database to ...` before the migration output.

## Restoring a backup

A bad migration can be undone by restoring the backup taken just before it, then deploying code that matches it. Anything saved after the backup, such as scrapes since the deploy, is lost.

1. Disable the scheduled scrape task so nothing writes during the restore.
2. In a Bash console, list the backups with `ls ~/db_backups`, then restore the one from before the deploy. Take the connection details from the Databases tab:

   ```bash
   pg_restore --clean --if-exists --no-owner \
     --host=<host> --port=<port> --username=<user> --dbname=<database> \
     ~/db_backups/<file>.dump
   ```

3. Deploy the code from before the migration. Revert the commit and push. The restored database already matches it, so `migrate` has nothing to do.
4. Re-enable the scheduled task.

Backups stay on the same server as the database, so they protect against bad migrations, not against losing the account. Copy one elsewhere if you need that.
