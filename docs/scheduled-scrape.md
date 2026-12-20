# Scheduled scrape

A scheduled task on PythonAnywhere runs `django_weather_tracker/scripts/scrape.sh` every 30 minutes. The script calls `POST /weather/`, then pings a check on [Healthchecks.io](https://healthchecks.io) if the scrape succeeded.

When the pings stop, Healthchecks.io sends an email. This covers failed scrapes, the site being down, and the task not running at all.

The task runs the copy of the script in the deployed repo, so a deploy updates it. Edit it here, not on the server.

## Settings

Both are secrets and live in `.env` at the root of the deployed repo, `/var/www/sites/mysite/.env`, without quotes:

- `SCRAPE_TOKEN`: the token `POST /weather/` requires.
- `HEALTHCHECK_URL`: the check's ping URL.

The Healthchecks.io check has a period of 30 minutes and a grace time of 1 hour. One or two failures in a row stay quiet, and the email arrives about 90 minutes after the last successful scrape, before the site calls its conditions Stale.

## Setup

1. On Healthchecks.io, create a check with the period and grace time above, and copy its ping URL.
2. On PythonAnywhere, add `HEALTHCHECK_URL=<ping URL>` to `.env`.
3. Run the script by hand. It should print `"success":true`, and the check should turn green:

   ```bash
   bash /var/www/sites/mysite/django_weather_tracker/scripts/scrape.sh
   ```

4. Set the scheduled task's command. Until #102, it runs the script from whichever backend folder is checked out:

   ```bash
   bash /var/www/sites/mysite/$(test -d /var/www/sites/mysite/backend && echo backend || echo django_weather_tracker)/scripts/scrape.sh
   ```

## When an alert arrives

Run the script by hand to see the error:

- **403:** the token in `.env` is missing or wrong, or the web app needs a reload.
- **502:** the marine feed couldn't be read.
- **503:** the feed couldn't be saved to the database.
- **Success:** check that the scheduled task is still enabled.

More detail is in `django_weather_tracker/django.log`.
