# IoT Visualized

Interactive 3D models of boards, sensors and modules. Rotate a part, tap a pin, and see what it does and the mistake people make with it.

It is to hardware what [DSA-Visualized](https://github.com/JSA-Masterchief/DSA-Visualized) is to algorithms.

**25 parts, 223 pins explained, 55 wires checked, 54 sources cited.** Live site: https://jsa-masterchief.github.io/iot-visualized/

| | Parts |
|---|---|
| **Boards** | [Arduino Nano](https://jsa-masterchief.github.io/iot-visualized/components/arduino-nano/), [Arduino UNO R3](https://jsa-masterchief.github.io/iot-visualized/components/arduino-uno-r3/), [ESP32-DevKitC V4](https://jsa-masterchief.github.io/iot-visualized/components/esp32-devkitc/), [Raspberry Pi Pico](https://jsa-masterchief.github.io/iot-visualized/components/raspberry-pi-pico/) |
| **Sensors** | [DHT22 / AM2302](https://jsa-masterchief.github.io/iot-visualized/components/dht22/), [DS18B20 temperature sensor](https://jsa-masterchief.github.io/iot-visualized/components/ds18b20/), [HC-SR04](https://jsa-masterchief.github.io/iot-visualized/components/hc-sr04/), [HC-SR501 PIR motion sensor](https://jsa-masterchief.github.io/iot-visualized/components/hc-sr501/), [Photoresistor (LDR, GL5528)](https://jsa-masterchief.github.io/iot-visualized/components/ldr-gl5528/), [TMP36 analog temperature sensor](https://jsa-masterchief.github.io/iot-visualized/components/tmp36/), [IR receiver (TSOP38238)](https://jsa-masterchief.github.io/iot-visualized/components/tsop38238/) |
| **Outputs** | [Active buzzer (12 mm)](https://jsa-masterchief.github.io/iot-visualized/components/active-buzzer/), [LED, 5 mm red](https://jsa-masterchief.github.io/iot-visualized/components/led-5mm/), [Relay, 5 V (SRD-05VDC-SL-C)](https://jsa-masterchief.github.io/iot-visualized/components/relay-srd-05vdc/), [RGB LED, common cathode](https://jsa-masterchief.github.io/iot-visualized/components/rgb-led/), [SG90 micro servo](https://jsa-masterchief.github.io/iot-visualized/components/servo-sg90/) |
| **Displays** | [16x2 character LCD](https://jsa-masterchief.github.io/iot-visualized/components/lcd-1602/), [7-segment display (5161AS)](https://jsa-masterchief.github.io/iot-visualized/components/seven-segment-5161as/) |
| **Power** | [LM7805 regulator](https://jsa-masterchief.github.io/iot-visualized/components/lm7805/) |
| **Basics** | [Electrolytic capacitor (100 uF)](https://jsa-masterchief.github.io/iot-visualized/components/capacitor-electrolytic/), [1N4007 diode](https://jsa-masterchief.github.io/iot-visualized/components/diode-1n4007/), [Potentiometer (10 kOhm, 9 mm)](https://jsa-masterchief.github.io/iot-visualized/components/potentiometer/), [Push button (6 x 6 mm)](https://jsa-masterchief.github.io/iot-visualized/components/push-button/), [Resistor (220 Ohm, 1/4 W)](https://jsa-masterchief.github.io/iot-visualized/components/resistor/), [PN2222A NPN transistor](https://jsa-masterchief.github.io/iot-visualized/components/transistor-pn2222a/) |

## It can't lie to you

1. **Facts have sources.** Every pin explanation and spec comes from a datasheet or official drawing, listed in the part's `component.json` with what it was used for.
2. **Models match the data.** Each model is built by a Blender script from published dimensions. The checker fails if any pin or part in the data has no anchor on the model, or the model has one the data doesn't.
3. **Wiring is checked.** Every wiring example runs through `check_wire`: a 5 V output into a 3.3 V pin, a power pin out of range, an input-only pin driven, a flash or USB serial pin used, an LED with no series resistor, all fail. `tests/` proves each of those is caught.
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
