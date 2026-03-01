"""YouTube MCP Server — exposes 9 analytics tools."""

import json
from mcp.server.fastmcp import FastMCP

import youtube_client

mcp = FastMCP("youtube-analytics")


@mcp.tool()
def youtube_get_channel_stats(channel_id: str = "") -> str:
    """Get subscriber count, total views, and video count for a channel.

    Args:
        channel_id: YouTube channel ID (default: NicksDevStories).
    """
    result = youtube_client.get_channel_stats(channel_id=channel_id or None)
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_recent_videos(max_results: int = 10, channel_id: str = "") -> str:
    """Get latest uploads with metadata (title, publish date, thumbnail).

    Args:
        max_results: Maximum number of videos to return (default 10).
        channel_id: YouTube channel ID (default: NicksDevStories).
    """
    result = youtube_client.get_recent_videos(max_results, channel_id=channel_id or None)
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_video_stats(video_id: str) -> str:
    """Get detailed stats for a single video including views, likes,
    comments, duration, and tags.

    Args:
        video_id: The YouTube video ID (e.g. "dQw4w9WgXcQ").
    """
    result = youtube_client.get_video_stats(video_id)
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_video_analytics(
    video_id: str,
    start_date: str = "",
    end_date: str = "",
    channel_id: str = "",
) -> str:
    """Get watch-time analytics for a video: average view duration,
    estimated minutes watched, and subscriber delta.

    Args:
        video_id: The YouTube video ID.
        start_date: Start date YYYY-MM-DD (default: 90 days ago).
        end_date: End date YYYY-MM-DD (default: today).
        channel_id: YouTube channel ID (default: NicksDevStories).
    """
    result = youtube_client.get_video_analytics(
        video_id,
        start_date=start_date or None,
        end_date=end_date or None,
        channel_id=channel_id or None,
    )
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_top_videos(
    metric: str = "views",
    max_results: int = 10,
    start_date: str = "",
    end_date: str = "",
    channel_id: str = "",
) -> str:
    """Get top videos ranked by chosen metric.

    Args:
        metric: Ranking metric — "views", "watch_time", "likes", or "comments".
        max_results: Maximum number of videos to return.
        start_date: Start date YYYY-MM-DD (default: 28 days ago).
        end_date: End date YYYY-MM-DD (default: today).
        channel_id: YouTube channel ID (default: NicksDevStories).
    """
    result = youtube_client.get_top_videos(
        metric=metric,
        max_results=max_results,
        start_date=start_date or None,
        end_date=end_date or None,
        channel_id=channel_id or None,
    )
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_channel_analytics(
    start_date: str = "",
    end_date: str = "",
    granularity: str = "day",
    channel_id: str = "",
) -> str:
    """Get channel-level time-series data: daily or monthly views,
    watch time, subscribers gained and lost.

    Args:
        start_date: Start date YYYY-MM-DD (default: 28 days ago).
        end_date: End date YYYY-MM-DD (default: today).
        granularity: Time granularity — "day" or "month".
        channel_id: YouTube channel ID (default: NicksDevStories).
    """
    result = youtube_client.get_channel_analytics(
        start_date=start_date or None,
        end_date=end_date or None,
        granularity=granularity,
        channel_id=channel_id or None,
    )
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_traffic_sources(
    start_date: str = "",
    end_date: str = "",
    channel_id: str = "",
) -> str:
    """Get traffic source breakdown (search, suggested, external, etc.)
    with view counts and percentages.

    Args:
        start_date: Start date YYYY-MM-DD (default: 28 days ago).
        end_date: End date YYYY-MM-DD (default: today).
        channel_id: YouTube channel ID (default: NicksDevStories).
    """
    result = youtube_client.get_traffic_sources(
        start_date=start_date or None,
        end_date=end_date or None,
        channel_id=channel_id or None,
    )
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_video_comments(
    video_id: str,
    max_results: int = 20,
) -> str:
    """Get top-level comments for a video.

    Args:
        video_id: The YouTube video ID (e.g. "dQw4w9WgXcQ").
        max_results: Maximum number of comments to return (default 20).
    """
    result = youtube_client.get_video_comments(
        video_id=video_id,
        max_results=max_results,
    )
    return json.dumps(result, indent=2)


@mcp.tool()
def youtube_get_comment_replies(
    comment_id: str,
    max_results: int = 20,
) -> str:
    """Get replies to a top-level comment.

    Args:
        comment_id: The comment thread ID (returned by youtube_get_video_comments).
        max_results: Maximum number of replies to return (default 20).
    """
    result = youtube_client.get_comment_replies(
        comment_id=comment_id,
        max_results=max_results,
    )
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    mcp.run()
