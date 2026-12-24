"""Batch: Adafruit breakouts and modules (adafruit3 group, batch 2).

Geometry: Adafruit's own Eagle .brd files, read with tools/eagle.py. Each header is only used when its
silkscreen labels line up with the pads (eagle.read reports label_match). Every pin text comes from the
Adafruit product page or learn.adafruit.com guide named in that part's sources; anything the sources do
not state is drawn as a pad but not listed as a pin.

    python batch_adafruit_2.py <folder with the adafruit-boards brd/ tree> <path to adafruit brd2/max4466.brd>
"""
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path(sys.argv[1])
MIC_BRD = Path(sys.argv[2])
GH = "https://github.com/adafruit/"
LEARN = "https://learn.adafruit.com/"


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = s.replace("+", "P").replace("-", "M")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


# ----------------------------------------------------------------- geometry
def read_board(path, header_names, main_key):
    d = eagle.read(str(path))
    els = {e["name"]: e for e in d["elements"]}
    rows, seen = [], set()
    for nm in header_names:
        e = els[nm]
        if not e.get("label_match"):
            raise SystemExit(f"{path.name} {nm}: silkscreen labels do not line up with the pads")
        th = sorted([q for q in e["pads"] if q["drill"] > 0], key=lambda q: int(q["name"]))
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q in th:
            i = pid_of(q["label"])
            while i in seen:
                i += "_2"
            seen.add(i)
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=q["label"]))
        rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e["name"] in header_names:
            continue
        for q in e["pads"]:
            if q["drill"] > 0 and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = []
    for e in d["elements"]:
        if e.get("bottom") or not any(q["drill"] == 0 for q in e["pads"]):
            continue
        smd.append(dict(name=e["name"], value=e["value"] or "", package=e["package"] or "",
                        pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6))
                              for q in e["pads"] if q["drill"] == 0]))
    main = next((e["name"] for e in smd if main_key.upper() in e["value"].upper()), None)
    if main is None:
        main = max(smd, key=lambda e: len(e["pads"]))["name"]
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd,
             main=main)
    return g


# ----------------------------------------------------------------- build.py helper (copied into each build.py)
HELPER = '''
import math
import kit, fam


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more labelled header rows.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = fam._p()
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    cx = {}
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        cx[e["name"]] = (mx, my)
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t,
                    kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if "TERMBLOCK" in pk or "USB" in pk or "MICROSD" in pk:
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (
                kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            if name.startswith("LED") or "LED" in pk:
                m = kit.mat("led_smd", (0.9, 0.9, 0.85), 0, .3)
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"])
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            if row["horiz"]:
                kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)
            else:
                kit.pin_anchor(h["id"], h["x"] + row["out"] * st, h["y"], t + 0.8)
    for pid, ename in parts_at.items():
        x, y = cx[ename]
        kit.part_anchor(pid, x, y, t + 2.2)
'''


def build_text(doc, g, colour, parts_at, anchored):
    return f'''"""{doc}"""
{HELPER}

kit.start()
g = {g!r}
eagle_multi(g, colour={colour!r}, parts_at={parts_at!r}, anchored={sorted(anchored)!r})
kit.export()
'''


SCAN = """
// Find the {name} on the I2C bus and print the address it answers at.
// Wiring: {wiring_text}
// {expect}

#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
}}

void loop() {{
  int found = 0;
  for (byte a = 1; a < 127; a++) {{
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {{
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }}
  }}
  if (!found) Serial.println("nothing found: check power, SDA and SCL");
  Serial.println();
  delay(3000);
}}
"""


def simple_board(cid, path, header_names, main_key, name, category, summary, specs, gotchas, sources,
                 spec_map, parts, parts_at, interfaces, wiring, code, sketch_name, sketch, note="",
                 camera=(18, 36, 34), colour=(0.02, 0.02, 0.025), repo=""):
    g = read_board(path, header_names, main_key=main_key)
    pins_by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in spec_map if k not in pins_by_id]
    assert not missing, f"{cid}: spec ids not on the board: {missing}"
    pins = [pin(pid, pins_by_id[pid]["label"], kind, text, [], **ex) for pid, (kind, text, ex) in spec_map.items()]
    names = {e["name"] for e in g["smd"]}
    for pid, ename in parts_at.items():
        assert ename in names, f"{cid}: part {pid} element {ename} not found"
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels and the component "
                       f"positions come from Adafruit's Eagle file {path.name}. Components are simplified boxes. "
                       f"Header pins are drawn fitted. " + note,
                       g, colour, parts_at, set(spec_map))
    d = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
             parts=parts, gotchas=gotchas,
             model_notes=(f"Outline, holes, header pads with silkscreen labels and component positions are exact, from "
                          f"{GH}{repo} ({path.name}). Component bodies are simplified boxes sized to their pads. "
                          "Pins are only those the product page or guide describes; header pads without a "
                          "described function are drawn but not listed. " + note),
             sources=sources, code=dict(title=code["title"], fqbn=code["fqbn"], libraries=list(code.get("libraries", []))),
             camera=list(camera))
    if category == "board":
        d["max_input_v"] = 3.3
    if wiring:
        d["wiring"] = wiring
    emit(cid, build, d, sketch_name, sketch)


# ================================================================= MAX98357A I2S amplifier
MAX_SKETCH = """
// Play a 440 Hz tone through an I2S amplifier (MAX98357A) on an ESP32, using the core's legacy I2S driver.
// Wiring: Vin -> 5V (or 3.3 V), GND -> GND, DIN -> GPIO 22, BCLK -> GPIO 26, LRC -> GPIO 25.
// GAIN and SD are left unconnected: 9 dB gain, and the board's own resistor sets the stereo-average mode.
// The speaker goes to the + and - terminals, not to ground.

#include <string.h>
#include <math.h>
#include <driver/i2s.h>

const i2s_port_t PORT = I2S_NUM_0;
const int PIN_BCLK = 26;
const int PIN_LRC = 25;
const int PIN_DIN = 22;
const float SAMPLE_RATE = 22050.0;
const float FREQ = 440.0;

void setup() {
  i2s_config_t cfg;
  memset(&cfg, 0, sizeof(cfg));
  cfg.mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX);
  cfg.sample_rate = 22050;
  cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  cfg.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  cfg.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
  cfg.dma_buf_count = 8;
  cfg.dma_buf_len = 64;
  cfg.use_apll = false;
  cfg.tx_desc_auto_clear = true;
  i2s_driver_install(PORT, &cfg, 0, NULL);

  i2s_pin_config_t pins;
  memset(&pins, 0, sizeof(pins));
  pins.bck_io_num = PIN_BCLK;
  pins.ws_io_num = PIN_LRC;
  pins.data_out_num = PIN_DIN;
  pins.data_in_num = I2S_PIN_NO_CHANGE;
  i2s_set_pin(PORT, &pins);
}

void loop() {
  static float phase = 0;
  int16_t frames[256];   // 128 stereo frames: left, right, left, right ...
  for (int i = 0; i < 256; i += 2) {
    int16_t s = (int16_t)(8000.0 * sin(phase));
    frames[i] = s;
    frames[i + 1] = s;
    phase += 2.0 * PI * FREQ / SAMPLE_RATE;
    if (phase > 2.0 * PI) phase -= 2.0 * PI;
  }
  size_t written = 0;
  i2s_write(PORT, frames, sizeof(frames), &written, portMAX_DELAY);
}
"""

simple_board(
    "adafruit-max98357-i2s-amp", BRD / "Adafruit-MAX98357-I2S-Amp-Breakout" / "Adafruit MAX98357 Breakout.brd",
    ["JP1"], "MAX98357", "I2S 3 W class-D amplifier breakout (Adafruit)", "output",
    "A mono I2S amplifier board: it takes digital audio from a microcontroller's I2S pins and drives a small speaker directly.",
    [["Chip", "MAX98357A"], ["Supply", "2.5 to 5.5 V"], ["Output", "3 W into 4 ohm at 5 V (10% THD), per the guide"],
     ["Input", "I2S: LRC, BCLK, DIN, 3.3 to 5 V logic"], ["Speaker", "4 ohm or more (guide)"]],
    ["It is a speaker amplifier, not a pre-amp: do not connect a line-level output to a speaker terminal.",
     "The speaker outputs are bridge-tied, so neither speaker wire goes to ground.",
     "The guide says to power it from 5 V for the most output, even when the logic is 3.3 V.",
     "Changing GAIN needs a power reset to take effect."],
    [S("Adafruit product 3006: I2S 3W Class D Amplifier Breakout - MAX98357A", "https://www.adafruit.com/product/3006",
       "product name, MAX98357A chip, 3 W class-D output"),
     S("Adafruit MAX98357 I2S Class-D Amp guide, mono pinouts", LEARN + "adafruit-max98357-i2s-class-d-mono-amp/pinouts",
       "Vin 2.5 to 5.5 V, LRC/BCLK/DIN 3.3 to 5 V logic, GAIN settings, SD thresholds, power and speaker figures"),
     S("Adafruit MAX98357 Eagle file (Adafruit MAX98357 Breakout.brd)", GH + "Adafruit-MAX98357-I2S-Amp-Breakout",
       "board outline, holes, header pads and silkscreen labels (Vin, GND, SD, GAIN, DIN, BCLK, LRC)")],
    {"Vin": ("power", "Power in, 2.5 to 5.5 V. At 5 V the amp can put up to 2.8 W into the speaker, so the supply should handle about 650 mA (guide).", dict(accepts=[2.5, 5.5])),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "SD": ("ctl", "Shutdown and channel mode. Below 0.16 V it is off. 0.16 to 0.77 V gives the average of left and right, 0.77 to 1.4 V the right channel, above 1.4 V the left channel. The board's 1 Mohm resistor from SD to Vin sets the stereo average at 5 V (guide).", {}),
     "GAIN": ("ctl", "Gain select. Unconnected is 9 dB (the default). GND gives 12 dB, Vin gives 6 dB. A 100 kohm resistor from GAIN to GND gives 15 dB, and from GAIN to Vin gives 3 dB (guide).", {}),
     "DIN": ("sig_in", "I2S data in. Left and right data share this pin. It takes 3.3 to 5 V logic (guide).", {}),
     "BCLK": ("sig_in", "I2S bit clock: tells the amp when to read each data bit. 3.3 to 5 V logic (guide).", {}),
     "LRC": ("sig_in", "I2S left/right clock: says which channel the data on DIN belongs to. 3.3 to 5 V logic (guide).", {})},
    [part("amp", "MAX98357A amplifier chip", "The MAX98357A: it turns I2S digital audio into a high-current PWM output that drives the speaker. It has no analog input.")],
    {"amp": "U1"}, ["I2S"], None,
    dict(title="Play a 440 Hz tone over I2S (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]), "tone_i2s",
    MAX_SKETCH,
    repo="Adafruit-MAX98357-I2S-Amp-Breakout",
    note="The I2S driver used by the sketch is the ESP32 core's legacy driver (driver/i2s.h).")


# ================================================================= PowerBoost 500 Basic
PB_SKETCH = """
// Read the low-battery output (LB) of a PowerBoost 500 Basic.
// Wiring: LB -> D2, GND -> GND. LB is pulled up to the battery voltage on the board, so no pull-up is needed here.
// The guide says LB drops low when the battery falls under 3.2 V.

const int LB_PIN = 2;

void setup() {
  pinMode(LB_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(LB_PIN) == HIGH) {
    Serial.println("battery OK (LB high)");
  } else {
    Serial.println("battery low (LB low): charge it soon");
  }
  delay(1000);
}
"""

simple_board(
    "adafruit-powerboost-500-basic", BRD / "Adafruit-PowerBoost-500-Basic-PCB" / "Adafruit PowerBoost 500 Basic.brd",
    ["JP1"], "TPS61090", "PowerBoost 500 Basic 5 V boost (Adafruit)", "power",
    "A 5 V boost converter: it steps a single LiPo cell (1.8 V and up) up to a steady 5 V USB-style output of up to 500 mA.",
    [["Input", "BAT, 1.8 to 5 V"], ["Output", "5 V, about 5.2 V when running, 500 mA"],
     ["Low battery", "LB goes low below 3.2 V (guide)"], ["Board", "27.9 x 21.6 mm"]],
    ["Keep the wires to BAT short, 3 inches or less: a bench supply or long wires can destroy the boost converter (guide).",
     "EN is pulled high to the battery voltage. Tie it to ground to turn the output off.",
     "The 5V pad is the boosted output: do not push power into it while the board is off."],
    [S("Adafruit product 1903: PowerBoost 500 Basic - 5V USB Boost @ 500mA from 1.8V+", "https://www.adafruit.com/product/1903",
       "product name, 500 mA, input from 1.8 V"),
     S("Adafruit PowerBoost guide pinouts", LEARN + "adafruit-powerboost/pinouts",
       "BAT 1.8 to 5 V, 5V output about 5.2 V, EN and LBO behaviour and the 3.2 V threshold, wire length advice"),
     S("Adafruit PowerBoost 500 Basic Eagle file (Adafruit PowerBoost 500 Basic.brd)", GH + "Adafruit-PowerBoost-500-Basic-PCB",
       "board outline, holes, header pads and silkscreen labels (Bat, GND, EN, LB, GND, 5V)")],
    {"Bat": ("power", "Battery input, 1.8 to 5 V. Higher voltage gives more current and better efficiency (guide). Keep the wires short: 3 inches or less.", dict(accepts=[1.8, 5.0])),
     "GND": ("gnd", "Ground (one of the two GND pads on this header).", {}),
     "EN": ("ctl", "Enable. Pulled high to the battery voltage by default. Connect it to ground to turn the booster off; the output is then disconnected from the input (guide).", {}),
     "LB": ("sig_out", "Low-battery output, labelled LB on the board (the guide calls it LBO). Pulled high to the battery voltage; it drops to 0 V when the battery is under 3.2 V (guide).", dict(drives_v="vcc")),
     "GND_2": ("gnd", "Ground (the second GND pad on this header).", {}),
     "5V": ("power", "Boosted 5 V output. About 5.2 V while running, dipping toward 5 V above 500 mA (guide).", dict(volts=5.2))},
    [part("boost", "TPS61090 boost converter", "The TPS61090 chip (part number from Adafruit's Eagle file): it boosts the battery voltage to 5 V."),
     part("power_led", "Green power LED", "Lights when the 5 V output is on (guide).")],
    {"boost": "U1", "power_led": "PWR"}, [], None,
    dict(title="Read the low-battery pin (LB)", fqbn="arduino:avr:uno", libraries=[]), "read_lb",
    PB_SKETCH,
    repo="Adafruit-PowerBoost-500-Basic-PCB",
    note="The USB connector (CN1) and the battery connector are not part of the header and are drawn as simplified boxes.")


# ================================================================= RFM69 / RFM9x LoRa radio breakout
RFM_SKETCH = """
// Start SPI and read one register from the RFM69 / RFM9x radio, then print the raw value.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, MISO -> D12, MOSI -> D11, CS -> D10.
// RST is not used here; the radio starts with its power-on defaults.
// Version registers, from the radio datasheets: RFM69HCW RegVersion is 0x10 and reads 0x24;
// RFM9x (SX1276) RegVersion is 0x42 and reads 0x12. Reading both tells you which radio is fitted.
#include <SPI.h>

const int CS_PIN = 10;

byte readRegister(byte addr) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(addr & 0x7F);      // top bit 0 = read
  byte value = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
}

void loop() {
  byte v69 = readRegister(0x10);   // RFM69 RegVersion
  byte v9x = readRegister(0x42);   // RFM9x / SX1276 RegVersion
  if (v69 == 0x24)      Serial.println("RFM69 found (RegVersion 0x10 = 0x24)");
  else if (v9x == 0x12) Serial.println("RFM9x LoRa found (RegVersion 0x42 = 0x12)");
  else {
    Serial.print("No radio answered: 0x10 = 0x"); Serial.print(v69, HEX);
    Serial.print(", 0x42 = 0x"); Serial.println(v9x, HEX);
  }
  delay(1000);
}
"""

simple_board(
    "adafruit-rfm69-rfm9x-breakout", BRD / "Adafruit-RFM-LoRa-Radio-Breakout-PCB" / "Adafruit RFM+LoRa Breakout.brd",
    ["JP3", "JP1"], "RFM69", "RFM69HCW / RFM95 LoRa radio breakout (Adafruit)", "wireless",
    "A packet radio breakout (RFM69HCW or RFM9x LoRa): it sends and receives short packets over 433, 868 or 915 MHz with SPI control.",
    [["Radio", "RFM69HCW or RFM9x (LoRa), same pinout"], ["Supply", "3.3 to 6 V in, 150 mA"],
     ["Logic", "SPI and control pins are level shifted, 3 to 5 V safe"], ["Bands", "900 MHz (green or blue dot), 433 MHz (red dot), per the guide"]],
    ["Use an antenna for the band on the board: the guide says the dot colour on the module shows 900 MHz or 433 MHz.",
     "The G1 to G5 pins are 3.3 V logic with no level shifting: do not feed them 5 V.",
     "The guide's wording on RST is contradictory (it says it is pulled high by default and also that pulling it low turns the radio on). Check the radio datasheet before relying on RST.",
     "Supply at least 150 mA: the guide notes that peak radio currents are high."],
    [S("Adafruit product 3070: RFM69HCW Transceiver Radio Breakout - 868 or 915 MHz [RadioFruit]", "https://www.adafruit.com/product/3070",
       "RFM69HCW product and bands"),
     S("Adafruit product 3072: RFM95W LoRa Radio Transceiver Breakout - 868 or 915 MHz [RadioFruit]", "https://www.adafruit.com/product/3072",
       "RFM95W (LoRa) product, same board family"),
     S("HopeRF RFM69HCW datasheet V1.1 (SparkFun mirror)", "https://cdn.sparkfun.com/datasheets/Wireless/General/RFM69HCW-V1.1.pdf",
       "RegVersion at 0x10, value 0x24"),
     S("Semtech SX1276/77/78/79 datasheet (Adafruit mirror)", "https://cdn-shop.adafruit.com/product-files/3179/sx1276_77_78_79.pdf",
       "RegVersion at 0x42, value 0x12 (the LoRa chip inside the RFM9x)"),
     S("Adafruit RFM69HCW and RFM9X LoRa breakouts guide pinouts",
       LEARN + "adafruit-rfm69hcw-and-rfm96-rfm95-rfm98-lora-packet-padio-breakouts/pinouts",
       "Vin 3.3 to 6 V, 150 mA, EN, SCK, MISO, MOSI, CS, RST, G0 and the 3.3 V logic on G0 to G5; dot colour bands"),
     S("Adafruit RFM+LoRa Breakout Eagle file (Adafruit RFM+LoRa Breakout.brd)", GH + "Adafruit-RFM-LoRa-Radio-Breakout-PCB",
       "board outline, holes, header pads and silkscreen labels (VIN, GND, EN, G0, SCK, MISO, MOSI, CS, RST, G1 to G5)")],
    {"VIN": ("power", "Power in, 3.3 to 6 V. The board regulates it to 3.3 V for the radio. Supply at least 150 mA (guide).", dict(accepts=[3.3, 6.0])),
     "GND": ("gnd", "Ground for logic and power.", {}),
     "EN": ("ctl", "Enable for the 3.3 V regulator. Pulled high to Vin by default; pull it low to cut power to the radio completely (guide).", {}),
     "G0": ("sig_out", "Radio GPIO 0, also the IRQ pin: the radio uses it to tell the microcontroller that a packet event happened. 3.3 V logic (guide).", dict(drives_v=3.3)),
     "SCK": ("sig_in", "SPI clock into the radio. Level shifted: safe with 3 to 5 V logic on Vin (guide).", {}),
     "MISO": ("sig_out", "SPI data from the radio to the microcontroller. 3.3 V logic (guide).", dict(drives_v=3.3)),
     "MOSI": ("sig_in", "SPI data from the microcontroller to the radio. Level shifted (guide).", {}),
     "CS": ("sig_in", "SPI chip select: pull low to start a transaction. Level shifted (guide).", {}),
     "RST": ("sig_in", "Radio reset line. The guide's wording is contradictory (see the gotchas); leave it unconnected unless you have checked the datasheet.", {}),
     "G1": ("io", "Radio GPIO 1. Extra radio GPIO for notifications or radio functions. 3.3 V logic, no level shifting (guide).", dict(drives_v=3.3)),
     "G2": ("io", "Radio GPIO 2. 3.3 V logic, no level shifting (guide).", dict(drives_v=3.3)),
     "G3": ("io", "Radio GPIO 3. 3.3 V logic, no level shifting (guide).", dict(drives_v=3.3)),
     "G4": ("io", "Radio GPIO 4. 3.3 V logic, no level shifting (guide).", dict(drives_v=3.3)),
     "G5": ("io", "Radio GPIO 5. 3.3 V logic, no level shifting (guide).", dict(drives_v=3.3))},
    [part("radio", "RFM69HCW radio chip module", "The radio module: the transceiver that sends and receives the packets. The guide says the RFM69 and RFM9x boards have the same pinout."),
     part("shifter", "74HC4050 level shifter (Eagle file)", "A level shifter for the SPI and control inputs, so 3 to 5 V logic is safe (guide: all inputs are level shifted)."),
     part("regulator", "AP2112K-3.3 regulator (Eagle file)", "The 3.3 V regulator for the radio. EN switches it.")],
    {"radio": "U1", "shifter": "U2", "regulator": "U3"}, ["SPI"],
    [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCK", to=f"{UNO}:D13"), dict(pin="MISO", to=f"{UNO}:D12"),
     dict(pin="MOSI", to=f"{UNO}:D11"), dict(pin="CS", to=f"{UNO}:D10")],
    dict(title="Read the RFM69 version register over SPI", fqbn="arduino:avr:uno", libraries=[]), "read_version",
    RFM_SKETCH,
    repo="Adafruit-RFM-LoRa-Radio-Breakout-PCB",
    note="The Eagle file names the header rows JP3 (VIN to RST, G0) and JP1 (G1 to G5).")


# ================================================================= PA1010D mini GPS
PA_SKETCH = SCAN.format(name="PA1010D GPS module", wiring_text="VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA",
                        expect="The product page says the board has an I2C interface and 5 V level safe inputs.")

simple_board(
    "adafruit-mini-gps-pa1010d", BRD / "Adafruit-PA1010D-Mini-GPS-PCB" / "Adafruit PA1010D Mini GPS.brd",
    ["JP1"], "PA1010D", "Mini GPS PA1010D (Adafruit)", "module",
    "A small GPS receiver with an antenna on top and both UART and I2C interfaces, 1 inch square.",
    [["Chip", "MTK3333 family (product page)"], ["Supply", "3.3 to 5 V in"], ["Current", "30 mA during navigation"],
     ["Update rate", "up to 10 location updates a second (product page)"], ["Board", "25.4 x 25.4 mm"]],
    ["It needs a clear view of the sky to get a fix.",
     "The UART and I2C inputs are 5 V level safe, so 5 V boards can drive them directly.",
     "The product page says the PPS output is a one-pulse-per-second timing signal on fix. It is not on the header in this model."],
    [S("Adafruit product 4415: Adafruit Mini GPS PA1010D - UART and I2C - STEMMA QT", "https://www.adafruit.com/product/4415",
       "chip family, 3.3 to 5 V input, 5 V level safe UART and I2C, 30 mA, 10 Hz, board size, STEMMA QT connectors"),
     S("Adafruit PA1010D Mini GPS Eagle file (Adafruit PA1010D Mini GPS.brd)", GH + "Adafruit-PA1010D-Mini-GPS-PCB",
       "board outline, holes, header pads and silkscreen labels (VIN, 3Vo, GND, SCL, SDA, Rst)")],
    {"VIN": ("power", "Power in, 3.3 to 5 V (product page).", dict(accepts=[3.3, 5.0])),
     "3Vo": ("power", "3.3 V output from the onboard regulator (product page: 3.3 V regulator).", dict(volts=3.3)),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "SCL": ("sig_in", "I2C clock. 5 V level safe (product page).", {}),
     "SDA": ("io", "I2C data. 5 V level safe (product page).", dict(drives_v=3.3)),
     "Rst": ("sig_in", "Reset input, labelled Rst on the board. The product page does not describe it; leave it unconnected unless your library needs it.", {})},
    [part("gps", "PA1010D GPS receiver", "The GPS receiver: a MTK3333-family module with a patch antenna on top (product page)."),
     part("regulator", "3.3 V regulator (Eagle file)", "The AP2112K-3.3 regulator (part number from the Eagle file). It lets the board run from 3.3 to 5 V.")],
    {"gps": "X1", "regulator": "U2"}, ["I2C"],
    [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")],
    dict(title="Scan the I2C bus for the GPS", fqbn="arduino:avr:uno", libraries=[]), "find_gps",
    PA_SKETCH,
    repo="Adafruit-PA1010D-Mini-GPS-PCB",
    note="The second header (JP2, unlabelled on the board) is drawn but not listed.")


# ================================================================= microSD breakout
SD_SKETCH = """
// List the files on a microSD card through the built-in SD library.
// Wiring: 5v -> 5V, GND -> GND, CLK -> D13, DO -> D12, DI -> D11, CS -> D10.
// The breakout has a 5 V to 3 V regulator and 3 V level shifting, so a 5 V Uno works with it.
#include <SPI.h>
#include <SD.h>

const int CS_PIN = 10;

void printDirectory(File dir, int depth) {
  while (true) {
    File entry = dir.openNextFile();
    if (!entry) break;
    for (int i = 0; i < depth; i++) Serial.print("  ");
    Serial.print(entry.name());
    if (entry.isDirectory()) {
      Serial.println("/");
      printDirectory(entry, depth + 1);
    } else {
      Serial.print("  ");
      Serial.println(entry.size());
    }
    entry.close();
  }
}

void setup() {
  Serial.begin(9600);
  if (!SD.begin(CS_PIN)) {
    Serial.println("card not found: check the wiring, the card and the CS pin");
    return;
  }
  Serial.println("card OK, files:");
  File root = SD.open("/");
  printDirectory(root, 0);
  root.close();
}

void loop() {
}
"""

simple_board(
    "adafruit-microsd-breakout", BRD / "MicroSD-breakout-board" / "microsd.brd",
    ["JP1"], "4050", "microSD card breakout (Adafruit)", "module",
    "A microSD card socket with a 5 V to 3 V regulator and level shifting, so a 3.3 V or 5 V board can read and write FAT16 or FAT32 cards.",
    [["Card", "microSD, FAT16 and FAT32, up to 2 GB+ (product page: 2 GB or more)"], ["Supply", "5 V in"],
     ["Regulator", "5 V to 3 V, 150 mA for the card"], ["Interface", "SPI, 3 or 4 digital pins"]],
    ["The card is not included.",
     "Use the SD library for FAT16 or FAT32 cards. The product page gives the Arduino wiring as CLK 13, DO 12, DI 11, CS 10.",
     "The CD (card detect) pad is drawn but not listed: the product page does not describe it."],
    [S("Adafruit product 254: MicroSD card breakout board+", "https://www.adafruit.com/product/254",
       "5 V to 3 V regulator (150 mA), 3 V level shifting, Arduino wiring (CLK 13, DO 12, DI 11, CS 10), dimensions, FAT16 and FAT32"),
     S("Adafruit MicroSD breakout Eagle file (microsd.brd)", GH + "MicroSD-breakout-board",
       "board outline, holes, header pads and silkscreen labels (5v, 3v, GND, CLK, DO, DI, CS, CD)")],
    {"5v": ("power", "5 V in: the product page says to connect it to the Arduino's 5V. The onboard regulator makes 3 V for the card. No input range is given, so treat it as a 5 V-only pin.", dict(accepts=[5.0, 5.0])),
     "3v": ("power", "3 V output from the onboard regulator, up to 150 mA for power-hungry cards (product page).", dict(volts=3.0)),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "CLK": ("sig_in", "SPI clock to the card. Pin 13 on an Arduino (product page). Level shifted.", {}),
     "DO": ("sig_out", "Data out from the card to the microcontroller, MISO. Pin 12 on an Arduino (product page).", dict(drives_v=3.0)),
     "DI": ("sig_in", "Data in from the microcontroller to the card, MOSI. Pin 11 on an Arduino (product page).", {}),
     "CS": ("sig_in", "SPI chip select for the card. Pin 10 on an Arduino (product page).", {})},
    [part("socket", "microSD card socket", "The push-push socket that holds the card, slightly over the edge of the board."),
     part("shifter", "74HC4050 level shifter (Eagle file)", "The level shifter (part number from the Eagle file) that makes the SPI lines 3 V safe on 3 V and 5 V boards."),
     part("regulator", "5 V to 3 V regulator (Eagle file)", "The regulator that powers the card.")],
    {"socket": "X1", "shifter": "IC1", "regulator": "IC2"}, ["SPI"],
    [dict(pin="5v", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="CLK", to=f"{UNO}:D13"), dict(pin="DO", to=f"{UNO}:D12"),
     dict(pin="DI", to=f"{UNO}:D11"), dict(pin="CS", to=f"{UNO}:D10")],
    dict(title="List the files on a microSD card", fqbn="arduino:avr:uno", libraries=[]), "list_card",
    SD_SKETCH,
    repo="MicroSD-breakout-board",
    note="The SD library ships with the Arduino AVR core, so no Library Manager install is needed.")


# ================================================================= 128x32 I2C OLED
simple_board(
    "adafruit-oled-128x32-i2c", BRD / "Adafruit-128x32-I2C-OLED-Breakout-PCB" / "Adafruit OLED 128x32 Mono I2C.brd",
    ["JP1"], "LCD1", "0.91 in 128x32 I2C OLED (Adafruit)", "display",
    "A small white 128 by 32 OLED on an SSD1306 driver, controlled over I2C. It runs from 3.3 V or 5 V with an onboard regulator and level shifter.",
    [["Panel", "128 x 32 white OLED, 0.91 in diagonal (product page)"], ["Driver", "SSD1306, I2C"],
     ["I2C address", "0x3C (product page)"], ["Current", "about 20 mA average from 3.3 V (product page)"]],
    ["The I2C address is 0x3C (product page). Scan the bus to confirm it on your board.",
     "The product page says the newer STEMMA QT revision added auto-reset circuitry, so on this board check whether your library needs the RST pin.",
     "The display stays dim if it is left on for long periods (product page: pixels can dim after 1000 hours)."],
    [S("Adafruit product 931: Monochrome 128x32 I2C OLED graphic display", "https://www.adafruit.com/product/931",
       "128x32 panel, SSD1306 over I2C, 0x3C address, 3.3 V regulator and level shifter, 20 mA current, auto-reset note"),
     S("Adafruit OLED 128x32 Mono I2C Eagle file (Adafruit OLED 128x32 Mono I2C.brd)", GH + "Adafruit-128x32-I2C-OLED-Breakout-PCB",
       "board outline, holes, header pads and silkscreen labels (VIN, 3.3V, GND, RST, SCL, SDA)")],
    {"VIN": ("power", "Power in, 3.3 to 5 V: the product page says the OLED's charge pump turns 3.3-5 V into the panel's drive voltage.", dict(accepts=[3.3, 5.0])),
     "3_3V": ("power", "3.3 V from the onboard regulator. It supplies the OLED logic and panel (about 20 mA average, product page).", dict(volts=3.3)),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "RST": ("sig_in", "Reset line for the SSD1306 driver, labelled RST on the board. The product page does not describe its use; see the gotchas.", {}),
     "SCL": ("sig_in", "I2C clock. Level shifted on the board (product page).", {}),
     "SDA": ("io", "I2C data. Level shifted on the board; the OLED side runs at 3.3 V logic (product page).", dict(drives_v=3.3))},
    [part("panel", "128x32 OLED panel", "The 128 by 32 white OLED panel. Each pixel makes its own light, so no backlight is needed (product page).")],
    {"panel": "LCD1"}, ["I2C"],
    [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")],
    dict(title="Scan the I2C bus for the OLED", fqbn="arduino:avr:uno", libraries=[]), "find_oled",
    SCAN.format(name="128x32 OLED", wiring_text="VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA",
                expect="The product page gives the address as 0x3C."),
    repo="Adafruit-128x32-I2C-OLED-Breakout-PCB",
    note="The OLED panel is the only SMD element in the model; the driver and regulator sit on the bottom side, which the model does not draw.")


# ================================================================= MAX4466 electret mic amplifier
MIC_SKETCH = """
// Measure the swing of the MAX4466 microphone amplifier on A0: the peak-to-peak raw reading over 50 ms.
// Wiring: VCC -> 3V3, GND -> GND, OUT -> A0. The output sits at half of VCC when the room is quiet.
// The gain trimmer on the board sets how much the signal is amplified.

void setup() {
  Serial.begin(115200);
}

void loop() {
  unsigned long start = millis();
  int lo = 1023;
  int hi = 0;
  while (millis() - start < 50) {
    int s = analogRead(A0);
    if (s < lo) lo = s;
    if (s > hi) hi = s;
  }
  Serial.print("swing (raw counts): ");
  Serial.println(hi - lo);
}
"""

simple_board(
    "adafruit-max4466-mic-amp", MIC_BRD,
    ["JP1"], "MAX4466", "MAX4466 electret microphone amplifier (Adafruit)", "sensor",
    "An electret microphone with an analog amplifier: it outputs an analog voltage that follows the sound level, with an adjustable gain trimmer.",
    [["Amplifier", "MAX4466 with adjustable gain (product name)"], ["Supply", "2.4 to 5 VDC (guide)"],
     ["Output", "analog, centred on VCC/2 (guide)"], ["Microphone", "electret capsule on the board"]],
    ["The output is centred on VCC/2, so a quiet room reads about half the supply voltage, not zero (guide).",
     "Read OUT with an ADC and measure the swing (peak-to-peak), not the absolute level.",
     "The gain trimmer changes how much the signal is amplified; turn it slowly and watch for clipping."],
    [S("Adafruit product 1063: Electret Microphone Amplifier - MAX4466 with Adjustable Gain", "https://www.adafruit.com/product/1063",
       "product name (MAX4466, adjustable gain)"),
     S("Adafruit Microphone Amplifier breakout guide, assembly and wiring",
       LEARN + "adafruit-microphone-amplifier-breakout/assembly-and-wiring",
       "VCC 2.4 to 5 VDC, the 3.3 V pin wiring, the VCC/2 DC bias on the output, GND"),
     S("Adafruit MAX4466 Mic Amp Eagle file (MAX4466 Mic Amp.brd)", GH + "Adafruit-MAX4466-Electret-Mic-Amplifier-PCBs",
       "board outline, holes, header pads and silkscreen labels (VCC, GND, OUT)")],
    {"VCC": ("power", "Supply, 2.4 to 5 VDC (guide). The guide uses the 3.3 V pin on an Arduino because it is the quietest supply.", dict(accepts=[2.4, 5.0])),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "OUT": ("analog", "Analog audio output, centred on VCC/2 (guide). Connect it to an ADC pin.", {})},
    [part("amp", "MAX4466 amplifier chip", "The MAX4466 (part number from the Eagle file): it amplifies the microphone signal and sets the gain with the trimmer.")],
    {"amp": "U1"}, ["Analog"],
    [dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="OUT", to=f"{UNO}:A0")],
    dict(title="Measure the microphone swing on A0", fqbn="arduino:avr:uno", libraries=[]), "mic_swing",
    MIC_SKETCH,
    repo="Adafruit-MAX4466-Electret-Mic-Amplifier-PCBs",
    note="The electret capsule is a through-hole element on the bottom, so the model draws the amplifier chip only.")

print("adafruit batch 2 written")
