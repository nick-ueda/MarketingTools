"""GA4 MCP Server — exposes 6 analytics tools."""

import json
from mcp.server.fastmcp import FastMCP

import ga4_client

mcp = FastMCP("ga4-analytics")


@mcp.tool()
def ga4_get_overview(
    property_id: str,
    start_date: str = "28daysAgo",
    end_date: str = "today",
) -> str:
    """Get total page views, sessions, users, bounce rate, engagement rate,
    average session duration, and new users for a GA4 property and date range.

    Args:
        property_id: Numeric GA4 property ID (e.g. "123456789").
        start_date: Start date (YYYY-MM-DD or relative like "28daysAgo").
        end_date: End date (YYYY-MM-DD or "today").
    """
    result = ga4_client.get_overview(property_id, start_date, end_date)
    return json.dumps(result, indent=2)


@mcp.tool()
def ga4_get_top_pages(
    property_id: str,
    start_date: str = "28daysAgo",
    end_date: str = "today",
    limit: int = 10,
) -> str:
    """Get top pages ranked by views with engagement metrics.

    Args:
        property_id: Numeric GA4 property ID.
        start_date: Start date (YYYY-MM-DD or relative).
        end_date: End date (YYYY-MM-DD or "today").
        limit: Max number of pages to return (default 10).
    """
    result = ga4_client.get_top_pages(property_id, start_date, end_date, limit)
    return json.dumps(result, indent=2)


@mcp.tool()
def ga4_get_traffic_sources(
    property_id: str,
    start_date: str = "28daysAgo",
    end_date: str = "today",
    limit: int = 10,
) -> str:
    """Get traffic source/medium breakdown with sessions and conversions.

    Args:
        property_id: Numeric GA4 property ID.
        start_date: Start date (YYYY-MM-DD or relative).
        end_date: End date (YYYY-MM-DD or "today").
        limit: Max number of sources to return.
    """
    result = ga4_client.get_traffic_sources(property_id, start_date, end_date, limit)
    return json.dumps(result, indent=2)


@mcp.tool()
def ga4_get_geographic_data(
    property_id: str,
    start_date: str = "28daysAgo",
    end_date: str = "today",
    limit: int = 10,
) -> str:
    """Get country/city breakdown of users.

    Args:
        property_id: Numeric GA4 property ID.
        start_date: Start date (YYYY-MM-DD or relative).
        end_date: End date (YYYY-MM-DD or "today").
        limit: Max number of locations to return.
    """
    result = ga4_client.get_geographic_data(property_id, start_date, end_date, limit)
    return json.dumps(result, indent=2)


@mcp.tool()
def ga4_get_trends(
    property_id: str,
    start_date: str = "28daysAgo",
    end_date: str = "today",
    granularity: str = "day",
) -> str:
    """Get time-series data with summary stats (min, max, avg, % change).

    Args:
        property_id: Numeric GA4 property ID.
        start_date: Start date (YYYY-MM-DD or relative).
        end_date: End date (YYYY-MM-DD or "today").
        granularity: Time granularity — "day", "week", or "month".
    """
    result = ga4_client.get_trends(property_id, start_date, end_date, granularity)
    return json.dumps(result, indent=2)


@mcp.tool()
def ga4_compare_periods(
    property_id: str,
    period1_start: str,
    period1_end: str,
    period2_start: str,
    period2_end: str,
) -> str:
    """Side-by-side comparison of two date ranges with percent changes
    for page views, sessions, users, bounce rate, engagement, and session duration.

    Args:
        property_id: Numeric GA4 property ID.
        period1_start: Start date of first period (YYYY-MM-DD).
        period1_end: End date of first period (YYYY-MM-DD).
        period2_start: Start date of second period (YYYY-MM-DD).
        period2_end: End date of second period (YYYY-MM-DD).
    """
    result = ga4_client.compare_periods(
        property_id, period1_start, period1_end, period2_start, period2_end
    )
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    mcp.run()
