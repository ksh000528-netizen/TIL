#!/bin/zsh
set -u
# Keep the Mac awake while this script runs (ends when the script exits).
# Runs inside zsh so the job keeps zsh's Desktop folder access.
caffeinate -i -w $$ &>/dev/null &
export USER="${USER:-$(id -un)}" LOGNAME="${LOGNAME:-$(id -un)}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

REPO="$HOME/Desktop/TIL"
S="$REPO/scripts"
TODAY=$(date +%Y-%m-%d)
LOG="$REPO/logs/daily.log"
FORCE="${1:-}"   # --force: ignore whether a commit exists today / --sync-only: sync + stage only

cd "$REPO" || exit 1
mkdir -p logs
echo "\n===== $(date '+%F %T') =====" >> "$LOG"

notify() { osascript -e "display notification \"$1\" with title \"🌱 TIL\"" 2>/dev/null; }

git pull -q --rebase --autostash origin main >> "$LOG" 2>&1 || echo "pull failed (offline?)" >> "$LOG"

COMMITTED_TODAY=0
git log -1 --format=%cd --date=format:%Y-%m-%d 2>/dev/null | grep -q "$TODAY" && COMMITTED_TODAY=1

# 1) Sync study folders
DESTS=()
while IFS='|' read -r src dst; do
  src="${src#"${src%%[![:space:]]*}"}"; src="${src%"${src##*[![:space:]]}"}"
  dst="${dst#"${dst%%[![:space:]]*}"}"; dst="${dst%"${dst##*[![:space:]]}"}"
  [[ -z "$src" || "$src" == \#* ]] && continue
  src="${src/#\~/$HOME}"
  [[ -d "$src" ]] || { echo "Folder not found: $src" >> "$LOG"; continue; }
  rsync -am --delete --delete-excluded --max-size=1m --filter="merge $S/sync-filter.txt" \
    "$src/" "$REPO/$dst/" >> "$LOG" 2>&1
  # Notebooks over 1 MB (graph outputs) are copied without their images.
  python3 "$S/slim-notebooks.py" "$src" "$REPO/$dst" >> "$LOG" 2>&1
  DESTS+=("$dst")
done < "$S/folders.txt"

(( ${#DESTS} )) && git add -- "${DESTS[@]}" 2>> "$LOG"

# Secret scan: unstage matching files and exclude them from now on.
# An all-lowercase "sk-..." match is not a key: scikit-learn's HTML model output in notebooks
# has CSS classes like sk-toggleable__label, while real keys are random and contain capitals.
has_secret() {
  grep -EIohf "$S/secret-patterns.txt" "$1" 2>/dev/null | grep -Ev '^sk-[a-z0-9_-]+$' | grep -q .
}
BLOCKED=0
git diff --cached --name-only --diff-filter=AM -z | while IFS= read -r -d '' f; do
  if has_secret "$f"; then
    git reset -q -- "$f"; echo "/$f" >> .git/info/exclude
    echo "🔒 Possible secret, excluded: $f" >> "$LOG"; BLOCKED=1
  fi
done
(( BLOCKED )) && notify "🔒 Excluded a file containing an API key. See logs/daily.log"

if [[ "$FORCE" == "--sync-only" ]]; then
  (( BLOCKED )) && grep '🔒' "$LOG" | tail -5
  git -c core.quotePath=false diff --cached --stat
  exit 0
fi

if ! git diff --cached --quiet; then
  AREAS=$(git diff --cached --name-only | cut -d/ -f1 | sort -u | paste -sd ',' - | sed 's/,/, /g')
  FILES=$(git diff --cached --name-only | awk -F/ '{print $NF}' | head -4 | paste -sd ',' - | sed 's/,/, /g')
  COUNT=$(git diff --cached --name-only | wc -l | tr -d ' ')
  # Write today's journal (daily/YYYY-MM-DD.md + README study log) from the staged code;
  # if that fails, still commit the code with the plain message.
  JMSG=$(mktemp)
  if python3 "$S/write-journal.py" "$TODAY" "$AREAS" > "$JMSG" 2>> "$LOG" && [[ -s "$JMSG" ]]; then
    git add daily README.md
    git commit -q -F "$JMSG" >> "$LOG" 2>&1
    MSG="Committed $AREAS study + journal: $(head -1 "$JMSG")"
  else
    echo "Journal generation failed; committing without journal" >> "$LOG"
    git commit -q -m "$AREAS: $TODAY 학습 기록 ($FILES 등 ${COUNT}개 파일)" >> "$LOG" 2>&1
    MSG="Committed $AREAS study changes (no journal)"
  fi
  rm -f "$JMSG"
elif [[ -z "$FORCE" ]] && (( COMMITTED_TODAY )); then
  echo "No new changes and already committed today, skipping" >> "$LOG"; exit 0
else
  OUT="$REPO/AI/$TODAY.md"
  mkdir -p "$REPO/AI"
  NEXT=$(ls "$REPO/.queue"/*.md 2>/dev/null | sort | head -1)
  if [[ -n "$NEXT" ]]; then
    TOPIC=$(head -1 "$NEXT" | sed 's/^# {{DATE}} | //')
    sed "s/{{DATE}}/$TODAY/" "$NEXT" > "$OUT"
    git rm -q "$NEXT"
    LEFT=$(ls "$REPO/.queue"/*.md 2>/dev/null | wc -l | tr -d ' ')
    (( LEFT < 7 )) && notify "📚 ${LEFT} queued notes left"
  else
  N=$(ls "$REPO/AI"/*.md 2>/dev/null | wc -l | tr -d ' ')
  TOTAL=$(grep -c . "$S/topics.txt")
  TOPIC=$(grep . "$S/topics.txt" | sed -n "$(( N % TOTAL + 1 ))p")

  claude -p "You are a study partner for a student preparing for AI engineer jobs.
Topic: \"$TOPIC\"
Write a TIL study note on this topic in Korean, in Markdown, using exactly these headings:
# $TODAY | $TOPIC
## 핵심 개념 (3~5개 bullet, 쉬운 설명)
## 코드 예제 (Python, 최신 LangChain/LangGraph API 기준, 30줄 이내, 주석 포함)
## 실무/프로젝트 적용 포인트
## 면접 예상 질문 3개 (답은 <details>로 접기)
## 오늘의 한 줄 정리
Output only the Markdown body, no extra explanation." < /dev/null > "$OUT" 2>> "$LOG"
  fi

  if [ ! -s "$OUT" ]; then
    rm -f "$OUT"; echo "Note generation failed" >> "$LOG"
    notify "⚠️ Note generation failed. See logs/daily.log"; exit 1
  fi
  git add "$OUT"
  git commit -q -m "AI: $TOPIC" >> "$LOG" 2>&1
  MSG="Today's AI note: $TOPIC"
fi

if git push -q origin main >> "$LOG" 2>&1; then
  notify "$MSG"; echo "push done: $MSG" >> "$LOG"
else
  notify "⚠️ push failed. See logs/daily.log"; echo "push failed" >> "$LOG"
fi
