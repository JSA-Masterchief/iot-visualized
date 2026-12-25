"""Batch: Adafruit sensor and module breakouts (adafruit group, batch 1).

Geometry comes from Adafruit's own published Eagle PCB files (github.com/adafruit/<repo>, parsed with
tools/eagle.py). Every board lists the header labels it expects; the generator refuses a board whose
labels differ from that list, or whose header failed the silkscreen label match. The expected labels
and every pin text were checked against the Adafruit product page or learn guide.

    python batch_adafruit_1.py <folder with the downloaded .brd files>
"""
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path(sys.argv[1])
REG = r"AP2112|AP2127|AP7312|AP3602|MIC5225|LP5907|SPX3819|LDO|MCP1700|RT9193|RT9361|TLV7"


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = s.replace("+", "P").replace("-", "M")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


def header_pads(d, name):
    el = next(e for e in d["elements"] if e["name"] == name)
    if not el.get("label_match"):
        raise SystemExit(f"{name}: silkscreen labels did not match the header pads")
    th = sorted([q for q in el["pads"] if q["drill"] > 0], key=lambda q: int(q["name"]) if q["name"].isdigit() else 0)
    return [dict(x=q["x"], y=q["y"], label=q["label"]) for q in th]


def geometry(cid, chip_key, heads, expect):
    """heads: element names of the labelled header(s); the first one is the main row, the rest are drawn
    as extra rows (their pins are added by the build code)."""
    d = eagle.read(BRD / f"{cid}.brd")
    rows = []
    for name in heads:
        rows.append(header_pads(d, name))
    labels = [[h["label"] for h in r] for r in rows]
    if [x for r in labels for x in r] != expect:
        raise SystemExit(f"{cid}: header labels {labels} do not match the expected {expect}")
    header, seen, extra = [], set(), []
    for r_i, r in enumerate(rows):
        out = []
        for h in r:
            i = pid_of(h["label"])
            while i in seen:
                i += "_2"
            seen.add(i)
            out.append(dict(x=h["x"], y=h["y"], id=i, label=h["label"]))
        (header if r_i == 0 else extra).append(out)
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    head_names = set(heads)
    other = []
    for e in d["elements"]:
        if e["name"] in head_names:
            continue
        for q in e["pads"]:
            if q["drill"] > 0 and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = [dict(name=e["name"], value=e["value"] or "", package=e["package"] or "",
                pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6)) for q in e["pads"] if q["drill"] == 0])
           for e in d["elements"] if not e.get("bottom") and any(q["drill"] == 0 for q in e["pads"])]
    # the chip: the element whose value names it, else the largest non-regulator SMD part
    hit = [e for e in smd if chip_key and chip_key.upper() in e["value"].upper()]
    if hit:
        chip_el, chip_text = hit[0]["name"], True
    else:
        cands = [e for e in smd if not re.search(REG, e["value"], re.I) and len(e["pads"]) >= 4]
        chip_el, chip_text = max(cands, key=lambda e: len(e["pads"]))["name"], False
    reg = next((e["name"] for e in smd if re.search(REG, e["value"], re.I)), None)
    qt = next((e["name"] for e in smd if re.search(r"JST|SH4|STEMMA", e["package"], re.I)), None)
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], header=header[0], other_th=other, smd=smd)
    return g, extra, chip_el, chip_text, reg, qt


STD = {
    "VIN": ("power", "Power in, 3 to 5 V. The onboard regulator makes the 3.3 V the sensor needs, so you can power it from either a 3.3 V or a 5 V board."),
    "3VO": ("power", "3.3 V output from the onboard regulator. You can draw a little current (up to about 100 mA) for other parts."),
    "GND": ("gnd", "Ground, shared with your board."),
    "SCL": ("sig_in", "I2C clock. Level-shifted and pulled up on the board, so it works with 3.3 V and 5 V boards."),
    "SDA": ("io", "I2C data. Level-shifted and pulled up on the board."),
}


def std_pins(header, overrides):
    pins = []
    for h in header:
        if h["label"] in overrides:
            spec = overrides[h["label"]]
            kind, text = spec[0], spec[1]
            extra = dict(spec[2]) if len(spec) > 2 else {}
        else:
            key = h["label"].upper()
            if key not in STD:
                raise SystemExit(f"no default text for header label {h['label']}; add an override")
            kind, text = STD[key]
            extra = {}
        if kind == "power" and "accepts" not in extra and "volts" not in extra:
            extra["accepts"] = [3.0, 5.5] if h["label"].upper() == "VIN" else None
            if extra["accepts"] is None:
                extra["volts"] = 3.3
                del extra["accepts"]
        if kind == "io" and "drives_v" not in extra:
            extra["drives_v"] = 0
        if kind == "sig_out" and "drives_v" not in extra:
            extra["drives_v"] = 3.3
        pins.append(pin(h["id"], h["label"], kind, text, [], **extra))
    return pins


SCAN = """
// Find the {name} on the I2C bus and print its address.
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

MUX_SKETCH = """
// Select each channel of the TCA9548A in turn and scan it for devices.
// Wiring: VIN -> 5V, GND -> GND, SDA -> A4, SCL -> A5
// The multiplexer answers at 0x70; writing one bit of a byte picks the channel.

#include <Wire.h>

const byte MUX = 0x70;

void selectChannel(byte bits) {
  Wire.beginTransmission(MUX);
  Wire.write(bits);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (byte ch = 0; ch < 8; ch++) {
    selectChannel(1 << ch);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(": ");
    int found = 0;
    for (byte a = 1; a < 127; a++) {
      if (a == MUX) continue;
      Wire.beginTransmission(a);
      if (Wire.endTransmission() == 0) {
        Serial.print("0x");
        Serial.print(a, HEX);
        Serial.print(' ');
        found++;
      }
    }
    if (!found) Serial.print("none");
    Serial.println();
  }
  selectChannel(0);   // turn all channels off
  Serial.println();
  delay(3000);
}
"""


EXTRA_SOURCES = {
    "veml6075": [("VEML6075 datasheet (Vishay, copy at cdn.components.ru)", "https://cdn.components.ru/media/PDF/3212368.pdf",
                  "operating supply voltage VDD 1.7 to 3.6 V (recommended operating conditions); 7-bit I2C slave address 0x10")],
    "htu31d": [("HTU31D datasheet (TE Connectivity REV3, copy on SparkFun CDN)", "https://cdn.sparkfun.com/assets/0/8/1/7/2/ENG_DS_HTU31_RHT_SENSOR_IC_3.pdf",
                "I2C address 0x40 (IC_Add pin to GND) or 0x41 (IC_Add to VDD through 10 kOhm); RST pin pulse width and unused-pin recommendation")],
    "bmp390": [("BMP390 datasheet (Bosch Sensortec)", "https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf",
                "I2C slave address 0x77 (SDO to VDDIO) or 0x76 (SDO to GND)")],
    "dps310": [("DPS310 datasheet (Infineon)", "https://community.infineon.com/gfawx74859/attachments/gfawx74859/KnowledgeBaseArticles/10104/3/Infineon-DPS310-DataSheet.pdf",
                "I2C address 0x77 by default, 0x76 when SDO is pulled to GND")],
}


def board(cid, pid_num, repo, brd_name, name, chip_key, summary, specs, gotchas, expect, overrides,
          learn=None, heads=("JP1",), interfaces=("I2C",),
          i2c=("SCL", "SDA"), wiring_pins=None, expect_text="It prints whatever address the board answers on.",
          sketch=None, sketch_name="find_it", code_title="Find it on the I2C bus", note="", chip_name="", chip_desc="",
          category="sensor", reg_part=None):
    g, extra_rows, chip_el, chip_txt, reg, qt = geometry(cid, chip_key, list(heads), expect)
    parts = [part("chip", chip_name or name, chip_desc)]
    at = {"chip": chip_el}
    if reg:
        rn, rt = reg_part or ("3.3 V regulator", "Lets the board run from 5 V as well as 3.3 V.")
        parts.append(part("regulator", rn, rt))
        at["regulator"] = reg
    if qt:
        parts.append(part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C: plug-and-play cables, no soldering."))
        at["qt"] = qt
    pins = std_pins(g["header"], overrides)
    for r in extra_rows:
        pins += std_pins(r, overrides)
    ids = [p["id"] for p in pins]
    if i2c and i2c[0] in ids and i2c[1] in ids:
        vin = next((i for i in ids if i.upper() == "VIN"), None)
        gnd = next((i for i in ids if i.upper() == "GND"), None)
        wiring = [dict(pin=vin, to=f"{UNO}:5V"), dict(pin=gnd, to=f"{UNO}:GND_1"),
                  dict(pin=i2c[0], to=f"{UNO}:A5"), dict(pin=i2c[1], to=f"{UNO}:A4")]
        wiring = [w for w in wiring if w["pin"]]
    else:
        wiring = []
    if wiring_pins is not None:
        wiring = wiring_pins
    wt = ", ".join(f"{w['pin']} -> {w['to'].split(':')[1]}" for w in wiring)
    rows_extra = [[dict(x=h["x"], y=h["y"], id=h["id"], label=h["label"]) for h in r] for r in extra_rows]
    build = f'''
    """{name}. Units: mm. Board outline, holes, header pads and labels, and component positions come from
    Adafruit's Eagle file ({repo} / {brd_name}); component bodies are simplified boxes. {note}"""
    import kit, fam
    kit.start()
    g = {g!r}
    rows = {rows_extra!r}
    fam.eagle_board(g, colour=(0.02, 0.02, 0.025), main={(chip_el if chip_txt else None)!r}, parts_at={at!r})
    p = fam._p()
    for r in rows:
        # extra header rows: pads are drawn by eagle_board (as other_th); add the pins here
        cx = sum(h["x"] for h in r) / len(r)
        out = 1 if cx > 0 else -1
        for i, h in enumerate(r):
            kit.male_pin("hx_" + h["id"], h["x"], h["y"], 1.6, p["gold"], p["plastic"])
            st = 3.0 if i % 2 == 0 else 6.2
            kit.pin_anchor(h["id"], h["x"] + out * st, h["y"], 1.6 + 0.8)
    kit.export()
    '''
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), logic_v=3.3,
                camera=[18, 36, 34], specs=specs, pins=pins, parts=parts, gotchas=gotchas,
                model_notes=(f"Board outline, holes, header pads and labels, and component positions come from Adafruit's Eagle file "
                             f"{brd_name} in {repo}. The header labels were checked against Adafruit's "
                             f"{'learn guide' if learn else 'product page'}. Component bodies are simplified boxes; "
                             f"the exact package of the chip is not modelled. {note}").strip(),
                sources=[S(f"Adafruit product {pid_num}", f"https://www.adafruit.com/product/{pid_num}", "specifications, I2C address and pin notes on the product page"),
                         S(f"Adafruit PCB files: {repo}", f"https://github.com/adafruit/{repo}", "board outline, header positions and labels, component placement")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    data["sources"] += [S(*s) for s in EXTRA_SOURCES.get(cid, [])]
    if learn:
        data["sources"].insert(1, S(f"Adafruit learn guide: {learn.split('/')[-1]}", learn, "pin descriptions in the Adafruit guide"))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch or SCAN.format(name=name, wiring_text=wt, expect=expect_text))


# ---------------------------------------------------------------- parts
board("as7341", 4698, "Adafruit-AS7341-PCB", "Adafruit_AS7341.brd", "AS7341 colour sensor (Adafruit)", "AS7341",
      "A 10-channel light sensor: it measures how much light falls in eight overlapping colour bands, plus white, near-infrared and flicker.",
      [["Channels", "8 colour bands, clear, near-infrared and flicker detection"], ["ADC", "16-bit, 6 channels (an internal SuperMUX routes the sensors to them)"],
       ["Supply", "3.3 V or 5 V boards (product guide)"], ["Interface", "I2C, plus optional INT and GPIO pins"]],
      ["Eleven readable sensor elements share six ADC channels, so one full reading takes several steps inside the chip.",
       "The colour bands overlap, so a reading is a set of counts per band, not a single colour name.",
       "INT and GPIO need setup from the datasheet; the basic code does not use them."],
      ["VIN", "GND", "SCL", "SDA", "GPIO", "INT"],
      {"VIN": ("power", "Power in, 3 to 5 V. The onboard regulator makes 1.8 V for the sensor chip, not 3.3 V."),
       "INT": ("sig_out", "Interrupt pin. Set up the AS7341 to pull it low when a condition is met, such as new measurement data being ready. The datasheet explains the setup."),
       "GPIO": ("io", "General-purpose input/output on the AS7341. It can be used to trigger measurements. Optional.")},
      learn="https://learn.adafruit.com/adafruit-as7341-10-channel-light-color-sensor-breakout",
      heads=["JP1"], chip_name="AS7341 light sensor", chip_desc="The AS7341 spectral sensor: photodiodes, filters and a 16-bit ADC, in a 3 x 2 mm package.",
      note="The AS7341 chip is in a small package that the model shows only as a box.",
      reg_part=("1.8 V regulator", "Lets the board run from 3 to 5 V and makes the 1.8 V the sensor chip needs."))

board("bh1750", 4681, "Adafruit-BH1750-PCB", "Adafruit BH1750.brd", "BH1750 light sensor (Adafruit)", "BH1750",
      "A digital ambient light sensor that reports light in lux over I2C: useful for dimming a screen or telling day from night.",
      [["Range", "0 to 65,535 lux (65K+ per the product page)"], ["Resolution", "16-bit"], ["Interface", "I2C"],
       ["Supply", "3 to 5 V into the regulator"], ["Connector", "STEMMA QT"]],
      ["Reaching 100,000 lux needs calibration and a changed measurement time, according to the product page.",
       "The ADDR pin selects the I2C address. Leave it alone unless a second BH1750 shares the bus.",
       "The STEMMA QT cable carries power and I2C, so it needs no soldering."],
      ["VIN", "3Vo", "GND", "SCL", "SDA", "ADDR"],
      {"ADDR": ("sig_in", "Address select. Pulling it high, or closing the solder jumper on the back, changes the I2C address. Leave it alone for the default.")},
      learn="https://learn.adafruit.com/adafruit-bh1750-ambient-light-sensor", heads=["JP1"],
      chip_name="BH1750 light sensor", chip_desc="The BH1750 light sensor chip from Rohm, which converts light to a 16-bit lux reading.")

board("bme680", 3660, "Adafruit-BME680-PCB", "Adafruit BME680.brd", "BME680 sensor (Adafruit)", "BME680",
      "Temperature, humidity, air pressure and a gas (VOC) sensor in one module, over I2C or SPI.",
      [["Measures", "temperature, humidity, pressure and VOC gas (as one resistance value)"], ["Accuracy", "humidity +-3 %, pressure +-1 hPa, temperature +-1.0 C"],
       ["Altitude", "about +-1 m as an altimeter"], ["Interfaces", "I2C or SPI"]],
      ["The gas reading is one resistance value for all VOCs together; it cannot tell gases apart.",
       "Run it for 48 hours when new to burn it in, and about 30 minutes before each use, as the product page advises.",
       "SCK and SDI are also the I2C clock and data pins, so the SPI and I2C labels are easy to mix up."],
      ["VIN", "3Vo", "GND", "SCK", "SDO", "SDI", "CS"],
      {"SCK": ("sig_in", "SPI clock input to the sensor. On this board the I2C clock (SCL) uses this same pin."),
       "SDO": ("sig_out", "SPI data out from the sensor. For I2C use, the data and clock are SDI and SCK, so this pin is not needed."),
       "SDI": ("io", "SPI data in to the sensor. On this board the I2C data line (SDA) uses this same pin."),
       "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction. Several BME680s can share SCK, SDO and SDI, each with its own CS.")},
      learn="https://learn.adafruit.com/adafruit-bme680-humidity-temperature-barometic-pressure-voc-gas", heads=["JP1"],
      i2c=("SCK", "SDI"), interfaces=("I2C", "SPI"),
      chip_name="BME680 sensor", chip_desc="The Bosch BME680: pressure, humidity, temperature and gas sensing elements with a heated metal-oxide gas sensor.")

board("bmp390", 4816, "Adafruit-BMP3xx-PCB", "Adafruit BMP390.brd", "BMP390 pressure sensor (Adafruit)", None,
      "A precise barometric pressure and altitude sensor (BMP390) with I2C or SPI and a STEMMA QT connector.",
      [["Accuracy", "relative about +-3 Pa (about +-0.25 m of altitude)"], ["Temperature", "+-0.5 C"], ["Interfaces", "I2C or SPI"],
       ["I2C address", "0x77 by default"], ["Supply", "3 to 5 V into the regulator"]],
      ["For absolute altitude, enter the sea-level pressure for your location; the weather changes it.",
       "Leave SDO and CS disconnected for I2C use, as the Adafruit guide says.",
       "The address is 0x77 by default; the ADDR jumper on the board changes it (see the guide)."],
      ["VIN", "3Vo", "GND", "SCL", "SDO", "SDA", "CS", "INT"],
      {"SCL": ("sig_in", "I2C clock. This pin is also the SPI clock (SCK) on this board."),
       "SDA": ("io", "I2C data. This pin is also the SPI data-in pin (SDI on the original version)."),
       "SDO": ("sig_out", "SPI data out. Leave it disconnected for I2C use."),
       "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction. Leave it disconnected for I2C use."),
       "INT": ("sig_out", "Interrupt output. The sensor can signal when data is ready; the Adafruit library does not use it.")},
      learn="https://learn.adafruit.com/adafruit-bmp388", heads=["JP1"], i2c=("SCL", "SDA"), interfaces=("I2C", "SPI"),
      chip_name="BMP390 pressure sensor", chip_desc="The BMP390 barometric pressure sensor chip, a surface-mount part soldered to the board.",
      note="The silkscreen reads BMP390 and product 4816 is the BMP390; the Eagle file names the chip BMP388 (the same pinout).")

board("dps310", 4494, "Adafruit-DPS310-PCB", "Adafruit DPS310.brd", "DPS310 pressure sensor (Adafruit)", None,
      "A high-precision barometric pressure and altitude sensor, precise enough to measure altitude changes of about 2 cm.",
      [["Pressure range", "300 to 1200 hPa"], ["Accuracy", "+-1 hPa absolute; up to +-0.002 hPa in high-precision mode"], ["Temperature", "+-0.5 C"],
       ["Interfaces", "I2C or SPI"], ["Operating temperature", "-40 to 85 C"]],
      ["For absolute altitude to about 1 m, set the sea-level pressure for your location.",
       "The I2C address is 0x77; pulling SDO low (or bridging the back jumper) makes it 0x76.",
       "SCK, SDI and SDO are shared with SPI, so connect them for the interface you use."],
      ["VIN", "3Vo", "GND", "SCK", "SDO", "SDI", "CS"],
      {"SCK": ("sig_in", "SPI clock. This is also the I2C clock (SCL) on this board."),
       "SDO": ("sig_out", "SPI data out. This pin is also the I2C address pin: pull it low to GND, or bridge the solder jumper on the back, to change the address from 0x77 to 0x76."),
       "SDI": ("io", "SPI data in. This is also the I2C data line (SDA) on this board."),
       "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction.")},
      learn="https://learn.adafruit.com/adafruit-dps310-precision-barometric-pressure-sensor", heads=["JP1"],
      i2c=("SCK", "SDI"), interfaces=("I2C", "SPI"),
      chip_name="DPS310 pressure sensor", chip_desc="The Infineon DPS310 barometric pressure sensor chip, with a temperature sensor built in.")

board("ens160", 5606, "Adafruit-ENS160-PCB", "Adafruit ENS160.brd", "ENS160 gas sensor (Adafruit)", None,
      "A gas sensor that estimates indoor air quality: TVOC, eCO2 and an AQI value, over I2C.",
      [["Outputs", "TVOC, eCO2 and AQI"], ["Gases", "reducing gases (VOCs) and oxidising gases"], ["Warm-up", "under 3 minutes; under 1 hour to reach full start-up"],
       ["I2C address", "0x53 (default)"], ["Supply", "3 to 5 V into the regulator"]],
      ["The ENS160 replaces the CCS811 but needs new driver code, so CCS811 sketches will not run as they are.",
       "The libraries do not support SPI; use I2C, where the pins are labelled SCK and SDI.",
       "Give it time: it needs warm-up, and the product page says to calibrate it against known sources for precise values."],
      ["VIN", "3Vo", "GND", "SCK", "SDO", "SDI", "CS", "INT"],
      {"SCK": ("sig_in", "I2C clock (labelled SCK on the board). In SPI mode it is the SPI clock, which the libraries do not support."),
       "SDO": ("sig_in", "Address pin: connect it to GND to change the I2C address to the other option (the default is 0x53)."),
       "SDI": ("io", "I2C data (labelled SDI on the board). In SPI mode it is the SPI data-in pin."),
       "CS": ("sig_in", "SPI chip select. Not used for I2C, which is the mode the libraries support."),
       "INT": ("sig_out", "Interrupt output. It can be pulled low when a sensor reading crosses a threshold.")},
      learn="https://learn.adafruit.com/adafruit-ens160-mox-gas-sensor", heads=["JP2"],
      i2c=("SCK", "SDI"), interfaces=("I2C",),
      chip_name="ENS160 gas sensor", chip_desc="The ScioSense ENS160 metal-oxide gas sensor with its heater control and I2C interface.")

board("htu21d", 1899, "Adafruit-HTU21D-Breakout-PCB", "Adafruit HTU21D-F STEMMA QT.brd", "HTU21D-F humidity sensor (Adafruit)", "HTU21D",
      "A humidity and temperature sensor on a STEMMA QT board, with a PTFE filter over the sensing element.",
      [["Humidity", "+-2 % typical, optimised for 5 to 95 % RH"], ["Temperature", "+-1 C from -30 to 90 C"], ["I2C address", "0x40 (fixed)"],
       ["Board", "25.5 x 17.0 x 5.0 mm"]],
      ["The address is fixed at 0x40, so only one HTU21D-F can sit on an I2C bus.",
       "Accuracy drops outside 5 to 95 % RH; readings still work there.",
       "The white plastic on top is the PTFE filter that keeps the sensor clean."],
      ["VIN", "3Vo", "GND", "SCL", "SDA"],
      {"SCL": ("sig_in", "I2C clock. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
       "SDA": ("io", "I2C data. Level-shifted on the board, so it works with 3.3 V and 5 V boards.")},
      learn="https://learn.adafruit.com/adafruit-htu21d-f-temperature-humidity-sensor", heads=["JP1"],
      chip_name="HTU21D-F sensor", chip_desc="The HTU21D-F humidity and temperature sensor chip, with a PTFE filter.")

board("htu31d", 4832, "Adafruit-HTU31-PCB", "Adafruit HTU31D.brd", "HTU31-D humidity sensor (Adafruit)", None,
      "A third-generation TE humidity and temperature sensor with CRC-checked data, an on-board heater and a reset pin.",
      [["Humidity", "+-2 % at 20 to 100 % RH, at 0 to 70 C"], ["Temperature", "+-0.2 C from 0 to 100 C"], ["I2C address", "0x40 or 0x41 (ADDR pin, sensor IC_Add)"],
       ["Extras", "on-board heater, reset pin, CRC on every reading"]],
      ["Use the heater only to dry condensation: temperature readings are not accurate while it is on.",
       "Each reading carries a CRC, so check it in your code before you trust the value.",
       "The ADDR pin picks 0x40 or 0x41, which lets two sensors share one bus."],
      ["VIN", "GND", "SCL", "SDA", "RST", "ADDR"],
      {"VIN": ("power", "Power in. The product page says the sensor works with 3.3 V to 5 V power and logic."),
       "SCL": ("sig_in", "I2C clock. Connect it to your board's SCL."),
       "SDA": ("io", "I2C data. Connect it to your board's SDA."),
       "RST": ("sig_in", "Reset input (sensor pin RST): a pulse of at least 1 us resets the sensor. If you do not use it, the datasheet recommends a 10 kOhm pull-up to VDD."),
       "ADDR": ("sig_in", "Address select (the sensor's IC_Add pin): to GND gives 0x40, to VDD through 10 kOhm gives 0x41, so two sensors can share one bus. Hold it steady during each I2C transfer (datasheet).")},
      heads=["JP1"], learn=None,
      chip_name="HTU31-D sensor", chip_desc="The TE HTU31-D humidity and temperature sensor chip, with a heater.",
      expect_text="Expect 0x40 (or 0x41 with ADDR set).")

board("mlx90640", 4407, "Adafruit-MLX90640-PCB", "Adafruit MLX90640 IR Thermal Camera.brd", "MLX90640 thermal camera (Adafruit)", "MLX90640",
      "A 32 by 24 array of infrared sensors: 768 temperature readings per frame over I2C, a low-resolution thermal camera.",
      [["Array", "24 x 32 pixels (768 readings per frame)"], ["Field of view", "55 x 35 degrees (this version)"], ["Measures", "-40 to 300 C; +-2 C from 0 to 100 C"],
       ["Frame rate", "up to 16 Hz"], ["Supply", "3.3 to 5 V; 3.3 V regulator on board"]],
      ["The Arduino code needs about 20 KB of RAM, so a SAMD21 or SAMD51 board is the usual choice (product page).",
       "A checkerboard dither appears when the sensor moves; the sensor reads each frame in two halves, so this is normal.",
       "The 55-degree and 110-degree boards share the same electronics; only the lens length differs (learn guide)."],
      ["VIN", "3Vo", "GND", "SCL", "SDA"], {},
      learn="https://learn.adafruit.com/adafruit-mlx90640-ir-thermal-camera", heads=["JP2"],
      chip_name="MLX90640 sensor array", chip_desc="The Melexis MLX90640 infrared sensor array, with its lens above it.",
      note="This is the 55-degree version; the 110-degree version uses the same board.")

board("mprls", 3965, "Adafruit-MPRLS-Pressure-Sensor-Breakout-PCB", "Adafruit MPR pressure sensor.brd", "MPRLS pressure sensor (Adafruit)", None,
      "A ported pressure sensor with a stainless-steel port for a tube: it measures pressure inside a closed space, 0 to 25 PSI absolute, over I2C.",
      [["Range", "0 to 25 PSI absolute"], ["Port", "stainless steel, 2.5 mm diameter, 3.7 mm long"], ["I2C address", "0x18 (fixed)"],
       ["Resolution", "24-bit ADC"], ["Supply", "3 to 5 V into the regulator"]],
      ["It measures absolute pressure: at sea level the reading is about 14.5 PSI.",
       "No tubing is included; buy tubing that fits the 2.5 mm port.",
       "The address is fixed at 0x18 and cannot be changed."],
      ["VIN", "3Vo", "GND", "SCL", "SDA", "EOC", "RST"],
      {"SCL": ("sig_in", "I2C clock. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
       "SDA": ("io", "I2C data. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
       "RST": ("sig_in", "Hardware reset input. It is pulled up by default; drive it to ground to reset the board. 3 to 5 V logic safe."),
       "EOC": ("sig_out", "End-of-conversion output. It toggles when a reading is ready. Optional: leave it disconnected and the code asks the chip instead.")},
      learn="https://learn.adafruit.com/adafruit-mprls-ported-pressure-sensor-breakout", heads=["JP1"],
      chip_name="MPRLS pressure sensor", chip_desc="The Honeywell MPR series pressure sensor, mounted in a metal port.",
      expect_text="Expect 0x18.")

board("pmsa003i", 4632, "Adafruit-PMSA003I-PCB", "Adafruit PMSA003I.brd", "PMSA003I air quality sensor (Adafruit)", None,
      "A particle sensor that reports PM1.0, PM2.5 and PM10 once a second over I2C, so it works on boards without a serial port.",
      [["Measures", "PM1.0, PM2.5 and PM10 (standard and environmental units)"], ["Update", "once per second"],
       ["Particle sizes", "0.3 to 10 micrometres in size bins"], ["Supply", "3.3 V or 5 V (onboard 5 V boost circuit)"],
       ["Active current", "up to 100 mA"]],
      ["Inside it is a UART sensor; this board converts it to I2C, so no serial code is needed.",
       "The product page gives an operating range of -10 to 60 C and 0 to 99 % humidity.",
       "The SET pin: low puts the sensor to sleep, high lets it work."],
      ["VIN", "3Vo", "GND", "SCL", "SDA", "RST", "SET"],
      {"RST": ("sig_in", "Module reset, active low: pull it low to reset the module."),
       "SET": ("sig_in", "Set pin: high while the sensor works; low puts it in sleep mode.")},
      learn="https://learn.adafruit.com/pmsa003i", heads=["JP3"],
      chip_name="PMSA003I particle sensor", chip_desc="The laser particle sensor module inside the breakout, with its own microprocessor.")

board("sgp40", 4829, "Adafruit-SGP40-PCB", "Adafruit SGP40.brd", "SGP40 air quality sensor (Adafruit)", None,
      "A gas sensor that returns a VOC index from 0 to 500 over I2C; the heater and analog reading are handled inside the chip.",
      [["Output", "VOC index, 0 to 500"], ["Gases", "volatile organic compounds and H2"], ["Interface", "I2C, no clock stretching"],
       ["Humidity compensation", "optional, from an external humidity sensor"], ["Supply", "3 to 5 V into the regulator"]],
      ["It gives a VOC index, not TVOC or eCO2 values; the SGP30 gives those.",
       "Like all VOC sensors it varies; calibrate against known sources for precise results, and use it for trends.",
       "Humidity compensation needs an external humidity sensor that writes RH% to it over I2C."],
      ["VIN", "3.3V", "GND", "SCL", "SDA"],
      {"3.3V": ("power", "3.3 V output from the onboard regulator. You can draw up to about 100 mA from it.", {"volts": 3.3})},
      learn="https://learn.adafruit.com/adafruit-sgp40", heads=["JP3"],
      chip_name="SGP40 gas sensor", chip_desc="The Sensirion SGP40 gas sensor: a metal-oxide plate with its own heater and control chip.")

board("sht40", 4885, "Adafruit-SHT40-PCB", "Adafruit SHT40.brd", "SHT40 humidity sensor (Adafruit)", None,
      "A Sensirion temperature and humidity sensor with a true I2C interface and a fixed address, 0x44.",
      [["Humidity", "+-1.8 % RH typical (25 to 75 %)"], ["Temperature", "+-0.2 C typical (0 to 75 C)"], ["Range", "0 to 100 % RH, -40 to 125 C"],
       ["I2C address", "0x44 (fixed)"], ["Current", "0.4 uA average at 1 Hz (bare sensor)"]],
      ["The address 0x44 cannot be changed, so two SHT40s need a multiplexer such as the TCA9548A on one bus.",
       "The 0.4 uA figure is for the bare sensor; the board's regulator draws more.",
       "The sensor has a variable-power heater to dry condensation (product page)."],
      ["VIN", "3Vo", "GND", "SCL", "SDA"], {},
      learn="https://learn.adafruit.com/adafruit-sht40-temperature-humidity-sensor", heads=["JP2"],
      chip_name="SHT40 sensor", chip_desc="The Sensirion SHT40 temperature and humidity sensor chip.",
      expect_text="Expect 0x44.")

board("shtc3", 4636, "Adafruit-SHTC3-PCB", "Adafruit_SHTC3.brd", "SHTC3 humidity sensor (Adafruit)", None,
      "A Sensirion humidity and temperature sensor with a true I2C interface, on a STEMMA QT board.",
      [["Humidity", "+-2 % RH typical, 0 to 100 %"], ["Temperature", "+-0.2 C typical, -40 to 125 C"], ["I2C address", "0x70"],
       ["Power-up", "within 1 ms"], ["Supply", "3 to 5 V into the regulator"]],
      ["The header has no address pin, so 0x70 is the only address this board can have.",
       "Pull-up resistors and capacitors are already on the board (product page); one set on the bus is enough."],
      ["VIN", "3Vo", "GND", "SCL", "SDA"], {},
      learn="https://learn.adafruit.com/adafruit-sensirion-shtc3-temperature-humidity-sensor", heads=["JP2"],
      chip_name="SHTC3 sensor", chip_desc="The Sensirion SHTC3 temperature and humidity sensor chip.",
      expect_text="Expect 0x70.")

board("si1145", 1777, "Adafruit-Si1145-Light-Sensor-PCB", "Adafruit Si1145 Breakout.brd", "Si1145 UV and light sensor (Adafruit)", "SI1145",
      "A visible, infrared and UV-index light sensor. The UV index is calculated from visible and IR light, not measured directly.",
      [["Visible light", "400 to 800 nm"], ["Infrared", "550 to 1000 nm"], ["Output", "visible, IR and an estimated UV index"],
       ["I2C address", "0x60"], ["Supply", "3 to 5 V (onboard regulator and level shifting)"]],
      ["The UV index is an estimate from visible and IR light, not a real UV measurement; the VEML6075 has real UVA and UVB sensors.",
       "The LED pin is for an IR LED used for proximity sensing, as the guide shows. The guide gives no current limit for that LED.",
       "The guide does not use the INT pin; leave it unconnected unless your code reads it."],
      ["Vin", "GND", "3Vo", "INT", "LED", "SCL", "SDA"],
      {"INT": ("sig_out", "Interrupt output from the chip. The guide does not use it."),
       "LED": ("sig_out", "Drives an IR LED for proximity sensing: the guide connects an IR LED to this pin.", {"drives_v": 0})},
      learn="https://learn.adafruit.com/adafruit-si1145-breakout-board-uv-ir-visible-sensor", heads=["JP1"],
      chip_name="Si1145 sensor", chip_desc="The Silicon Labs Si1145 optical sensor chip, with visible, IR and UV-index measurements.",
      expect_text="Expect 0x60.")

board("si7021", 3251, "Adafruit-Si7021-PCB", "Adafruit Si7021 Temperature and Humidity.brd", "Si7021 humidity sensor (Adafruit)", "SI7021",
      "A Silicon Labs humidity and temperature sensor on a STEMMA QT board, with a PTFE filter.",
      [["Humidity", "+-3 % RH, over the 0 to 80 % RH range"], ["Temperature", "+-0.4 C, from -10 to 85 C"], ["Interface", "I2C"],
       ["Supply", "3 to 5 V into the regulator"]],
      ["The humidity accuracy is specified for 0 to 80 % RH only.",
       "The white flat part on top is a PTFE filter that keeps the sensor clean.",
       "The product page describes 3.3 V and 5 V use; the onboard regulator and level shifting make both safe."],
      ["VIN", "3Vo", "GND", "SCL", "SDA"],
      {"SCL": ("sig_in", "I2C clock. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
       "SDA": ("io", "I2C data. Level-shifted on the board, so it works with 3.3 V and 5 V boards.")},
      learn="https://learn.adafruit.com/adafruit-si7021-temperature-plus-humidity-sensor", heads=["JP1"],
      chip_name="Si7021 sensor", chip_desc="The Silicon Labs Si7021 humidity and temperature sensor chip.")

board("tca9548a", 2717, "Adafruit-TCA9548A-I2C-Multiplexer-PCB", "Adafruit TCA9548A.brd", "TCA9548A I2C multiplexer (Adafruit)", None,
      "A 1-to-8 I2C multiplexer: it gives you eight separate I2C buses, so devices with the same address can share one microcontroller.",
      [["Channels", "8 separate I2C buses (SD0/SC0 to SD7/SC7)"], ["Address", "0x70 to 0x77 (set by A0 to A2)"],
       ["Supply", "3 to 5 V (use your board's logic level)"], ["Control", "write one byte to pick the channel or channels"]],
      ["Pick a channel by writing a byte to the mux; then talk to the device on that channel as usual.",
       "RST is pulled high by default; connect it to GND to reset the multiplexer.",
       "Changing A0 to A2 gives each TCA9548A its own address, so two can share one control bus."],
      ["VIN", "GND", "SDA", "SCL", "RST", "A0", "A1", "A2", "SD0", "SC0", "SD1", "SC1",
       "SD2", "SC2", "SD3", "SC3", "SD4", "SC4", "SD5", "SC5", "SD6", "SC6", "SD7", "SC7"],
      {"VIN": ("power", "Power in, 3 to 5 V, straight to the chip. The guide gives no regulator: give VIN the same voltage as your board's logic level.", {"accepts": [3.0, 5.0]}),
       "SCL": ("sig_in", "I2C clock for the multiplexer chip itself. Connect it to your board's SCL."),
       "SDA": ("io", "I2C data for the multiplexer chip itself. Connect it to your board's SDA."),
       "RST": ("sig_in", "Reset, active low: pulled high by default. Connect it to GND to reset the multiplexer."),
       "A0": ("sig_in", "Address select, lowest bit. Low by default (address 0x70); connect it to Vin to set this bit."),
       "A1": ("sig_in", "Address select, middle bit. Low by default; connect it to Vin to set this bit."),
       "A2": ("sig_in", "Address select, highest bit. Low by default; connect it to Vin to set this bit."),
       **{f"SD{n}": ("io", f"Channel {n} data (the SDA side of the multiplexed bus {n}). Each channel is a separate I2C bus.") for n in range(8)},
       **{f"SC{n}": ("sig_in", f"Channel {n} clock (the SCL side of the multiplexed bus {n}).") for n in range(8)}},
      learn="https://learn.adafruit.com/adafruit-tca9548a-1-to-8-i2c-multiplexer-breakout", heads=["JP3", "JP1"],
      chip_name="TCA9548A multiplexer", chip_desc="The TCA9548A 1-to-8 I2C switch chip.",
      category="module", sketch=MUX_SKETCH, sketch_name="mux_scan", code_title="Scan each multiplexer channel",
      expect_text="Expect 0x70, and the devices you put on each channel.")

board("vcnl4040", 4161, "Adafruit-VCNL4040-PCB", "Adafruit VCNL4040.brd", "VCNL4040 proximity and light sensor (Adafruit)", "VCNL4040",
      "A two-in-one sensor: it detects an object up to about 200 mm away and measures light up to 6553 lux.",
      [["Proximity", "0 to 200 mm (approximate)"], ["Light", "0.0125 to 6553 lux"], ["Interface", "I2C"],
       ["Interrupt", "INT pin for proximity or lux thresholds"], ["Supply", "3 to 5 V into the regulator"]],
      ["The lux range depends on the integration time: at 80 ms the top reading is 6553.5 lux.",
       "Proximity readings are approximations, as the product page says; they are not a precise ruler.",
       "The INT pin is pulled low when a threshold you set is crossed."],
      ["VIN", "3Vo", "GND", "SCL", "SDA", "INT"],
      {"INT": ("sig_out", "Interrupt pin: pulled low when a proximity or lux threshold you set is crossed."),
       "SCL": ("sig_in", "I2C clock. Connect it to your board's SCL. The product page says the board is made for 3.3 V and 5 V logic."),
       "SDA": ("io", "I2C data. Connect it to your board's SDA. The product page says the board is made for 3.3 V and 5 V logic.")},
      learn="https://learn.adafruit.com/adafruit-vcnl4040-proximity-sensor", heads=["JP1"],
      chip_name="VCNL4040 sensor", chip_desc="The Vishay VCNL4040 proximity and ambient light sensor chip.")

board("veml6075", 3964, "Adafruit-VEML6075-UV-Sensor-PCB", "Adafruit VEML6075.brd", "VEML6075 UVA and UVB sensor (Adafruit)", None,
      "A real UVA and UVB light sensor with a UV index calculation, over I2C.",
      [["Bands", "UVA and UVB (true UV sensing)"], ["I2C address", "0x10"], ["Supply", "chip 1.7 to 3.6 V (datasheet); board VIN 3 to 5 V"],
       ["Output", "UVA and UVB counts; UV index with the calibration registers"]],
      ["The UVA and UVB counts become a UV index only after the calibration step in the datasheet.",
       "Unlike the Si1145, which estimates UV from visible and IR light, this one has a real UV-sensitive element.",
       "The breakout includes a regulator and level shifting, so 3 V and 5 V boards both work."],
      ["VIN", "3Vo", "GND", "SCL", "SDA"],
      {"SCL": ("sig_in", "I2C clock. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
       "SDA": ("io", "I2C data. Level-shifted on the board, so it works with 3.3 V and 5 V boards.")},
      learn="https://learn.adafruit.com/adafruit-veml6075-uva-uvb-uv-index-sensor", heads=["JP2"],
      chip_name="VEML6075 sensor", chip_desc="The Vishay VEML6075 UVA and UVB sensor chip.",
      expect_text="Expect 0x10.")

board("vl6180x", 3316, "Adafruit-VL6180X-ToF-Distance-Sensor-PCB", "Adafruit VL6180X.brd", "VL6180X distance sensor (Adafruit)", "VL6180X",
      "A time-of-flight distance sensor for very short range, about 5 to 100 mm, that also includes a light sensor.",
      [["Range", "about 5 to 100 mm (150 to 200 mm seen in good conditions)"], ["Also", "an ambient light sensor"], ["Interface", "I2C"],
       ["Chip supply", "2.8 V, from the onboard regulator"], ["Input", "3 to 5 V"]],
      ["For longer distances use the VL53L0X (50 to 1200 mm) or the VL53L1X (up to about 4 m).",
       "The GPIO pin is not level shifted and runs at 2.8 V logic, so a 3.3 V or 5 V input may not read it reliably.",
       "XSHUT is pulled high; pull it low to put the sensor in shutdown."],
      ["VIN", "GND", "SCL", "SDA", "GPIO", "XSHUT"],
      {"VIN": ("power", "Power in, 3 to 5 V. The onboard regulator makes 2.8 V for the sensor chip, not 3.3 V."),
       "SCL": ("sig_in", "I2C clock. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
       "SDA": ("io", "I2C data. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
       "GPIO": ("sig_out", "Data-ready output. It signals that a measurement is ready, which saves polling. It runs at 2.8 V and has no level shifting.", {"drives_v": 2.8}),
       "XSHUT": ("sig_in", "Shutdown pin, active low, pulled high by default. Pulling it low shuts the sensor down. A level-shifting diode makes 3 to 5 V logic safe.")},
      learn="https://learn.adafruit.com/adafruit-vl6180x-time-of-flight-micro-lidar-distance-sensor-breakout", heads=["JP2"],
      chip_name="VL6180X sensor", chip_desc="The ST VL6180X time-of-flight ranging and ambient light sensor chip.",
      reg_part=("2.8 V regulator", "Lets the board run from 3 to 5 V and makes the 2.8 V the sensor chip needs."))

board("vl53l1x", 3967, "Adafruit-VL53L1X-PCB", "Adafruit VL53L1X.brd", "VL53L1X distance sensor (Adafruit)", None,
      "A long-range time-of-flight distance sensor: about 30 mm to 4 m, with a narrow 940 nm laser beam.",
      [["Range", "about 30 to 4000 mm"], ["Update rate", "up to 50 Hz"], ["Field of view", "about 27 degrees"],
       ["Interface", "I2C up to 400 kHz, default address 0x29"], ["Laser", "940 nm, Class 1"]],
      ["The beam is narrow, so it measures the surface straight in front of the sensor.",
       "XSHUT (shutdown) lets you give several sensors different addresses: hold the others low while you set each one's address in software.",
       "The GPIO interrupt output runs at 2.8 V logic."],
      ["VIN", "GND", "SCL", "SDA", "GPIO", "XSHUT"],
      {"VIN": ("power", "Power in, 3 to 5 V. The onboard regulator makes 2.8 V for the sensor chip, not 3.3 V."),
       "GPIO": ("sig_out", "Interrupt output from the sensor, at 2.8 V logic. It can be read by 3.3 V and most 5 V inputs.", {"drives_v": 2.8}),
       "XSHUT": ("sig_in", "Shutdown pin, active low. It is level shifted, so 3 V or 5 V logic is safe. Hold it low to shut the sensor down.")},
      learn="https://learn.adafruit.com/adafruit-vl53l1x", heads=["JP2"],
      chip_name="VL53L1X sensor", chip_desc="The ST VL53L1X long-range time-of-flight sensor chip, with a 940 nm laser.",
      expect_text="Expect 0x29.",
      reg_part=("2.8 V regulator", "Lets the board run from 3 to 5 V and makes the 2.8 V the sensor chip needs."))

print("adafruit batch 1 written")
