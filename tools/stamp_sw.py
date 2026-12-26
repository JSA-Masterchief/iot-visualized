"""Stamp the service worker for a release: write site/precache.json and put a content hash of the app shell into site/sw.js.

    python tools/stamp_sw.py

Called at the end of tools/build_site.py. Browsers only install a new service worker when sw.js changes byte for byte, so the version
line below changes whenever any shell file does; the old caches are then deleted by the new worker (see site/sw.js).

precache.json
  core   files cached when the worker installs (pages, scripts, styles, the parts/projects indexes). Small.
  extra  vendor libraries and the rest of what the Builder and simulator load; fetched by "Download for offline use" and cached as they are used.
  big    the in-browser compiler (site/avrc): size and a short hash per file, so a changed file replaces its cached copy.
"""
import hashlib, json, re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
SHELL_PAGES = ["", "build/", "parts/", "projects/", "plan/", "compat/", "embed/"]
SHELL_DATA = ["manifest.webmanifest", "api/parts.json", "api/projects.json", "api/boards.json", "api/wokwi.json", "sim/index.json", "parts/search.json"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    core, extra, big = [], [], {}
    for p in SHELL_PAGES:
        if (SITE / p / "index.html").exists():
            core.append(p)
    for p in SHELL_DATA:
        if (SITE / p).exists():
            core.append(p)
    for f in sorted((SITE / "assets").rglob("*")):
        if not f.is_file() or f.suffix not in (".js", ".css", ".svg", ".png", ".webmanifest", ".txt", ".gif", ".cur"):
            continue
        r = f.relative_to(SITE).as_posix()
        if r == "assets/og.png":
            continue
        (extra if r.startswith("assets/vendor/") else core).append(r)
    extra = [{"u": u, "s": (SITE / u).stat().st_size} for u in extra]
    for f in sorted((SITE / "avrc").rglob("*")):
        if f.is_file() and f.suffix not in (".md", ".txt"):
            big[f.relative_to(SITE).as_posix()] = {"s": f.stat().st_size, "h": sha(f)[:12]}
    h = hashlib.sha256()
    for u in core + [e["u"] for e in extra]:
        h.update(u.encode())
        # page text and data files change with every content rebuild and are served network-first anyway: only code and styles set the version
        if u == "" or u.endswith("/") or u.startswith(("api/", "sim/", "parts/")):
            continue
        h.update(sha(SITE / u).encode())
    sw = SITE / "sw.js"
    text = sw.read_text(encoding="utf-8")
    body = re.sub(r"const VERSION = '[^']*';", "const VERSION = '';", text)
    h.update(body.encode())
    version = h.hexdigest()[:10]
    sw.write_text(re.sub(r"const VERSION = '[^']*';", f"const VERSION = '{version}';", text), encoding="utf-8")
    (SITE / "precache.json").write_text(json.dumps({"version": version, "core": core, "extra": extra, "big": big}, separators=(",", ":")), encoding="utf-8")
    print(f"stamp_sw: version {version}, {len(core)} core files, {len(extra)} extra, {len(big)} compiler files")
    return version


if __name__ == "__main__":
    main()
