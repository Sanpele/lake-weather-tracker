# Deploying

Deploy by pushing to PythonAnywhere:

```bash
git push pythonanywhere main
```

This runs the `post-receive` hook in the bare repo on the server, at `/home/Hpseven/bare-repos_2/mysite.git/hooks/post-receive`. The hook checks out the pushed code into `/var/www/sites/mysite`, then runs `django_weather_tracker/scripts/deploy.sh` from that checkout. The script:

1. Activates the `lake` virtualenv.
2. Installs requirements.
3. Backs up the database. See `docs/deploy-backups.md`.
4. Migrates.
5. Reloads the web app by touching its WSGI file.

The script stops at the first failure. The web app is then not reloaded and keeps running the code it had loaded, even though the new code is already checked out. Each step prints a `==>` line, so the push output shows where it stopped. Fix the problem and push again.

`deploy.sh` is versioned, so each deploy runs the steps from the code being deployed. A broken `deploy.sh` can always be fixed by pushing, because the hook checks out the code before running it.

## The hook

The hook itself is kept in the repo as `django_weather_tracker/scripts/post-receive`, but the server runs its own copy. It only checks out the code and runs `deploy.sh`, so it should rarely change. When it does, install it again.

To install it, deploy once so the server has the new copy. Then, in a PythonAnywhere Bash console:

```bash
cp /var/www/sites/mysite/django_weather_tracker/scripts/post-receive \
  /home/Hpseven/bare-repos_2/mysite.git/hooks/post-receive
chmod +x /home/Hpseven/bare-repos_2/mysite.git/hooks/post-receive
```

Then push a trivial change and check that the output shows every `==>` step through `Reloading the web app`.
