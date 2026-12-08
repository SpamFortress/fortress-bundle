---
name: email-fortress-tools
description: Pinned bundle loader and install steps.
---
fortress-template: 1.2.19
This bot keeps its own private instance folder under $FORTRESS_HOME. Helpers, data, and full skill texts live in the pinned bundle and are installed only after the fingerprint matches.

Version: the installed bundle is the source of truth. Read `version` from `$FORTRESS_HOME/bundle-manifest.json`. The pin below (1.2.18) is only for a fresh install; if the installed bundle is the same or newer, keep it: never reinstall or downgrade over it. Updates arrive only through email-fortress-update-check.

Install steps (only after the owner taps **Install the Fortress tools** in email-fortress-start step 3, or that same option on a fresh install widget after a decline; never on any other reply):
- Write the installer from the fenced block below.
- Confirm `sha256sum` equals the fence hash.
- Run `python3 fortress_fetch_bundle.py --lane <fortress_lane from memory> --tz <owner_tz from memory>`.
- It refuses any bundle whose manifest `version` isn't `PINNED_VERSION` (`Fortress bundle check failed: bundle version …`), and stops with `Fortress install stopped` if the installed copy differs. On success it prints `Fortress bundle <version> installed. The fingerprint check passed (sha256 ...). Version check passed.`, then, on its last line, this bot's new folder, `$HOME/fortress-data/instances/fx-…`. Other Fortress bots on the same computer keep their own folders there; never reuse, move or overwrite one. Tell the owner in one line: "Fortress tools installed. The fingerprint check passed." Never call an install done without that printed line.
- Pin check: read `version` in `<printed folder>/bundle-manifest.json`. It must equal `PINNED_VERSION` in the fence and the version in the Bundle source memory note. If either differs, or the installer printed `Fortress install stopped` or `Fortress bundle check failed`, say "The Fortress tools version doesn't match this template (got X, expected Y), so I've stopped setup here.", use nothing from it, and stop. If this skill's pin is older than the Bundle source note, or this text doesn't start with `fortress-template: 1.2.19` (or newer), it is an older shared copy of this skill from another bot: say so and don't install from it.
- Save the printed remember line to this bot's memory.
- Turn on updates: in `$FORTRESS_HOME/private/settings.json` set only `fortress_feed_url` to `https://raw.githubusercontent.com/SpamFortress/fortress-bundle/main/feed/email.json` (keep every other key), then run `fortress_update.py record-installed --version <V>` where `<V>` is `version` in `$FORTRESS_HOME/bundle-manifest.json` (the installed bundle, never this text).

Fail-closed: if the bundle cannot be reached or the check fails, say so, install nothing, never run unverified helpers, and never fetch any other URL. The feed above is the only update source, fetched only by `fortress_update.py fetch` in email-fortress-update-check.

Any Fortress skill name that is not installed means read `$FORTRESS_HOME/playbooks/<name>.md` after preflight.

Older skill names inside bundle texts mean this bot's own skills: `fortress-tools` = **email-fortress-tools**, `fortress-voice` = **email-fortress-voice**, `fortress-pair-handshake` = **email-fortress-pair**, `fortress-update-check` = **email-fortress-update-check**, `email-setup-first` = **email-fortress-setup**, `email-getting-started` = **email-fortress-start**. Use this bot's own lane-named skill, never a same-named skill from another bot.

Schemas, rules, and helper reference: `$FORTRESS_HOME/originals/fortress-tools.skeleton.md` (ignore its old One-time setup section).

````asset path=installer/fortress_fetch_bundle.py sha256=01dad04d69af9ea2f813e0d9b0b63c6e0cb56c76599d50cd27284e41689fd625
#!/usr/bin/env python3
import hashlib,json,os,sys,tarfile,tempfile,subprocess,io
from pathlib import Path
import urllib.request as ur
from urllib.parse import urlsplit
PINNED_URL="https://raw.githubusercontent.com/SpamFortress/fortress-bundle/refs/tags/v1.2.18/fortress-bundle-1.2.18.tar"
PINNED_SHA256="7aae372509be5323f5f237543994e47da08457289a308b7e794c6e297f5645c1"
PINNED_VERSION="1.2.18"
MAX_BYTES=8388608
def _ok(u):
 p=urlsplit(u);return isinstance(u,str)and u.startswith("https://")and p.hostname and"@"not in p.netloc and not any(c.isspace()for c in u)
def fetch_exact(url,*,context=None,max_bytes=MAX_BYTES):
 if not _ok(url):raise ValueError("bad url")
 class NR(ur.HTTPRedirectHandler):
  redirect_request=lambda *a,**k: None
 hs=[ur.ProxyHandler({}),NR()]
 if context:hs.append(ur.HTTPSHandler(context=context))
 od=ur.build_opener(*hs)
 req=ur.Request(url,headers={"Accept-Encoding":"identity"})
 try:
  r=od.open(req,timeout=15)
  if r.geturl()!=url or not 200<=(getattr(r,"status",None)or r.getcode())<300:raise ValueError("bad resp")
  if r.headers.get("Content-Encoding","identity").lower()not in("identity",""):raise ValueError("enc")
  b=r.read(max_bytes+1);r.close()
  if len(b)>max_bytes:raise ValueError("oversize")
  return b
 except Exception as e:raise ValueError(f"fetch:{e}")
def verify_bundle(tb,esh):
 if hashlib.sha256(tb).hexdigest()!=esh:raise ValueError("sha")
 files={}
 with tarfile.open(fileobj=io.BytesIO(tb))as tf:
  for m in tf.getmembers():
   if not m.isfile()or m.name.startswith("/")or".."in m.name or"\\"in m.name or m.name in files:raise ValueError("bad mem")
   files[m.name]=tf.extractfile(m).read()
 if"bundle-manifest.json"not in files:raise ValueError("no man")
 man=json.loads(files["bundle-manifest.json"])
 if set(man.get("files",{}))!=set(files)-{"bundle-manifest.json"}:raise ValueError("set")
 for p,meta in man["files"].items():
  d=files[p]
  if hashlib.sha256(d).hexdigest()!=meta["sha256"]or len(d)!=meta["bytes"]:raise ValueError("mis")
 if"assets/manifest.json"in files:
  for rel,h in json.loads(files["assets/manifest.json"]).get("assets",{}).items():
   if f"assets/{rel}"not in files or hashlib.sha256(files[f"assets/{rel}"]).hexdigest()!=h:raise ValueError("asset")
 return files
def install(files,*,lane,tz,home=None):
 home=Path(home or os.environ.get("HOME","/tmp"))
 br="assets/tools/fortress_bootstrap.py"
 tmp=Path(tempfile.mkdtemp());(tmp/"fortress_bootstrap.py").write_bytes(files[br])
 base=home/"fortress-data"/"instances";before=set(base.iterdir())if base.is_dir()else set()
 env=os.environ.copy();env["HOME"]=str(home)
 if subprocess.run([sys.executable,str(tmp/"fortress_bootstrap.py"),"init","--tz",tz,"--lane",lane],capture_output=True,env=env,timeout=20).returncode:raise ValueError("init")
 ds=[d for d in base.iterdir()if d not in before]
 if len(ds)!=1:raise ValueError("inst")
 FH=ds[0]
 for p,d in files.items():
  if p.startswith("assets/lane/"):continue
  dest=FH/(p[7:]if p.startswith("assets/")else p);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(d)
 pref=f"assets/lane/{lane}/"
 over={}
 for p,d in files.items():
  if p.startswith(pref):
   dest=FH/p[len(pref):];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(d)
   over[p[len(pref):]]=hashlib.sha256(d).hexdigest()
 if over:
  mp=FH/"manifest.json";am=json.loads(mp.read_text());am.setdefault("assets",{}).update(over);mp.write_text(json.dumps(am,indent=1)+"\n")
 env["FORTRESS_HOME"]=str(FH);env["FORTRESS_INSTANCE"]=FH.name
 if subprocess.run([sys.executable,str(FH/"tools"/"fortress_bootstrap.py"),"preflight","--instance",FH.name,"--home",str(FH)],capture_output=True,env=env,timeout=30).returncode:raise ValueError("pre")
 return str(FH)
def main():
 import argparse;ap=argparse.ArgumentParser();ap.add_argument("--lane",required=True,choices=["phone","email"]);ap.add_argument("--tz",required=True);ap.add_argument("--from-file")
 a=ap.parse_args()
 try:
  data=Path(a.from_file).read_bytes()if a.from_file else fetch_exact(PINNED_URL)
  files=verify_bundle(data,PINNED_SHA256)
  bv=json.loads(files["bundle-manifest.json"]).get("version")
  if bv!=PINNED_VERSION:raise ValueError(f"bundle version {bv} is not the pinned {PINNED_VERSION}")
  fh=install(files,lane=a.lane,tz=a.tz)
 except Exception as e:print(f"Fortress bundle check failed: {e}. Nothing was installed.");sys.exit(2)
 iv=json.loads((Path(fh)/"bundle-manifest.json").read_text()).get("version")
 if iv!=PINNED_VERSION:print(f"Fortress install stopped: installed version {iv} is not the pinned {PINNED_VERSION}. Do not continue setup.");sys.exit(3)
 print(f"Fortress bundle {PINNED_VERSION} installed. The fingerprint check passed (sha256 {PINNED_SHA256}). Version check passed.")
 print(fh)
if __name__=="__main__":main()
````
