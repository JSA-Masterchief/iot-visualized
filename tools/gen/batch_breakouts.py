"""Batch: Adafruit breakout boards. Geometry comes from Adafruit's own published Eagle PCB files
(parsed by tools/eagle.py); facts come from each product page.

    python batch_breakouts.py <folder with the downloaded .brd files>
"""
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path(sys.argv[1])


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = s.replace("+", "P").replace("-", "M")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


def geometry(cid, chip_key):
    d = eagle.read(BRD / f"{cid}.brd")
    heads = [e for e in d["elements"] if e.get("label_match") and len([q for q in e["pads"] if q["drill"] > 0]) >= 2]
    head = max(heads, key=lambda e: len(e["pads"]))
    header, seen = [], set()
    for q in sorted([q for q in head["pads"] if q["drill"] > 0], key=lambda q: int(q["name"]) if q["name"].isdigit() else 0):
        i = pid_of(q["label"])
        while i in seen:
            i += "_2"
        seen.add(i)
        header.append(dict(x=q["x"], y=q["y"], id=i, label=q["label"]))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e is head:
            continue
        for q in e["pads"]:
            if q["drill"] > 0 and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = [dict(name=e["name"], value=e["value"] or "", package=e["package"] or "",
                pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6)) for q in e["pads"] if q["drill"] == 0])
           for e in d["elements"] if not e.get("bottom") and any(q["drill"] == 0 for q in e["pads"])]
    main = next((e["name"] for e in smd if chip_key.upper() in e["value"].upper()), None)
    if main is None:
        main = max(smd, key=lambda e: len(e["pads"]))["name"]
    reg = next((e["name"] for e in smd if re.search(r"AP2112|MIC5225|SPX3819|LDO|MCP1700|RT9193|TLV7", e["value"], re.I)), None)
    qt = next((e["name"] for e in smd if re.search(r"JST|SH4|STEMMA", e["package"], re.I)), None)
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], header=header, other_th=other, smd=smd)
    return g, main, reg, qt


STD = {
    "VIN": ("power", "Power in, 3 to 5 V. The onboard regulator makes the 3.3 V the sensor needs, so you can power it from either a 3.3 V or a 5 V board."),
    "3VO": ("power", "3.3 V output from the onboard regulator. You can draw a little current (up to about 100 mA) for other parts."),
    "3V": ("power", "3.3 V output from the onboard regulator."),
    "GND": ("gnd", "Ground, shared with your board."),
    "SCL": ("sig_in", "I2C clock. Level-shifted on the board and pulled up, so it works with 3.3 V and 5 V boards."),
    "SDA": ("io", "I2C data. Level-shifted and pulled up on the board."),
    "INT": ("sig_out", "Interrupt output: signals when the sensor has news (new data, a threshold crossed), so your code need not poll."),
    "IRQ": ("sig_out", "Interrupt output, active low: goes low when a touch changes."),
    "RST": ("sig_in", "Reset input. Leave it unconnected for normal use."),
    "RST_N": ("sig_in", "Reset, active low. Leave it unconnected for normal use."),
    "CS": ("sig_in", "Chip select for SPI. Leave it unconnected (pulled high) to use I2C."),
    "SDO": ("sig_out", "SPI data out (MISO). In I2C mode it selects the address."),
    "SDI": ("sig_in", "SPI data in (MOSI). In I2C mode this is SDA."),
    "SCK": ("sig_in", "SPI clock. In I2C mode this is SCL."),
}


def std_pins(header, overrides):
    pins = []
    for h in header:
        key = h["id"].upper()
        spec = overrides.get(h["id"], STD.get(key, ("lead", "")))
        kind, text = spec[0], spec[1]
        extra = {}
        if kind == "power" and key in ("VIN", "VDD", "V", "VP"):
            extra = dict(accepts=[3.0, 5.5])
        elif kind == "power":
            extra = dict(volts=3.3)
        elif kind == "io":
            extra = dict(drives_v=0)
        elif kind == "sig_out":
            extra = dict(drives_v=3.3)
        if len(spec) > 2:  # optional per-pin extras, e.g. the accepted supply range
            extra.update(spec[2])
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


EXTRA_SOURCES = {
    "mpu6050": [("DS3231 datasheet (copy hosted by University of Illinois PHYS 371)", "https://courses.physics.illinois.edu/PHYS371/sp2023/code/DS3231.pdf",
                 "I2C slave address 1101000 (0x68)")],
    "vl53l0x": [("VL53L0X datasheet (STMicroelectronics)", "https://www.st.com/resource/en/datasheet/vl53l0x.pdf",
                 "940 nm VCSEL laser emitter; default I2C address 0x52 (8-bit form)")],
}


def board(cid, pid_num, repo, brd_name, name, chip_key, summary, specs, gotchas, overrides=None, i2c=("SCL", "SDA"),
          expect="", category="sensor", colour=(0.02, 0.02, 0.025), extra_parts=(), sketch=None, sketch_name="find_it",
          code_title="Find it on the I2C bus", libs=(), interfaces=("I2C",), wiring=None, chip_text="",
          src_used="specifications, I2C address, supply, dimensions", learn=None,
          learn_used="regulator and level shifting on the board", reg_part=None):
    g, main, reg, qt = geometry(cid, chip_key)
    parts = [part("chip", chip_key, chip_text or f"The {chip_key} itself: the sensor and its converter, with everything else on the board supporting it.")]
    at = {"chip": main}
    if reg:
        rn, rt = reg_part or ("3.3 V regulator", "Lets the board run from 5 V as well as 3.3 V.")
        parts.append(part("regulator", rn, rt))
        at["regulator"] = reg
    if qt:
        parts.append(part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C: plug-and-play cables, no soldering."))
        at["qt"] = qt
    pins = std_pins(g["header"], overrides or {})
    ids = [p["id"] for p in pins]
    if wiring is None and i2c and i2c[0] in ids and i2c[1] in ids:
        vin = next((i for i in ids if i.upper() in ("VIN", "VDD", "V")), None)
        gnd = next((i for i in ids if i.upper() == "GND"), None)
        wiring = [dict(pin=vin, to=f"{UNO}:5V"), dict(pin=gnd, to=f"{UNO}:GND_1"),
                  dict(pin=i2c[0], to=f"{UNO}:A5"), dict(pin=i2c[1], to=f"{UNO}:A4")]
        wiring = [w for w in wiring if w["pin"]]
    wt = ", ".join(f"{w['pin']} -> {w['to'].split(':')[1]}" for w in (wiring or []))
    build = f'''
    """{name}. Units: mm. Board outline, holes, header pads and component positions extracted from
    Adafruit's published Eagle file ({brd_name}); component shapes are simplified boxes."""
    import kit, fam
    kit.start()
    g = {g!r}
    fam.eagle_board(g, colour={colour!r}, main={main!r}, parts_at={at!r})
    kit.export()
    '''
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), logic_v=3.3,
                camera=[18, 36, 34], specs=specs, pins=pins, parts=parts, gotchas=gotchas,
                model_notes=f"Board outline, holes, header and component positions come from Adafruit's Eagle file in {repo} (the revision published there; newer boards may differ slightly). Component bodies are simplified boxes.",
                sources=[S(f"Adafruit product {pid_num}: {name}", f"https://www.adafruit.com/product/{pid_num}", src_used),
                         S(f"Adafruit PCB files: {repo}", f"https://github.com/adafruit/{repo}", "board outline, header positions and labels, component placement")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=list(libs)))
    data["sources"] += [S(*s) for s in EXTRA_SOURCES.get(cid, [])]
    if learn:
        data["sources"].insert(1, S(f"Adafruit learn guide: {learn.split('/')[-1]}", learn, learn_used))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch or SCAN.format(name=name, wiring_text=wt, expect=expect or "It prints whatever address the board answers on."))


board("bme280", 2652, "Adafruit-BME280-Breakout-PCB", "Adafruit BME280.brd", "BME280 sensor (Adafruit)", "BME280",
      "Temperature, humidity and air pressure in one tiny sensor: accurate enough to work as an altimeter.",
      [["Humidity", "+-3 %"], ["Pressure", "+-1 hPa absolute"], ["Temperature", "+-1.0 C"], ["Altitude", "about +-1 m from pressure"], ["Interfaces", "I2C or SPI"]],
      ["SCK and SDI double as SCL and SDA in I2C mode, which confuses everyone the first time.",
       "It warms itself slightly when read quickly; read every few seconds for accurate temperature.",
       "Altitude needs today's sea-level pressure for your location to be accurate."],
      overrides={"SCK": ("sig_in", "SPI clock, and I2C SCL (connect to the board's SCL in I2C mode)."),
                 "SDI": ("io", "SPI data in, and I2C SDA (connect to the board's SDA in I2C mode)."),
                 "SDO": ("sig_out", "SPI data out. In I2C mode it picks the address: high (default) or low."),
                 "CS": ("sig_in", "SPI chip select. Leave unconnected for I2C.")},
      i2c=("SCK", "SDI"), interfaces=("I2C", "SPI"),
      learn="https://learn.adafruit.com/adafruit-bme280-humidity-barometric-pressure-temperature-sensor-breakout")
board("bmp280", 2651, "Adafruit-BMP280-Breakout-PCB", "Adafruit BMP280 STEMMA QT.brd", "BMP280 pressure sensor (Adafruit)", "BMP280",
      "Air pressure and temperature, precise enough to tell which floor of a building you are on.",
      [["Pressure", "+-1 hPa absolute"], ["Temperature", "+-1.0 C"], ["Altitude", "about +-1 m"], ["Interfaces", "I2C or SPI"]],
      ["It has no humidity sensor; that is the BME280.",
       "SCK and SDI are also SCL and SDA in I2C mode.",
       "Pressure also changes with the weather, so altitude drifts over hours."],
      overrides={"SCK": ("sig_in", "SPI clock, and I2C SCL."), "SDI": ("io", "SPI data in, and I2C SDA."),
                 "SDO": ("sig_out", "SPI data out; in I2C mode it picks the address."), "CS": ("sig_in", "SPI chip select. Leave unconnected for I2C.")},
      i2c=("SCK", "SDI"), interfaces=("I2C", "SPI"),
      learn="https://learn.adafruit.com/adafruit-bmp280-barometric-pressure-plus-temperature-sensor-breakout")
board("sht31", 2857, "Adafruit-SHT31-Sensor-Breakout-PCB", "Adafruit SHT31 Breakout.brd", "SHT31-D humidity sensor (Adafruit)", "SHT31",
      "A high-accuracy Sensirion temperature and humidity sensor with a simple I2C interface.",
      [["Humidity", "+-2 % RH"], ["Temperature", "+-0.3 C"], ["I2C address", "0x44 or 0x45"], ["Board", "12.7 x 18 x 2.6 mm"]],
      ["Keep it away from the warm regulator and microcontroller, or it measures their heat.",
       "Two addresses only: two sensors per bus at most without a multiplexer.",
       "The PTFE filter keeps dust out; do not poke it."],
      overrides={"ADR": ("sig_in", "Address select: low = 0x44 (default), high = 0x45."),
                 "RST": ("sig_in", "Reset, active low. Leave unconnected."),
                 "ALR": ("sig_out", "Alert output: goes active when temperature or humidity crosses a limit you set."),
                 "VIN": ("power", "Power in, 2.5 to 5 V, straight to the sensor. The guide gives no regulator: give VIN the same voltage as your board's logic level.", dict(accepts=[2.5, 5.0])),
                 "SCL": ("sig_in", "I2C clock. Pulled up to VIN on the board (10K), so its logic level follows VIN."),
                 "SDA": ("io", "I2C data. Pulled up to VIN on the board (10K), so its logic level follows VIN.")},
      expect="Expect 0x44 (or 0x45 with ADR high).", learn="https://learn.adafruit.com/adafruit-sht31-d-temperature-and-humidity-sensor-breakout",
      learn_used="power and I2C pin descriptions")
board("aht20", 4566, "Adafruit-AHT20-PCB", "Adafruit AHT20 Temperature & Humidity.brd", "AHT20 humidity sensor (Adafruit)", "AHT20",
      "An inexpensive, reasonably accurate temperature and humidity sensor for 3.3 V or 5 V boards.",
      [["Humidity", "0 to 100 %, +-3 % typical"], ["Temperature", "-40 to 85 C, +-1 C typical"], ["I2C address", "0x38"], ["Supply", "3.3 or 5 V"]],
      ["Only one address (0x38), so one per I2C bus.", "Like any humidity sensor, it reads high right after you breathe on it; let it settle."],
      overrides={"VIN": ("power", "Power in, 2.7 to 5.5 V, straight to the sensor. The guide gives no regulator: give VIN the same voltage as your board's logic level.", dict(accepts=[2.7, 5.5])),
                 "SCL": ("sig_in", "I2C clock. Pulled up to VIN on the board (10K), so its logic level follows VIN."),
                 "SDA": ("io", "I2C data. Pulled up to VIN on the board (10K), so its logic level follows VIN.")},
      expect="Expect 0x38.", learn="https://learn.adafruit.com/adafruit-aht20", learn_used="power and I2C pin descriptions")
board("mcp9808", 1782, "Adafruit-MCP9808-Breakout-PCB", "Adafruit MCP9808 Breakout.brd", "MCP9808 temperature sensor (Adafruit)", "MCP9808",
      "A precise digital thermometer, 0.25 C typical accuracy, with eight possible addresses so you can put many on one bus.",
      [["Range", "-40 to 125 C"], ["Accuracy", "0.25 C typical"], ["Supply", "2.7 to 5.5 V"], ["I2C address", "0x18 to 0x1F"], ["Board", "21 x 13 x 2 mm"]],
      ["There is no regulator: VDD powers the chip directly, 2.7 to 5.5 V.",
       "Set A0-A2 differently on each sensor before putting several on one bus."],
      overrides={"Vdd": ("power", "Power, 2.7 to 5.5 V, straight to the chip (no regulator on this board)."),
                 "Gnd": ("gnd", "Ground."),
                 "Alert": ("sig_out", "Alert output, open drain: active when the temperature passes a limit you set."),
                 "A0": ("sig_in", "Address bit 0 (pulled low on the board)."), "A1": ("sig_in", "Address bit 1."), "A2": ("sig_in", "Address bit 2.")},
      expect="Expect 0x18 with A0-A2 low.")
board("vl53l0x", 3317, "Adafruit-VL53L0X-ToF-Distance-Sensor-PCB", "Adafruit VL530X STEMMA QT.brd", "VL53L0X laser distance sensor (Adafruit)", "VL53L0X",
      "Measures distance by timing a pulse of invisible laser light: about 5 cm to 1.2 m, regardless of the target's colour.",
      [["Range", "about 50 to 1200 mm"], ["Method", "time of flight, 940 nm laser"], ["Power", "chip needs 2.8 V; the board regulates"], ["Interface", "I2C"]],
      ["Bright sunlight and shiny or very dark targets shorten the range.",
       "Every VL53L0X starts at the same address. For several, hold the others in reset with XSHUT and change addresses one by one.",
       "Peel off the protective film over the sensor windows."],
      overrides={"GPIO": ("sig_out", "Interrupt output: signals when a measurement is ready. It runs at 2.8 V logic and has no level shifting.", {"drives_v": 2.8}),
                 "XSHUT": ("sig_in", "Shutdown, active low. Pull low to turn the sensor off (used to give several sensors different addresses)."),
                 "VIN": ("power", "Power in, 3 to 5 V. The onboard regulator makes 2.8 V for the sensor chip, not 3.3 V."),
                 "SCL": ("sig_in", "I2C clock. Level-shifted on the board, so it works with 3.3 V and 5 V boards."),
                 "SDA": ("io", "I2C data. Level-shifted on the board, so it works with 3.3 V and 5 V boards.")},
      chip_text="The VL53L0X: a laser emitter and a single-photon detector array that times reflections.",
      reg_part=("2.8 V regulator", "Lets the board run from 3 to 5 V and makes the 2.8 V the sensor chip needs."),
      learn="https://learn.adafruit.com/adafruit-vl53l0x-micro-lidar-distance-sensor-breakout", learn_used="power and I2C pin descriptions")
board("apds9960", 3595, "Adafruit-APDS9960-Breakout-PCB", "APDS-9960 Rev B.brd", "APDS-9960 gesture sensor (Adafruit)", "APDS9960",
      "Senses hand swipes (up, down, left, right), proximity, colour and ambient light, all in one small chip.",
      [["Functions", "gesture, proximity, RGB colour, ambient light"], ["Proximity", "up to a few centimetres, 8-bit"], ["Supply", "3.3 or 5 V"], ["Interface", "I2C"]],
      ["Gestures only work within about 10 cm, with a clear view.",
       "Its IR LED is pulsed hard; a weak supply makes readings jumpy."],
      overrides={"Gnd": ("gnd", "Ground."), "Int": ("sig_out", "Interrupt output, active low: a gesture or proximity event happened.")},
      learn="https://learn.adafruit.com/adafruit-apds9960-breakout")
board("tsl2591", 1980, "Adafruit-TSL2591-Breakout-PCB", "Adafruit TSL2591 Original.brd", "TSL2591 light sensor (Adafruit)", "TSL2591",
      "A light sensor with a huge range: from starlight (188 micro-lux) to bright sun (88,000 lux).",
      [["Range", "188 uLux to 88,000 lux"], ["Dynamic range", "600,000,000 : 1"], ["Supply", "3.3 to 5 V into the regulator"], ["I2C address", "0x29 and 0x28"], ["Board", "19 x 16 x 1 mm"]],
      ["It answers on two addresses (0x28 and 0x29), so nothing else can use either.",
       "It has separate visible and infrared channels; lux is computed from both."],
      overrides={"Vin": ("power", "Power in, 3.3 to 5 V (onboard regulator)."), "3vo": ("power", "3.3 V from the regulator."),
                 "Int": ("sig_out", "Interrupt output: light crossed a threshold.")},
      expect="Expect 0x28 and 0x29.")
board("ina219", 904, "Adafruit-INA219-Current-Sensor-PCB", "Adafruit INA219 STEMMA QT.brd", "INA219 current sensor (Adafruit)", "INA219",
      "Measures the current flowing to a load and the voltage it gets, through a tiny resistor on the board, and reports both over I2C.",
      [["Accuracy", "+-1 % (INA219A) or +-0.5 % (INA219B) over temperature"], ["Measures", "current and high-side voltage"], ["Interface", "I2C"]],
      ["It goes in series on the positive side: supply into VIN+, load from VIN-.",
       "Its ground must be shared with the circuit being measured, or the bus voltage reads wrong.",
       "Mind the shunt's current rating; too much current overheats it."],
      overrides={"VINM": ("lead", "Measurement input: from the load (the current leaves through here)."),
                 "VINP": ("lead", "Measurement input: from the supply (the current enters here)."),
                 "VIN": ("power", "Power in, 3 to 5 VDC, as the product page says. It powers the sensor chip."),
                 "SCL": ("sig_in", "I2C clock. Connect it to your board's SCL."),
                 "SDA": ("io", "I2C data. Connect it to your board's SDA.")},
      chip_text="The INA219 measures the tiny voltage across the 0.1 Ohm shunt resistor and the bus voltage, and calculates current and power.")
board("ds3231", 3013, "Adafruit-DS3231-Precision-RTC-Breakout-PCB", "Adafruit DS3231 RTC Breakout.brd", "DS3231 precision RTC (Adafruit)", "DS3231",
      "A real-time clock that keeps time to about a minute a year, even with the power off, thanks to a backup coin cell and a temperature-compensated crystal.",
      [["Accuracy", "temperature-compensated (about a minute per year)"], ["Backup", "CR1220 coin cell"], ["Board", "23 x 17.6 x 7.2 mm"], ["Interface", "I2C"]],
      ["Put the coin cell in, or the time is lost at every power cut.",
       "The chip's time starts wrong; set it once from code (the RTClib example uses the compile time)."],
      overrides={"Vin": ("power", "Power in, 3.3 to 5 V."),
                 "BAT": ("power", "Backup battery connection (the coin cell is on the board; this pin is for an external one)."),
                 "32K": ("sig_out", "A 32.768 kHz clock output, open drain."),
                 "SQW": ("sig_out", "Square wave or alarm interrupt output, open drain."),
                 "RST_N": ("sig_in", "Reset, active low.")},
      category="module", expect="Expect 0x68.")
board("pcf8523", 3295, "Adafruit-PCF8523-RTC-Breakout-PCB", "Adafrruit PCF8523 QT.brd", "PCF8523 RTC (Adafruit)", "PCF8523",
      "An inexpensive real-time clock with a coin-cell backup, for logging and time-stamping.",
      [["Interface", "I2C, address 0x68"], ["Supply", "3.3 or 5 V"], ["Board", "25.5 x 21.7 x 4.8 mm"], ["Mounting holes", "2.2 mm, 25 mm apart"]],
      ["It drifts a few seconds a day; use the DS3231 for long-term accuracy.",
       "Address 0x68 clashes with the MPU-6050 and DS3231 defaults."],
      overrides={"SQW": ("sig_out", "Square wave / interrupt output."),
                 "VIN": ("power", "Power in, 3 to 5 V, straight to the chip. The guide says there is no on-board regulator, so give VIN the same voltage as your board's logic level."),
                 "SCL": ("sig_in", "I2C clock. Connect it to your board's SCL. The product page says it runs on 3.3 V or 5 V logic."),
                 "SDA": ("io", "I2C data. Connect it to your board's SDA. The product page says it runs on 3.3 V or 5 V logic.")},
      category="module", expect="Expect 0x68.", learn="https://learn.adafruit.com/adafruit-pcf8523-real-time-clock", learn_used="power and I2C pin descriptions")
board("max9814", 1713, "Adafruit-MAX9814-AGC-Microphone-PCB", "Adafruit MAX9814.brd", "MAX9814 microphone amplifier (Adafruit)", "MAX9814",
      "A microphone with automatic gain control: quiet sounds get boosted, loud ones get turned down, so the output stays in range.",
      [["Output", "about 2 Vpp on a 1.25 V bias"], ["Gain", "40, 50 or 60 dB (G pin)"], ["Board", "26 x 14 mm"]],
      ["The output sits at 1.25 V with no sound; subtract that before measuring volume.",
       "Automatic gain means you cannot use it to measure absolute loudness."],
      overrides={"VP": ("power", "Supply, 2.7 to 5.5 V."), "G": ("sig_in", "Gain: unconnected = 60 dB, to GND = 50 dB, to V+ = 40 dB."),
                 "Out": ("sig_out", "Audio out, about 2 Vpp centred on 1.25 V. Connect to an analog input."),
                 "AR": ("sig_in", "Attack/release ratio: unconnected 1:4000, to GND 1:2000, to V+ 1:500.")},
      i2c=None, interfaces=("Analog audio",), src_used="product name, gain and attack/release options, board size (26 x 14 mm)",
      wiring=[dict(pin="VP", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="Out", to=f"{UNO}:A0")],
      sketch_name="loudness", code_title="Sound level", sketch="""
// MAX9814: peak-to-peak sound level on A0 over 50 ms windows.
// Wiring: V+ -> 5V, GND -> GND, Out -> A0

void setup() {
  Serial.begin(115200);
}

void loop() {
  unsigned long t0 = millis();
  int lo = 1023, hi = 0;
  while (millis() - t0 < 50) {
    int v = analogRead(A0);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.println(hi - lo);      // bigger = louder
}
""", chip_text="The MAX9814 amplifier with automatic gain control, next to the electret microphone capsule.")
board("adxl345", 1231, "Adafruit_ADXL345_PCB", "ADXL345 STEMMA QT.brd", "ADXL345 accelerometer (Adafruit)", "ADXL345",
      "A 3-axis accelerometer: measures tilt, motion and taps, with ranges from +-2 g to +-16 g.",
      [["Ranges", "+-2, +-4, +-8 or +-16 g"], ["Axes", "X, Y, Z"], ["I2C address", "0x53"], ["Supply", "3 or 5 V (regulator and level shifting)"]],
      ["Lower ranges give finer resolution; pick the smallest range that does not clip.",
       "At rest it reads about 1 g pointing down: that is gravity, not an error."],
      expect="Expect 0x53.", learn="https://learn.adafruit.com/adxl345-digital-accelerometer")
board("lis3dh", 2809, "Adafruit-LIS3DH-Breakout-PCB", "Adafruit LIS3DH Original.brd", "LIS3DH accelerometer (Adafruit)", "LIS3DH",
      "A low-power 3-axis accelerometer with tap and free-fall detection, over I2C or SPI.",
      [["Ranges", "+-2, +-4, +-8 or +-16 g"], ["Resolution", "10 bit"], ["Interfaces", "I2C (2 addresses) or SPI"]],
      ["In I2C mode SDO selects between its two addresses.",
       "It also has three ADC inputs on the board edge (A1-A3 pads), handy for extra analog readings."],
      overrides={"Vin": ("power", "Power in, 3 to 5 V."), "SDO": ("sig_out", "SPI data out; in I2C mode it selects the address."),
                 "INT": ("sig_out", "Interrupt output: tap, free fall or data ready.")}, interfaces=("I2C", "SPI"))
board("mpu6050", 3886, "Adafruit-MPU6050-PCB", "Adafruit MPU6050.brd", "MPU-6050 accelerometer and gyro (Adafruit)", "MPU6050",
      "Six axes of motion: a 3-axis accelerometer plus a 3-axis gyroscope, the classic part for balancing robots and drones.",
      [["Sensors", "3-axis accelerometer + 3-axis gyroscope"], ["Supply", "3.3 or 5 V logic"], ["Board", "26.0 x 17.8 x 4.6 mm"], ["Interface", "I2C"]],
      ["Gyros drift over time; combine them with the accelerometer (a complementary or Kalman filter).",
       "Address 0x68 is also the address of the DS3231 real-time clock, so the two cannot share a bus at their defaults."],
      expect="Expect 0x68 (or 0x69).", learn="https://learn.adafruit.com/mpu6050-6-dof-accelerometer-and-gyro")
board("bno055", 2472, "Adafruit-BNO055-Breakout-PCB", "Adafruit BNO055 STEMMA QT.brd", "BNO055 orientation sensor (Adafruit)", "BNO055",
      "A 9-axis motion sensor with its own processor that does the sensor fusion for you: it outputs ready-made orientation angles.",
      [["Sensors", "accelerometer, gyroscope, magnetometer"], ["Output", "fused orientation (Euler angles or quaternions)"], ["I2C address", "0x28 (default) or 0x29"], ["Board", "20 x 27 x 4 mm"]],
      ["It calibrates itself as you move it; readings are poor until the calibration status reaches 3.",
       "It uses I2C clock stretching, which some boards (notably the ESP8266) handle badly."],
      overrides={"3V": ("power", "3.3 V from the regulator."), "RST": ("sig_in", "Reset, active low.")}, expect="Expect 0x28.",
      learn="https://learn.adafruit.com/adafruit-bno055-absolute-orientation-sensor")
board("sgp30", 3709, "Adafruit-SGP30-PCB", "SGP30 Rev C.brd", "SGP30 air quality sensor (Adafruit)", "SGP30",
      "Measures volatile organic compounds and estimates CO2-equivalent levels indoors.",
      [["eCO2", "400 to 60,000 ppm"], ["TVOC", "0 to 60,000 ppb"], ["Accuracy", "about 15 % of reading"], ["Interface", "I2C"]],
      ["eCO2 is estimated from VOCs, not measured; use a real CO2 sensor (SCD-40) for CO2.",
       "It needs about 15 seconds after power-up, and days of running to settle its baseline."],
      overrides={"1V8": ("power", "1.8 V output from the board's regulator for the sensor; usually left unconnected.", dict(volts=1.8)),
                 "VIN": ("power", "Power in, 3 to 5 V. The onboard regulator makes 1.8 V for the sensor chip; the 1V8 pin is that output.")},
      reg_part=("1.8 V regulator", "Lets the board run from 3 to 5 V and makes the 1.8 V the sensor chip needs."),
      learn="https://learn.adafruit.com/adafruit-sgp30-gas-tvoc-eco2-mox-sensor", learn_used="power and I2C pin descriptions")
board("ccs811", 3566, "Adafruit-CCS811-Breakout-PCB", "Adafruit CCS811 STEMMA QT.brd", "CCS811 air quality sensor (Adafruit)", "CCS811",
      "Detects volatile organic compounds and estimates indoor eCO2, from a heated metal-oxide sensor.",
      [["eCO2", "400 to 8,192 ppm"], ["TVOC", "0 to 1,187 ppb"], ["I2C address", "0x5A"], ["Interface", "I2C"]],
      ["It needs a 48-hour burn-in when new, and about 20 minutes to warm up each time.",
       "It uses I2C clock stretching; some boards need a slower bus speed."],
      overrides={"RST_N": ("sig_in", "Reset, active low."), "WAKE_N": ("sig_in", "Wake, active low: must be low for the sensor to talk. Tie it to GND if unused.")},
      expect="Expect 0x5A.", learn="https://learn.adafruit.com/adafruit-ccs811-air-quality-sensor")
print("breakout batch written")
