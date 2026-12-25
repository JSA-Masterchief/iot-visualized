"""site/assets/rules.js must give the same answers as the Python checker it mirrors.

Runs only when Node.js is installed (it is on GitHub's Ubuntu runners).
"""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_site, check  # noqa: E402

NODE = shutil.which("node")
BOARDS = ["arduino-uno-r3", "esp32-devkitc", "raspberry-pi-pico", "arduino-nano-every", "lolin-s2-mini"]


@unittest.skipUnless(NODE, "Node.js not installed")
class RulesMatchPython(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.comps = check.load_all()

    def run_js(self, script, payload):
        with tempfile.TemporaryDirectory() as d:
            data = Path(d) / "in.json"
            data.write_text(json.dumps(payload), encoding="utf-8")
            js = Path(d) / "run.mjs"
            shutil.copy(ROOT / "site" / "assets" / "rules.js", Path(d) / "rules.mjs")   # .mjs so Node loads it as a module
            js.write_text("import * as R from './rules.mjs';\nimport fs from 'fs';\n"
                          f"const P = JSON.parse(fs.readFileSync({json.dumps(str(data))}, 'utf8'));\n{script}", encoding="utf-8")
            r = subprocess.run([NODE, str(js)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            return json.loads(r.stdout)

    def test_compat_matches(self):
        boards = [self.comps[b] for b in BOARDS if b in self.comps]
        parts = [c for c in self.comps.values() if c["category"] != "board"]
        want = {}
        for c in parts:
            for b, probs, _ in build_site.compat(c, boards):
                want[f"{c['id']}|{b['id']}"] = len(probs)
        got = self.run_js("const out = {};\nfor (const c of P.parts) for (const b of P.boards) "
                          "out[c.id + '|' + b.id] = R.compat(c, b).probs.length;\nconsole.log(JSON.stringify(out));",
                          {"parts": parts, "boards": boards})
        diff = [k for k in want if want[k] != got.get(k)]
        self.assertEqual(diff, [], f"{len(diff)} part/board pairs disagree, e.g. {diff[:5]}")

    def test_wires_match(self):
        cases, want = [], []
        for cid, c in self.comps.items():
            pins = {p["id"]: p for p in c["pins"]}
            sv = check.supply_of(c, self.comps)
            for w in (c.get("wiring") or []):
                bid, _, bp = w["to"].partition(":")
                b = self.comps.get(bid)
                q = next((q for q in (b or {}).get("pins", []) if q["id"] == bp), None)
                if not (b and q and w["pin"] in pins):
                    continue
                ww = dict(w, supply_v=sv)
                cases.append({"src": c["id"], "spin": pins[w["pin"]], "board": {k: b.get(k) for k in ("name", "max_input_v", "logic_v")},
                              "bpin": q, "w": ww})
                want.append(len(check.check_wire(c, pins[w["pin"]], b, q, ww)))
        got = self.run_js("console.log(JSON.stringify(P.map(x => R.checkWire(x.src, x.spin, x.board, x.bpin, x.w).length)));", cases)
        diff = [i for i, (a, b) in enumerate(zip(want, got)) if a != b]
        self.assertEqual(diff, [], f"{len(diff)} wires disagree, e.g. {[cases[i]['src'] for i in diff[:5]]}")


if __name__ == "__main__":
    unittest.main()
