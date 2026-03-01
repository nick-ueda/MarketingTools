"""Google Analytics 4 Data API wrapper."""

import os
import sys
from datetime import datetime, timedelta

from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange,
    Dimension,
    Metric,
    OrderBy,
    RunReportRequest,
)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from shared.google_auth import get_credentials

SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]
CREDENTIALS_DIR = os.path.join(os.path.dirname(__file__), "credentials")


def _get_client() -> BetaAnalyticsDataClient:
    creds = get_credentials(SCOPES, CREDENTIALS_DIR)
    return BetaAnalyticsDataClient(credentials=creds)


def _run_report(
    property_id: str,
    dimensions: list[str],
    metrics: list[str],
    start_date: str,
    end_date: str,
    limit: int = 10,
    order_by_metric: str | None = None,
    descending: bool = True,
) -> list[dict]:
    client = _get_client()
    request = RunReportRequest(
        property=f"properties/{property_id}",
        dimensions=[Dimension(name=d) for d in dimensions],
        metrics=[Metric(name=m) for m in metrics],
        date_ranges=[DateRange(start_date=start_date, end_date=end_date)],
        limit=limit,
    )
    if order_by_metric:
        request.order_bys = [
            OrderBy(
                metric=OrderBy.MetricOrderBy(metric_name=order_by_metric),
                desc=descending,
            )
        ]

    response = client.run_report(request)

    rows = []
    dim_headers = [h.name for h in response.dimension_headers]
    met_headers = [h.name for h in response.metric_headers]

    for row in response.rows:
        entry = {}
        for i, dim in enumerate(row.dimension_values):
            entry[dim_headers[i]] = dim.value
        for i, met in enumerate(row.metric_values):
            entry[met_headers[i]] = met.value
        rows.append(entry)

    return rows


def get_overview(property_id: str, start_date: str, end_date: str) -> dict:
    """Get high-level metrics for a property and date range."""
    rows = _run_report(
        property_id=property_id,
        dimensions=[],
        metrics=[
            "screenPageViews",
            "sessions",
            "totalUsers",
            "bounceRate",
            "engagementRate",
            "averageSessionDuration",
            "newUsers",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=1,
    )
    return rows[0] if rows else {}


def get_top_pages(
    property_id: str, start_date: str, end_date: str, limit: int = 10
) -> list[dict]:
    """Get top pages ranked by views."""
    return _run_report(
        property_id=property_id,
        dimensions=["pagePath", "pageTitle"],
        metrics=[
            "screenPageViews",
            "sessions",
            "engagementRate",
            "averageSessionDuration",
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="screenPageViews",
    )


def get_traffic_sources(
    property_id: str, start_date: str, end_date: str, limit: int = 10
) -> list[dict]:
    """Get traffic source/medium breakdown."""
    return _run_report(
        property_id=property_id,
        dimensions=["sessionSource", "sessionMedium"],
        metrics=["sessions", "totalUsers", "conversions", "engagementRate"],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="sessions",
    )


def get_geographic_data(
    property_id: str, start_date: str, end_date: str, limit: int = 10
) -> list[dict]:
    """Get country/city breakdown of users."""
    return _run_report(
        property_id=property_id,
        dimensions=["country", "city"],
        metrics=["totalUsers", "sessions", "engagementRate"],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        order_by_metric="totalUsers",
    )


def get_trends(
    property_id: str,
    start_date: str,
    end_date: str,
    granularity: str = "day",
) -> dict:
    """Get time-series data with summary stats."""
    dim_map = {"day": "date", "week": "yearWeek", "month": "yearMonth"}
    dimension = dim_map.get(granularity, "date")

    rows = _run_report(
        property_id=property_id,
        dimensions=[dimension],
        metrics=["screenPageViews", "sessions", "totalUsers"],
        start_date=start_date,
        end_date=end_date,
        limit=500,
        order_by_metric=None,
    )

    # Sort by date dimension
    rows.sort(key=lambda r: r.get(dimension, ""))

    # Calculate summary stats
    if rows:
        views = [int(r.get("screenPageViews", 0)) for r in rows]
        summary = {
            "min_views": min(views),
            "max_views": max(views),
            "avg_views": round(sum(views) / len(views), 1),
            "total_views": sum(views),
            "periods": len(views),
        }
        if len(views) >= 2 and views[0] != 0:
            summary["percent_change"] = round(
                ((views[-1] - views[0]) / views[0]) * 100, 1
            )
    else:
        summary = {}

    return {"data": rows, "summary": summary}


def compare_periods(
    property_id: str,
    period1_start: str,
    period1_end: str,
    period2_start: str,
    period2_end: str,
) -> dict:
    """Side-by-side comparison of two date ranges with percent changes."""
    metrics = [
        "screenPageViews",
        "sessions",
        "totalUsers",
        "bounceRate",
        "engagementRate",
        "averageSessionDuration",
    ]

    period1 = _run_report(
        property_id=property_id,
        dimensions=[],
        metrics=metrics,
        start_date=period1_start,
        end_date=period1_end,
        limit=1,
    )
    period2 = _run_report(
        property_id=property_id,
        dimensions=[],
        metrics=metrics,
        start_date=period2_start,
        end_date=period2_end,
        limit=1,
    )

    p1 = period1[0] if period1 else {}
    p2 = period2[0] if period2 else {}

    comparison = {}
    for metric in metrics:
        v1 = float(p1.get(metric, 0))
        v2 = float(p2.get(metric, 0))
        pct = round(((v2 - v1) / v1) * 100, 1) if v1 != 0 else None
        comparison[metric] = {
            "period1": v1,
            "period2": v2,
            "percent_change": pct,
        }

    return {
        "period1": {"start": period1_start, "end": period1_end},
        "period2": {"start": period2_start, "end": period2_end},
        "comparison": comparison,
    }
