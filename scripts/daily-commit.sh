#!/bin/zsh
# 매일 23:00 launchd가 실행하는 TIL 자동 커밋 스크립트
#  1) folders.txt 의 공부 폴더들에 바뀐 코드가 있으면 → 그걸 커밋
#  2) 없으면 → Claude가 AI(LLM/LangChain/RAG/LangGraph) 학습노트를 작성해서 커밋
# 안전장치: 코드 파일만 복사(sync-filter.txt), 1MB 초과 제외, API 키 패턴 검사(secret-patterns.txt)
set -u
export USER="${USER:-$(id -un)}" LOGNAME="${LOGNAME:-$(id -un)}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

REPO="$HOME/Desktop/TIL"
S="$REPO/scripts"
TODAY=$(date +%Y-%m-%d)
LOG="$REPO/logs/daily.log"
FORCE="${1:-}"   # --force: 오늘 커밋 여부 무시 / --sync-only: 동기화+스테이징만 ("오늘" 스킬용)

cd "$REPO" || exit 1
mkdir -p logs
echo "\n===== $(date '+%F %T') =====" >> "$LOG"

notify() { osascript -e "display notification \"$1\" with title \"🌱 TIL 잔디\"" 2>/dev/null; }

# GitHub Actions가 맥 대신 올린 커밋이 있을 수 있으니 먼저 받아온다
git pull -q --rebase --autostash origin main >> "$LOG" 2>&1 || echo "pull 실패(오프라인?)" >> "$LOG"

# 이미 오늘 커밋했으면 종료 (Mac이 잠자다 깨서 중복 실행되는 경우 대비)
if [[ -z "$FORCE" ]] && git log -1 --format=%cd --date=format:%Y-%m-%d 2>/dev/null | grep -q "$TODAY"; then
  echo "오늘 이미 커밋됨 → 건너뜀" >> "$LOG"; exit 0
fi

# 1) 공부 폴더들 동기화
DESTS=()
while IFS='|' read -r src dst; do
  src="${src#"${src%%[![:space:]]*}"}"; src="${src%"${src##*[![:space:]]}"}"
  dst="${dst#"${dst%%[![:space:]]*}"}"; dst="${dst%"${dst##*[![:space:]]}"}"
  [[ -z "$src" || "$src" == \#* ]] && continue
  src="${src/#\~/$HOME}"
  [[ -d "$src" ]] || { echo "폴더 없음: $src" >> "$LOG"; continue; }
  rsync -am --delete --delete-excluded --max-size=1m --filter="merge $S/sync-filter.txt" \
    "$src/" "$REPO/$dst/" >> "$LOG" 2>&1
  DESTS+=("$dst")
done < "$S/folders.txt"

(( ${#DESTS} )) && git add -- "${DESTS[@]}" 2>> "$LOG"

# 비밀키 검사: 걸린 파일은 커밋에서 빼고, 앞으로도 무시하도록 등록
BLOCKED=0
git diff --cached --name-only --diff-filter=AM -z | while IFS= read -r -d '' f; do
  if grep -EIqf "$S/secret-patterns.txt" "$f" 2>/dev/null; then
    git reset -q -- "$f"; echo "/$f" >> .git/info/exclude
    echo "🔒 비밀키 의심 → 제외: $f" >> "$LOG"; BLOCKED=1
  fi
done
(( BLOCKED )) && notify "🔒 API 키가 든 파일을 제외했어요 — logs/daily.log 확인"

# "오늘" 스킬: 여기서 멈추고 스테이징 결과만 보여줌 (커밋 메시지는 Claude가 작성)
if [[ "$FORCE" == "--sync-only" ]]; then
  (( BLOCKED )) && grep '🔒' "$LOG" | tail -5
  git -c core.quotePath=false diff --cached --stat
  exit 0
fi

if ! git diff --cached --quiet; then
  AREAS=$(git diff --cached --name-only | cut -d/ -f1 | sort -u | paste -sd ',' - | sed 's/,/, /g')
  FILES=$(git diff --cached --name-only | awk -F/ '{print $NF}' | head -4 | paste -sd ',' - | sed 's/,/, /g')
  COUNT=$(git diff --cached --name-only | wc -l | tr -d ' ')
  git commit -q -m "$AREAS: $TODAY 학습 기록 ($FILES 등 ${COUNT}개 파일)" >> "$LOG" 2>&1
  MSG="$AREAS 공부 내용을 커밋했어요"
else
  # 2) AI 학습노트: 미리 만든 대기열(.queue)에서 꺼내고, 비었으면 Claude로 새로 생성
  OUT="$REPO/AI/$TODAY.md"
  mkdir -p "$REPO/AI"
  NEXT=$(ls "$REPO/.queue"/*.md 2>/dev/null | sort | head -1)
  if [[ -n "$NEXT" ]]; then
    TOPIC=$(head -1 "$NEXT" | sed 's/^# {{DATE}} | //')
    sed "s/{{DATE}}/$TODAY/" "$NEXT" > "$OUT"
    git rm -q "$NEXT"
    LEFT=$(ls "$REPO/.queue"/*.md 2>/dev/null | wc -l | tr -d ' ')
    (( LEFT < 7 )) && notify "📚 노트 대기열이 ${LEFT}개 남았어요 — scripts/make-queue.sh 실행 추천"
  else
  N=$(ls "$REPO/AI"/*.md 2>/dev/null | wc -l | tr -d ' ')
  TOTAL=$(grep -c . "$S/topics.txt")
  TOPIC=$(grep . "$S/topics.txt" | sed -n "$(( N % TOTAL + 1 ))p")

  claude -p "너는 AI 엔지니어 취업을 준비하는 학생의 스터디 파트너야.
주제: \"$TOPIC\"
이 주제로 한국어 TIL 학습노트를 마크다운으로 작성해줘. 형식:
# $TODAY | $TOPIC
## 핵심 개념 (3~5개 bullet, 쉬운 설명)
## 코드 예제 (Python, 최신 LangChain/LangGraph API 기준, 30줄 이내, 주석 포함)
## 실무/프로젝트 적용 포인트
## 면접 예상 질문 3개 (답은 <details>로 접기)
## 오늘의 한 줄 정리
설명 문장 없이 마크다운 본문만 출력해." < /dev/null > "$OUT" 2>> "$LOG"
  fi

  if [ ! -s "$OUT" ]; then
    rm -f "$OUT"; echo "노트 생성 실패" >> "$LOG"
    notify "⚠️ 학습노트 생성 실패 — logs/daily.log 확인"; exit 1
  fi
  git add "$OUT"
  git commit -q -m "AI: $TOPIC" >> "$LOG" 2>&1
  MSG="오늘의 AI 노트: $TOPIC (꼭 읽어보기!)"
fi

if git push -q origin main >> "$LOG" 2>&1; then
  notify "$MSG"; echo "push 완료: $MSG" >> "$LOG"
else
  notify "⚠️ push 실패 — logs/daily.log 확인"; echo "push 실패" >> "$LOG"
fi
