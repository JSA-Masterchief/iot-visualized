# Contributing to IoT Visualized

Thanks for helping. Fixes, new parts and bug reports are all welcome. Every change is reviewed and merged by the maintainer ([@JSA-Masterchief](https://github.com/JSA-Masterchief)): nothing reaches `main` without that approval.

## Ways to help

Pick the path that matches what you have. Each one ends with the maintainer's review.

| You have | Do this |
|---|---|
| A wrong pin, voltage or spec | Open "Wrong pin or fact" with the datasheet page that shows the right value. |
| A wiring example or pin trap that is wrong (a "checked" wire that is unsafe, or a false warning) | Open "Wiring check is wrong" with the wire and the source. |
| A part you want added | Open "Request a part" with its official datasheet or product page. |
| A part you already researched (pins, specs, sources) | Open "Submit a part (with sources)", or send a pull request (below). |
| A project (a board, parts, wiring, steps, a sketch) | Open "Submit a project", or send a pull request (below). |
| A bug on the website | Open "Site bug" with the browser, page and what happened. |
| A fix or feature in code | Fork, branch, open a PR against `main`. |

## Add a part (pull request)

1. Create `components/<id>/component.json` (lowercase id with dashes, same as the folder). Copy the shape of a similar part, for example `components/bme280/component.json`. Required: `id, name, category, summary, pins, parts, specs, gotchas, sources, code, model_notes`.
2. Every pin, spec and voltage comes from a source you opened (datasheet, official page, maker's design files). List each one in `sources` with `label`, `url` and `used_for`; the URL must return HTTP 200. Verify the pin order against the drawing. If you cannot confirm it, leave the part out.
3. Add 2 to 4 real `gotchas`, a `code` entry (title, `fqbn`, exact Library Manager names) and the sketch file it points to.
4. Boards also need `pincaps.json` (which pins do PWM, ADC, I2C and so on, with its own sources) and an entry in `data/chips/boards.json` saying which chip it has and how header pins map to GPIOs.
5. Optional wiring example: `"wiring": [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, ...]`. Use `"via": "220 Ohm"` for a series resistor and `"tie": true` to tie an input to a rail on purpose.
6. Optional credit: `"contributor": "your-github-handle"` (a handle only, never an email). It shows on the part page and on the Contributors page.
7. Run the checks (next section). The model is built by the maintainer unless you have Blender 5.3 (`python tools/build_models.py <id>`).

## Add a project (pull request)

Create `projects/<id>/project.json` plus the sketch under `projects/<id>/code/`: `id, title, summary, level, board, parts [{ref, id}], wiring [{from: "ref:PIN", to: "board pin or ref:PIN", via?, tie?}], steps (3 or more), code {file, fqbn, libraries}`. Optional `"contributor"` as above. `python tools/check.py --no-models` runs every wire through the same rules as the part pages.

## Report a wiring check that is wrong

A "checked" badge means the wire passed `check_wire` in `tools/check.py`, which the browser mirrors in `site/assets/rules.js`. If it passed something unsafe (or flagged something fine), use the "Wiring check is wrong" form: name the wire, say what happens on the real board, and link the source. Fixing it means changing the rule or the pin data, with a test in `tests/`.

## The rules every part follows

The site promises it can't lie to you. A PR is merged only if it keeps that promise:

1. **Every fact has a source.** Pin names, pin order, voltages, currents and specs come from a datasheet, an official product page or the maker's own design files. List each source in `sources` with what you used it for. If you can't find a source, leave the fact out.
2. **Don't borrow specs from a different product.** A clone's datasheet is not a source for the original, and the reverse.
3. **Models match the data.** Every pin and part in `component.json` needs an anchor in `build.py`. Say in `model_notes` what is exact and what is approximate.
4. **Wiring is checked.** Wiring examples must pass `tools/check.py`. Serial lines cross (TX to RX). Never wire a 5 V output into a 3.3 V pin.
5. **Code compiles.** Sketches must compile for their `fqbn`. Don't list core-bundled libraries (SoftwareSerial, Wire, SPI, EEPROM) in `libraries`.

## Before you open a PR

```bash
python tools/check.py --no-models     # data, sources and wiring rules
python -W ignore -m pytest tests -q   # checker tests (python -m unittest discover tests also works)
python tools/check.py --online        # every source link returns 200 (slow)
```

If you have Blender 5.3 and arduino-cli, also run `python tools/build_models.py <id>` and `python tools/check.py --compile`. CI runs the full set on every PR, and a PR has to pass it before it can be merged.

## Regenerating the Adafruit parts

About 70 Adafruit boards and breakouts are generated from Adafruit's own Eagle `.brd` files (board outline, holes, header pads). The `.brd` files are not in this repository. `tools/gen/eagle_sources.json` pins every one to its upstream repository, a commit and a SHA-256, so anyone can rebuild the parts:

```
python tools/gen/regen_eagle.py              # download into .cache/eagle (git-ignored), verify, run every generator
python tools/gen/fetch_eagle.py              # only download and verify; prints the generator commands
python tools/gen/regen_eagle.py --only batch_samd_1
```

With the pinned files the generators rewrite `components/*/build.py` and `component.json` byte for byte, so `git status` should stay clean. A download whose SHA-256 differs is rejected. The Adafruit PCB repositories are published under Creative Commons Attribution-ShareAlike 3.0 (credit: Adafruit Industries); the manifest records each repository's licence wording. If you add a generator that reads new `.brd` files, add them to the manifest too.

## Visitor statistics (owner setup, optional, 2 minutes)

The site ships with no analytics. To count visitors without cookies and without personal data, it can add [GoatCounter](https://www.goatcounter.com/) (free for non-commercial sites). Nothing is injected until you fill in one file.

1. Sign up at https://www.goatcounter.com/signup and pick a site code, for example `iot-visualized`. Your stats page will be `https://iot-visualized.goatcounter.com`.
2. Edit `tools/analytics.json`:
   ```json
   { "provider": "goatcounter", "code": "iot-visualized" }
   ```
3. Rebuild and publish: `python tools/build_site.py`, then push as usual. Every page now carries GoatCounter's official snippet (`data-goatcounter="https://iot-visualized.goatcounter.com/count"`, script from `gc.zgo.at/count.js`).
4. Open the live site once and check your GoatCounter dashboard for the first hit (ad blockers hide it from your own browser; test in a private window or on a phone).

Leave `provider` or `code` empty (the default) and no tracking code is added at all. Visitors whose browser sends Do Not Track or Global Privacy Control are never counted (the loader checks both before it fetches the script). The service worker (`site/sw.js`) never caches or answers `gc.zgo.at` and `*.goatcounter.com`, so a visit is always sent live and never replayed from a cache. The embed iframes (`site/embed/`) are static files and carry no counter.

## Chip-level pin facts

The "Pins to be careful with" table on a board page comes from `data/chips/`, not from the board. `<chip>.json` holds one MCU family: its sources and a list of facts (strapping pins, flash pins, input-only pins, ADC2 with Wi-Fi, 5 V tolerance, current limits). Every fact needs a `ref` (the datasheet section or table number) and a `src` (index into that chip's `sources`, each of which must answer HTTP 200). `boards.json` says which chip a board has and how its header pins map to GPIOs (`direct` when the pin names are GPIO numbers, or a `variant` table copied from the official Arduino core). `python tools/check.py --no-models` rejects unknown GPIOs, missing references and unmapped boards. Write facts from the document you read, never from memory.

## Credit

Contributors are listed on the site's Contributors page (`data/contributors.json`, refreshed from git with `python tools/contributors.py`, handles only) and on each part or project that names them in its `contributor` field. No email addresses are ever published.

## Licence of your contribution

By contributing you agree that your code is released under the MIT License and your content (part data, models, text) under CC BY-SA 4.0, the same as the rest of the project (see [LICENSE](LICENSE)). Only submit work you have the right to share.

## Conduct

Be kind and assume good faith. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
