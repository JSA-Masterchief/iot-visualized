"""Refresh data/contributors.json from git history: GitHub handles only, never emails.

A handle comes from a GitHub noreply address (<id>+<handle>@users.noreply.github.com) or, failing that, from an author name that is
already shaped like a handle (no spaces). Everyone else is skipped, so no personal name or address reaches the site.
The maintainer keeps the 'role' text by hand; this script preserves it. Usage: python tools/contributors.py
The contributors page (tools/guides.py) also credits people named in a part's or project's optional 'contributor' field."""
import collections, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "contributors.json"
HANDLE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
NOREPLY = re.compile(r"^(?:\d+\+)?([A-Za-z0-9-]+)@users\.noreply\.github\.com$")


def main():
    log = subprocess.run(["git", "log", "--format=%an\t%ae"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    counts = collections.Counter()
    for line in log.splitlines():
        name, _, email = line.partition("\t")
        m = NOREPLY.match(email.strip())
        h = m.group(1) if m else (name.strip() if HANDLE.match(name.strip()) else None)
        if h and not h.endswith("[bot]"):
            counts[h] += 1
    old = {e["handle"]: e for e in json.loads(OUT.read_text(encoding="utf-8"))} if OUT.exists() else {}
    rows = [{"handle": h, "role": old.get(h, {}).get("role", ""), "commits": n} for h, n in counts.most_common()]
    OUT.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print(f"{len(rows)} contributor(s) written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
