"""Clearly labeled sample data for practicing the KOBIS tool flow offline."""

from datetime import datetime
from typing import Any


_MOVIES = [
    {
        "id": "fake-kobis:demo-001",
        "title": "[데모] 마지막 상영회",
        "runtime": 108,
        "release_date": "2026-11-01",
        "rating": "15세이상관람가",
        "popularity": 10,
    },
    {
        "id": "fake-kobis:demo-002",
        "title": "[데모] 비 오는 날의 극장",
        "runtime": 96,
        "release_date": "2026-10-28",
        "rating": "12세이상관람가",
        "popularity": 8,
    },
    {
        "id": "fake-kobis:demo-003",
        "title": "[데모] 별빛 매표소",
        "runtime": 121,
        "release_date": "2026-10-20",
        "rating": "전체관람가",
        "popularity": 6,
    },
]


def candidate_search(date: str | None = None) -> dict[str, Any]:
    return {
        "requested_date": date or datetime.now().date().isoformat(),
        "checked_at": datetime.now().astimezone().isoformat(),
        "source": "DEMO_FAKE_KOBIS (가상 데이터)",
        "items": [
            {
                "id": movie["id"],
                "title": movie["title"],
                "release_date": movie["release_date"],
                "popularity": movie["popularity"],
            }
            for movie in _MOVIES
        ],
    }


def movie_detail(movie_id: str) -> dict[str, Any] | None:
    return next((movie.copy() for movie in _MOVIES if movie["id"] == movie_id), None)
