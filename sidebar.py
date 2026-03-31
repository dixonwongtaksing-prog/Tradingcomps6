#!/bin/bash
# Daily data fetch script for Services Trading Comps.
# Add to crontab for scheduled refresh.
#
# Example crontab entry (5:30 PM ET weekdays):
#   30 17 * * 1-5 /path/to/services_comps/fetch_cron.sh

cd "$(dirname "$0")"

echo "$(date '+%Y-%m-%d %H:%M:%S') Starting services comps fetch..." >> data/fetch.log

python3 -m fetcher.yf_fetcher >> data/fetch.log 2>&1

echo "$(date '+%Y-%m-%d %H:%M:%S') Fetch complete." >> data/fetch.log
