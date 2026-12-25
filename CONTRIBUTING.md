# Contributing to IoT Visualized

Thanks for helping. Fixes, new parts and bug reports are all welcome. Every change is reviewed and merged by the maintainer ([@JSA-Masterchief](https://github.com/JSA-Masterchief)): nothing reaches `main` without that approval.

## Ways to help

- **Report a wrong fact.** Open an issue with the "Wrong pin or fact" template. Link the datasheet page that shows the right value. This is the most useful thing you can do.
- **Request a part.** Use the "Request a part" template and link its official datasheet or product page.
- **Report a site bug.** Use the "Site bug" template (browser, page and what happened).
- **Send a pull request.** Fork the repo, make your change on a branch, and open a PR against `main`.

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
python -m unittest discover tests     # checker tests
python tools/check.py --online        # every source link returns 200 (slow)
```

If you have Blender 5.3 and arduino-cli, also run `python tools/build_models.py <id>` and `python tools/check.py --compile`. CI runs the full set on every PR, and a PR has to pass it before it can be merged.

## Licence of your contribution

By contributing you agree that your code is released under the MIT License and your content (part data, models, text) under CC BY-SA 4.0, the same as the rest of the project (see [LICENSE](LICENSE)). Only submit work you have the right to share.

## Conduct

Be kind and assume good faith. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
