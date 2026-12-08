#!/bin/zsh
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
REPO="$HOME/Desktop/TIL"; Q="$REPO/.queue"; mkdir -p "$Q"

gen() {
  local i=$1 topic=$2 out="$Q/$(printf %03d $1).md"
  [[ -s "$out" ]] && return
  claude -p "You are a study partner for a student preparing for AI engineer jobs.
Topic: \"$topic\"
Write a TIL study note on this topic in Korean, in Markdown. The first line must be exactly:
# {{DATE}} | $topic
Then use exactly these headings:
## 핵심 개념 (3~5개 bullet, 쉬운 설명)
## 코드 예제 (Python, 최신 LangChain/LangGraph API 기준, 30줄 이내, 주석 포함)
## 실무/프로젝트 적용 포인트
## 면접 예상 질문 3개 (답은 <details>로 접기)
## 오늘의 한 줄 정리
Output only the Markdown body, no extra explanation." < /dev/null > "$out.tmp" 2>/dev/null
  if head -1 "$out.tmp" | grep -q '^# {{DATE}} |'; then mv "$out.tmp" "$out"; echo "✅ $i $topic"
  else rm -f "$out.tmp"; echo "❌ $i $topic"; fi
}

i=0
grep . "$REPO/scripts/topics.txt" | while IFS= read -r t; do
  i=$((i+1)); gen $i "$t" &
  (( i % 6 == 0 )) && wait
done
wait
echo "$(ls "$Q"/*.md 2>/dev/null | wc -l | tr -d ' ') notes"
