#!/usr/bin/env python3
"""Copy notebooks over 1 MB (skipped by rsync --max-size=1m) without their images.

  python3 scripts/slim-notebooks.py <src folder> <dest folder>

Graph practice notebooks get big because every plot is saved as a PNG output.
The code and text outputs are what the study log needs, so image outputs are
dropped (text outputs stay). If it is still over 1 MB, all outputs are dropped.
Only notebooks changed in the last 36 hours are copied, so old big files
(textbook material etc.) that were never uploaded stay out.
"""
import json, os, sys, time

LIMIT = 1024 * 1024
RECENT = 36 * 3600  # only notebooks studied in the last day and a half
SKIP = {".ipynb_checkpoints", ".git", "node_modules", "venv", ".venv", "site-packages", "__pycache__"}
src, dst = sys.argv[1], sys.argv[2]

for root, dirs, files in os.walk(src):
    dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".venv")]
    for f in files:
        p = os.path.join(root, f)
        if not f.endswith(".ipynb") or os.path.getsize(p) <= LIMIT:
            continue
        if time.time() - os.path.getmtime(p) > RECENT:
            continue
        try:
            nb = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for keep_text in (True, False):
            for c in nb.get("cells", []):
                if c.get("cell_type") != "code":
                    continue
                outs = []
                for o in c.get("outputs", []):
                    if not keep_text:
                        break
                    data = o.get("data")
                    if data:
                        data = {k: v for k, v in data.items() if not k.startswith("image/")}
                        if not data:
                            continue
                        o["data"] = data
                    outs.append(o)
                c["outputs"] = outs
            text = json.dumps(nb, ensure_ascii=False, indent=1) + "\n"
            if len(text.encode()) <= LIMIT:
                break
        out = os.path.join(dst, os.path.relpath(p, src))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"slimmed: {os.path.relpath(p, src)} ({os.path.getsize(p)//1024} KB -> {len(text.encode())//1024} KB)")
