// Pack the debug info of an AVR ELF into the compact JSON the in-browser step debugger loads (site/sim/<id>.dbg.json).
//   node tools/dwarf_pack.mjs <firmware.elf> <out.json> <sketch file name> [more sketch file names ...]
// Uses the same parser the browser runs on the in-browser compiler's ELF (site/assets/dwarf.js), so both paths give the same data.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), si = args.indexOf('--src'), srcFile = si >= 0 ? args.splice(si, 2)[1] : null;   // --src <file>: the main sketch file, stored so the editor can show exactly what was compiled
const [elf, out, ...user] = args;
if (!elf || !out || !user.length) { console.error('usage: node dwarf_pack.mjs firmware.elf out.json sketch.ino [other sketch files]'); process.exit(2); }
const src = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'site', 'assets', 'dwarf.js'), 'utf8');
const { buildDebugInfo } = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));
const info = buildDebugInfo(fs.readFileSync(elf), { user });
if (srcFile) info.src = fs.readFileSync(srcFile, 'utf8').replace(/
/g, '
');
fs.writeFileSync(out, JSON.stringify(info));
console.log(`${path.basename(out)}: ${info.rows.length} line rows, ${info.funcs.length} functions, ${info.globals.length} globals, ${info.locals.length} locals`);
