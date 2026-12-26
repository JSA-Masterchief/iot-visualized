"""site/assets/sim-decode.js (logic-analyzer decoders, waveform rebuilders, VCD writer) round-trips and writes a well-formed VCD.

Runs only when Node.js is installed.
"""
import json, re, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")

JS = r"""
import * as D from './decode.mjs';
const hz = 16e6, vcc = 5, out = {};
const edges = w => D.toEdges(w, hz, vcc);
// UART 9600 8N1: "Hi\n" and a 0x00 / 0xFF byte
const u = new D.UartWave(vcc, hz);
let t = 1000; for (const b of [72, 105, 10, 0, 255]) { u.byte(t, b, 9600); t += 3000; }
out.uart = D.decodeUart(edges(u.w), 9600).map(x => x.v);
out.uartOk = D.decodeUart(edges(u.w), 9600).every(x => x.ok);
out.baud = D.detectBaud(edges(u.w));
// I2C: write 0x3C [0x00 0xAF], then a repeated start read of 0x76 returning 0xD0 (NACKed by master), stop
const b = new D.I2CWave(vcc, hz, 100000);
b.start(0); b.byte(0, 0x3C << 1, 0); b.byte(0, 0x00, 0); b.byte(0, 0xAF, 0);
b.start(0); b.byte(0, (0x76 << 1) | 1, 0); b.byte(0, 0xD0, 1); b.stop(0);
const dec = D.decodeI2C(edges(b.sda), edges(b.scl));
out.i2c = dec.transactions.map(x => ({ addr: x.addr, rw: x.rw, ack: x.ack, bytes: x.bytes.map(y => [y.v, y.ack]), stop: x.stop }));
// SPI mode 0, MSB first, bit-banged like shiftOut: clock low, data set, clock high, clock low
const clk = { t: [], v: [] }, dat = { t: [], v: [] }; let c = 100;
const put = (w, v) => { w.t.push(c); w.v.push(v); c += 40; };
put(clk, 0); put(dat, 0);
for (const byte of [0xA5, 0x01, 0x80]) { for (let k = 7; k >= 0; k--) { put(dat, (byte >> k) & 1 ? 5 : 0); put(clk, 5); put(clk, 0); } c += 5000; }
out.spi = D.decodeSpi({ clk: edges(clk), mosi: edges(dat), miso: null, cs: null }, {}).map(x => x.mosi);
out.spiLsb = D.decodeSpi({ clk: edges(clk), mosi: edges(dat) }, { msbFirst: false }).map(x => x.mosi);
// VCD
out.vcd = D.toVcd([{ name: 'D11 clk', t: clk.t, v: clk.v }, { name: 'D11 clk', t: dat.t, v: dat.v }, { name: 'floaty', t: [0, 1600], v: [-1, 5] }], hz, vcc, { date: 'x' });
// measure: 1 kHz 25 % square wave sampled in cycles
const sq = { t: [], v: [] }; for (let k = 0; k < 50; k++) { sq.t.push(k * 16000); sq.v.push(5); sq.t.push(k * 16000 + 4000); sq.v.push(0); }
const m = D.measure(sq, hz, vcc, 49 * 0.001 + 0.0005, 0.02);
out.meas = { f: m.freq, d: m.duty, vavg: m.vavg };
console.log(JSON.stringify(out));
"""

def check_vcd(text):
    """Structural check of an IEEE 1364 VCD: header sections in order, declared ids, ascending time stamps, legal values."""
    lines = text.splitlines(); i = 0; ids = {}
    assert lines[0] == "$date" and lines[2] == "$end"
    seen = [l.split()[0] for l in lines if l.startswith("$")]
    assert "$timescale" in seen and "$enddefinitions" in seen and seen.index("$timescale") < seen.index("$enddefinitions")
    end = lines.index("$enddefinitions $end")
    for l in lines[:end]:
        m = re.match(r"\$var (\w+) (\d+) (\S+) (\S+) \$end$", l)
        if m: assert m.group(3) not in ids and re.fullmatch(r"[\w.\[\]]+", m.group(4)); ids[m.group(3)] = m.group(4)
    assert ids
    last = -1; in_dump = False
    for l in lines[end + 1:]:
        if l == "$dumpvars": in_dump = True; continue
        if l == "$end": in_dump = False; continue
        if l.startswith("#"):
            t = int(l[1:]); assert t > last or (t == 0 and last == -1) or t == last == 0, (t, last); last = t; continue
        assert l[0] in "01xXzZ" and l[1:] in ids, l
    return ids


@unittest.skipUnless(NODE, "Node.js not installed")
class Decode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(ROOT / "site" / "assets" / "sim-decode.js", Path(d) / "decode.mjs")
            (Path(d) / "run.mjs").write_text(JS, encoding="utf-8")
            r = subprocess.run([NODE, str(Path(d) / "run.mjs")], capture_output=True, text=True, encoding="utf-8")
            assert r.returncode == 0, r.stderr
            cls.o = json.loads(r.stdout)

    def test_uart(self):
        self.assertEqual(self.o["uart"], [72, 105, 10, 0, 255]); self.assertTrue(self.o["uartOk"]); self.assertEqual(self.o["baud"], 9600)

    def test_i2c(self):
        t = self.o["i2c"]
        self.assertEqual(t[0], {"addr": 0x3C, "rw": "W", "ack": True, "bytes": [[0, True], [0xAF, True]], "stop": False})
        self.assertEqual((t[1]["addr"], t[1]["rw"], t[1]["bytes"], t[1]["stop"]), (0x76, "R", [[0xD0, False]], True))

    def test_spi(self):
        self.assertEqual(self.o["spi"], [0xA5, 0x01, 0x80])
        self.assertEqual(self.o["spiLsb"], [0xA5, 0x80, 0x01])      # the same wires read LSB first

    def test_measure(self):
        self.assertAlmostEqual(self.o["meas"]["f"], 1000, delta=1); self.assertAlmostEqual(self.o["meas"]["d"], 0.25, delta=0.01)
        self.assertAlmostEqual(self.o["meas"]["vavg"], 1.25, delta=0.1)

    def test_vcd(self):
        ids = check_vcd(self.o["vcd"])
        self.assertEqual(sorted(ids.values()), ["D11_clk", "D11_clk_2", "floaty"])


if __name__ == "__main__":
    unittest.main()
