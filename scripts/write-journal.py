#!/usr/bin/env python3
"""Write today's study journal for the staged changes, called by daily-commit.sh.

  python3 scripts/write-journal.py <YYYY-MM-DD> <area> [--dry-run]

1. Summarizes the staged changes with study-context.py.
2. Asks `claude -p` (no tools) to write the journal in the same format as the
   /오늘 skill.
3. Writes daily/<date>.md (or appends an "추가 학습" section if it exists) and
   adds a line to the study-log list under the folder table in README.md.
4. Prints the commit message to stdout.

With --dry-run nothing is written; the journal and commit message are printed.
Exits non-zero on failure, so the caller can fall back to a plain commit.
"""
import datetime
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README_KEEP = 10

PROMPT = """You write a daily study journal (작업일지) for a student preparing for AI/web developer jobs.
The input below lists the code the student wrote today (new or changed notebook cells and code lines) from their TIL GitHub repo.
An interviewer may read it, so it must be accurate and clear.

Rules:
- Write everything in Korean. Do not use any tools; use only the input.
- Describe only what is actually in the input. Do not exaggerate or invent code.
  Cells that are still blank problem templates (only comments or <#...> placeholders) are not study; skip them.
- Code excerpts must be copied from the input (5-15 lines each).
- Link files relative to the daily/ folder with angle brackets, because paths have spaces:
  [`short name`](<../AICE/folder/file.ipynb>)
- Output exactly the three parts below and nothing else (no code fence around the whole output).

SUMMARY: <one line, about 40-55 Korean characters, in this shape: "<what was solved: which problem set / exam / project, with numbers or ranges> + <what was studied>". Example: "그래프 100제(M25~M100) 완주 + 공식 샘플문항 분류·회귀 풀이와 drop·입력층 정리". Lead with what was solved, never only with a single concept that was confirmed.>
COMMIT:
- <concept 1: what was practiced and what was learned, one line>
- <concept 2>
(2-4 bullets)
JOURNAL:
{journal_format}
"""

NEW_FORMAT = """# {date} | <SUMMARY와 같은 한 줄>

> 영역: <예: AICE (pandas · scikit-learn)> · 파일 N개

## 📚 오늘 공부한 것
- <what was built or practiced, with file links>

## 💡 그래서 알게 된 것
### <개념 1>
<2-4 plain sentences: what it is and why it is used; comparing with an alternative helps>
```python
<5-15 lines copied from the input>
```
### <개념 2> ... (2-4 concepts in total)

## 🤔 헷갈리기 쉬운 점
- <1-3 common mistakes in this code or concept, or bugs seen in the code>

## ➡️ 다음에 공부할 것
- <1-3 topics that follow naturally>"""

APPEND_FORMAT = """## 추가 학습 ({time}) | <SUMMARY와 같은 한 줄>

### 📚 공부한 것
- <what was practiced, with file links>

### 💡 그래서 알게 된 것
#### <개념 1>
<2-4 plain sentences>
```python
<5-15 lines copied from the input>
```
(1-3 concepts in total)

### 🤔 헷갈리기 쉬운 점
- <1-2 items>"""


def run(cmd, **kw):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, **kw)


def parse(out):
    out = out.strip()
    m = re.search(r"^SUMMARY:\s*(.+)$", out, re.M)
    c = re.search(r"^COMMIT:\s*$(.*?)^JOURNAL:\s*$", out, re.M | re.S)
    j = re.search(r"^JOURNAL:\s*$(.*)", out, re.M | re.S)
    if not (m and c and j):
        return None
    summary = m.group(1).strip().strip("`\"'")
    bullets = [l.strip() for l in c.group(1).splitlines() if l.strip().startswith("-")]
    journal = j.group(1).strip()
    if journal.startswith("```"):
        journal = re.sub(r"^```[a-z]*\n|\n```$", "", journal)
    if not summary or not journal.startswith("#"):
        return None
    return summary, bullets, journal.rstrip() + "\n"


def update_readme(date, summary):
    """Add today's line to the study-log list right under the folder table.

    The list has no heading of its own: it is the run of "- [YYYY-MM-DD](./daily/...)"
    lines below the table. A "## 📅 공부 일지" section left by an older version is
    merged into that list and removed.
    """
    path = os.path.join(REPO, "README.md")
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    is_entry = lambda l: re.match(r"- \[\d{4}-\d{2}-\d{2}\]\(\./daily/", l) is not None

    # Fold an old "## 📅 공부 일지" section into the main list.
    extra = []
    if "## 📅 공부 일지" in lines:
        h = lines.index("## 📅 공부 일지")
        e = h + 1
        while e < len(lines) and not lines[e].startswith("##"):
            e += 1
        extra = [l for l in lines[h + 1:e] if is_entry(l)]
        del lines[h:e]

    idx = [i for i, l in enumerate(lines) if is_entry(l)]
    if idx:
        head, end = idx[0], idx[0]
        while end < len(lines) and is_entry(lines[end]):
            end += 1
    else:
        # No list yet: put it after the folder table (first blank line after a "|" row).
        t = next((i for i, l in enumerate(lines) if l.startswith("|")), None)
        head = end = len(lines)
        if t is not None:
            head = t
            while head < len(lines) and lines[head].startswith("|"):
                head += 1
            lines[head:head] = ["", ""]
            head = end = head + 1

    entries = extra + lines[head:end]
    if not any(l.startswith(f"- [{date}]") for l in entries):
        entries.insert(0, f"- [{date}](./daily/{date}.md) — {summary}")
    seen, uniq = set(), []
    for l in sorted(entries, key=lambda l: l[3:13], reverse=True):
        if l[3:13] not in seen:
            seen.add(l[3:13]); uniq.append(l)
    lines[head:end] = uniq[:README_KEEP]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(args) != 2:
        sys.exit("usage: write-journal.py <YYYY-MM-DD> <area> [--dry-run]")
    date, area = args
    journal_path = os.path.join(REPO, "daily", f"{date}.md")
    append = os.path.exists(journal_path)

    ctx = run([sys.executable, os.path.join(REPO, "scripts", "study-context.py")])
    if ctx.returncode != 0 or not ctx.stdout.strip():
        sys.exit("study-context failed: " + ctx.stderr[-500:])

    time = datetime.datetime.now().strftime("%H:%M")
    fmt = APPEND_FORMAT.format(time=time) if append else NEW_FORMAT.format(date=date)
    prompt = PROMPT.format(journal_format=fmt)
    try:
        res = run(["claude", "-p", "--tools", "", "--strict-mcp-config",
                   "--no-session-persistence", prompt],
                  input=ctx.stdout, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as e:
        sys.exit(f"claude failed: {e}")
    if res.returncode != 0:
        sys.exit("claude failed: " + (res.stderr or res.stdout)[-500:])
    parsed = parse(res.stdout)
    if not parsed:
        sys.exit("could not parse claude output:\n" + res.stdout[:1000])
    summary, bullets, journal = parsed

    message = f"{area}: {summary}\n\n"
    if bullets:
        message += "\n".join(bullets) + "\n\n"
    message += f"📝 daily/{date}.md\n"

    if dry:
        print(journal)
        print("=" * 40)
        print(message, end="")
        return

    os.makedirs(os.path.dirname(journal_path), exist_ok=True)
    if append:
        with open(journal_path, "a", encoding="utf-8") as f:
            f.write("\n" + journal)
    else:
        with open(journal_path, "w", encoding="utf-8") as f:
            f.write(journal)
    update_readme(date, summary)
    print(message, end="")


if __name__ == "__main__":
    main()
