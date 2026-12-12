#!/usr/bin/env python3
"""Print what was studied in a change, compactly, for writing the daily journal.

  python3 scripts/study-context.py            # staged changes (index vs HEAD)
  python3 scripts/study-context.py <commit>   # one commit (commit vs its parent)

For .ipynb files only the cells that are new or changed are printed (code and
markdown source, plus the error name if the cell raised one); outputs such as
images and HTML are skipped. Other files print their added lines.
"""
import json
import subprocess
import sys

TOTAL_LIMIT = 60000      # characters for the whole output
CELL_LINES = 40          # lines kept per cell


def git(*args):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args],
                       capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def changed_files(rev):
    if rev:
        out = git("diff-tree", "--no-commit-id", "-r", "-z", "--name-status", "--root", rev)
    else:
        out = git("diff", "--cached", "-z", "--name-status")
    parts = [p for p in (out or "").split("\0") if p]
    files = []
    i = 0
    while i < len(parts):
        status = parts[i]
        if status[0] in "RC":
            files.append((status[0], parts[i + 2]))
            i += 3
        else:
            files.append((status[0], parts[i + 1]))
            i += 2
    return files


def versions(rev, path):
    if rev:
        old = git("show", f"{rev}^:{path}")
        new = git("show", f"{rev}:{path}")
    else:
        old = git("show", f"HEAD:{path}")
        new = git("show", f":{path}")
    return old, new


def cells(text):
    try:
        nb = json.loads(text)
    except (TypeError, ValueError):
        return []
    result = []
    for c in nb.get("cells", []):
        src = c.get("source", "")
        src = "".join(src) if isinstance(src, list) else src
        if not src.strip():
            continue
        err = ""
        for o in c.get("outputs", []) or []:
            if o.get("output_type") == "error":
                err = f"{o.get('ename', '')}: {o.get('evalue', '')}"[:200]
        result.append((c.get("cell_type", "code"), src.rstrip(), err))
    return result


def notebook_part(old, new):
    old_sources = {}
    for _, src, _ in cells(old):
        old_sources[src] = old_sources.get(src, 0) + 1
    out = []
    for kind, src, err in cells(new):
        if old_sources.get(src):
            old_sources[src] -= 1
            continue
        lines = src.splitlines()
        if len(lines) > CELL_LINES:
            lines = lines[:CELL_LINES] + [f"... ({len(lines) - CELL_LINES} more lines)"]
        tag = "markdown" if kind == "markdown" else "python"
        block = f"```{tag}\n" + "\n".join(lines) + "\n```"
        if err:
            block += f"\n(this cell raised {err})"
        out.append(block)
    return "\n".join(out)


def text_part(rev, path):
    if rev:
        diff = git("show", "--format=", "--unified=0", rev, "--", path)
    else:
        diff = git("diff", "--cached", "--unified=0", "--", path)
    added = [l[1:] for l in (diff or "").splitlines()
             if l.startswith("+") and not l.startswith("+++")]
    return "\n".join(l[:300] for l in added)


def main():
    rev = sys.argv[1] if len(sys.argv) > 1 else None
    files = changed_files(rev)
    if not files:
        return
    per_file = max(3000, TOTAL_LIMIT // len(files))
    print(f"Changed files: {len(files)}")
    for status, path in files:
        print(f"- [{status}] {path}")
    print()
    used = 0
    for status, path in files:
        if status == "D":
            continue
        old, new = versions(rev, path)
        if path.endswith(".ipynb"):
            body = notebook_part(old, new)
        else:
            body = text_part(rev, path)
        if not body.strip():
            body = "(no code changes: only outputs or whitespace)"
        if len(body) > per_file:
            body = body[:per_file] + "\n... (truncated)"
        section = f"### {path} ({'new file' if status == 'A' else 'changed'})\n{body}\n"
        if used + len(section) > TOTAL_LIMIT:
            print(f"### {path}\n(omitted: output limit reached)\n")
            continue
        print(section)
        used += len(section)


if __name__ == "__main__":
    main()
