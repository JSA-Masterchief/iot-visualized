"""Rewrite the README's count line and parts table from components/*/component.json.

    python tools/readme_sync.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_site import CAT  # category -> plural label, in display order

BASE = "https://jsa-masterchief.github.io/iot-visualized"


def main():
    comps = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "components").glob("*/component.json"))]
    n_pins = sum(len(c["pins"]) for c in comps)
    n_wires = sum(len(c.get("wiring", [])) for c in comps)
    n_src = sum(len(c["sources"]) for c in comps)
    stats = f"**{len(comps)} parts, {n_pins} pins explained, {n_wires} wires checked, {n_src} sources cited.**"

    rows = ["| | Parts |", "|---|---|"]
    for cat, label in CAT.items():
        group = sorted((c for c in comps if c["category"] == cat), key=lambda c: c["name"].lower())
        if group:
            links = ", ".join(f"[{c['name']}]({BASE}/components/{c['id']}/)" for c in group)
            rows.append(f"| **{label}** ({len(group)}) | {links} |")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"\*\*\d+ parts, \d+ pins explained, \d+ wires checked, \d+ sources cited\.\*\*", stats, text, count=1)
    text = re.sub(r"\| \| Parts \|\n\|---\|---\|\n(?:\|.*\|\n)+", "\n".join(rows) + "\n", text, count=1)
    readme.write_text(text, encoding="utf-8")
    print(stats)


if __name__ == "__main__":
    main()
