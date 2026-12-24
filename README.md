# IoT Visualized

Interactive 3D models of boards, sensors and modules. Rotate a part, tap a pin, and see what it does and the mistake people make with it.

It is to hardware what [DSA-Visualized](https://github.com/JSA-Masterchief/DSA-Visualized) is to algorithms.

| Part | Pins | What you can learn |
|---|---|---|
| ESP32-DevKitC V4 | 38 | strapping pins, ADC2 vs Wi-Fi, input-only and flash pins |
| Arduino UNO R3 | 32 | the serial pins, the 3V3 limit, A4/A5 = SDA/SCL |
| HC-SR04 | 4 | the sound pulse (animated), 5 V echo into 3.3 V boards |
| DHT22 / AM2302 | 4 | the 2 second limit, the pull-up |

## It can't lie to you

1. **Facts have sources.** Every pin explanation and spec comes from a datasheet or official drawing, listed in the part's `component.json` with what it was used for.
2. **Models match the data.** Each model is built by a Blender script from published dimensions. The checker fails if any pin or part in the data has no anchor on the model, or the model has one the data doesn't.
3. **Wiring is checked.** Every wiring example runs through `check_wire`: a 5 V output into a 3.3 V pin, a power pin out of range, an input-only pin driven, a flash or USB serial pin used, all fail. `tests/` proves each of those is caught.
4. **Code compiles.** Every sketch is compiled for its board with arduino-cli in CI.

Where a model part is placed from photos rather than a drawing, the page says so (`model_notes`).

## Layout

```
components/<id>/
  component.json   pins, parts, specs, gotchas, wiring, sources
  build.py         Blender script -> model.glb
  code/            the example sketch
tools/
  blender/kit.py   shared modelling helpers and the anchor contract
  build_models.py  runs every build.py through Blender, one at a time
  check.py         the checker (--online for links, --compile for sketches)
  build_site.py    gallery + one page per part
  thumbs.py        gallery thumbnails and page screenshots (headless Edge/Chrome)
site/              the static site (GitHub Pages)
tests/             proves the checker catches bad wiring
```

## Build it

```sh
python tools/build_models.py        # needs Blender (set BLENDER if not in the default place)
python tools/check.py               # add --compile and --online for the full check
python -m unittest discover tests
python tools/build_site.py
python tools/thumbs.py              # needs: pip install websockets pillow
python -m http.server -d site 8000
```

## Adding a part

1. Write `components/<id>/build.py` with `kit`. Put a `kit.pin_anchor(id, ...)` where each pin's label should sit and a `kit.part_anchor(id, ...)` on each part worth explaining.
2. Write `component.json` with the same pin and part ids, and a source for every fact.
3. Add a sketch under `code/`.
4. Run the build. The checker tells you what doesn't match.

Known issue: on phone screens, boards with many pins show dense labels; zoom in to read them.
