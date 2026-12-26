"""site/assets/dwarf.js (ELF + DWARF line table / functions / globals / call frame reader) and debugger.js (breakpoints, stepping, call stack,
variables on a real avr8js CPU) under Node. Runs only when Node.js is installed.

Fixtures in tests/data are real avr-gcc 7.3 builds (arduino-cli, -g) of projects/knight-rider-595 and of tests/data/globals/globals.ino.
"""
import json, shutil, struct, subprocess, tempfile, unittest
from pathlib import Path

NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parent.parent
A, DATA = ROOT / "site" / "assets", Path(__file__).resolve().parent / "data"


def synth_elf(line_program, version=2):
    """A minimal ELF32 with only a .debug_line section holding one hand-made line program (file src/a.ino)."""
    # min_inst, (max_ops, v4), default_is_stmt, line_base -5, line_range, opcode_base
    if version >= 4:
        hdr_rest = bytes([1, 1, 1, 0xFB, 14, 13])
    else:
        hdr_rest = bytes([1, 1, 0xFB, 14, 13])
    std = bytes([0, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 1])
    files = b"src\0\0" + b"a.ino\0" + bytes([1, 0, 0]) + b"\0"
    after_len = hdr_rest + std + files
    unit = struct.pack("<HI", version, len(after_len)) + after_len + line_program
    line = struct.pack("<I", len(unit)) + unit
    names = b"\0.debug_line\0.shstrtab\0"
    off_line, off_names = 52, 52 + len(line)
    shoff = off_names + len(names)
    sh = lambda name, typ, off, size: struct.pack("<IIIIIIIIII", name, typ, 0, 0, off, size, 0, 0, 1, 0)
    sections = sh(0, 0, 0, 0) + sh(1, 1, off_line, len(line)) + sh(13, 3, off_names, len(names))
    ehdr = b"\x7fELF" + bytes([1, 1, 1, 0]) + bytes(8) + struct.pack("<HHIIIIIHHHHHH", 1, 83, 1, 0, 0, shoff, 0, 52, 0, 0, 40, 3, 2)
    return ehdr + line + names + sections


def special(addr_adv, line_adv):
    return bytes([(line_adv + 5) + 14 * addr_adv + 13])


PROGRAM = (bytes([0, 5, 2]) + struct.pack("<I", 0x100)      # DW_LNE_set_address 0x100
           + bytes([3, 9, 1])                                  # advance_line +9 (line 10), copy
           + special(4, 1)                                     # addr +4, line +1 -> 0x104, line 11
           + bytes([2, 6, 3, 0x7D, 1])                         # advance_pc 6, advance_line -3, copy -> 0x10a, line 8
           + bytes([8]) + special(0, 0)                        # const_add_pc (+17), special: -> 0x11b, line 8
           + bytes([9, 3, 0, 6, 1])                            # fixed_advance_pc 3, negate_stmt, copy -> 0x11e line 8, not a statement
           + bytes([2, 2, 0, 1, 1]))                           # advance_pc 2, end_sequence -> 0x120


@unittest.skipUnless(NODE, "Node.js not installed")
class DwarfJs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp())
        (cls.dir / "package.json").write_text('{"type":"module"}')
        for n in ("dwarf.js", "debugger.js"):
            (cls.dir / n).write_text((A / n).read_text(encoding="utf-8"), encoding="utf-8")
        (cls.dir / "avr8js.js").write_text((A / "vendor" / "avr8js-0.21.1.js").read_text(encoding="utf-8"), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def run_js(self, body):
        (self.dir / "t.mjs").write_text("import fs from 'node:fs';\n" + body, encoding="utf-8")
        r = subprocess.run([NODE, str(self.dir / "t.mjs")], capture_output=True, text=True, encoding="utf-8", cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def line_rows(self, version):
        (self.dir / f"s{version}.elf").write_bytes(synth_elf(PROGRAM, version))
        return self.run_js(f"""import {{ parseElf, parseLines, buildDebugInfo }} from './dwarf.js';
const b = fs.readFileSync('s{version}.elf');
console.log(JSON.stringify({{ raw: parseLines(parseElf(b)).rows, info: buildDebugInfo(b, {{ user: ['a.ino'] }}).rows }}));""")

    def test_line_program_state_machine(self):
        for v in (2, 4):
            out = self.line_rows(v)
            got = [(r["addr"], r["file"], r["line"], r["stmt"], r["end"]) for r in out["raw"]]
            self.assertEqual(got, [(0x100, "src/a.ino", 10, True, False), (0x104, "src/a.ino", 11, True, False), (0x10A, "src/a.ino", 8, True, False),
                                   (0x11B, "src/a.ino", 8, True, False), (0x11E, "src/a.ino", 8, False, False), (0x120, "src/a.ino", 8, False, True)], f"DWARF v{v}")
            # compact table: the repeated line-8 row is merged, the end of the sequence becomes a "not your code" marker (file -1)
            self.assertEqual(out["info"], [[0x100, 0, 10, 1], [0x104, 0, 11, 1], [0x10A, 0, 8, 1], [0x11E, 0, 8, 0], [0x120, -1, 0, 0]], f"DWARF v{v}")

    def test_rejects_non_elf(self):
        (self.dir / "bad.bin").write_bytes(b"MZ not an elf")
        out = self.run_js("""import { parseElf } from './dwarf.js';
let m = ''; try { parseElf(fs.readFileSync('bad.bin')); } catch (e) { m = e.message; } console.log(JSON.stringify(m));""")
        self.assertIn("not an ELF", out)

    def test_real_build_tables(self):
        shutil.copy(DATA / "knight_rider_595.elf", self.dir)
        out = self.run_js("""import { buildDebugInfo } from './dwarf.js';
const i = buildDebugInfo(fs.readFileSync('knight_rider_595.elf'), { user: ['knight_rider_595.ino'] });
const fde = i.cfi.find(f => f[0] === 618);
console.log(JSON.stringify({ lines: [...new Set(i.rows.filter(r => r[1] >= 0).map(r => r[2]))], files: i.files, userFuncs: i.funcs.filter(f => f[3]).map(f => f[2]),
  inl: i.inl.filter(x => x[3]).map(x => x[2]), ra: i.ra, fde, first: i.rows.find(r => r[1] >= 0), locals: [...new Set(i.locals.map(l => l.n))].sort(), globals: i.globals }));""")
        self.assertEqual(out["files"], ["knight_rider_595.ino"])
        self.assertEqual(sorted(out["lines"]), [10, 11, 13, 14, 17, 18, 19, 20, 24, 25, 26, 28, 29, 30])   # the executable lines of the sketch
        self.assertEqual(out["userFuncs"], ["showBits"])
        self.assertEqual(sorted(set(out["inl"])), ["loop", "setup"])        # -Os inlined setup() and loop() into main()
        self.assertEqual(out["ra"], 2)                                      # 2-byte return addresses on the ATmega328P
        self.assertEqual(out["first"], [618, 0, 10, 1])
        # showBits(): CFA = SP+2 at entry, +3 after "push r28", +4 after "push r29" (the saved Y bytes are at cfa-2 / cfa-3)
        self.assertEqual(out["fde"][2], [[0, 32, 2, None, None], [2, 32, 3, -2, None], [4, 32, 4, -2, -3]])
        self.assertEqual(out["locals"], ["bits", "i"])
        self.assertEqual(out["globals"], [])

    def test_real_build_globals_and_types(self):
        shutil.copy(DATA / "globals.elf", self.dir)
        out = self.run_js("""import { buildDebugInfo } from './dwarf.js';
const i = buildDebugInfo(fs.readFileSync('globals.elf'), { user: ['globals.ino'] });
const ty = t => i.types[t];
console.log(JSON.stringify(i.globals.map(g => [g.n, g.a >= 0x100, ty(g.t).k, ty(g.t).n, ty(g.t).sz ?? ty(g.t).of ?? null])));""")
        by = {g[0]: g for g in out}
        self.assertEqual(set(by), {"counter", "big", "temp", "level", "armed", "label", "readings", "pt", "ticks"})
        self.assertEqual((by["counter"][2], by["counter"][3]), ("i", "int"))
        self.assertEqual((by["big"][2], by["big"][4]), ("i", 4))
        self.assertEqual((by["temp"][2], by["temp"][4]), ("f", 4))
        self.assertEqual((by["level"][2], by["level"][3]), ("c", "byte"))      # typedef name kept
        self.assertEqual(by["armed"][2], "b")
        self.assertEqual(by["label"][2], "a")
        self.assertEqual(by["pt"][2], "s")
        self.assertTrue(all(g[1] for g in out))

    def avr_session(self, elf, hexfile, user, body):
        shutil.copy(DATA / elf, self.dir); shutil.copy(DATA / hexfile, self.dir)
        return self.run_js(f"""import * as AVR from './avr8js.js';
import {{ buildDebugInfo }} from './dwarf.js';
import {{ AvrDebugger }} from './debugger.js';
function parseHex(text, words = 0x4000) {{ const bytes = new Uint8Array(words * 2).fill(0xff);
  for (const line of text.split(/\\r?\\n/)) {{ if (line[0] !== ':') continue; const n = parseInt(line.substr(1, 2), 16), a = parseInt(line.substr(3, 4), 16), t = parseInt(line.substr(7, 2), 16);
    if (t === 0) for (let i = 0; i < n; i++) bytes[a + i] = parseInt(line.substr(9 + i * 2, 2), 16); }} return new Uint16Array(bytes.buffer); }}
const cpu = new AVR.CPU(parseHex(fs.readFileSync('{hexfile}', 'utf8')), 0x800);
new AVR.AVRTimer(cpu, AVR.timer0Config); new AVR.AVRIOPort(cpu, AVR.portBConfig); new AVR.AVRIOPort(cpu, AVR.portDConfig);
const sim = {{ listeners: [], mcu: {{ cpu }}, running: true, start() {{ this.running = true; }}, pause() {{ this.running = false; }} }};
const dbg = new AvrDebugger(sim); sim.dbg = dbg;
dbg.setInfo(buildDebugInfo(fs.readFileSync('{elf}'), {{ user: ['{user}'] }}));
const go = () => {{ for (let i = 0; i < 400 && sim.running; i++) dbg.run(sim.mcu, 100000, performance.now() + 50, AVR); return sim.running ? 'timeout' : dbg.stopped.reason; }};
const where = () => {{ const f = dbg.frames()[0]; return f.name + ':' + f.line; }};
{body}""")

    def test_breakpoint_and_stepping_on_a_real_avr(self):
        out = self.avr_session("knight_rider_595.elf", "knight_rider_595.hex", "knight_rider_595.ino", """
const res = [];
dbg.setBreakpoints([25]);
res.push(go(), where());                                        // breakpoint in loop()
dbg.resume('over'); res.push(go(), where());                    // step over: the next line
dbg.resume('over'); res.push(go(), where());
dbg.resume('into'); res.push(go(), where(), dbg.frames().map(f => f.name));   // into showBits()
dbg.resume('out'); res.push(go(), where());                     // out: back in loop()
dbg.setBreakpoints([]); dbg.resume('run'); for (let i = 0; i < 3; i++) dbg.run(sim.mcu, 200000, performance.now() + 50, AVR);
res.push(sim.running);                                          // no breakpoints: runs freely
console.log(JSON.stringify(res));""")
        self.assertEqual(out[0:2], ["breakpoint", "loop:25"])
        self.assertEqual(out[2], "step"); self.assertEqual(out[3], "loop:24")
        self.assertEqual(out[4:6], ["step", "loop:25"])
        self.assertEqual(out[6], "step"); self.assertTrue(out[7].startswith("showBits:"), out[7]); self.assertEqual(out[8][:2], ["showBits", "loop"])
        self.assertEqual(out[9], "step"); self.assertTrue(out[10].startswith("loop:"), out[10])
        self.assertTrue(out[11])

    def test_globals_change_and_formats(self):
        out = self.avr_session("globals.elf", "globals.hex", "globals.ino", """
const g = () => Object.fromEntries(dbg.globals().map(v => [v.name, v.text]));
const before = g();
dbg.setBreakpoints([24]);                                       // temp += 0.5;  in loop() (bump() on line 23 is inlined)
const res = [go(), where()];
const a = g(); dbg.resume('run'); res.push(go(), where()); const b = g();
console.log(JSON.stringify({ res, before, a, b, types: dbg.globals().map(v => [v.name, v.type]), kids: dbg.globals().find(v => v.name === 'pt').kids.map(k => [k.name, k.text]) }));""")
        self.assertEqual(out["res"], ["breakpoint", "loop:24", "breakpoint", "loop:24"])
        t = dict(out["types"])
        self.assertEqual((t["counter"], t["big"], t["temp"], t["level"], t["armed"]), ("int", "long int", "float", "byte", "bool"))
        self.assertEqual(t["readings"], "int[4]")
        a = out["a"]                                                    # first stop: the startup code has copied the initial values in
        self.assertEqual(out["before"]["big"], "0")                     # at reset (pc 0) the variables still read 0: .data is not copied yet
        self.assertGreaterEqual(int(a["big"]), 100000); self.assertIn(a["armed"], ("true", "false"))
        self.assertRegex(a["label"], r'^"u.o"$'); self.assertRegex(a["readings"], r"^\{-?\d+, -?\d+, -?\d+, -?\d+\}$"); self.assertGreaterEqual(float(a["temp"]), 21.5)
        self.assertEqual([k[0] for k in out["kids"]], ["x", "y"]); self.assertEqual(out["kids"][1][1], "9"); self.assertGreaterEqual(int(out["kids"][0][1]), 8)   # pt.x++ each pass
        self.assertEqual(int(out["b"]["counter"]), int(out["a"]["counter"]) + 1)               # one more loop() pass: bump() ran
        self.assertEqual(float(out["b"]["temp"]), float(out["a"]["temp"]) + 0.5)               # and temp += 0.5


if __name__ == "__main__":
    unittest.main()
