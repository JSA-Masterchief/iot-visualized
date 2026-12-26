"""site/assets/compile.js and code-editor.js pure functions (error parsing, highlighting) under Node."""
import json, shutil, subprocess, tempfile, unittest
from pathlib import Path

NODE = shutil.which("node")
A = Path(__file__).resolve().parent.parent / "site" / "assets"


@unittest.skipUnless(NODE, "Node.js not installed")
class CompileJs(unittest.TestCase):
    def run_js(self, body):
        d = Path(tempfile.mkdtemp())
        (d / "package.json").write_text('{"type":"module"}')
        # compile.js reads window/Worker only when called; give it a window and import the config sibling
        for n in ("compile.js", "compile-config.js", "code-editor.js"):
            (d / n).write_text((A / n).read_text(encoding="utf-8"), encoding="utf-8")
        (d / "t.mjs").write_text("globalThis.window = globalThis; globalThis.document = {getElementById: () => ({})};\n" + body, encoding="utf-8")
        r = subprocess.run([NODE, str(d / "t.mjs")], capture_output=True, text=True, encoding="utf-8", cwd=d)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_parse_errors(self):
        out = self.run_js(r"""import { parseErrors } from './compile.js';
console.log(JSON.stringify(parseErrors("/tmp/x/sketch/sketch.ino:12:5: error: 'x' was not declared\nsketch.ino:3: warning: unused\nfoo.h:9:1: fatal error: Nope.h: No such file\nnoise")));""")
        self.assertEqual([(e["line"], e["severity"]) for e in out], [(12, "error"), (3, "warning"), (9, "error")])

    def test_can_compile(self):
        out = self.run_js(r"""import { canCompile } from './compile.js';
console.log(JSON.stringify([canCompile('arduino:avr:uno'), canCompile('rp2040:rp2040:rpipico'), canCompile('esp32:esp32:esp32')]));""")
        self.assertEqual(out, ["browser", None, None])

    def test_highlight_escapes(self):
        out = self.run_js(r"""import { highlight } from './code-editor.js';
console.log(JSON.stringify(highlight('int x = 1; // <b>&\n#include <Wire.h>')));""")
        self.assertIn("&lt;b&gt;&amp;", out); self.assertNotIn("<b>", out); self.assertIn('class="p"', out)


if __name__ == "__main__":
    unittest.main()
