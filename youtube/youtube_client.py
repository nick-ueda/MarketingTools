"""YouTube Data API v3 + YouTube Analytics API v2 wrapper."""

import os
import sys
from datetime import datetime, timedelta

from googleapiclient.discovery import build

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.google_auth import get_credentials

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
CREDENTIALS_DIR = os.path.join(os.path.dirname(__file__), "credentials")

# Default channel ID — set to NicksDevStories. Override per-call if needed.
DEFAULT_CHANNEL_ID = "UCp1K-xHErURRVYbeYwXj81Q"


def _get_youtube_service():
    creds = get_credentials(SCOPES, CREDENTIALS_DIR)
    return build("youtube", "v3", credentials=creds)


def _get_analytics_service():
    creds = get_credentials(SCOPES, CREDENTIALS_DIR)
    return build("youtubeAnalytics", "v2", credentials=creds)


def _resolve_channel_id(channel_id: str | None = None) -> str:
    return channel_id or DEFAULT_CHANNEL_ID


def _analytics_channel_id(channel_id: str | None = None) -> str:
    """For Analytics API: use channel==MINE (works with OAuth identity)."""
    return f"channel=={channel_id}" if channel_id else "channel==MINE"


def get_channel_stats(channel_id: str | None = None) -> dict:
    """Get subscriber count, total views, and video count."""
    yt = _get_youtube_service()
    cid = _resolve_channel_id(channel_id)
    resp = (
        yt.channels()
        .list(part="statistics,snippet", id=cid)
        .execute()
    )
    if not resp.get("items"):
        return {"error": f"Channel {cid} not found"}
    item = resp["items"][0]
    stats = item["statistics"]
    return {
        "channel_id": cid,
        "title": item["snippet"]["title"],
        "subscriber_count": int(stats.get("subscriberCount", 0)),
        "total_views": int(stats.get("viewCount", 0)),
        "video_count": int(stats.get("videoCount", 0)),
    }


def get_recent_videos(max_results: int = 10, channel_id: str | None = None) -> list[dict]:
    """Get latest uploads with metadata."""
    yt = _get_youtube_service()
    cid = _resolve_channel_id(channel_id)

    # Get uploads playlist
    ch_resp = (
        yt.channels()
        .list(part="contentDetails", id=cid)
        .execute()
    )
    uploads_id = ch_resp["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

    resp = (
        yt.playlistItems()
        .list(part="snippet", playlistId=uploads_id, maxResults=max_results)
        .execute()
    )

    videos = []
    for item in resp.get("items", []):
        snippet = item["snippet"]
        videos.append({
            "video_id": snippet["resourceId"]["videoId"],
            "title": snippet["title"],
            "published_at": snippet["publishedAt"],
            "description": snippet["description"][:200],
            "thumbnail": snippet.get("thumbnails", {}).get("medium", {}).get("url", ""),
        })
    return videos


def get_video_stats(video_id: str) -> dict:
    """Get detailed stats for a single video."""
    yt = _get_youtube_service()
    resp = (
        yt.videos()
        .list(part="statistics,snippet,contentDetails", id=video_id)
        .execute()
    )
    if not resp.get("items"):
        return {"error": f"Video {video_id} not found"}

    item = resp["items"][0]
    stats = item["statistics"]
    snippet = item["snippet"]
    return {
        "video_id": video_id,
        "title": snippet["title"],
        "published_at": snippet["publishedAt"],
        "duration": item["contentDetails"]["duration"],
        "views": int(stats.get("viewCount", 0)),
        "likes": int(stats.get("likeCount", 0)),
        "comments": int(stats.get("commentCount", 0)),
        "tags": snippet.get("tags", []),
        "category_id": snippet.get("categoryId", ""),
    }


def get_video_analytics(
    video_id: str,
    start_date: str | None = None,
    end_date: str | None = None,
    channel_id: str | None = None,
) -> dict:
    """Get analytics for a video. Uses Analytics API when available,
    falls back to Data API for brand channels."""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")

    # Try Analytics API first
    try:
        yta = _get_analytics_service()
        resp = (
            yta.reports()
            .query(
                ids=_analytics_channel_id(channel_id),
                startDate=start_date,
                endDate=end_date,
                metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost",
                filters=f"video=={video_id}",
            )
            .execute()
        )
        headers = [col["name"] for col in resp.get("columnHeaders", [])]
        row = resp["rows"][0] if resp.get("rows") else [0] * len(headers)
        data = dict(zip(headers, row))
        # If Analytics API returned real data (not all zeros), use it
        if any(v != 0 for v in data.values()):
            data["video_id"] = video_id
            data["source"] = "analytics_api"
            if "subscribersGained" in data and "subscribersLost" in data:
                data["subscriber_delta"] = data["subscribersGained"] - data["subscribersLost"]
            return data
    except Exception:
        pass

    # Fall back to Data API (works for brand channels)
    return get_video_stats(video_id)


def get_top_videos(
    metric: str = "views",
    max_results: int = 10,
    start_date: str | None = None,
    end_date: str | None = None,
    channel_id: str | None = None,
) -> list[dict]:
    """Get top videos ranked by chosen metric."""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=28)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")

    metric_map = {
        "views": "views",
        "watch_time": "estimatedMinutesWatched",
        "likes": "likes",
        "comments": "comments",
    }
    api_metric = metric_map.get(metric, "views")

    yta = _get_analytics_service()
    resp = (
        yta.reports()
        .query(
            ids=_analytics_channel_id(channel_id),
            startDate=start_date,
            endDate=end_date,
            metrics="views,estimatedMinutesWatched,likes,comments",
            dimensions="video",
            sort=f"-{api_metric}",
            maxResults=max_results,
        )
        .execute()
    )

    headers = [col["name"] for col in resp.get("columnHeaders", [])]
    videos = []
    for row in resp.get("rows", []):
        videos.append(dict(zip(headers, row)))

    # Enrich with titles
    if videos:
        video_ids = [v["video"] for v in videos]
        yt = _get_youtube_service()
        vids_resp = (
            yt.videos()
            .list(part="snippet", id=",".join(video_ids))
            .execute()
        )
        title_map = {
            item["id"]: item["snippet"]["title"]
            for item in vids_resp.get("items", [])
        }
        for v in videos:
            v["title"] = title_map.get(v["video"], "Unknown")

    return videos


def get_channel_analytics(
    start_date: str | None = None,
    end_date: str | None = None,
    granularity: str = "day",
    channel_id: str | None = None,
) -> dict:
    """Get channel-level time-series (daily/monthly views, watch time, subs)."""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=28)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")

    dimension = "month" if granularity == "month" else "day"

    yta = _get_analytics_service()
    resp = (
        yta.reports()
        .query(
            ids=_analytics_channel_id(channel_id),
            startDate=start_date,
            endDate=end_date,
            metrics="views,estimatedMinutesWatched,subscribersGained,subscribersLost",
            dimensions=dimension,
            sort=dimension,
        )
        .execute()
    )

    headers = [col["name"] for col in resp.get("columnHeaders", [])]
    data = [dict(zip(headers, row)) for row in resp.get("rows", [])]

    # Summary
    if data:
        views = [int(d.get("views", 0)) for d in data]
        summary = {
            "total_views": sum(views),
            "avg_daily_views": round(sum(views) / len(views), 1),
            "min_views": min(views),
            "max_views": max(views),
            "periods": len(views),
        }
    else:
        summary = {}

    return {"data": data, "summary": summary}


def get_traffic_sources(
    start_date: str | None = None,
    end_date: str | None = None,
    channel_id: str | None = None,
) -> list[dict]:
    """Get traffic source breakdown (search, suggested, external, etc.)."""
    if not start_date:
        start_date = (datetime.now() - timedelta(days=28)).strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")

    yta = _get_analytics_service()
    resp = (
        yta.reports()
        .query(
            ids=_analytics_channel_id(channel_id),
            startDate=start_date,
            endDate=end_date,
            metrics="views,estimatedMinutesWatched",
            dimensions="insightTrafficSourceType",
            sort="-views",
        )
        .execute()
    )

    headers = [col["name"] for col in resp.get("columnHeaders", [])]
    sources = [dict(zip(headers, row)) for row in resp.get("rows", [])]

    # Calculate percentages
    total_views = sum(int(s.get("views", 0)) for s in sources)
    if total_views:
        for s in sources:
            s["percent"] = round(int(s.get("views", 0)) / total_views * 100, 1)

    return sources


def get_video_comments(
    video_id: str,
    max_results: int = 20,
) -> list[dict]:
    """Get top-level comments for a video."""
    yt = _get_youtube_service()
    resp = (
        yt.commentThreads()
        .list(
            part="snippet",
            videoId=video_id,
            maxResults=max_results,
            order="time",
        )
        .execute()
    )

    comments = []
    for item in resp.get("items", []):
        snippet = item["snippet"]["topLevelComment"]["snippet"]
        comments.append({
            "comment_id": item["id"],
            "author": snippet["authorDisplayName"],
            "text": snippet["textDisplay"],
            "likes": snippet["likeCount"],
            "published_at": snippet["publishedAt"],
            "reply_count": item["snippet"]["totalReplyCount"],
        })
    return comments


def get_comment_replies(
    comment_id: str,
    max_results: int = 20,
) -> list[dict]:
    """Get replies to a top-level comment."""
    yt = _get_youtube_service()
    resp = (
        yt.comments()
        .list(
            part="snippet",
            parentId=comment_id,
            maxResults=max_results,
        )
        .execute()
    )

    replies = []
    for item in resp.get("items", []):
        snippet = item["snippet"]
        replies.append({
            "author": snippet["authorDisplayName"],
            "text": snippet["textDisplay"],
            "likes": snippet["likeCount"],
            "published_at": snippet["publishedAt"],
        })
    return replies
