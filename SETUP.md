# AI Daily Briefing — Setup

Searches YouTube for AI/agent content from the last 7 days, scores each video against your stack using Claude, and posts the top 5 to Slack.

## Prerequisites

- Python 3.10+
- A YouTube Data API v3 key
- An Anthropic API key
- A Slack incoming webhook URL

## Install

```bash
cd ~/ai-briefing
pip install -r requirements.txt
```

## Configure

```bash
cp .env.template .env
# Edit .env with your actual keys
```

Keys needed:

| Variable | Where to get it |
|---|---|
| `YOUTUBE_API_KEY` | [Google Cloud Console](https://console.cloud.google.com/) → APIs & Services → YouTube Data API v3 |
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com/) |
| `SLACK_WEBHOOK_URL` | Slack app settings → Incoming Webhooks |

## Run manually

```bash
source .env && python run.py
```

Or export keys inline:

```bash
YOUTUBE_API_KEY=... ANTHROPIC_API_KEY=... SLACK_WEBHOOK_URL=... python run.py
```

## Schedule with cron

Run every weekday morning at 7 AM:

```bash
crontab -e
```

Add:

```
0 7 * * 1-5 cd /home/kyle/ai-briefing && source .env && /usr/bin/python3 run.py >> ~/ai-briefing/briefing.log 2>&1
```

## Tuning

Edit the config block at the top of `run.py`:

- **`SEARCH_QUERIES`** — add/remove topics to adjust signal
- **`CHANNEL_ALLOWLIST`** — add YouTube channel IDs to bias toward trusted sources
- **`MIN_RELEVANCE`** — raise (stricter) or lower (more results) the scoring threshold (default: 7/10)
- **`DAYS_LOOKBACK`** — how far back to search (default: 7 days)
- **`MAX_VIDEOS`** — how many to post to Slack (default: 5)
- **`TRANSCRIPT_CHARS`** — characters of transcript sent to Claude; lower = cheaper, higher = more accurate scoring

## Cost estimate

~64 videos scored per run (8 queries × 8 results) at ~6K transcript chars each.
With claude-haiku at current pricing, a typical run costs well under $0.10.
YouTube Data API has a 10,000 unit/day free quota; this script uses ~900 units per run.
