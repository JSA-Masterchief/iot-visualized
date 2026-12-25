"""Download the Adafruit Eagle .brd files that the Adafruit generators read, and verify them.

The generators (batch_adaboards_1.py, batch_adafruit_2..5.py, batch_adaretry_*.py, batch_breakouts.py,
batch_adadev_1.py, batch_samd_1.py, batch_nrf_1.py) parse Adafruit's published Eagle boards for the exact
board outline, holes and header pads. The files are not stored in this repository (about 25 MB of
binaries); tools/gen/eagle_sources.json pins every one to an upstream repository, a commit and a SHA-256.

    python tools/gen/fetch_eagle.py                 fetch everything, verify, print the generator commands
    python tools/gen/fetch_eagle.py --only batch_samd_1 batch_nrf_1
    python tools/gen/fetch_eagle.py --check         verify what is already in .cache/eagle, download nothing
    python tools/gen/fetch_eagle.py --commands      only print the commands

Files land in .cache/eagle/<generator>/arg<N>/<path>, which is git-ignored. A file whose SHA-256 differs from
the manifest is deleted and reported: it is never silently accepted. Needs only the standard library.
"""
import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "eagle_sources.json"
CACHE = ROOT / ".cache" / "eagle"


def load():
    return json.loads(MANIFEST.read_text(encoding="utf8"))


def local_path(gen, f):
    return CACHE / gen / f"arg{f['slot']}" / f["file"]


def raw_url(f):
    return "https://raw.githubusercontent.com/{o}/{r}/{c}/{p}".format(
        o=f["owner"], r=f["repo"], c=f["commit"], p=urllib.parse.quote(f["repo_path"]))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_one(f, dest):
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(raw_url(f), headers={"User-Agent": "iot-visualized-fetch-eagle"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if hashlib.sha256(data).hexdigest() != f["sha256"] or len(data) != f["size"]:
                raise ValueError("sha256/size mismatch (upstream commit content changed?)")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return None
        except (urllib.error.URLError, OSError, ValueError) as e:
            last = e
            if isinstance(e, urllib.error.HTTPError) and e.code in (404, 403):
                break
            time.sleep(1.5 * (attempt + 1))
    return str(last)


def arg_paths(man, gen):
    """The generator's arguments as absolute paths."""
    out = []
    for slot in man["generators"][gen]["args"]:
        p = CACHE / gen / f"arg{slot['slot']}"
        out.append(str(p / slot["file"] if slot["kind"] == "file" else p))
    return out


def command_lines(man, gens):
    out = []
    for gen in gens:
        rel = [Path("..", "..", ".cache", "eagle", gen, Path(a).relative_to(CACHE / gen)).as_posix()
               for a in arg_paths(man, gen)]
        out.append("cd tools/gen && python %s.py %s" % (gen, " ".join(rel)))
    return out


def run(only=None, check=False, commands=False):
    man = load()
    gens = [g for g in man["generators"] if not only or g in only]
    bad = []
    if not commands:
        for gen in gens:
            files = man["generators"][gen]["files"]
            n_dl = n_ok = 0
            for f in files:
                dest = local_path(gen, f)
                if dest.exists() and dest.stat().st_size == f["size"] and sha256(dest) == f["sha256"]:
                    n_ok += 1
                    continue
                if dest.exists():
                    dest.unlink()
                if check:
                    bad.append((gen, f["file"], "missing or wrong sha256"))
                    continue
                err = fetch_one(f, dest)
                if err:
                    bad.append((gen, f["file"], err))
                else:
                    n_dl += 1
            print(f"{gen}: {len(files)} files, {n_ok} already cached, {n_dl} downloaded")
    for gen, name, err in bad:
        print(f"FAILED {gen}: {name}: {err}", file=sys.stderr)
    if not bad:
        print("\nRun these (from the repository root) to regenerate the parts:\n")
        for line in command_lines(man, gens):
            print("  " + line)
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*", help="generator names, e.g. batch_samd_1")
    ap.add_argument("--check", action="store_true", help="verify only, no downloads")
    ap.add_argument("--commands", action="store_true", help="only print the generator commands")
    a = ap.parse_args()
    sys.exit(run(a.only, a.check, a.commands))
