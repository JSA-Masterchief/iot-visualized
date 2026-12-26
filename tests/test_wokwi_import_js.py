"""Wokwi diagram.json import (builder-core.js fromWokwi) is the inverse of the export, and custom parts survive the circuit JSON / share codec.

Round trip: project -> toWokwi -> fromWokwi, then both circuits must have the same nets. Runs only when Node.js is installed.
"""
import json, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
A = ROOT / "site" / "assets"
AMBIGUOUS = {"esp32-oled-clock"}

JS = r"""
import * as C from './builder-core.js';
import fs from 'fs';
const API = process.argv[2], projects = JSON.parse(fs.readFileSync(API + '/projects.json', 'utf8')), wk = JSON.parse(fs.readFileSync(API + '/wokwi.json', 'utf8'));
const P = new Map(); const load = id => { if (!P.has(id)) P.set(id, JSON.parse(fs.readFileSync(`${API}/parts/${id}.json`, 'utf8')).part); };
const fwd = (circuit, uid, pin) => { const id = circuit.parts.find(p => p.uid === uid).id; return `${id}:${wk.parts[id].pins[pin]}`; };
// nets as sorted lists of "partId:wokwiPin" (uids are not comparable between the two circuits)
const netsOf = c => {
  const used = {}; const tag = new Map(); for (const p of c.parts) { used[p.id] = (used[p.id] || 0) + 1; tag.set(p.uid, p.id + '#' + used[p.id]); }
  return C.buildNets(c, P, { split: true }).map(n => n.pins.map(([u, pin]) => tag.get(u) + ':' + wk.parts[c.parts.find(p => p.uid === u).id].pins[pin]).sort().filter((x, i, arr) => arr.indexOf(x) === i)).filter(n => n.length > 1).map(n => n.join(',')).sort();
};
const out = { rt: {}, skippedAll: {} };
for (const id of process.argv.slice(3)) {
  const pj = projects[id]; for (const x of [pj.board, ...pj.parts.map(p => p.id)]) load(x);
  const c = C.fromProject(pj); for (const w of c.wires) if (!w.color) w.color = C.autoColor(c, P, w.a, w.b);
  const ex = C.toWokwi(c, P, wk);
  if (ex.skipped.length || !ex.diagram) { out.rt[id] = { exportSkipped: ex.skipped.length || 1 }; continue; }
  const im = C.fromWokwi(ex.diagram, wk);
  const a = netsOf(c), b = netsOf(im.circuit);
  out.rt[id] = { exportSkipped: ex.skipped.length, importSkipped: im.skipped, partsIn: c.parts.length, partsOut: im.circuit.parts.length, wiresIn: c.wires.length, wiresOut: im.circuit.wires.length, same: JSON.stringify(a) === JSON.stringify(b), nets: a.length, diff: JSON.stringify(a) === JSON.stringify(b) ? null : [a.filter(x => !b.includes(x)).slice(0, 3), b.filter(x => !a.includes(x)).slice(0, 3)] };
}
// an unmapped part and an odd resistor are listed, not guessed
const odd = C.fromWokwi({ version: 1, parts: [{ type: 'wokwi-arduino-uno', id: 'uno' }, { type: 'wokwi-led', id: 'l1', attrs: { color: 'red' } }, { type: 'wokwi-fantasy-chip', id: 'x' }, { type: 'wokwi-resistor', id: 'r1', attrs: { value: '4700' } }],
  connections: [['uno:5', 'r1:1', 'green', []], ['r1:2', 'l1:A', 'green', []], ['l1:C', 'uno:GND.1', 'black', []], ['x:IN', 'uno:2', 'blue', []]] }, wk);
out.odd = { parts: odd.circuit.parts.map(p => p.id), wires: odd.circuit.wires.map(w => [w.a[1], w.b[1], w.via || null]), skipped: odd.skipped };
// custom part round trip through the compact form (JSON file and share link)
const cc = C.emptyCircuit(); const def = C.cleanCustom({ id: 'custom-lm', name: 'My level shifter', size: [30, 15, 8], color: '#aa3355', pins: [{ name: 'VCC', kind: 'power', volts: 3.3 }, { name: 'GND', kind: 'gnd' }, { name: 'IN 1', kind: 'sig_in' }] });
cc.custom.push(def); cc.parts.push({ uid: 1, id: 'custom-lm', x: 0, z: 0, rot: 0 }); cc.nextUid = 2;
const back = C.fromCompact(JSON.parse(JSON.stringify(C.toCompact(cc))));
out.custom = { pins: back.custom[0].pins, name: back.custom[0].name, size: back.custom[0].size, rec: C.customRecord(back.custom[0]).pins.map(p => [p.id, p.kind, p.volts ?? null]), verified: C.customRecord(def).verified };
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(NODE, "Node.js not installed")
class WokwiImport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        projects = json.loads((ROOT / "site" / "api" / "projects.json").read_text(encoding="utf-8"))
        cls.ids = [i for i in ("knight-rider-595", "ultrasonic-distance-lcd", "ds18b20-thermometer", "button-counter-7seg", "ldr-night-light", "esp32-oled-clock") if i in projects]
        with tempfile.TemporaryDirectory() as d:
            for f in ("builder-core.js", "rules.js", "breadboard.js", "sketchgen.js"):
                shutil.copy(A / f, Path(d) / f)
            (Path(d) / "package.json").write_text('{"type":"module"}', encoding="utf-8")
            (Path(d) / "run.mjs").write_text(JS, encoding="utf-8")
            r = subprocess.run([NODE, str(Path(d) / "run.mjs"), str(ROOT / "site" / "api"), *cls.ids], capture_output=True, text=True, encoding="utf-8")
            assert r.returncode == 0, r.stderr
            cls.o = json.loads(r.stdout)

    def test_round_trip_nets(self):
        self.assertGreaterEqual(len(self.ids), 3)
        checked = 0
        for i in self.ids:
            r = self.o["rt"][i]
            if r["exportSkipped"] or i in AMBIGUOUS:
                continue        # a part with no Wokwi equivalent cannot round-trip (the export lists it); two OLEDs share one Wokwi type
            checked += 1
            self.assertEqual(r["importSkipped"], [], i)
            self.assertEqual(r["partsIn"], r["partsOut"], i); self.assertTrue(r["same"], (i, r["diff"]))
        self.assertGreaterEqual(checked, 4)

    def test_unmapped_listed(self):
        o = self.o["odd"]
        self.assertEqual(o["parts"], ["arduino-uno-r3", "led-5mm"])
        self.assertEqual(sorted(o["wires"], key=str), [["D5", "A", "4.7 kOhm"], ["K", "GND_1", None]])
        self.assertTrue(any("wokwi-fantasy-chip" in s for s in o["skipped"]))
        self.assertTrue(any("not imported" in s for s in o["skipped"]))

    def test_custom_part_round_trip(self):
        c = self.o["custom"]
        self.assertEqual(c["name"], "My level shifter"); self.assertEqual(c["size"], [30, 15, 8]); self.assertFalse(c["verified"])
        self.assertEqual(c["rec"], [["VCC", "power", 3.3], ["GND", "gnd", None], ["IN_1", "sig_in", None]])


if __name__ == "__main__":
    unittest.main()
