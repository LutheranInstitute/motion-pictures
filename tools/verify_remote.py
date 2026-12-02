#!/usr/bin/env python3
"""Compare a local dir with a GitHub tree by git blob SHA (no download needed). Usage: verify_remote.py OWNER/REPO LOCAL_DIR [ref=main]
Prints differing paths; exit 1 if any differ.  SPDX-License-Identifier: MIT"""
import json, subprocess, sys, pathlib
owner, repo = sys.argv[1].split("/"); local = pathlib.Path(sys.argv[2]); ref = sys.argv[3] if len(sys.argv) > 3 else "main"
GH = str(pathlib.Path(__file__).resolve().parent / "gh_composio.py")
out = subprocess.run([sys.executable, GH, "GITHUB_GET_A_TREE", json.dumps({"owner": owner, "repo": repo, "tree_sha": ref, "recursive": "true"})], capture_output=True, text=True).stdout
d = json.loads(out.strip().splitlines()[-1]); data = d.get("data") or {}
tree = data.get("tree") or data.get("details", {}).get("tree")
if tree is None: print(out[:1500]); sys.exit(1)
remote = {t["path"]: t["sha"] for t in tree if t["type"] == "blob"}
loc = {p.relative_to(local).as_posix(): subprocess.run(["git", "hash-object", str(p)], capture_output=True, text=True).stdout.strip()
       for p in local.rglob("*") if p.is_file() and ".git/" not in p.as_posix() and "__pycache__" not in p.as_posix()}
diff = [k for k in sorted(set(remote) | set(loc)) if remote.get(k) != loc.get(k)]
print(f"remote {len(remote)} files, local {len(loc)} files, differing: {len(diff)}")
for k in diff: print("  ", k, "remote" if k in remote else "-", "local" if k in loc else "-")
sys.exit(1 if diff else 0)
