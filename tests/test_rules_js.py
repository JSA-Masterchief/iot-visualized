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

    def test_pin_advice_matches(self):
        """Chip-fact advice (strapping, flash, ADC2 + Wi-Fi ...) is the same in Python and in the browser, on every wire
        and on every signal kind of part pin wired to every trapped pin of the five test boards plus the ESP32 family."""
        boards = [self.comps[b] for b in BOARDS + ["esp32-c3-devkitm-1", "lolin-d1-mini", "esp32-s3-devkitc-1", "arduino-nano"] if b in self.comps]
        cases, want = [], []
        spins = [{"id": f"p_{k}", "name": f"P {k}", "kind": k, "text": txt} for k in
                 ("sig_in", "sig_out", "io", "anode", "cathode", "lead", "gnd", "power") for txt in ("A digital pin.", "An analog output.")]
        for b in boards:
            for bp in b["pins"]:
                if not bp.get("traps"):
                    continue
                for sp in spins:
                    cases.append({"spin": sp, "board": {k: b.get(k) for k in ("name", "interfaces")}, "bpin": bp, "w": {}})
                    want.append(check.pin_advice(sp, b, bp, {}))
        self.assertGreater(len(cases), 200)
        self.assertTrue(any(want), "no advice produced at all: the chip facts are not reaching the pins")
        got = self.run_js("console.log(JSON.stringify(P.map(x => R.pinAdvice(x.spin, x.board, x.bpin, x.w))));", cases)
        diff = [i for i, (a, b) in enumerate(zip(want, got)) if a != b]
        self.assertEqual(diff, [], f"{len(diff)} pin advice lists disagree, e.g. {[(cases[i]['bpin']['name'], want[diff[0]], got[diff[0]]) for i in diff[:1]]}")

    def test_links_match(self):
        """checkLink (part pin to part pin, used by the Circuit Builder) answers like tools/check.py check_link for every pair of
        pin kinds in the data, with and without a series resistor, and with each supply voltage known or not."""
        kinds = {}
        for c in self.comps.values():
            for p in c["pins"]:
                key = (p["kind"], p.get("volts"), tuple(p["accepts"]) if p.get("accepts") else None, p.get("drives_v"), p.get("min_high_v"))
                kinds.setdefault(key, {"id": p["id"], "name": p["name"], **{k: p[k] for k in ("kind", "volts", "accepts", "drives_v", "min_high_v") if k in p}})
        pins = list(kinds.values())
        self.assertGreater(len(pins), 40)
        cases, want = [], []
        for i, a in enumerate(pins):
            for b in pins[i:]:
                for via in (None, "220 Ohm"):
                    for va, vb in ((None, None), (3.3, 5.0)):
                        w = {"via": via} if via else {}
                        cases.append({"a": a, "b": b, "w": w, "va": va, "vb": vb})
                        want.append(check.check_link(a, b, w, va, vb))
        got = self.run_js("console.log(JSON.stringify(P.map(x => R.checkLink(x.a, x.b, x.w, x.va, x.vb))));", cases)
        diff = [i for i, (x, y) in enumerate(zip(want, got)) if x != y]
        self.assertEqual(diff, [], f"{len(diff)} link checks disagree, e.g. {[(cases[i]['a']['name'], cases[i]['b']['name'], want[i], got[i]) for i in diff[:2]]}")

    def _members(self, label, cid, pid):
        c = self.comps[cid]
        pin = next(p for p in c["pins"] if p["id"] == pid)
        return {"label": label, "part": {k: c.get(k) for k in ("id", "name", "category", "interfaces", "logic_v", "max_input_v", "specs")}, "pin": pin}

    def test_net_rules_match(self):
        """netRules (browser) == net_rules (tools/check.py): on every project's nets, and on made-up nets with two I2C devices on
        one bus, several outputs on one net and supply nets loaded with many parts."""
        nets = []
        for pid, pj in check.load_projects().items():
            nets += check.project_nets(pj, self.comps)
        i2c = [c for c in self.comps.values() if check.i2c_address(c["specs"]) and any(check.i2c_role(p) == "sda" for p in c["pins"])]
        self.assertGreater(len(i2c), 30)
        scl = lambda c: next(p["id"] for p in c["pins"] if check.i2c_role(p) == "scl")
        sda = lambda c: next(p["id"] for p in c["pins"] if check.i2c_role(p) == "sda")
        boards = [self.comps[b] for b in BOARDS if b in self.comps]
        for k, a in enumerate(i2c):
            for b in i2c[k: k + 6]:
                for bd in boards[:2]:
                    bsda = next(p["id"] for p in bd["pins"] if check.i2c_role(p) == "sda")
                    nets.append({"name": "SDA", "volts": None, "pullupV": [3.3] if (k % 3 == 0) else [], "members": [
                        self._members("Board", bd["id"], bsda), self._members("A", a["id"], sda(a)), self._members("B" if b is not a else "A2", b["id"], sda(b))]})
        outs = [c for c in self.comps.values() if any(p["kind"] == "sig_out" for p in c["pins"])][:40]
        for k, a in enumerate(outs):
            for b in outs[k: k + 4]:
                pa = next(p["id"] for p in a["pins"] if p["kind"] == "sig_out"); pb = next(p["id"] for p in b["pins"] if p["kind"] == "sig_out")
                nets.append({"name": "N1", "volts": None, "pullupV": [], "members": [self._members("A", a["id"], pa), self._members("B" if b is not a else "A2", b["id"], pb)]})
        loads = [c for c in self.comps.values() if check.part_current(c["specs"]) and any(p["kind"] == "power" and p.get("accepts") for p in c["pins"])]
        self.assertGreater(len(loads), 20)
        for bd in boards:
            for sp in [p for p in bd["pins"] if p["kind"] == "power" and not p.get("accepts") and p.get("volts")]:
                mem = [self._members("Board", bd["id"], sp["id"])]
                for n_load in (1, 4, 30):
                    use = [l for l in loads if any(p["kind"] == "power" and p.get("accepts") for p in l["pins"])][:n_load]
                    nets.append({"name": sp["name"], "volts": sp["volts"], "pullupV": [], "members": mem + [
                        self._members(f"L{j}", l["id"], next(p["id"] for p in l["pins"] if p["kind"] == "power" and p.get("accepts"))) for j, l in enumerate(use)]})
        want = [check.net_rules(n) for n in nets]
        self.assertGreater(sum(len(w) for w in want), 100, "the net rules never fired on the test nets")
        for sev in ("error", "warn", "info"):
            self.assertTrue(any(r["sev"] == sev for w in want for r in w), f"no {sev} produced by the test nets")
        got = self.run_js("console.log(JSON.stringify(P.map(n => R.netRules(n))));", nets)
        diff = [i for i, (a, b) in enumerate(zip(want, got)) if a != b]
        self.assertEqual(diff, [], f"{len(diff)} nets disagree, e.g. {[(want[i], got[i]) for i in diff[:1]]}")

    def test_net_rule_parsers_match(self):
        """The text parsers behind the net rules (I2C address, current, supply limit) agree on every part and board pin."""
        specs = [c["specs"] for c in self.comps.values()]
        texts = [p["text"] for c in self.comps.values() if c["category"] == "board" for p in c["pins"] if p["kind"] == "power"]
        pins = [p for c in self.comps.values() for p in c["pins"]]
        want = {"addr": [check.i2c_address(s) for s in specs], "cur": [check.part_current(s) for s in specs],
                "lim": [check.supply_limit(t) for t in texts], "role": [check.i2c_role(p) for p in pins]}
        got = self.run_js("console.log(JSON.stringify({ addr: P.specs.map(R.i2cAddress), cur: P.specs.map(R.partCurrent), lim: P.texts.map(R.supplyLimit), role: P.pins.map(R.i2cRole) }));",
                          {"specs": specs, "texts": texts, "pins": pins})
        for k in want:
            self.assertEqual(want[k], got[k], f"{k} parsers disagree")
        self.assertTrue(any(want["addr"]) and any(want["cur"]) and any(x is not None for x in want["lim"]))

    def test_chip_facts_reach_the_pins(self):
        c = self.comps["esp32-devkitc"]
        pins = {p["name"]: p for p in c["pins"]}
        self.assertIn("strap", [t["kind"] for t in pins["IO12"]["traps"]])
        self.assertIn("adc_wifi", [t["kind"] for t in pins["IO25"]["traps"]])
        self.assertIn("input_only", [t["kind"] for t in pins["IO34"]["traps"]])
        self.assertIn("flash", [t["kind"] for t in pins["SD0"]["traps"]])


if __name__ == "__main__":
    unittest.main()
