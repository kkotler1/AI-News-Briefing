#!/usr/bin/env python3
"""
AI Daily Briefing — Minisforum cron script
Pulls YouTube videos from last 7 days, scores relevance to Kyle's stack,
posts top 5 to Slack.
"""

import os
import sys
import json
import pathlib
from dotenv import load_dotenv
load_dotenv()
import logging
import re
import requests
from datetime import datetime, timedelta, timezone
from googleapiclient.discovery import build

# ─────────────────────────────────────────────
# CONFIG — edit these
# ─────────────────────────────────────────────

YOUTUBE_API_KEY   = os.getenv("YOUTUBE_API_KEY", "YOUR_YT_API_KEY")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "YOUR_SLACK_WEBHOOK")

# Channels to always skip (YouTube channel IDs, UC...)
BLOCKED_CHANNELS: list[str] = []

# Optional channel allowlist — set to [] to disable
# Format: YouTube channel IDs (UC...)
CHANNEL_ALLOWLIST = [
    # "UCbmNph6atAoGfqLoCL_duAg",  # Andrej Karpathy
]

KEYWORDS = [
    "ollama", "local ai", "anthropic", "openai", "claude", "claude code",
    "cursor", "windsurf", "agentic coding", "aider", "codex", "codex cli",
    "copilot", "local llm", "self-hosted ai", "on-device ai",
    "mistral", "qwen", "qwen 3", "llama", "rag", "ai agents", "agentic systems",
    "hermes agent", "tool use", "function calling",
    "automation", "workflow automation", "homelab", "vending machine",
    "self-hosted", "docker", "gemma 4", "grok", "deepseek",
    "vibe coding", "agents.md", "opencode", "verdent",
    "multi-agent", "open webui", "lm studio", "nvidia nim",
    "google gemini", "unsloth", "computer use", "reasoning model",
    "o3", "open weights", "local inference",
]

CLICKBAIT_PHRASES = [
    "you won't believe",
    "insane results",
    "mind blowing",
    "game changer",
    "i made $",
]

MAX_VIDEOS        = 5
MIN_SUBSCRIBERS   = 1000
MIN_LIKE_VIEW_PCT = 1.0   # like/view ratio minimum (%)
MIN_DURATION_SECS = 300   # 5 minutes — excludes Shorts
DAYS_LOOKBACK     = 7
MAX_RESULTS_PER_Q = 8   # YouTube API results per query

# Search queries — add/remove as you tune signal
SEARCH_QUERIES = [
    "Claude Code vs Codex 2026",
    "vibe coding AI agents",
    "local LLM Ollama 2026",
    "Gemma 4 open source AI",
    "multi-agent orchestration LLM",
    "DeepSeek Qwen open weights",
    "AI coding agent Cursor Codex",
    "self-hosted AI local inference 2026",
    "Google Gemini AI tools 2026",
    "open source reasoning model",
]

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────

logging.root.handlers.clear()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.expanduser("~/ai-briefing/briefing.log")),
    ]
)
log = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# HEURISTIC FILTERS
# ─────────────────────────────────────────────

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001F9FF"
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251]",
    re.UNICODE,
)


_NON_LATIN_SCRIPT_RE = re.compile(
    "["
    "Ѐ-ԯ"   # Cyrillic
    "֐-׿"   # Hebrew
    "؀-ۿ"   # Arabic
    "ݐ-ݿ"   # Arabic Supplement
    "ऀ-ॿ"   # Devanagari
    "฀-๿"   # Thai
    "぀-ヿ"   # Hiragana / Katakana
    "一-鿿"   # CJK Unified Ideographs
    "가-힯"   # Hangul
    "]"
)


def is_english(video: dict) -> bool:
    """Return True if the video looks English. Uses YT language metadata when set,
    falls back to a non-Latin-script check on the title (catches Russian, CJK, etc.
    when the creator left the language fields blank)."""
    lang = (video.get("default_audio_language") or video.get("default_language") or "").lower()
    if lang and not lang.startswith("en"):
        return False
    if _NON_LATIN_SCRIPT_RE.search(video.get("title", "")):
        return False
    return True


def is_clickbait(title: str) -> bool:
    """Return True if the title should be skipped."""
    lower = title.lower()
    # More than 60% of letters are uppercase
    letters = [c for c in title if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.60:
        return True
    # 3 or more emoji
    if len(_EMOJI_RE.findall(title)) >= 3:
        return True
    # Clickbait phrases
    if any(phrase in lower for phrase in CLICKBAIT_PHRASES):
        return True
    return False


def like_view_ok(view_count: int, like_count: int) -> bool:
    """Return True if like/view ratio is acceptable (or data is unavailable)."""
    if view_count <= 0:
        return True   # no views yet — let through
    if like_count < 0:
        return True   # hidden — let through
    return (like_count / view_count * 100) >= MIN_LIKE_VIEW_PCT


def load_seen_video_ids() -> set[str]:
    """
    Load all video_ids from previous runs with status 'posted' or 'dry_run'.
    Returns a set of video_id strings to skip.
    """
    seen: set[str] = set()
    runs_dir = pathlib.Path.home() / "ai-briefing" / "runs"
    if not runs_dir.exists():
        return seen
    for path in runs_dir.glob("*.json"):
        try:
            data = json.loads(path.read_text())
            if data.get("status") in ("posted", "dry_run"):
                for v in data.get("videos", []):
                    vid = v.get("video_id")
                    if vid:
                        seen.add(vid)
        except Exception as e:
            log.warning(f"Could not read run file {path.name}: {e}")
    return seen


def count_keywords(video: dict) -> tuple[int, list[str]]:
    """Count how many keywords appear in title + description. Returns (count, matched)."""
    haystack = " ".join([
        video.get("title", ""),
        video.get("description", ""),
    ]).lower()
    matched = [kw for kw in KEYWORDS if kw in haystack]
    return len(matched), matched


# ─────────────────────────────────────────────
# YOUTUBE HELPERS
# ─────────────────────────────────────────────

def search_videos(youtube, query: str, published_after: str) -> list[dict]:
    """Search YouTube for videos matching query published after date."""
    try:
        res = youtube.search().list(
            part="snippet",
            q=query,
            type="video",
            publishedAfter=published_after,
            maxResults=MAX_RESULTS_PER_Q,
            order="relevance",
            relevanceLanguage="en",
        ).execute()
        return res.get("items", [])
    except Exception as e:
        log.warning(f"Search failed for '{query}': {e}")
        return []


def get_video_details(youtube, video_ids: list[str]) -> dict[str, dict]:
    """Fetch duration and stats for a list of video IDs. Batches in groups of 50."""
    results = {}
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        try:
            res = youtube.videos().list(
                part="contentDetails,snippet,statistics",
                id=",".join(batch)
            ).execute()
            for item in res.get("items", []):
                results[item["id"]] = item
        except Exception as e:
            log.warning(f"Video details fetch failed for batch {i//50 + 1}: {e}")
    return results


def get_channel_subscribers(youtube, channel_ids: list[str]) -> dict[str, int]:
    """
    Fetch subscriber counts for channel IDs. Batches in groups of 50.
    Returns {channel_id: subscriber_count}.
    Channels with hidden subscriber counts return -1 (treated as passing the filter).
    """
    counts = {}
    for i in range(0, len(channel_ids), 50):
        batch = channel_ids[i:i + 50]
        try:
            res = youtube.channels().list(
                part="statistics",
                id=",".join(batch)
            ).execute()
            for item in res.get("items", []):
                cid = item["id"]
                stats = item.get("statistics", {})
                if stats.get("hiddenSubscriberCount"):
                    counts[cid] = -1  # hidden — let through
                else:
                    counts[cid] = int(stats.get("subscriberCount", 0))
        except Exception as e:
            log.warning(f"Channel stats fetch failed for batch {i//50 + 1}: {e}")
    return counts


def iso_duration_to_seconds(duration: str) -> int:
    """Convert ISO 8601 duration (PT4M13S) to seconds."""
    match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duration)
    if not match:
        return 0
    h, m, s = (int(x or 0) for x in match.groups())
    return h * 3600 + m * 60 + s


# ─────────────────────────────────────────────
# SLACK FORMATTING
# ─────────────────────────────────────────────

def format_slack_message(scored_videos: list[dict]) -> dict:
    """Build Slack Block Kit message from scored videos."""
    today = datetime.now().strftime("%A, %B %d")

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f"AI Briefing — {today}"}
        },
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"Top {len(scored_videos)} videos from the last 7 days · Scored by keyword relevance"}]
        },
        {"type": "divider"}
    ]

    for i, v in enumerate(scored_videos, 1):
        kw_count    = v.get("keyword_count", 0)
        title       = v["title"]
        channel     = v["channel"]
        url         = f"https://www.youtube.com/watch?v={v['video_id']}"
        matched_kws = v.get("matched_keywords", [])
        duration    = v.get("duration_str", "")
        views       = v.get("view_count", 0)

        kw_text = ", ".join(f"`{k}`" for k in matched_kws[:8])
        if len(matched_kws) > 8:
            kw_text += f" +{len(matched_kws) - 8} more"

        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    f"*{i}. <{url}|{title}>*\n"
                    f"📺 {channel}  ·  🔑 {kw_count} keyword{'s' if kw_count != 1 else ''}  ·  {duration}  ·  {views:,} views\n\n"
                    f"*Matched:* {kw_text or '_(none)_'}"
                )
            }
        })
        blocks.append({"type": "divider"})

    # Footer
    blocks.append({
        "type": "context",
        "elements": [{"type": "mrkdwn", "text": "Blaze AI Briefing · Minisforum cron · `~/ai-briefing/run.py`"}]
    })

    return {"blocks": blocks}


def post_to_slack(payload: dict) -> bool:
    """POST payload to Slack webhook."""
    try:
        r = requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=10)
        r.raise_for_status()
        return True
    except Exception as e:
        log.error(f"Slack post failed: {e}")
        return False


# ─────────────────────────────────────────────
# RUN PERSISTENCE
# ─────────────────────────────────────────────

def save_run_json(top: list[dict], sub_counts: dict, stats: dict, status: str) -> str:
    """Save structured run output to ~/ai-briefing/runs/YYYY-MM-DD.json."""
    runs_dir = pathlib.Path.home() / "ai-briefing" / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d")
    out_path = runs_dir / f"{date_str}.json"

    videos = []
    for i, v in enumerate(top, 1):
        subs = sub_counts.get(v.get("channel_id"), -1)
        videos.append({
            "rank":             i,
            "video_id":         v["video_id"],
            "url":              f"https://www.youtube.com/watch?v={v['video_id']}",
            "title":            v["title"],
            "channel":          v["channel"],
            "channel_id":       v.get("channel_id", ""),
            "subscriber_count": subs,
            "published_at":     v.get("published_at", ""),
            "duration_seconds": v.get("duration_seconds", 0),
            "duration_str":     v.get("duration_str", ""),
            "view_count":       v.get("view_count", 0),
            "like_count":       v.get("like_count", -1),
            "keyword_count":    v.get("keyword_count", 0),
            "matched_keywords": v.get("matched_keywords", []),
        })

    payload = {
        "date":         date_str,
        "run_at":       datetime.now(timezone.utc).isoformat(),
        "status":       status,
        "slack_posted": status == "posted",
        "config": {
            "queries":           SEARCH_QUERIES,
            "days_lookback":     DAYS_LOOKBACK,
            "min_subscribers":   MIN_SUBSCRIBERS,
            "min_like_view_pct": MIN_LIKE_VIEW_PCT,
            "max_videos":        MAX_VIDEOS,
        },
        "stats":  stats,
        "videos": videos,
    }

    out_path.write_text(json.dumps(payload, indent=2))
    log.info(f"Run saved → {out_path}")
    return str(out_path)


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    dry_run = "--dry-run" in sys.argv
    if dry_run:
        log.info("=== AI Briefing starting (DRY RUN — Slack post skipped) ===")
    else:
        log.info("=== AI Briefing starting ===")

    youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

    published_after = (datetime.now(timezone.utc) - timedelta(days=DAYS_LOOKBACK)).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Search all queries, collect unique video IDs
    this_run_ids = set()
    raw_videos = []

    for query in SEARCH_QUERIES:
        log.info(f"Searching: {query}")
        items = search_videos(youtube, query, published_after)
        for item in items:
            vid_id = item["id"]["videoId"]
            if vid_id not in this_run_ids:
                this_run_ids.add(vid_id)
                raw_videos.append({
                    "video_id": vid_id,
                    "title": item["snippet"]["title"],
                    "channel": item["snippet"]["channelTitle"],
                    "channel_id": item["snippet"]["channelId"],
                    "description": item["snippet"].get("description", ""),
                    "published_at": item["snippet"]["publishedAt"],
                })

    videos_found = len(raw_videos)
    log.info(f"Found {videos_found} unique videos")

    # 2. Fetch video details (duration, stats) — batched in groups of 50
    all_ids = [v["video_id"] for v in raw_videos]
    details = get_video_details(youtube, all_ids)

    for v in raw_videos:
        d = details.get(v["video_id"], {})
        duration_iso = d.get("contentDetails", {}).get("duration", "PT0S")
        secs = iso_duration_to_seconds(duration_iso)
        mins = secs // 60
        v["duration_seconds"] = secs
        v["duration_str"] = f"{mins}m" if mins < 60 else f"{mins // 60}h {mins % 60}m"
        vstats = d.get("statistics", {})
        v["view_count"] = int(vstats.get("viewCount", 0))
        v["like_count"] = int(vstats["likeCount"]) if "likeCount" in vstats else -1
        snip = d.get("snippet", {})
        v["default_audio_language"] = snip.get("defaultAudioLanguage", "")
        v["default_language"] = snip.get("defaultLanguage", "")

    # Language filter — English only (drops e.g. Russian, CJK, Arabic titles)
    before = len(raw_videos)
    raw_videos = [v for v in raw_videos if is_english(v)]
    log.info(f"Language filter (English only): {before} → {len(raw_videos)} videos ({before - len(raw_videos)} removed)")

    # Duration filter — exclude Shorts (< 5 minutes)
    before = len(raw_videos)
    raw_videos = [v for v in raw_videos if v.get("duration_seconds", 0) >= MIN_DURATION_SECS]
    log.info(f"Duration filter (<{MIN_DURATION_SECS}s): {before} → {len(raw_videos)} videos ({before - len(raw_videos)} removed)")

    # 3. Blocked channels filter
    if BLOCKED_CHANNELS:
        blocked_set = set(BLOCKED_CHANNELS)
        raw_videos = [v for v in raw_videos if v.get("channel_id") not in blocked_set]

    # 4. Deduplication — skip videos already posted in previous runs
    seen_ids = load_seen_video_ids()
    before = len(raw_videos)
    raw_videos = [v for v in raw_videos if v["video_id"] not in seen_ids]
    log.info(f"Dedup filter: {before} → {len(raw_videos)} videos ({before - len(raw_videos)} duplicates removed)")

    # 5. Clickbait title filter
    before = len(raw_videos)
    raw_videos = [v for v in raw_videos if not is_clickbait(v["title"])]
    log.info(f"Clickbait filter: {before} → {len(raw_videos)} videos ({before - len(raw_videos)} removed)")

    # 6. Subscriber filter — skip channels below MIN_SUBSCRIBERS
    channel_ids = list({v["channel_id"] for v in raw_videos if v.get("channel_id")})
    sub_counts = get_channel_subscribers(youtube, channel_ids)
    before = len(raw_videos)
    raw_videos = [
        v for v in raw_videos
        if sub_counts.get(v.get("channel_id"), 0) >= MIN_SUBSCRIBERS
        or sub_counts.get(v.get("channel_id")) == -1  # hidden count — let through
    ]
    after_sub_filter = len(raw_videos)
    log.info(f"Subscriber filter (<{MIN_SUBSCRIBERS}): {before} → {after_sub_filter} videos ({before - after_sub_filter} removed)")

    # 7. Like/view ratio filter
    before = len(raw_videos)
    raw_videos = [v for v in raw_videos if like_view_ok(v["view_count"], v["like_count"])]
    log.info(f"Like/view filter (<{MIN_LIKE_VIEW_PCT}%): {before} → {len(raw_videos)} videos ({before - len(raw_videos)} removed)")

    # 8. Channel allowlist filter (if configured)
    if CHANNEL_ALLOWLIST:
        allowed_ids = set(CHANNEL_ALLOWLIST)
        filtered = [v for v in raw_videos if v.get("channel_id") in allowed_ids]
        raw_videos = filtered or raw_videos  # Falls back to all if allowlist produces 0 results

    # 9. Score by keyword matching
    for v in raw_videos:
        count, matched = count_keywords(v)
        v["keyword_count"] = count
        v["matched_keywords"] = matched

    # 10. Sort by keyword count desc, then view count desc; cap at MAX_VIDEOS
    raw_videos.sort(key=lambda x: (x["keyword_count"], x["view_count"]), reverse=True)
    top = raw_videos[:MAX_VIDEOS]

    log.info(f"Top {len(top)} videos selected after heuristic scoring")

    stats = {
        "videos_found":            videos_found,
        "after_subscriber_filter": after_sub_filter,
        "posted":                  len(top),
    }

    if not top:
        log.info("No relevant videos found today — skipping Slack post")
        save_run_json([], sub_counts, stats, "no_results")
        return

    # 11. Format and post (or print for dry run)
    payload = format_slack_message(top)

    if dry_run:
        log.info("=== DRY RUN OUTPUT ===")
        for i, v in enumerate(top, 1):
            subs = sub_counts.get(v.get("channel_id"), "?")
            subs_str = "hidden" if subs == -1 else f"{subs:,}"
            print(f"\n{'='*60}")
            print(f"#{i} [{v.get('keyword_count')} keywords] {v['title']}")
            print(f"    Channel : {v['channel']} ({subs_str} subs)")
            print(f"    Duration: {v.get('duration_str', '?')}  |  Views: {v.get('view_count', 0):,}")
            print(f"    URL     : https://www.youtube.com/watch?v={v['video_id']}")
            print(f"    Keywords: {', '.join(v.get('matched_keywords', []))}")
        print(f"\n{'='*60}")
        save_run_json(top, sub_counts, stats, "dry_run")
        log.info("=== Dry run complete — Slack NOT posted ===")
    else:
        success = post_to_slack(payload)
        log.info("Posted to Slack ✓" if success else "Slack post failed ✗")
        save_run_json(top, sub_counts, stats, "posted" if success else "slack_failed")
        log.info("=== Done ===")


if __name__ == "__main__":
    main()
