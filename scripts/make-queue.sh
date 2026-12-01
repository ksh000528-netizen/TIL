#!/bin/zsh
# topics.txt 의 주제로 AI 학습노트를 미리 만들어 .queue/ 에 쌓아둔다.
# (맥이 꺼진 날 GitHub Actions가 여기서 하나씩 꺼내 커밋함)
# 사용: zsh scripts/make-queue.sh   → 이미 만든 번호는 건너뜀, 6개씩 병렬 생성
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
REPO="$HOME/Desktop/TIL"; Q="$REPO/.queue"; mkdir -p "$Q"

gen() {
  local i=$1 topic=$2 out="$Q/$(printf %03d $1).md"
  [[ -s "$out" ]] && return
  claude -p "너는 AI 엔지니어 취업을 준비하는 학생의 스터디 파트너야.
주제: \"$topic\"
이 주제로 한국어 TIL 학습노트를 마크다운으로 작성해줘. 첫 줄은 정확히 다음과 같아야 해:
# {{DATE}} | $topic
그 다음 섹션:
## 핵심 개념 (3~5개 bullet, 쉬운 설명)
## 코드 예제 (Python, 최신 LangChain/LangGraph API 기준, 30줄 이내, 주석 포함)
## 실무/프로젝트 적용 포인트
## 면접 예상 질문 3개 (답은 <details>로 접기)
## 오늘의 한 줄 정리
설명 문장 없이 마크다운 본문만 출력해." < /dev/null > "$out.tmp" 2>/dev/null
  if head -1 "$out.tmp" | grep -q '^# {{DATE}} |'; then mv "$out.tmp" "$out"; echo "✅ $i $topic"
  else rm -f "$out.tmp"; echo "❌ $i $topic"; fi
}

i=0
grep . "$REPO/scripts/topics.txt" | while IFS= read -r t; do
  i=$((i+1)); gen $i "$t" &
  (( i % 6 == 0 )) && wait
done
wait
echo "대기열: $(ls "$Q"/*.md 2>/dev/null | wc -l | tr -d ' ')개"
