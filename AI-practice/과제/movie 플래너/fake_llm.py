"""Deterministic, clearly labeled response fallback for offline agent practice."""

from typing import Any


def reply(message: str, facts: dict[str, Any]) -> str:
    recommendation = facts.get("recommended_movie")
    source = facts.get("candidate_source") or ""

    if not recommendation:
        if facts.get("candidate_error"):
            return "영화 정보를 확인하지 못했어. API 연결이나 데모 모드를 확인해 줘."
        return "지금 조건에 맞는 영화를 찾지 못했어. 시간 조건을 조금 바꿔볼까?"

    title = recommendation["title"]
    runtime = recommendation.get("runtime_minutes")
    latest_start = recommendation.get("latest_start")
    if source.startswith("DEMO_FAKE_KOBIS"):
        intro = f"체험용 가상 데이터로는 **{title}**가 있어."
    elif source.startswith("KOBIS"):
        intro = f"최근 KOBIS 박스오피스에서 **{title}**를 찾았어."
    else:
        intro = f"현재 상영작 목록에서 **{title}**를 찾았어."

    if runtime and latest_start:
        timing = f"러닝타임 {runtime}분 기준으로는 {latest_start}쯤 시작하면 말한 시간에 맞아."
    elif runtime:
        timing = f"러닝타임은 {runtime}분이야. 보고 싶은 시간을 알려주면 일정도 맞춰볼게."
    else:
        timing = "러닝타임 정보가 없어 종료 시간을 계산하지 못했어."

    if source.startswith(("DEMO_FAKE_KOBIS", "KOBIS")):
        caveat = "실제 상영 정보가 아니니 극장 예매 페이지에서 꼭 확인해 줘."
    else:
        caveat = "실제 회차는 극장 예매 페이지에서 확인해 줘."
    return f"{intro} {timing} {caveat}"
