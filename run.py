#!/usr/bin/env python3
"""
AI Daily Briefing — Minisforum cron script
Pulls YouTube videos from last 7 days, scores relevance to Kyle's stack,
posts top 5 to Slack.
"""

import os
import sys
import json
from dotenv import load_dotenv
load_dotenv()
import logging
import re
import requests
from datetime import datetime, timedelta, timezone
from typing import Optional
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi

# ─────────────────────────────────────────────
# CONFIG — edit these
# ─────────────────────────────────────────────

YOUTUBE_API_KEY   = os.getenv("YOUTUBE_API_KEY", "YOUR_YT_API_KEY")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "YOUR_SLACK_WEBHOOK")
OLLAMA_URL        = "http://localhost:11434/api/generate"
OLLAMA_MODEL      = "mistral"

# Kyle's stack context — used to personalize relevance scoring
USER_CONTEXT = """
The user runs a Minisforum mini PC with Ollama and Mistral for local LLM inference.
They build MCP (Model Context Protocol) servers on Supabase Edge Functions with Deno/Hono.
They use Claude API for orchestration and have Open Brain (knowledge capture), Code Forge
(autonomous coding agent), and Open Wellness (wellness tracking) — all custom-built.
They want to improve local agent architecture, tool use, multi-agent coordination,
and are interested in running capable models within modest hardware constraints (~16GB RAM).
Score relevance based on practical applicability to this specific stack.
"""

# Search queries — add/remove as you tune signal
SEARCH_QUERIES = [
    "AI agent architecture 2025",
    "MCP model context protocol agents",
    "local LLM agent Ollama",
    "agentic AI workflow tools",
    "multi-agent systems LLM",
    "LLM tool use function calling",
    "Claude agent MCP",
    "AI inference local hardware",
]

# Optional channel allowlist — set to [] to disable
# Format: YouTube channel IDs (UC...)
CHANNEL_ALLOWLIST = [
    # "UCbmNph6atAoGfqLoCL_duAg",  # Andrej Karpathy
    # Add channel IDs here to bias toward trusted sources
]

MAX_VIDEOS        = 5
MIN_RELEVANCE     = 7   # 1–10, videos below this are dropped
MIN_SUBSCRIBERS   = 1000  # Skip channels with fewer subscribers than this
DAYS_LOOKBACK     = 7
MAX_RESULTS_PER_Q = 8   # YouTube API results per query
TRANSCRIPT_CHARS  = 6000  # Trim transcript to keep prompt cost reasonable

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.expanduser("~/ai-briefing/briefing.log")),
    ]
)
log = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# YOUTUBE HELPERS
# ─────────────────────────────────────────────

def search_videos(youtube, query: str, published_after: str) -> list[dict]:
    """Search YouTube for videos matching query published after date."""
    try:
        params = dict(
            part="snippet",
            q=query,
            type="video",
            publishedAfter=published_after,
            maxResults=MAX_RESULTS_PER_Q,
            order="relevance",
            relevanceLanguage="en",
        )
        if CHANNEL_ALLOWLIST:
            # YouTube API doesn't support multi-channel search directly,
            # so we run per-channel searches separately (handled in main)
            pass

        res = youtube.search().list(**params).execute()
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


def get_transcript(video_id: str) -> Optional[str]:
    """Fetch and trim transcript for a video. Returns None if unavailable."""
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id, languages=["en"])
        full_text = " ".join(snippet.text for snippet in transcript)
        return full_text[:TRANSCRIPT_CHARS]
    except Exception as e:
        msg = str(e)
        if any(x in msg.lower() for x in ["disabled", "no transcript", "not available"]):
            return None
        log.warning(f"Transcript error for {video_id}: {e}")
        return None


# ─────────────────────────────────────────────
# OLLAMA SCORING
# ─────────────────────────────────────────────

def score_video(video: dict, max_retries: int = 3) -> Optional[dict]:
    """
    Ask Ollama/Mistral to score and summarize a video.
    Returns dict with score, key_points, why_it_matters — or None if below threshold.
    Retries up to max_retries times on JSON parse failure.
    """
    title       = video["title"]
    channel     = video["channel"]
    description = video.get("description", "")[:500]
    transcript  = video.get("transcript")

    content_block = f"TRANSCRIPT (trimmed):\n{transcript}" if transcript else \
                    f"DESCRIPTION:\n{description}\n\n(No transcript available — score based on title/description/channel.)"

    prompt = f"""You are scoring YouTube videos for relevance to a specific user's AI/agent work.

USER CONTEXT:
{USER_CONTEXT}

VIDEO:
Title: {title}
Channel: {channel}
{content_block}

Respond ONLY with a JSON object, no markdown, no extra text:
{{
  "score": <integer 1-10>,
  "key_points": ["point 1", "point 2", "point 3"],
  "why_it_matters": "<one sentence tied to the user's specific stack>",
  "has_transcript": <true|false>
}}

Score rubric:
9-10 = Directly actionable for their local agent stack
7-8  = Relevant concepts, worth reading
5-6  = Tangentially related
1-4  = Generic AI content, not useful
"""

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.post(
                OLLAMA_URL,
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
                timeout=120,
            )
            response.raise_for_status()
            raw = response.json().get("response", "").strip()

            # Strip markdown code fences if Mistral wraps output in them
            if raw.startswith("```"):
                raw = re.sub(r"^```[a-z]*\n?", "", raw)
                raw = re.sub(r"\n?```$", "", raw)

            result = json.loads(raw)
            result["has_transcript"] = transcript is not None
            return result
        except json.JSONDecodeError as e:
            log.warning(f"JSON parse failed for '{title}' (attempt {attempt}/{max_retries}): {e}")
            if attempt == max_retries:
                log.warning(f"Giving up on '{title}' after {max_retries} attempts")
                return None
        except Exception as e:
            log.warning(f"Scoring failed for '{title}': {e}")
            return None


# ─────────────────────────────────────────────
# SLACK FORMATTING
# ─────────────────────────────────────────────

def format_slack_message(scored_videos: list[dict]) -> dict:
    """Build Slack Block Kit message from scored videos."""
    today = datetime.now().strftime("%A, %B %d")

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f"🤖 AI Briefing — {today}"}
        },
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"Top {len(scored_videos)} videos from the last 7 days · Scored for your local agent stack"}]
        },
        {"type": "divider"}
    ]

    for i, v in enumerate(scored_videos, 1):
        score       = v["score"]
        title       = v["title"]
        channel     = v["channel"]
        url         = f"https://www.youtube.com/watch?v={v['video_id']}"
        key_points  = v.get("key_points", [])
        why         = v.get("why_it_matters", "")
        has_tx      = v.get("has_transcript", False)
        duration    = v.get("duration_str", "")
        tx_tag      = "" if has_tx else " · _(no transcript — scored on title/description)_"

        points_text = "\n".join(f"  • {p}" for p in key_points)

        blocks.append({
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": (
                    f"*{i}. <{url}|{title}>*\n"
                    f"📺 {channel}  ·  ⭐ Relevance: *{score}/10*  ·  {duration}{tx_tag}\n\n"
                    f"*Key points:*\n{points_text}\n\n"
                    f"💡 *Why it matters:* {why}"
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
    seen_ids = set()
    raw_videos = []

    for query in SEARCH_QUERIES:
        log.info(f"Searching: {query}")
        items = search_videos(youtube, query, published_after)
        for item in items:
            vid_id = item["id"]["videoId"]
            if vid_id not in seen_ids:
                seen_ids.add(vid_id)
                raw_videos.append({
                    "video_id": vid_id,
                    "title": item["snippet"]["title"],
                    "channel": item["snippet"]["channelTitle"],
                    "channel_id": item["snippet"]["channelId"],
                    "description": item["snippet"].get("description", ""),
                    "published_at": item["snippet"]["publishedAt"],
                })

    log.info(f"Found {len(raw_videos)} unique videos")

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
        v["view_count"] = int(d.get("statistics", {}).get("viewCount", 0))

    # 3. Subscriber filter — skip channels below MIN_SUBSCRIBERS
    channel_ids = list({v["channel_id"] for v in raw_videos if v.get("channel_id")})
    sub_counts = get_channel_subscribers(youtube, channel_ids)
    before = len(raw_videos)
    raw_videos = [
        v for v in raw_videos
        if sub_counts.get(v.get("channel_id"), 0) >= MIN_SUBSCRIBERS
        or sub_counts.get(v.get("channel_id")) == -1  # hidden count — let through
    ]
    removed = before - len(raw_videos)
    log.info(f"Subscriber filter (<{MIN_SUBSCRIBERS}): {before} → {len(raw_videos)} videos ({removed} removed)")

    # 4. Channel allowlist filter (if configured)
    if CHANNEL_ALLOWLIST:
        allowed_ids = set(CHANNEL_ALLOWLIST)
        filtered = [v for v in raw_videos if v.get("channel_id") in allowed_ids]
        raw_videos = filtered or raw_videos  # Falls back to all if allowlist produces 0 results

    # 5. Fetch transcripts
    for v in raw_videos:
        log.info(f"Fetching transcript: {v['title'][:60]}")
        v["transcript"] = get_transcript(v["video_id"])

    # 6. Score with Ollama
    scored = []
    for v in raw_videos:
        log.info(f"Scoring: {v['title'][:60]}")
        result = score_video(v)
        if result and result.get("score", 0) >= MIN_RELEVANCE:
            v.update(result)
            scored.append(v)

    # 7. Sort by score desc, cap at MAX_VIDEOS
    scored.sort(key=lambda x: x.get("score", 0), reverse=True)
    top = scored[:MAX_VIDEOS]

    log.info(f"{len(scored)} videos scored ≥{MIN_RELEVANCE}, posting top {len(top)}")

    if not top:
        log.info("No relevant videos found today — skipping Slack post")
        return

    # 8. Format and post (or print for dry run)
    payload = format_slack_message(top)

    if dry_run:
        log.info("=== DRY RUN OUTPUT ===")
        for i, v in enumerate(top, 1):
            subs = sub_counts.get(v.get("channel_id"), "?")
            subs_str = "hidden" if subs == -1 else f"{subs:,}"
            print(f"\n{'='*60}")
            print(f"#{i} [{v.get('score')}/10] {v['title']}")
            print(f"    Channel : {v['channel']} ({subs_str} subs)")
            print(f"    Duration: {v.get('duration_str', '?')}  |  Views: {v.get('view_count', 0):,}")
            print(f"    URL     : https://www.youtube.com/watch?v={v['video_id']}")
            print(f"    Transcript: {'yes' if v.get('transcript') else 'no'}")
            print(f"    Key points:")
            for p in v.get("key_points", []):
                print(f"      • {p}")
            print(f"    Why it matters: {v.get('why_it_matters', '')}")
        print(f"\n{'='*60}")
        log.info("=== DRY Run complete — Slack NOT posted ===")
    else:
        success = post_to_slack(payload)
        log.info("Posted to Slack ✓" if success else "Slack post failed ✗")
        log.info("=== Done ===")


if __name__ == "__main__":
    main()
