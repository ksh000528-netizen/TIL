#!/bin/zsh
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
REPO="$HOME/Desktop/TIL"; Q="$REPO/.queue"; mkdir -p "$Q"

gen() {
  local i=$1 topic=$2 out="$Q/$(printf %03d $1).md"
  [[ -s "$out" ]] && return
  claude -p "You are a study partner for a student preparing for AI engineer jobs.
Topic: \"$topic\"
Write a TIL study note on this topic in English, in Markdown. The first line must be exactly:
# {{DATE}} | $topic
Then these sections:
## Key Concepts (3-5 bullets, plain explanations)
## Code Example (Python, current LangChain/LangGraph API, under 30 lines, with comments)
## Applying It in Real Projects
## 3 Likely Interview Questions (answers folded in <details>)
## One-Line Summary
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
