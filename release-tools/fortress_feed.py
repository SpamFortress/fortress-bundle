#!/usr/bin/env python3
"""Fortress full-feed builder and completeness check (1.2.16+).

  build --repo DIR --version X.Y.Z --from-min A.B.C   write feed/phone.json and feed/email.json
  check --repo DIR                                     CI gate: exit 1 if any file that changed between a supported
                                                       base release and the feed's release is missing, stale or extra

Why: feeds up to 1.2.15 were hand-listed (whats-new and a few data files), so tools/ and playbooks/ changes never reached
owners who update with Apply. A full feed carries every installed file that differs between ANY released bundle in
[from_min, version) and the new bundle, per lane (lane overlays applied the way the installer applies them):
  patches        data/ and tools/ files (kinds data/tool; every Fortress updater since 1.2.10 can apply these).
                 tools/fortress_update.py goes LAST, so an older updater writes the new helper at the very end.
  extra_patches  playbooks/, originals/ and bundle-manifest.json (kind file). Older updaters ignore this key; it is still
                 covered by the manifest hash the owner approves, and the 1.2.16 helper finishes it from the sealed plan.
  release        {version, bundle_manifest_sha256}: every file patch must equal the file in that bundle manifest.
  skill patches  optional (required:false) lane skills from skills/<lane>-fortress-tools/SKILL.md and (1.2.18+)
                 skills/<lane>-fortress-start/SKILL.md, so Apply also refreshes the start guide in the owner's shared library.
"""
import argparse, hashlib, io, json, re, sys, tarfile
from pathlib import Path
LANES = ("phone", "email")
RAW = "https://raw.githubusercontent.com/SpamFortress/fortress-bundle/main/feed/{lane}.json"
MAX_PATCHES, MAX_BODY, MAX_FEED = 200, 2 * 1024 * 1024, 8 * 1024 * 1024
TRACKED = ("data/", "tools/")
def sha(b): return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()
def vt(v): return tuple(int(x) for x in v.split("."))
def tar_files(path):
    with tarfile.open(path) as tf:
        return {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
def installed_view(files, lane):
    """Exactly what fortress_fetch_bundle.install() writes under FORTRESS_HOME (manifest.json excluded: it is the
    installed asset manifest, kept by the updater entry by entry)."""
    out = {}
    for p, d in files.items():
        if p.startswith("assets/lane/"): continue
        out[p[7:] if p.startswith("assets/") else p] = d
    pre = f"assets/lane/{lane}/"
    for p, d in files.items():
        if p.startswith(pre): out[p[len(pre):]] = d
    out.pop("manifest.json", None)
    return out
def releases(repo):
    out = {}
    for t in repo.glob("fortress-bundle-*.tar"):
        v = t.name[len("fortress-bundle-"):-4]
        if not re.fullmatch(r"\d+\.\d+\.\d+", v): continue
        want = (repo / (t.name + ".sha256")).read_text().split()[0]
        got = sha(t.read_bytes())
        if got != want: raise SystemExit(f"{t.name}: sha256 {got} != published {want}")
        out[v] = t
    return out
def changed_targets(repo, version, from_min, lane):
    rel = releases(repo)
    if version not in rel: raise SystemExit(f"no fortress-bundle-{version}.tar in repo")
    new = installed_view(tar_files(rel[version]), lane)
    bases = sorted((v for v in rel if vt(from_min) <= vt(v) < vt(version)), key=vt)
    if from_min not in rel: raise SystemExit(f"from_min {from_min} is not a released tar in the repo")
    changed, removed = set(), set()
    for b in bases:
        old = installed_view(tar_files(rel[b]), lane)
        removed |= {p for p in old if p not in new}
        changed |= {p for p in new if old.get(p) != new[p]}
    return new, bases, changed, removed
def build(repo, version, from_min):
    bm_bytes = tar_files(releases(repo)[version])["bundle-manifest.json"]
    for lane in LANES:
        new, bases, changed, removed = changed_targets(repo, version, from_min, lane)
        if removed: raise SystemExit(f"{lane}: files removed since a base release (updater cannot delete): {sorted(removed)}")
        tracked = sorted(p for p in changed if p.startswith(TRACKED))
        tracked.sort(key=lambda p: (p == "tools/fortress_update.py", p))
        extra = sorted((p for p in changed if not p.startswith(TRACKED)), key=lambda p: (p == "bundle-manifest.json", p))
        def body(p):
            try: return new[p].decode("utf-8")
            except UnicodeDecodeError: raise SystemExit(f"{p}: not UTF-8 text; the feed carries text bodies only")
        def pid(p): return f"{version}-" + re.sub(r"[^A-Za-z0-9._-]", "_", p)[:60] + "-" + sha(p)[:8]
        patches = [{"id": pid(p), "kind": "tool" if p.startswith("tools/") else "data", "target": p, "sha256": sha(new[p]), "body": body(p), "required": True} for p in tracked]
        for name in (f"{lane}-fortress-tools", f"{lane}-fortress-start"):
            sk = repo / "skills" / name / "SKILL.md"
            if sk.exists():
                t = sk.read_text()
                patches.append({"id": f"{version}-skill-{name}", "kind": "skill", "target": name, "sha256": sha(t), "body": t, "required": False})
        extras = [{"id": pid(p), "kind": "file", "target": p, "sha256": sha(new[p]), "body": body(p), "required": True} for p in extra]
        feed = {"format": "fortress-patch/1", "lane": lane, "version": version, "from_min": from_min, "source_url": RAW.format(lane=lane),
                "release": {"version": version, "bundle_manifest_sha256": sha(bm_bytes)}, "patches": patches, "extra_patches": extras}
        raw = json.dumps(feed, indent=1, ensure_ascii=False) + "\n"
        (repo / "feed").mkdir(exist_ok=True); (repo / "feed" / f"{lane}.json").write_text(raw)
        print(f"{lane}: bases {bases}; {len(patches)} patches ({sum(1 for p in patches if p['kind']!='skill')} files), {len(extras)} extra files, {len(raw.encode())} bytes")
def check(repo):
    fails = []
    for lane in LANES:
        f = repo / "feed" / f"{lane}.json"
        raw = f.read_bytes(); feed = json.loads(raw)
        v, fm = feed.get("version"), feed.get("from_min")
        if feed.get("source_url") != RAW.format(lane=lane): fails.append(f"{lane}: source_url is not the lane feed URL")
        if feed.get("lane") != lane: fails.append(f"{lane}: lane field wrong")
        new, bases, changed, removed = changed_targets(repo, v, fm, lane)
        if removed: fails.append(f"{lane}: files removed since a base release (updater cannot delete): {sorted(removed)}")
        files = [p for p in feed.get("patches", []) if p.get("kind") != "skill"] + list(feed.get("extra_patches", []))
        by = {p["target"]: p for p in files}
        for p in sorted(changed):
            if p not in by: fails.append(f"{lane}: {p} changed between a base release and {v} but is NOT in the feed")
        for t, p in by.items():
            if t not in new: fails.append(f"{lane}: feed target {t} is not in the {v} bundle")
            elif p["body"].encode() != new[t] or p["sha256"] != sha(new[t]): fails.append(f"{lane}: feed body for {t} is not the {v} file")
        for p in feed.get("patches", []):
            if p.get("kind") == "skill":
                if p.get("required", True): fails.append(f"{lane}: skill patch {p['target']} must be required:false")
            elif not p["target"].startswith(TRACKED) or (p["kind"] == "tool") != p["target"].startswith("tools/"):
                fails.append(f"{lane}: {p['target']} in patches must be data/ (kind data) or tools/ (kind tool)")
        for p in feed.get("extra_patches", []):
            if p["target"].startswith(TRACKED) or p.get("kind") != "file": fails.append(f"{lane}: {p['target']} in extra_patches must be kind file outside data/ and tools/")
        tp = [p["target"] for p in feed.get("patches", []) if p.get("kind") != "skill"]
        if "tools/fortress_update.py" in tp and tp[-1] != "tools/fortress_update.py": fails.append(f"{lane}: tools/fortress_update.py must be the last file patch")
        bm = tar_files(releases(repo)[v])["bundle-manifest.json"]
        if feed.get("extra_patches"):
            if (feed.get("release") or {}).get("bundle_manifest_sha256") != sha(bm) or (feed.get("release") or {}).get("version") != v:
                fails.append(f"{lane}: release block does not pin the {v} bundle manifest")
            if "bundle-manifest.json" not in by: fails.append(f"{lane}: bundle-manifest.json missing from extra_patches")
        n = len(feed.get("patches", [])) + len(feed.get("extra_patches", []))
        if n > MAX_PATCHES: fails.append(f"{lane}: {n} patches > {MAX_PATCHES}")
        if len(raw) > MAX_FEED: fails.append(f"{lane}: feed {len(raw)} bytes > {MAX_FEED}")
        for p in files:
            if len(p["body"].encode()) > MAX_BODY: fails.append(f"{lane}: {p['target']} body > {MAX_BODY}")
        print(f"{lane}: {v} from {fm} (bases {bases}): {len(changed)} changed files, feed carries {len(by)}")
    for x in fails: print("FAIL", x)
    print("FEED COMPLETE: OK" if not fails else f"FEED COMPLETE: {len(fails)} problem(s)")
    return 1 if fails else 0
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["build", "check"]); ap.add_argument("--repo", default=".")
    ap.add_argument("--version"); ap.add_argument("--from-min"); a = ap.parse_args()
    if a.cmd == "build": build(Path(a.repo), a.version, a.from_min)
    else: sys.exit(check(Path(a.repo)))
