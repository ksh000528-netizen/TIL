#!/bin/zsh
# 매일 23:00 launchd가 실행하는 TIL 자동 커밋 스크립트
#  1) ~/Desktop/Vue 에 오늘 바뀐 내용이 있으면 → 그걸 커밋
#  2) 없으면 → Claude가 AI(LLM/LangChain/RAG/LangGraph) 학습노트를 작성해서 커밋
set -u
export USER="${USER:-$(id -un)}" LOGNAME="${LOGNAME:-$(id -un)}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

REPO="$HOME/Desktop/TIL"
VUE_SRC="$HOME/Desktop/Vue"
TODAY=$(date +%Y-%m-%d)
LOG="$REPO/logs/daily.log"

cd "$REPO" || exit 1
echo "\n===== $(date '+%F %T') =====" >> "$LOG"

notify() { osascript -e "display notification \"$1\" with title \"🌱 TIL 잔디\"" 2>/dev/null; }

# 이미 오늘 커밋했으면 종료 (Mac이 잠자다 깨서 중복 실행되는 경우 대비)
if git log -1 --format=%cd --date=format:%Y-%m-%d 2>/dev/null | grep -q "$TODAY"; then
  echo "오늘 이미 커밋됨 → 건너뜀" >> "$LOG"; exit 0
fi

# 1) Vue 공부 내용 동기화
rsync -a --delete --exclude node_modules --exclude .git --exclude dist --exclude .DS_Store \
  "$VUE_SRC/" "$REPO/Vue/" >> "$LOG" 2>&1
git add Vue

if ! git diff --cached --quiet -- Vue; then
  FILES=$(git diff --cached --name-only -- Vue | sed 's#^Vue/##' | head -5 | paste -sd ', ' -)
  git commit -q -m "Vue: $TODAY 학습 기록 ($FILES)" >> "$LOG" 2>&1
  MSG="Vue 공부 내용을 커밋했어요"
else
  # 2) AI 학습노트 생성 (topics.txt 를 순서대로 진행)
  N=$(ls "$REPO/AI"/*.md 2>/dev/null | wc -l | tr -d ' ')
  TOTAL=$(wc -l < "$REPO/scripts/topics.txt" | tr -d ' ')
  TOPIC=$(sed -n "$(( N % TOTAL + 1 ))p" "$REPO/scripts/topics.txt")
  OUT="$REPO/AI/$TODAY.md"

  claude -p "너는 AI 엔지니어 취업을 준비하는 학생의 스터디 파트너야.
주제: \"$TOPIC\"
이 주제로 한국어 TIL 학습노트를 마크다운으로 작성해줘. 형식:
# $TODAY | $TOPIC
## 핵심 개념 (3~5개 bullet, 쉬운 설명)
## 코드 예제 (Python, 최신 LangChain/LangGraph API 기준, 30줄 이내, 주석 포함)
## 실무/프로젝트 적용 포인트
## 면접 예상 질문 3개 (답은 <details>로 접기)
## 오늘의 한 줄 정리
설명 문장 없이 마크다운 본문만 출력해." > "$OUT" 2>> "$LOG"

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
