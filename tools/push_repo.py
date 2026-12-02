#!/usr/bin/env python3
"""Commit local files to a GitHub repo in batches via Composio GITHUB_COMMIT_MULTIPLE_FILES (base64 upserts, ≤ ~3.3 MB per call).
Usage: push_repo.py OWNER/REPO LOCAL_DIR "message" [file ...]   (no files = every file under LOCAL_DIR except .git/)
Publishing rule: films go only to LutheranInstitute/molt-photos. Never MYaelMendez/*.  SPDX-License-Identifier: MIT"""
import os, sys, json, base64, subprocess, pathlib, tempfile
full, root, msg = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
owner, repo = full.split("/")
assert owner.lower() != "myaelmendez", "never write to MYaelMendez repos"
files = sys.argv[4:] or [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and ".git/" not in p.as_posix() and "__pycache__" not in p.as_posix()]
files.sort(key=lambda p: -os.path.getsize(root / p))
GH = str(pathlib.Path(__file__).resolve().parent / "gh_composio.py")
batches, cur, sz, LIM = [], [], 0, 3_300_000
for p in files:
    b = 4 * ((os.path.getsize(root / p) + 2) // 3)
    if cur and sz + b > LIM: batches.append(cur); cur, sz = [], 0
    cur.append(p); sz += b
if cur: batches.append(cur)
for i, bt in enumerate(batches):
    up = [{"path": p, "content": base64.b64encode((root / p).read_bytes()).decode(), "encoding": "base64"} for p in bt]
    fd, af = tempfile.mkstemp(suffix=".json"); os.close(fd)
    json.dump({"owner": owner, "repo": repo, "branch": "main", "message": msg if len(batches) == 1 else f"{msg} ({i+1}/{len(batches)})", "upserts": up}, open(af, "w"))
    out = subprocess.run([sys.executable, GH, "GITHUB_COMMIT_MULTIPLE_FILES", json.dumps({"@file": af})], capture_output=True, text=True).stdout
    os.unlink(af)
    try: d = json.loads(out.strip().splitlines()[-1]); ok = d.get("successful")
    except Exception: ok = False
    print(i, len(bt), "files", "OK" if ok else "FAIL " + out[:600], flush=True)
    if not ok: sys.exit(1)
