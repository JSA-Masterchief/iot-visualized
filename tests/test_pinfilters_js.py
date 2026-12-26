"""The pin-filter flags rendered into the static pin guides (tools/guides.py pin_flags) equal those computed in the browser
(site/assets/pinfilters.js, used by the planner) for every pin of every board. Runs only when Node.js is installed."""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_site, check, guides  # noqa: E402

NODE = shutil.which("node")
JS = """
import { pinFlags, boardFilters } from './pinfilters.js';
import fs from 'fs';
const boards = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), out = {};
for (const b of boards) { out[b.id] = { pins: Object.fromEntries(b.pins.map(p => [p.id, (pinFlags(p, b) || {}).flags || null])), filters: boardFilters(b).map(f => f.flag) }; }
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(NODE, "Node.js not installed")
class PinFilters(unittest.TestCase):
    def test_same_flags_as_python(self):
        comps = list(check.load_all().values())
        for c in comps:
            build_site.merge_caps(c)
        boards = [c for c in comps if c["category"] == "board" and c.get("_chip")]
        guides.S.clear(); guides.S.update(an={})
        slim = [{"id": b["id"], "logic_v": b.get("logic_v"), "pins": [dict(p, traps=[{k: t[k] for k in ("kind", "sev", "title")} for t in p.get("traps", [])]) for p in b["pins"]]} for b in boards]
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(ROOT / "site" / "assets" / "pinfilters.js", Path(d) / "pinfilters.mjs")
            (Path(d) / "pinfilters.js").write_text((ROOT / "site" / "assets" / "pinfilters.js").read_text(encoding="utf-8"), encoding="utf-8")
            (Path(d) / "package.json").write_text('{"type":"module"}', encoding="utf-8")
            (Path(d) / "run.mjs").write_text(JS, encoding="utf-8")
            (Path(d) / "b.json").write_text(json.dumps(slim), encoding="utf-8")
            r = subprocess.run([NODE, str(Path(d) / "run.mjs"), str(Path(d) / "b.json")], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            js = json.loads(r.stdout)
        self.assertGreater(len(boards), 50)
        for b in boards:
            an = guides.analyse(b)
            py = {x["p"]["id"]: guides.pin_flags(b, x) for x in an["pins"]}
            self.assertEqual(set(py), {k for k, v in js[b["id"]]["pins"].items() if v is not None}, b["id"])
            for pid, flags in py.items():
                self.assertEqual(flags, js[b["id"]]["pins"][pid], (b["id"], pid))
            self.assertEqual([f[0] for f in guides.board_filters(b, an)], js[b["id"]]["filters"], b["id"])


if __name__ == "__main__":
    unittest.main()
