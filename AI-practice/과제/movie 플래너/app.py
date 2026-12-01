import os
import logging
import re
import sqlite3
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional
from zoneinfo import ZoneInfo

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from dotenv import load_dotenv
import fake_kobis
import fake_llm
from logging_agent import LoggingAgent

load_dotenv()
ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "movie_planner.db"
SEOUL_TZ = ZoneInfo("Asia/Seoul")
logger = logging.getLogger(__name__)
logging_agent = LoggingAgent()
MAX_REPLANS = 3


def demo_mode_enabled() -> bool:
    return os.getenv("DEMO_MODE", "").strip().lower() in {"1", "true", "yes", "on"}


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS plans (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                movie_id TEXT,
                theater TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS execution_logs (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                event_order INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


init_db()

app = FastAPI(title="Movie Planner Agent")
cors_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]
if cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: Optional[str] = None


class PlanCreate(BaseModel):
    title: str
    date: str
    start_time: str
    end_time: str
    movie_id: Optional[str] = None
    theater: Optional[str] = None


class PlanUpdate(BaseModel):
    title: Optional[str] = None
    date: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    movie_id: Optional[str] = None
    theater: Optional[str] = None


def tool_response(ok: bool, data: Any = None, code: str = "", message: str = ""):
    return {"ok": ok, "data": data} if ok else {"ok": False, "error": {"code": code, "message": message}}


def tool_candidate_search(date: Optional[str] = None):
    tmdb_key = os.getenv("TMDB_API_KEY")
    if tmdb_key:
        try:
            res = requests.get(
                "https://api.themoviedb.org/3/movie/now_playing",
                params={
                    "api_key": tmdb_key,
                    "language": "ko-KR",
                    "region": "KR",
                    "page": 1,
                },
                timeout=8,
            )
            res.raise_for_status()
            items = [
                {
                    "id": str(movie["id"]),
                    "title": movie.get("title"),
                    "release_date": movie.get("release_date"),
                    "popularity": movie.get("popularity", 0),
                }
                for movie in res.json().get("results", [])
                if movie.get("id") and movie.get("title")
            ][:8]
            return tool_response(True, {
                "requested_date": date or datetime.now(SEOUL_TZ).date().isoformat(),
                "checked_at": datetime.now(SEOUL_TZ).isoformat(),
                "source": "TMDB 한국 현재 상영작",
                "items": items,
            })
        except requests.RequestException as exc:
            logger.warning("TMDB 현재 상영작 조회 실패: %s", type(exc).__name__)
            if not os.getenv("KOBIS_API_KEY") and not demo_mode_enabled():
                return tool_response(False, code="API_ERROR", message="현재 상영작 목록을 가져오지 못했습니다.")

    return tool_kobis_candidate_search(date)


def tool_kobis_candidate_search(date: Optional[str] = None):
    kobis_key = os.getenv("KOBIS_API_KEY")
    if not kobis_key:
        if demo_mode_enabled():
            return tool_response(True, fake_kobis.candidate_search(date))
        return tool_response(
            False,
            code="API_KEY_MISSING",
            message="현재 영화 후보를 조회하려면 KOBIS_API_KEY 또는 TMDB_API_KEY 설정이 필요합니다.",
        )

    requested_date = date or datetime.now(SEOUL_TZ).date().isoformat()
    try:
        target_day = datetime.now(SEOUL_TZ).date() - timedelta(days=1)
        response = None
        report_date = None
        for _ in range(8):
            report_date = target_day.strftime("%Y%m%d")
            candidate_response = requests.get(
                "https://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json",
                params={"key": kobis_key, "targetDt": report_date},
                timeout=8,
            )
            candidate_response.raise_for_status()
            payload = candidate_response.json()
            box_office = payload.get("boxOfficeResult", {})
            header = box_office.get("boxofficeType")
            if not header and payload.get("faultInfo"):
                if demo_mode_enabled():
                    return tool_response(True, fake_kobis.candidate_search(date))
                return tool_response(False, code="API_ERROR", message="KOBIS 인증 또는 요청을 확인하지 못했습니다.")
            if box_office.get("dailyBoxOfficeList"):
                response = box_office
                break
            target_day -= timedelta(days=1)
        if response is None:
            if demo_mode_enabled():
                return tool_response(True, fake_kobis.candidate_search(date))
            return tool_response(False, code="NO_RESULT", message="최근 박스오피스 영화 정보를 찾지 못했습니다.")
    except (requests.RequestException, ValueError) as exc:
        logger.warning("KOBIS 영화 후보 조회 실패: %s", type(exc).__name__)
        if demo_mode_enabled():
            return tool_response(True, fake_kobis.candidate_search(date))
        return tool_response(False, code="API_ERROR", message="KOBIS 영화 정보를 가져오지 못했습니다.")

    items = [
        {
            "id": f"kobis:{movie['movieCd']}",
            "title": movie.get("movieNm"),
            "release_date": movie.get("openDt"),
            "popularity": max(0, 10 - int(movie.get("rank", 10))),
        }
        for movie in response.get("dailyBoxOfficeList", [])
        if movie.get("movieCd") and movie.get("movieNm")
    ][:8]
    if not items and demo_mode_enabled():
        return tool_response(True, fake_kobis.candidate_search(date))
    return tool_response(True, {
        "requested_date": requested_date,
        "checked_at": datetime.now(SEOUL_TZ).isoformat(),
        "source": f"KOBIS 일별 박스오피스 ({report_date})",
        "items": items,
    })


def tool_movie_detail(movie_id: str):
    if movie_id.startswith("fake-kobis:"):
        detail = fake_kobis.movie_detail(movie_id)
        if detail:
            return tool_response(True, detail)
        return tool_response(False, code="NO_RESULT", message="데모 영화 정보를 찾지 못했습니다.")

    if movie_id.startswith("kobis:"):
        kobis_key = os.getenv("KOBIS_API_KEY")
        if not kobis_key:
            return tool_response(False, code="API_KEY_MISSING", message="영화 상세정보를 조회하려면 KOBIS_API_KEY 설정이 필요합니다.")
        try:
            res = requests.get(
                "https://www.kobis.or.kr/kobisopenapi/webservice/rest/movie/searchMovieInfo.json",
                params={"key": kobis_key, "movieCd": movie_id.removeprefix("kobis:")},
                timeout=8,
            )
            res.raise_for_status()
        except requests.RequestException as exc:
            logger.warning("KOBIS 영화 상세정보 조회 실패: %s", type(exc).__name__)
            return tool_response(False, code="API_ERROR", message="KOBIS 영화 상세정보를 가져오지 못했습니다.")

        data = res.json().get("movieInfoResult", {}).get("movieInfo", {})
        try:
            runtime = int(data["showTm"]) if data.get("showTm") else None
        except (TypeError, ValueError):
            runtime = None
        return tool_response(True, {
            "id": movie_id,
            "title": data.get("movieNm"),
            "runtime": runtime,
            "release_date": data.get("openDt"),
            "rating": next(
                (audit.get("watchGradeNm") for audit in data.get("audits", []) if audit.get("watchGradeNm")),
                "상세 등급 미제공",
            ),
        })

    tmdb_key = os.getenv("TMDB_API_KEY")
    if not tmdb_key:
        return tool_response(False, code="API_KEY_MISSING", message="영화 상세정보를 조회하려면 TMDB_API_KEY 설정이 필요합니다.")

    try:
        res = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": tmdb_key, "language": "ko-KR"},
            timeout=8,
        )
        res.raise_for_status()
    except requests.RequestException as exc:
        logger.warning("TMDB 영화 상세정보 조회 실패: %s", type(exc).__name__)
        return tool_response(False, code="API_ERROR", message="영화 상세정보를 가져오지 못했습니다.")

    data = res.json()
    return tool_response(True, {
        "id": str(data["id"]),
        "title": data.get("title"),
        "runtime": data.get("runtime"),
        "release_date": data.get("release_date"),
        "rating": "상세 등급 미제공",
    })


def tool_theater_search(region: str = "", keyword: str = ""):
    kakao_key = os.getenv("KAKAO_REST_API_KEY")
    query = f"{region} {keyword or 'CGV 롯데시네마 메가박스'}".strip()
    if not kakao_key:
        return tool_response(False, code="API_KEY_MISSING", message="주변 영화관을 확인하려면 KAKAO_REST_API_KEY 설정이 필요합니다.")

    try:
        res = requests.get(
            "https://dapi.kakao.com/v2/local/search/keyword.json",
            headers={"Authorization": f"KakaoAK {kakao_key}"},
            params={"query": query, "category_group_code": "CT1", "size": 10},
            timeout=8,
        )
        res.raise_for_status()
    except requests.RequestException:
        logger.exception("카카오 영화관 검색에 실패했습니다.")
        return tool_response(False, code="API_ERROR", message="주변 영화관을 가져오지 못했습니다.")

    docs = res.json().get("documents", [])
    return tool_response(True, {
        "query": query,
        "items": [
            {"name": d["place_name"], "address": d["address_name"], "url": d.get("place_url", "")}
            for d in docs
        ],
    })


TOOLS = [
    {"name": "movie_candidates", "description": "TMDB 현재 상영작이 필요하면 TMDB에서, 없으면 KOBIS 최신 일별 박스오피스에서 영화 후보를 찾는다. KOBIS 박스오피스는 지역별 현재 상영작이나 극장별 상영 시간표가 아니다.", "parameters": {"date": "string"}},
    {"name": "movie_detail", "description": "영화 식별자로 TMDB 또는 KOBIS에서 러닝타임과 관람등급을 조회한다.", "parameters": {"movie_id": "string"}},
    {"name": "theater_search", "description": "지역과 키워드로 영화관 이름과 주소를 찾는다.", "parameters": {"region": "string", "keyword": "string"}},
]


SESSIONS: dict[str, dict[str, Any]] = {}


def parse_time(text: str) -> Optional[str]:
    for token in text.replace(":", " ").replace("시", " ").split():
        if token.isdigit():
            value = int(token)
            if 0 <= value <= 23:
                return f"{value:02d}:00"
    return None


def extract_conditions(message: str, prior: dict[str, Any]) -> dict[str, Any]:
    conditions = dict(prior)
    today = datetime.now(SEOUL_TZ).date()
    if "내일" in message:
        conditions["date"] = (today + timedelta(days=1)).strftime("%Y-%m-%d")
    elif "오늘" in message:
        conditions["date"] = today.strftime("%Y-%m-%d")
    else:
        conditions.setdefault("date", today.strftime("%Y-%m-%d"))

    region_match = re.search(
        r"(?<!\S)([가-힣A-Za-z0-9]+)(?:에서|(?:\s+)(?:근처|주변|쪽))",
        message,
    )
    if region_match and region_match.group(1) not in {"오늘", "내일", "서울의"}:
        conditions["region"] = region_match.group(1)

    for match in re.finditer(r"(?:(오전|오후)\s*)?(\d{1,2})(?::(\d{2})|시)", message):
        meridiem, hour_text, minute_text = match.groups()
        hour = int(hour_text)
        minute = int(minute_text or 0)
        if hour > 23 or minute > 59:
            continue

        before = message[max(0, match.start() - 6):match.start()]
        after = message[match.end():match.end() + 8]
        if any(word in after for word in ("전에", "전까지", "까지", "이내")):
            condition_key = "deadline"
        elif any(word in after for word in ("이후", "부터")):
            condition_key = "preferred_start"
        else:
            condition_key = "preferred_start"

        if meridiem == "오후" and hour < 12:
            hour += 12
        elif meridiem == "오전" and hour == 12:
            hour = 0
        elif not meridiem and hour < 12 and not ("오전" in before):
            hour += 12

        conditions[condition_key] = f"{hour:02d}:{minute:02d}"

    if "다른 영화" in message:
        conditions.pop("movie_title", None)
        conditions["avoid_movie_id"] = conditions.get("last_movie_id")
    return conditions


def emit(session_id: str, event_type: str, payload: dict[str, Any]):
    try:
        logging_agent.record(DB_PATH, session_id, event_type, payload)
    except sqlite3.Error:
        logger.exception("실행 로그 저장에 실패했습니다.")


def is_greeting(message: str) -> bool:
    return bool(re.fullmatch(r"\s*(안녕(?:하세요)?|반가워요?|도움말|뭐 할 수 있어요\??)[.!?~\s]*", message))


def gms_reply(message: str, facts: dict[str, Any]) -> Optional[str]:
    key = os.getenv("GMS_API_KEY")
    if not key:
        return None

    from openai import OpenAI, OpenAIError

    try:
        client = OpenAI(api_key=key, base_url=os.getenv("GMS_BASE_URL", "https://gms.ssafy.io/gmsapi/api.openai.com/v1"))
        response = client.chat.completions.create(
            model=os.getenv("GMS_MODEL", "gpt-4o-mini"),
            messages=[
                {
                    "role": "system",
                    "content": (
                        "너는 영화 좋아하는 친구처럼 편하게 말하는 한국어 영화 플래너야. "
                        "딱딱한 보고서 말투나 AI 비서 같은 과한 인사말은 쓰지 말고, 너무 매끈한 상담원처럼 굴지 말고 일상 채팅처럼 2~4문장으로 답해. "
                        "제공된 확인 정보만 사실처럼 말하고, 모르는 영화·극장·상영시간표는 지어내지 마. "
                        "사용자가 말하지 않은 시작·종료 시각을 임의로 만들지 마. 시간이 없으면 영화와 러닝타임만 말하고 시간을 물어봐. "
                        "TMDB 후보는 한국 현재 상영작 목록, KOBIS 후보는 최근 일별 박스오피스 목록이야. "
                        "어느 쪽도 요청한 동네의 실제 상영을 보장하지 않아. "
                        "극장 목록은 위치 정보일 뿐 그 영화의 상영 여부나 시간표를 뜻하지 않는다고 밝혀야 해. "
                        "정확한 시간표가 없으면 영화관 예매 페이지에서 확인해 달라고 짧게 덧붙여."
                    ),
                },
                {
                    "role": "user",
                    "content": f"사용자 말: {message}\n확인된 정보(JSON): {__import__('json').dumps(facts, ensure_ascii=False)}",
                },
            ],
            max_tokens=180,
            temperature=0.7,
        )
        answer = response.choices[0].message.content
        return answer.strip() if answer else None
    except OpenAIError as exc:
        logger.warning("SSAFY GMS 답변 생성 실패: %s", type(exc).__name__)
        return None


def run_agent(message: str, session_id: str):
    prior = SESSIONS.get(session_id, {})
    emit(session_id, "agent.stage.enter", {"stage": "analyze"})
    conditions = extract_conditions(message, prior)
    if is_greeting(message):
        emit(session_id, "agent.stage.exit", {"stage": "analyze", "tool_calls": 0})
        answer = "안녕! 어느 동네에서 몇 시쯤 볼지 말해주면 같이 찾아볼게."
        SESSIONS[session_id] = conditions
        return {"answer": answer, "conditions": conditions, "plan": None, "replan_count": 0, "assistant_mode": "local", "intent": "greeting"}

    emit(session_id, "agent.stage.exit", {"stage": "analyze"})
    emit(session_id, "agent.stage.enter", {"stage": "plan"})
    plan = ["movie_candidates"]
    if conditions.get("region"):
        plan.append("theater_search")
    plan.insert(1, "movie_detail")
    emit(session_id, "agent.plan", {"tools": plan})
    emit(session_id, "agent.stage.exit", {"stage": "plan"})

    replan_count = 0
    candidates = []
    theaters = []
    candidate_error = None
    candidate_error_code = None
    theater_error = None
    candidate_source = None
    checked_at = None
    emit(session_id, "agent.stage.enter", {"stage": "execute"})
    started = time.perf_counter()
    candidate_result = tool_candidate_search(conditions.get("date"))
    emit(session_id, "tool.request", {"tool": "movie_candidates", "input": {"date": conditions.get("date"), "region": "KR", "now_playing": True}})
    emit(session_id, "tool.response", {"tool": "movie_candidates", "ok": candidate_result["ok"], "elapsed_ms": round((time.perf_counter() - started) * 1000)})
    if candidate_result["ok"]:
        candidate_source = candidate_result["data"]["source"]
        checked_at = candidate_result["data"]["checked_at"]
        for candidate in candidate_result["data"]["items"]:
            detail_started = time.perf_counter()
            detail = tool_movie_detail(candidate["id"])
            emit(session_id, "tool.request", {"tool": "movie_detail", "input": {"movie_id": candidate["id"]}})
            emit(session_id, "tool.response", {"tool": "movie_detail", "ok": detail["ok"], "elapsed_ms": round((time.perf_counter() - detail_started) * 1000)})
            if detail["ok"]:
                candidates.append({**detail["data"], "popularity": candidate.get("popularity", 0)})
        if not candidate_result["data"]["items"]:
            candidate_error = "현재 상영 중인 영화가 검색 결과에 없어요."
            candidate_error_code = "NO_RESULT"
    else:
        candidate_error = candidate_result["error"]["message"]
        candidate_error_code = candidate_result["error"]["code"]

    if "theater_search" in plan:
        theater = tool_theater_search(conditions.get("region", ""), "")
        emit(session_id, "tool.request", {"tool": "theater_search", "input": {"region": conditions.get("region")}})
        emit(session_id, "tool.response", {"tool": "theater_search", "ok": theater["ok"]})
        if theater["ok"]:
            theaters = theater["data"]["items"]
            if not theaters:
                theater_error = "해당 지역의 영화관을 찾지 못했어요."
        else:
            theater_error = theater["error"]["message"]
    emit(session_id, "agent.stage.exit", {"stage": "execute"})

    emit(session_id, "agent.stage.enter", {"stage": "judge"})
    feasible = []
    excluded = []
    candidate_pool = sorted(candidates, key=lambda movie: movie.get("popularity", 0), reverse=True)
    if conditions.get("avoid_movie_id"):
        candidate_pool = [
            movie for movie in candidate_pool
            if movie["id"] != conditions["avoid_movie_id"]
        ]

    attempts = 0
    for movie in candidate_pool:
        if attempts >= MAX_REPLANS + 1:
            break
        attempts += 1
        runtime = movie.get("runtime")
        if not runtime:
            excluded.append({"title": movie["title"], "reason": "러닝타임 정보가 없어 판단하지 못함"})
            reason = "러닝타임 정보가 없어 판단하지 못함"
        else:
            preferred_text = conditions.get("preferred_start")
            deadline_text = conditions.get("deadline")
            preferred = datetime.strptime(preferred_text, "%H:%M") if preferred_text else None
            deadline = datetime.strptime(deadline_text, "%H:%M") if deadline_text else None
            latest = deadline - timedelta(minutes=runtime + 20) if deadline else None
            if latest and deadline and latest.date() < deadline.date():
                reason = "요청한 종료 시각 전까지 필요한 관람 시간을 확보할 수 없음"
                excluded.append({"title": movie["title"], "reason": reason})
            elif latest and preferred and latest < preferred:
                reason = f"{runtime + 20}분이 필요해 제약 시각 전 종료가 어렵음"
                excluded.append({"title": movie["title"], "reason": reason})
            else:
                start = preferred or latest
                end = start + timedelta(minutes=runtime + 20) if start else None
                feasible.append({
                    "movie": movie,
                    "latest_start": latest.strftime("%H:%M") if latest else None,
                    "start_time": start.strftime("%H:%M") if start else None,
                    "end_time": end.strftime("%H:%M") if end else None,
                    "needed_minutes": runtime + 20,
                })
                break

        if attempts <= MAX_REPLANS and attempts < len(candidate_pool):
            replan_count += 1
            emit(session_id, "agent.replan", {
                "count": replan_count,
                "max_replans": MAX_REPLANS,
                "reason": f"{movie['title']} 후보를 제외하고 다음 후보를 검토",
                "reused_candidate_details": True,
            })
    if not feasible and attempts == MAX_REPLANS + 1 and attempts < len(candidate_pool):
        emit(session_id, "agent.replan_limit", {
            "count": replan_count,
            "max_replans": MAX_REPLANS,
            "reason": "재계획 상한에 도달해 남은 후보 검토를 중단",
        })
    emit(session_id, "agent.judge", {"feasible": len(feasible), "excluded": len(excluded)})
    emit(session_id, "agent.stage.exit", {"stage": "judge"})

    emit(session_id, "agent.stage.enter", {"stage": "respond"})
    recommendation = None
    facts: dict[str, Any] = {
        "date": conditions["date"],
        "region_requested": conditions.get("region"),
        "preferred_start": conditions.get("preferred_start"),
        "deadline": conditions.get("deadline"),
        "candidate_source": candidate_source,
        "checked_at": checked_at,
        "candidate_error": candidate_error,
        "candidate_error_code": candidate_error_code,
        "theater_error": theater_error,
        "movies_considered": [
            {"title": movie["title"], "runtime_minutes": movie.get("runtime")}
            for movie in candidates
        ],
    }

    if feasible:
        top = feasible[0]
        movie = top["movie"]
        theater = theaters[0] if theaters else None
        facts["recommended_movie"] = {
            "title": movie["title"],
            "runtime_minutes": movie["runtime"],
            "latest_start": top["latest_start"],
        }
        facts["nearby_theater"] = (
            {"name": theater["name"], "address": theater["address"]}
            if theater else None
        )
        if top["start_time"] and top["end_time"]:
            recommendation = {
                "title": movie["title"],
                "date": conditions["date"],
                "start_time": top["start_time"],
                "end_time": top["end_time"],
                "movie_id": movie["id"],
                "theater": theater["name"] if theater else None,
            }
    else:
        facts["recommendation"] = None

    answer = gms_reply(message, facts)
    if answer:
        assistant_mode = "gms"
    elif demo_mode_enabled():
        answer = fake_llm.reply(message, facts)
        assistant_mode = "fake"
    else:
        assistant_mode = "local"
    if not answer:
        if feasible:
            movie = feasible[0]["movie"]
            theater_text = (
                f" {conditions['region']} 쪽에 {theaters[0]['name']}도 있대."
                if theaters and conditions.get("region")
                else f" {conditions['region']} 쪽 영화관은 지금 확인을 못 했어." if conditions.get("region")
                else ""
            )
            schedule_note = (
                f"{conditions['region']}에서 실제로 하는 회차인지는 극장 예매 페이지에서 확인해 줘."
                if conditions.get("region")
                else "실제 상영 시간표는 극장 예매 페이지에서 확인해 줘."
            )
            candidate_intro = (
                f"{movie['title']}가 최근 KOBIS 일별 박스오피스에 있었네. "
                if candidate_source and candidate_source.startswith("KOBIS")
                else f"{movie['title']}가 한국 현재 상영작 목록에는 있네. "
            )
            if feasible[0]["start_time"]:
                timing_text = (
                    f"러닝타임은 {movie['runtime']}분이야. "
                    f"{conditions['deadline']} 전에는 {feasible[0]['latest_start']}쯤 시작하면 돼."
                    if feasible[0]["latest_start"]
                    else f"러닝타임은 {movie['runtime']}분이야. {feasible[0]['start_time']}에 시작하면 약 {feasible[0]['end_time']}에 끝나."
                )
                answer = f"{candidate_intro}{timing_text}{theater_text} {schedule_note}"
            else:
                answer = f"{candidate_intro}러닝타임은 {movie['runtime']}분이야. 보고 싶은 시간을 알려주면 일정도 맞춰볼게."
        elif candidate_error:
            if candidate_error_code == "API_KEY_MISSING":
                answer = (
                    "아, 영화 데이터 API 키가 설정되지 않아 영화 정보를 가져오지 못했어. "
                    "KOBIS_API_KEY나 TMDB_API_KEY를 백엔드 환경변수에 넣고 서버를 다시 시작해 줘. "
                    "예전 영화로 대신 추천하진 않을게."
                )
            else:
                answer = (
                    "아, TMDB에서 현재 상영작을 가져오지 못했어. "
                    "예전 영화로 대신 추천하진 않을게. 잠시 후 다시 시도하거나 백엔드의 TMDB 연결 설정을 확인해 줘."
                )
        else:
            answer = "지금 상영작 중에는 말해준 시간에 맞는 영화를 못 찾았어. 시간을 조금 바꿔서 다시 볼까?"

    provider = {"gms": "SSAFY GMS", "fake": "DEMO_FAKE_LLM", "local": "local"}[assistant_mode]
    emit(session_id, "llm.reply", {"provider": provider, "used": assistant_mode != "local"})
    emit(session_id, "agent.stage.exit", {"stage": "respond"})
    if recommendation:
        conditions["last_movie_id"] = recommendation["movie_id"]
    conditions.pop("avoid_movie_id", None)
    SESSIONS[session_id] = conditions
    return {"answer": answer, "conditions": conditions, "plan": recommendation, "replan_count": replan_count,
            "excluded": excluded, "theaters": theaters, "assistant_mode": assistant_mode,
            "source": candidate_source, "checked_at": checked_at, "candidate_error_code": candidate_error_code,
            "intent": "planning"}


@app.post("/api/chat")
def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())
    try:
        result = run_agent(req.message, session_id)
        return {"session_id": session_id, **result}
    except Exception:
        emit(session_id, "agent.error", {"message": "요청 처리 중 문제가 발생했습니다."})
        raise HTTPException(status_code=500, detail="요청 처리 중 문제가 발생했습니다.")


@app.get("/api/tools")
def tools():
    return {"tools": TOOLS}


@app.post("/api/plans")
def create_plan(plan: PlanCreate):
    plan_id = str(uuid.uuid4())
    created_at = datetime.now().isoformat()
    conflicts = []
    with db() as conn:
        conn.execute(
            "INSERT INTO plans(id,title,date,start_time,end_time,movie_id,theater,created_at) VALUES(?,?,?,?,?,?,?,?)",
            (plan_id, plan.title, plan.date, plan.start_time, plan.end_time, plan.movie_id, plan.theater, created_at),
        )
        rows = conn.execute("SELECT * FROM plans WHERE date=? AND id<>?", (plan.date, plan_id)).fetchall()
    for row in rows:
        if plan.start_time < row["end_time"] and row["start_time"] < plan.end_time:
            conflicts.append(dict(row))
    return {"id": plan_id, "title": plan.title, "date": plan.date, "start_time": plan.start_time,
            "end_time": plan.end_time, "movie_id": plan.movie_id, "theater": plan.theater,
            "created_at": created_at, "conflicts": conflicts}


@app.get("/api/plans")
def list_plans():
    with db() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM plans ORDER BY created_at DESC").fetchall()]


@app.get("/api/plans/{plan_id}")
def get_plan(plan_id: str):
    with db() as conn:
        row = conn.execute("SELECT * FROM plans WHERE id=?", (plan_id,)).fetchone()
    if not row:
        raise HTTPException(404, "계획을 찾을 수 없습니다.")
    return dict(row)


@app.put("/api/plans/{plan_id}")
def update_plan(plan_id: str, patch: PlanUpdate):
    with db() as conn:
        row = conn.execute("SELECT * FROM plans WHERE id=?", (plan_id,)).fetchone()
        if not row:
            raise HTTPException(404, "계획을 찾을 수 없습니다.")
        values = dict(row)
        for key, value in patch.model_dump(exclude_unset=True).items():
            values[key] = value
        conn.execute(
            "UPDATE plans SET title=?,date=?,start_time=?,end_time=?,movie_id=?,theater=? WHERE id=?",
            (values["title"], values["date"], values["start_time"], values["end_time"], values["movie_id"], values["theater"], plan_id),
        )
        rows = conn.execute("SELECT * FROM plans WHERE date=? AND id<>?", (values["date"], plan_id)).fetchall()
    conflicts = [
        dict(other) for other in rows
        if values["start_time"] < other["end_time"] and other["start_time"] < values["end_time"]
    ]
    return {**values, "conflicts": conflicts}


@app.delete("/api/plans/{plan_id}")
def delete_plan(plan_id: str):
    with db() as conn:
        cur = conn.execute("DELETE FROM plans WHERE id=?", (plan_id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "계획을 찾을 수 없습니다.")
    return {"deleted": True}


@app.get("/api/logs")
def list_logs():
    with db() as conn:
        rows = conn.execute(
            "SELECT session_id, COUNT(*) AS event_count, MAX(created_at) AS updated_at FROM execution_logs GROUP BY session_id ORDER BY updated_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/logs/{session_id}")
def get_log(session_id: str):
    with db() as conn:
        rows = conn.execute("SELECT event_order,event_type,payload,created_at FROM execution_logs WHERE session_id=? ORDER BY event_order", (session_id,)).fetchall()
    return [
        {"order": row["event_order"], "type": row["event_type"], "payload": __import__("json").loads(row["payload"]), "created_at": row["created_at"]}
        for row in rows
    ]


@app.delete("/api/logs/{session_id}")
def delete_log(session_id: str):
    with db() as conn:
        conn.execute("DELETE FROM execution_logs WHERE session_id=?", (session_id,))
    return {"deleted": True}


app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")
