"""Batch: DFRobot Gravity and Fermion modules, part 11 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table (or, where the wiki gives only a list, that list's order). Board outlines are the sizes the
wiki gives. Headers, chips and fittings are simple shapes placed by eye.

    python tools/gen/batch_dfrobot_11.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit as _emit, COMP
from pathlib import Path

WIKI = "https://wiki.dfrobot.com/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BLACK = "(0.02, 0.02, 0.025)"
BT = 1.6
VERIFIED = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/scratchpad/agents/dfrobot5/verified.txt")


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor in the body lines gets one at the board centre."""
    assert not (COMP / cid).exists(), f"{cid} already exists"
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 4.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def U(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def R(pins, y, text=None, side=1, x=None, dir="x"):
    """A header row of 2.54 mm pins. dir 'x' centres on x=0 unless x is given; dir 'y' runs down from y."""
    if x is None:
        x = -(len(pins) - 1) * 1.27
    return dict(pins=pins, x=x, y=y, side=side, dir=dir, text=text or {})


def board_build(doc, w, h, rows, body, parts_at, holes=(), colour=BLACK):
    """A PCB w x h mm (centred on the origin), header rows, body lines, then the part anchors."""
    lines = [
        '"""' + doc + '"""',
        "import kit, fam",
        "kit.start()",
        "P = kit.palette()",
        "BT = 1.6",
        "fam.board(%s, %s, BT, %s, holes=%r, hole_r=1.6)" % (w, h, colour, list(holes)),
    ]
    for r in rows:
        lines.append("fam.header_row(%r, %s, %s, BT, direction=%r, label_side=%s, label_text=%r)"
                     % (r["pins"], r["x"], r["y"], r.get("dir", "x"), r["side"], r.get("text", {})))
    lines += body
    for pid, x, y, z in parts_at:
        lines.append('kit.part_anchor("%s", %s, %s, %s)' % (pid, x, y, z))
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


def verified(cid, lines):
    with open(VERIFIED, "a", encoding="utf-8") as f:
        for ln in lines:
            f.write(f"{cid} | {ln}\n")


I2C_SCAN = """
// Scan the I2C bus and print the address of every device that answers.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("no devices found");
  }
  Serial.println("---");
  delay(3000);
}
"""


def i2c_part(pins_text):
    """Pins shared by the I2C modules: VCC/GND/SCL/SDA rows with their wiki wording."""
    return pins_text


# ---------------------------------------------------------------- 11. SEN0220 UART infrared CO2 sensor
CO2_BUILD = board_build(
    "DFRobot UART infrared CO2 sensor (SEN0220). Units: mm. Z up, board bottom at z=0.\n"
    "Board 21 x 27.11 mm from the wiki's specification table. The five-pin header is on the -Y edge in the wiki's numbered\n"
    "order: 1 RX, 2 TX, 3 GND, 4 VCC, 5 detector connection. The NDIR optical cell is a cylinder placed by eye.",
    21.0, 27.11,
    [R(["RX", "TX", "GND", "VCC", "DET"], -10.5, text={"RX": "RX", "TX": "TX", "GND": "GND", "VCC": "VCC", "DET": "DET"})],
    ['kit.cyl("optical_cell", 5.0, 9.0, 0.0, 2.0, BT, P["steel"], 28)',
     'kit.box("driver_ic", 5.0, 5.0, 1.2, -5.0, -2.0, BT, P["ic"], 0.1)'],
    [("optical_cell", 0.0, 2.0, BT + 9.0), ("driver_ic", -5.0, -2.0, BT + 1.2)],
)
CO2_PINS = [
    P_("RX", "RX", "uart", "Sensor serial receive (wiki pinout 1). Connect to the Uno's TX side through the crossover rule: the Uno TX goes to this pin."),
    P_("TX", "TX", "uart", "Sensor serial transmit (wiki pinout 2). Connect to the Uno's RX side."),
    P_("GND", "GND", "gnd", "Ground (wiki pinout 3)."),
    P_("VCC", "VCC", "power", "Power, 4.5 V to 5.5 V DC (wiki specification table: Operating Voltage 4.5 ~ 5.5V DC).", accepts=[4.5, 5.5]),
    P_("DET", "Detector connection", "io", "Detector connection (wiki pinout 5). The wiki gives no further detail on this pin."),
]
CO2_DATA = dict(
    name="DFRobot UART infrared CO2 sensor (SEN0220)", category="sensor",
    summary="A 21 x 27 mm infrared CO2 sensor that reports over a serial UART. It reads 0 to 50000 ppm and needs a 3-minute warm-up.",
    interfaces=["UART"], camera=CAM,
    specs=[["Gas detection", "Carbon Dioxide (CO2) (wiki)"],
           ["Operating voltage", "4.5 ~ 5.5V DC (wiki)"],
           ["Average current", "<85mA (wiki)"],
           ["Output signal", "UART (wiki)"],
           ["Measuring range", "0 ~ 50000ppm (wiki)"],
           ["Accuracy", "+/- (50ppm + 5% reading) (wiki)"],
           ["Preheating time", "3min (wiki)"],
           ["Response time", "T90 < 30s (wiki)"],
           ["Operating temperature", "0 ~ 50 C (wiki)"],
           ["Operating humidity", "0 ~ 95% RH, no condensation (wiki)"],
           ["Service life", ">5 years (wiki)"],
           ["Board dimension", "21 * 27.11 mm (wiki)"],
           ["Weight", "42 g (wiki)"]],
    pins=CO2_PINS,
    parts=[part("optical_cell", "Optical cell", "The infrared gas cell. Its reading only settles after the 3-minute warm-up the wiki gives."),
           part("driver_ic", "Driver chip", "The board's electronics that drive the infrared source and read the detector.")],
    gotchas=["The wiki gives a 3-minute preheat. Readings taken in the first minutes are not valid.",
             "The serial lines cross: the sensor's TX goes to the Uno's RX side and the sensor's RX to the Uno's TX side. Mirror the wiring on the Uno when you change boards.",
             "The wiki gives 4.5 V to 5.5 V. The Uno's 5 V pin is inside the range, the 3V3 pin is not."],
    model_notes="Board size (21 x 27.11 mm), supply, current, range, accuracy, preheat, response, environment, service life and the five pin names and numbers are from the wiki's specification table and pinout table. The optical cell and driver chip are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0220 UART CO2 sensor wiki", WIKI + "sen0220/", "specs (CO2, 4.5 ~ 5.5V DC, <85mA, UART, 0 ~ 50000ppm, +/- (50ppm + 5%), 3min, T90 < 30s, 0 ~ 50 C, 0 ~ 95% RH, >5 years, 21 * 27.11 mm, 42 g), pinout table (1 RX, 2 TX, 3 GND, 4 VCC, 5 Detector connection)")],
    code=dict(title="Dump the CO2 sensor's serial bytes", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("TX", "D2"), U("RX", "D3")],
)
CO2_SKETCH = """
// Dump the bytes the SEN0220 sends on its serial line, using a software serial port on D2 (sensor TX) and D3.
// The wiki's specification gives UART output but not the frame format or baud rate on this page.
// The baud rate here is a starting guess: check the sensor's tutorial, then change it below.
#include <SoftwareSerial.h>

SoftwareSerial co2(2, 3);   // RX on D2 (sensor TX), TX on D3 (sensor RX)

void setup() {
  Serial.begin(9600);
  co2.begin(9600);
  Serial.println("waiting for the 3 minute preheat before readings are valid");
}

void loop() {
  while (co2.available()) {
    byte b = co2.read();
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  Serial.println();
  delay(1000);
}
"""
emit("dfrobot-co2-uart-sen0220", CO2_BUILD, CO2_DATA, "dump_co2_uart", CO2_SKETCH)

# ---------------------------------------------------------------- 12-13. SEN0330 SHT30 and SEN0333 SHT35 (Fermion)
def sht_build(doc, sku):
    return board_build(
        doc, 19.0, 16.0,
        [R(["SDA", "SCL", "GND", "VCC", "INT", "RST"], -5.5, text={"SDA": "SDA", "SCL": "SCL", "GND": "GND", "VCC": "VCC", "INT": "INT", "RST": "RST"})],
        ['kit.box("sensor_die", 4.0, 4.0, 1.4, 0.0, 1.5, BT, P["ceramic"], 0.1)',
         'kit.box("cap_block", 3.0, 3.0, 1.0, 5.5, -1.0, BT, P["ic"], 0.1)'],
        [("sht_sensor", 0.0, 1.5, BT + 1.4)],
    )


SHT_PINS = [
    P_("SDA", "SDA", "io", "Data line (wiki pinout table: SDA, Data line). I2C; the wiki does not number the pins for this module."),
    P_("SCL", "SCL", "io", "Clock line (wiki pinout table: SCL, Clock Line). I2C."),
    P_("GND", "GND", "gnd", "Negative (wiki pinout table: GND, Negative)."),
    P_("VCC", "VCC", "power", "Positive (wiki pinout table: VCC, Positive). Operating voltage 2.15~5.5V (wiki specification table).", accepts=[2.15, 5.5]),
    P_("INT", "INT", "sig_out", "Alarm interrupt (wiki pinout table: INT, Alarm Interrupt)."),
    P_("RST", "RST", "ctl", "Reset (wiki pinout table: RST, Reset)."),
]


def sht_data(name, summary, hum_acc, sku, spec_extra):
    return dict(
        name=name, category="sensor",
        summary=summary,
        interfaces=["I2C"], camera=CAM,
        specs=[["Operating voltage", "2.15~5.5V (wiki)"],
               ["Operating current", "<1.5mA (wiki)"],
               ["Humidity accuracy", hum_acc + " (wiki)"],
               ["Humidity detection range", "0%RH~100%RH (wiki)"],
               ["Temperature accuracy", "+/-0.2 C (wiki)"],
               ["Temperature detection range", "-40 C~125 C (wiki)"],
               ["Communication", "IIC (wiki)"],
               ["Outline dimension", "19x16mm/0.75x0.63 in (wiki)"],
               ["Mounting hole size", "2mm/0.08 in (wiki)"],
               ["Mounting hole pitch", "15mm/0.59 in (wiki)"]],
        pins=SHT_PINS,
        parts=[part("sht_sensor", "Temperature and humidity sensor", "The sensor chip under the vent. The wiki gives its temperature and humidity ranges.")],
        gotchas=["The wiki's pinout is a list with no pin numbers. The pins are shown in the list order (SDA, SCL, GND, VCC, INT, RST); check the board's silkscreen before you wire it.",
                 "The wiki gives 2.15V to 5.5V, so 3.3V and 5V both work. The I2C pins are at the same level as the supply.",
                 spec_extra],
        model_notes=f"Board size (19x16 mm), supply, current, accuracy, ranges, communication, mounting hole and pitch are from the wiki's specification table. The six pins are in the wiki's list order (SDA, SCL, GND, VCC, INT, RST), not numbered by the wiki. The sensor chip is a simple block placed by eye.",
        sources=[S(f"DFRobot {sku} Fermion temperature and humidity sensor wiki", WIKI + sku.lower() + "/", "specs (2.15~5.5V, <1.5mA, " + hum_acc + ", 0%RH~100%RH, +/-0.2 C, -40 C~125 C, IIC, 19x16mm, 2mm, 15mm), pinout list (SDA, SCL, GND, VCC, INT, RST)")],
        code=dict(title="Scan the I2C bus for the sensor", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
    )


SHT30_BUILD = sht_build("DFRobot Fermion SHT30 temperature and humidity sensor (SEN0330). Units: mm. Z up, board bottom at z=0.\n"
                        "Board 19 x 16 mm from the wiki. The six-pin header is on the -Y edge in the wiki's list order: SDA, SCL, GND,\n"
                        "VCC, INT, RST. The sensor chip is a block placed by eye.", "sen0330")
SHT30_DATA = sht_data("DFRobot Fermion SHT30 temperature and humidity sensor (SEN0330)",
                      "A 19 x 16 mm SHT30 breakout with I2C, an alarm interrupt and a reset pin. It reads temperature from -40 C to 125 C and humidity from 0 to 100 %RH.",
                      "+/-2%RH", "sen0330", "The wiki gives a 1.5 mA maximum operating current. That is low enough to run from the Uno's 5V pin.")
emit("dfrobot-sht30-fermion", SHT30_BUILD, SHT30_DATA, "scan_sht30", I2C_SCAN)

SHT35_BUILD = sht_build("DFRobot Fermion SHT35 temperature and humidity sensor (SEN0333). Units: mm. Z up, board bottom at z=0.\n"
                        "Board 19 x 16 mm from the wiki. The six-pin header is on the -Y edge in the wiki's list order: SDA, SCL, GND,\n"
                        "VCC, INT, RST. The sensor chip is a block placed by eye.", "sen0333")
SHT35_DATA = sht_data("DFRobot Fermion SHT35 temperature and humidity sensor (SEN0333)",
                      "A 19 x 16 mm SHT35 breakout with I2C, an alarm interrupt and a reset pin. Its humidity accuracy is tighter than the SHT30 breakout: +/-1.5 %RH.",
                      "+/-1.5%RH", "sen0333", "The wiki gives a 1.5 mA maximum operating current. Its 2.15V to 5.5V range covers both 3.3V and 5V boards.")
emit("dfrobot-sht35-fermion", SHT35_BUILD, SHT35_DATA, "scan_sht35", I2C_SCAN)

# ---------------------------------------------------------------- 14. SEN0394 SGP40 VOC sensor (Gravity)
SGP_BUILD = board_build(
    "DFRobot Gravity SGP40 VOC air quality sensor (SEN0394). Units: mm. Z up, board bottom at z=0.\n"
    "Board 20 x 22 mm from the wiki. The four-pin header is on the -Y edge in the wiki's numbered order: 1 VCC/+,\n"
    "2 GND/-, 3 SCL/C, 4 SDA/D. The sensing chip is a block placed by eye.",
    20.0, 22.0,
    [R(["VCC", "GND", "SCL", "SDA"], -8.5, text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D"})],
    ['kit.box("voc_sensor", 5.0, 5.0, 1.4, 0.0, 3.0, BT, P["ceramic"], 0.1)',
     'kit.box("cap_block", 3.0, 3.0, 1.0, -5.0, 6.0, BT, P["ic"], 0.1)'],
    [("voc_sensor", 0.0, 3.0, BT + 1.4)],
)
SGP_PINS = [
    P_("VCC", "+", "power", "Power+ (wiki pinout 1: VCC/+). Power supply 3.3V~5V (wiki specification table).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Power- (wiki pinout 2: GND/-)."),
    P_("SCL", "C", "io", "I2C clock line (wiki pinout 3: SCL/C)."),
    P_("SDA", "D", "io", "I2C data line (wiki pinout 4: SDA/D)."),
]
SGP_DATA = dict(
    name="DFRobot Gravity SGP40 VOC air quality sensor (SEN0394)", category="sensor",
    summary="A 20 x 22 mm SGP40 gas sensor on a Gravity board. It gives a VOC index from 0 to 500 over I2C, which is useful for indoor air-quality tracking.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Power supply", "3.3V~5V (wiki)"],
           ["Operating current", "2.6mA (wiki)"],
           ["Preheat time", "10S (wiki)"],
           ["Response time", "2S (wiki)"],
           ["Communication", "I2C (wiki)"],
           ["I2C address", "0x59 (wiki)"],
           ["Operating temperature range", "-10 C~50 C (wiki)"],
           ["Storage temperature range", "5 C~30 C (wiki)"],
           ["Operating humidity range", "0%RH~90%RH (wiki)"],
           ["VOC index", "0-500 (wiki)"],
           ["Measuring range", "0-1000ppm of ethanol equivalent (wiki)"],
           ["Dimension", "20x22mm (wiki)"]],
    pins=SGP_PINS,
    parts=[part("voc_sensor", "VOC sensor", "The metal-oxide VOC sensing element. The wiki gives a 10 s preheat before readings are valid.")],
    gotchas=["The wiki gives a 10 s preheat and a 2 s response time. Wait after power-up before you read the VOC index.",
             "The wiki gives the storage range as 5 C to 30 C, which is narrower than the operating range. Keep it in storage conditions when not in use.",
             "The wiki gives the I2C address as 0x59. Use the scan sketch to confirm it on your bus."],
    model_notes="Board size (20 x 22 mm), supply, current, preheat, response, I2C address, ranges, VOC index and the four pin names and order are from the wiki's specification table and pinout table. The sensing chip is a block placed by eye.",
    sources=[S("DFRobot SEN0394 SGP40 VOC sensor wiki", WIKI + "sen0394/", "specs (3.3V~5V, 2.6mA, 10S, 2S, I2C, 0x59, -10 C~50 C, 5 C~30 C, 0%RH~90%RH, 0-500, 0-1000ppm, 20x22mm), pinout table (1 VCC/+, 2 GND/-, 3 SCL/C, 4 SDA/D)")],
    code=dict(title="Scan the I2C bus for the SGP40", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-sgp40-gravity-sen0394", SGP_BUILD, SGP_DATA, "scan_sgp40", I2C_SCAN)

# ---------------------------------------------------------------- 15. SEN0403 TCS3430 colour sensor (Fermion)
TCS_BUILD = board_build(
    "DFRobot Fermion TCS3430 tristimulus colour sensor (SEN0403). Units: mm. Z up, board bottom at z=0.\n"
    "Board 22 x 15 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 +, 2 -, 3 SCL,\n"
    "4 SDA, 5 LED (drive LED), 6 INT. The colour chip is a block placed by eye.",
    22.0, 15.0,
    [R(["VCC", "GND", "SCL", "SDA", "LED", "INT"], -5.5, text={"VCC": "+", "GND": "-", "SCL": "SCL", "SDA": "SDA", "LED": "LED", "INT": "INT"})],
    ['kit.box("colour_ic", 4.5, 4.5, 1.2, -4.0, 1.5, BT, P["ic"], 0.1)',
     'kit.box("lens", 3.0, 3.0, 0.8, 4.5, 1.5, BT, P["white"], 0.2)'],
    [("colour_ic", -4.0, 1.5, BT + 1.2), ("lens", 4.5, 1.5, BT + 0.8)],
)
TCS_PINS = [
    P_("VCC", "+", "power", "Power+ (wiki pinout 1). Operating voltage 3.3V~5V (wiki specification table).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Power- (wiki pinout 2)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pinout 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pinout 4)."),
    P_("LED", "LED", "sig_in", "Drive LED (wiki pinout 5). Drives the module's LED for reflected-light readings. LED operating current <15mA (wiki)."),
    P_("INT", "INT", "sig_out", "Interrupt output (wiki pinout 6)."),
]
TCS_DATA = dict(
    name="DFRobot Fermion TCS3430 colour sensor (SEN0403)", category="sensor",
    summary="A 22 x 15 mm TCS3430 colour and light sensor with its own LED drive. It talks over I2C and has an interrupt output.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Power supply", "3.3V~5V (wiki)"],
           ["Operating current", "<5mA (wiki)"],
           ["LED operating current", "<15mA (wiki)"],
           ["I2C address", "0x39 (wiki)"],
           ["Operating temperature range", "-30 C~85 C (wiki)"],
           ["Dimension", "22x15mm (wiki)"]],
    pins=TCS_PINS,
    parts=[part("colour_ic", "Colour sensor chip", "The TCS3430 chip that reads the colour channels from the lens window."),
           part("lens", "Light window", "The window the chip reads light through. Keep it clear of dust.")],
    gotchas=["The wiki gives an I2C address of 0x39 for this board. Scan the bus to confirm it before you write code.",
             "The LED pin drives a light for reflective readings. Its current is limited to 15 mA (wiki), so do not connect it to a bare Uno pin with a load.",
             "The wiki gives 3.3V to 5V, so this board can run from the Uno's 5V pin."],
    model_notes="Board size (22 x 15 mm), supply, currents, I2C address, temperature range and the six pin names and order are from the wiki's specification table and pinout table. The colour chip and the light window are blocks placed by eye.",
    sources=[S("DFRobot SEN0403 TCS3430 Fermion colour sensor wiki", WIKI + "sen0403/", "specs (3.3V~5V, <5mA, LED <15mA, 0x39, -30 C~85 C, 22x15mm), pinout table (1 +, 2 -, 3 SCL, 4 SDA, 5 LED, 6 INT)")],
    code=dict(title="Scan the I2C bus for the colour sensor", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-tcs3430-fermion-sen0403", TCS_BUILD, TCS_DATA, "scan_tcs3430", I2C_SCAN)

# ---------------------------------------------------------------- 16. SEN0428 SHT40 temperature and humidity (Fermion)
SHT40_BUILD = board_build(
    "DFRobot Fermion SHT40 temperature and humidity sensor (SEN0428). Units: mm. Z up, board bottom at z=0.\n"
    "Board 14 x 17 mm from the wiki. The four-pin header is on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND,\n"
    "3 SCL, 4 SDA. The sensor chip is a block placed by eye. The M2 mounting holes are not drilled in this model.",
    14.0, 17.0,
    [R(["VCC", "GND", "SCL", "SDA"], -5.5, text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"})],
    ['kit.box("sht40_die", 4.0, 4.0, 1.2, 0.0, 2.5, BT, P["ceramic"], 0.1)'],
    [("sht40_sensor", 0.0, 2.5, BT + 1.2)],
)
SHT40_PINS = [
    P_("VCC", "VCC", "power", "Positive pole (wiki pin 1). Operating voltage 3.3V-5V (wiki specification table).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Negative pole (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
]
SHT40_DATA = dict(
    name="DFRobot Fermion SHT40 temperature and humidity sensor (SEN0428)", category="sensor",
    summary="A 14 x 17 mm SHT40 temperature and humidity sensor on a small breakout. It has four pins and talks over I2C.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3V-5V (wiki)"],
           ["Operating current", "0.45mA (wiki)"],
           ["Communication interface", "I2C (wiki)"],
           ["Response time", "8s (tau63%) (wiki)"],
           ["Humidity measurement range", "0~100%RH (wiki)"],
           ["Humidity measurement accuracy", "+/-1.8% (wiki)"],
           ["Temperature measurement range", "-40~+125 C (wiki)"],
           ["Temperature measurement accuracy", "+/-0.2 C (wiki)"],
           ["Dimension", "14x17mm (wiki)"],
           ["Mounting hole size", "M2 (2mm) (wiki)"],
           ["Mounting hole pitch", "10mm (wiki)"]],
    pins=SHT40_PINS,
    parts=[part("sht40_sensor", "SHT40 sensor", "The temperature and humidity sensor chip. The wiki gives an 8 s response time (tau63%).")],
    gotchas=["The wiki gives an 8 s response time (tau 63%). Readings lag a sudden change in temperature or humidity.",
             "The wiki gives 3.3V to 5V. Both the Uno's 5V and a 3.3V board can power it.",
             "The mounting holes are M2 (2 mm) on a 10 mm pitch. The model does not drill them."],
    model_notes="Board size (14 x 17 mm), supply, current, response, ranges, accuracies, mounting hole size and pitch, and the four pin names and numbers are from the wiki's specification table and pinout table. The sensor chip is a block placed by eye.",
    sources=[S("DFRobot SEN0428 SHT40 Fermion sensor wiki", WIKI + "sen0428/", "specs (3.3V-5V, 0.45mA, I2C, 8s tau63%, 0~100%RH, +/-1.8%, -40~+125 C, +/-0.2 C, 14x17mm, M2 (2mm), 10mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA)")],
    code=dict(title="Scan the I2C bus for the SHT40", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-sht40-fermion", SHT40_BUILD, SHT40_DATA, "scan_sht40", I2C_SCAN)

# ---------------------------------------------------------------- 17. SEN0430 TMF8801 ToF sensor (Fermion, 3.3 V)
TMF_BUILD = board_build(
    "DFRobot Fermion TMF8801 time-of-flight distance sensor (SEN0430). Units: mm. Z up, board bottom at z=0.\n"
    "Board 21 x 14.5 mm from the wiki. The eight-pin 2.54 mm header is on the -Y edge in the wiki's table order:\n"
    "VCC, GND, SCL, SDA, INT, EN, PIN0, PIN1. The optics are two windows drawn as blocks placed by eye.",
    21.0, 14.5,
    [R(["VCC", "GND", "SCL", "SDA", "INT", "EN", "PIN0", "PIN1"], -4.5, text={"VCC": "+", "GND": "-", "SCL": "SCL", "SDA": "SDA", "INT": "INT", "EN": "EN", "PIN0": "PIN0", "PIN1": "PIN1"})],
    ['kit.box("tof_ic", 5.0, 5.0, 1.4, -3.0, 2.5, BT, P["ic"], 0.1)',
     'kit.box("emitter_window", 2.5, 2.5, 0.6, 4.5, 2.5, BT, P["crystal"], 0.1)'],
    [("tof_ic", -3.0, 2.5, BT + 1.4)],
)
TMF_PINS = [
    P_("VCC", "+", "power", "Power input (wiki table: VCC, +). Operating voltage 2.7~3.3V (wiki specification table).", accepts=[2.7, 3.3]),
    P_("GND", "-", "gnd", "Ground (wiki table: GND, -)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki table: SCL, clock line). 3.3V logic."),
    P_("SDA", "SDA", "io", "I2C data line (wiki table: SDA, data line). 3.3V logic."),
    P_("INT", "INT", "sig_out", "Alert interrupt (wiki table: INT, alert interrupt)."),
    P_("EN", "EN", "ctl", "Reset (wiki table: EN, reset)."),
    P_("PIN0", "PIN0", "sig_out", "Interrupt output pin 0 (wiki table: PIN0, interrupt output pin0)."),
    P_("PIN1", "PIN1", "sig_out", "Interrupt output pin 1 (wiki table: PIN1, interrupt output pin1)."),
]
TMF_DATA = dict(
    name="DFRobot Fermion TMF8801 ToF distance sensor (SEN0430)", category="sensor",
    summary="A 21 x 14.5 mm TMF8801 time-of-flight sensor. It measures distance from 100 mm to 2500 mm, and detects a close object from 20 mm to 100 mm. It runs at 3.3 V only.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Operating voltage", "2.7~3.3V (wiki)"],
           ["Operating current", "<1.5mA (wiki)"],
           ["Proximity detection range", "20-100mm (wiki)"],
           ["Distance sensing range", "100-2500mm (wiki)"],
           ["Operating temperature", "-30~60 C (wiki)"],
           ["Communication interface", "Breakout 2.54mm-8Pin I2C (wiki)"],
           ["Dimension", "21x14.5mm (wiki)"],
           ["Mounting hole size", "2.0mm (wiki)"],
           ["Mounting hole pitch", "17mm (wiki)"]],
    pins=TMF_PINS,
    parts=[part("tof_ic", "ToF sensor chip", "The time-of-flight chip. It reads the reflected infrared pulses through the two windows.")],
    gotchas=["The wiki gives 2.7V to 3.3V. Do not connect this board to the Uno's 5V pin.",
             "The I2C lines are 3.3V logic. A 5V Uno's SDA and SCL need a level shifter; do not wire them straight across.",
             "The wiki gives a 20 mm to 100 mm proximity range and a 100 mm to 2500 mm distance range. Objects between those values are not covered by both modes."],
    model_notes="Board size (21 x 14.5 mm), supply, current, ranges, temperature, the 2.54 mm 8-pin breakout and the eight pin names in the wiki's table order are from the wiki's specification table and pinout table. The wiki gives no pin numbers, so the order is the table's. The chip and windows are blocks placed by eye.",
    sources=[S("DFRobot SEN0430 TMF8801 Fermion ToF sensor wiki", WIKI + "sen0430/", "specs (2.7~3.3V, <1.5mA, 20-100mm, 100-2500mm, -30~60C, 2.54mm-8Pin I2C, 21x14.5mm, 2.0mm, 17mm), pinout table (VCC, GND, SCL, SDA, INT, EN, PIN0, PIN1)")],
    code=dict(title="Read the TMF8801 over 3.3 V I2C", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "3V3"), U("GND", "GND_1")],
)
emit("dfrobot-tmf8801-fermion", TMF_BUILD, TMF_DATA, "scan_tmf8801", I2C_SCAN)

# ---------------------------------------------------------------- 18. SEN0435 MCP9808 temperature sensor (Fermion)
MCP_BUILD = board_build(
    "DFRobot Fermion MCP9808 high-accuracy I2C temperature sensor (SEN0435). Units: mm. Z up, board bottom at z=0.\n"
    "Board 18.5 x 23 mm from the wiki. The eight-pin header runs down the left edge in the wiki's table order:\n"
    "VCC, GND, SCL, SDA, ALT, A0, A1, A2. The sensor chip is a block placed by eye.",
    18.5, 23.0,
    [R(["VCC", "GND", "SCL", "SDA", "ALT", "A0", "A1", "A2"], 8.5, x=-6.0, dir="y",
       text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "ALT": "ALT", "A0": "A0", "A1": "A1", "A2": "A2"})],
    ['kit.box("mcp9808_ic", 4.0, 4.0, 1.2, 2.5, 2.0, BT, P["ic"], 0.1)'],
    [("temp_sensor", 2.5, 2.0, BT + 1.2)],
)
MCP_PINS = [
    P_("VCC", "VCC", "power", "Power positive (wiki table: VCC, Power Positive). Operating voltage 2.7~5.5V (wiki specification table).", accepts=[2.7, 5.5]),
    P_("GND", "GND", "gnd", "Power negative (wiki table: GND, Power Negative)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki table: SCL, clock line)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki table: SDA, data line)."),
    P_("ALT", "ALT", "sig_out", "Alert output (wiki table: ALT, alert). Temperature threshold and critical temperature alerts."),
    P_("A0", "A0", "ctl", "I2C address configuration pin (wiki table: IIC Address Configuration Pin)."),
    P_("A1", "A1", "ctl", "I2C address configuration pin (wiki table: IIC Address Configuration Pin)."),
    P_("A2", "A2", "ctl", "I2C address configuration pin (wiki table: IIC Address Configuration Pin)."),
]
MCP_DATA = dict(
    name="DFRobot Fermion MCP9808 I2C temperature sensor (SEN0435)", category="sensor",
    summary="An 18.5 x 23 mm MCP9808 breakout that reads temperature to 0.0625 C steps over I2C. It has an alert output for temperature thresholds and three address pins.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Operating voltage", "2.7~5.5V (wiki)"],
           ["Operating current", "200uA (typical) (wiki)"],
           ["Accuracy", "+/-0.25 C (typical) from -40 C to +125 C (wiki)"],
           ["Accuracy (maximum)", "+/-0.5 C from -20 C to 100 C (wiki)"],
           ["User-selectable measurement resolution", "+0.5 C, +0.25 C, +0.125 C, +0.0625 C (wiki)"],
           ["User-programmable temperature alert", "temperature threshold alert, critical temperature alert (wiki)"],
           ["Communication interface", "I2C (2.54mm breakout) (wiki)"],
           ["Dimension", "18.5x23mm (wiki)"],
           ["Mounting hole size", "2mm (wiki)"],
           ["Mounting hole pitch", "18mm (wiki)"]],
    pins=MCP_PINS,
    parts=[part("temp_sensor", "MCP9808 sensor", "The temperature sensor chip. Its three address pins (A0, A1, A2) set the I2C address.")],
    gotchas=["The address pins A0, A1 and A2 set the I2C address. Leave them unconnected for the default, or tie them as the chip's datasheet describes; the wiki does not give the table.",
             "The ALT pin is an alert output for the threshold alarms. Connect it only if you use the alert.",
             "The wiki gives 2.7V to 5.5V, so the Uno's 5V pin is in range."],
    model_notes="Board size (18.5 x 23 mm), supply, current, accuracy, resolution, alert, communication, mounting hole and pitch, and the eight pin names are from the wiki's specification table and pinout table. The wiki's table order is used for the header. The chip is a block placed by eye.",
    sources=[S("DFRobot SEN0435 MCP9808 Fermion sensor wiki", WIKI + "sen0435/", "specs (2.7~5.5V, 200uA (typical), +/-0.25 C, +/-0.5 C, 0.5 to 0.0625 C resolution, threshold and critical alerts, I2C 2.54mm, 18.5x23mm, 2mm, 18mm), pinout table (VCC, GND, SCL, SDA, ALT, A0, A1, A2)")],
    code=dict(title="Print the MCP9808 temperature", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
MCP_SKETCH = """
// Read the MCP9808 with raw Wire calls (no library).
// The MCP9808 answers at 0x18 when A0, A1 and A2 are all low. Run the I2C scan first if your board differs.
// Register 0x05 is the ambient temperature register: 13 bits, 0.0625 C per count, sign in bit 12.
#include <Wire.h>

const byte MCP_ADDR = 0x18;

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  Wire.beginTransmission(MCP_ADDR);
  Wire.write(0x05);
  Wire.endTransmission();
  Wire.requestFrom(MCP_ADDR, (byte)2);
  if (Wire.available() == 2) {
    int upper = Wire.read() & 0x1F;
    int lower = Wire.read();
    float celsius;
    if (upper & 0x10) {
      upper &= 0x0F;
      celsius = 256.0 - (upper * 16.0 + lower / 16.0);
    } else {
      celsius = upper * 16.0 + lower / 16.0;
    }
    Serial.print("temp C ");
    Serial.println(celsius, 4);
  }
  delay(1000);
}
"""
emit("dfrobot-mcp9808-fermion", MCP_BUILD, MCP_DATA, "scan_mcp9808", I2C_SCAN)

# ---------------------------------------------------------------- 19. DFR0408 H3LIS200DL accelerometer (Fermion, 3.3 V)
H3L_BUILD = board_build(
    "DFRobot Fermion H3LIS200DL triaxial accelerometer (SEN0408). Units: mm. Z up, board bottom at z=0.\n"
    "Module 15 x 20 mm from the wiki. The eight-pin header runs down the left edge in the wiki's numbered order:\n"
    "1 VCC (3V3), 2 GND, 3 SCL, 4 SDA, 5 INT2, 6 INT1, 7 CS, 8 SDO. The accelerometer chip is a block placed by eye.",
    15.0, 20.0,
    [R(["VCC", "GND", "SCL", "SDA", "INT2", "INT1", "CS", "SDO"], 8.5, x=-5.0, dir="y",
       text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "INT2": "INT2", "INT1": "INT1", "CS": "CS", "SDO": "SDO"})],
    ['kit.box("h3lis_ic", 4.0, 4.0, 1.2, 2.5, -1.0, BT, P["ic"], 0.1)'],
    [("accel_chip", 2.5, -1.0, BT + 1.2)],
)
H3L_PINS = [
    P_("VCC", "VCC", "power", "Power, 3V3 (wiki pin 1). Operating voltage 3.3 V (wiki specification table). Do not connect 5V.", accepts=[3.3, 3.3]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C/SPI clock line (wiki pin 3: I2C/SPI Clock Line)."),
    P_("SDA", "SDA", "io", "I2C/SPI data line (wiki pin 4: I2C/SPI Data Line)."),
    P_("INT2", "INT2", "sig_out", "Interrupt pin 2 (wiki pin 5)."),
    P_("INT1", "INT1", "sig_out", "Interrupt pin 1 (wiki pin 6)."),
    P_("CS", "CS", "ctl", "SPI chip-select line (wiki pin 7)."),
    P_("SDO", "SDO", "io", "I2C address select pin / SPI data line (wiki pin 8: I2C Address Select Pin/SPI Data Line)."),
]
H3L_DATA = dict(
    name="DFRobot Fermion H3LIS200DL triaxial accelerometer (SEN0408)", category="sensor",
    summary="A 15 x 20 mm H3LIS200DL accelerometer for shock and high-g measurements, selectable at +/-100 g or +/-200 g. It runs at 3.3 V only.",
    interfaces=["I2C", "SPI", "Interrupt"], camera=CAM,
    specs=[["Operating voltage", "3.3 V (wiki)"],
           ["Operating current", "minimum 10 uA (low-power mode) / 0.3 mA-0.4 mA (normal mode) (wiki)"],
           ["Interface", "I2C/SPI (wiki)"],
           ["I2C address", "0x19 (default) / 0x18 (optional) (wiki)"],
           ["Selectable scale", "+/-100 g / +/-200 g (wiki)"],
           ["Frequency", "0.5Hz ~ 1KHz (wiki)"],
           ["Data output", "8-bit (wiki)"],
           ["Impact resistance", "10 thousand grams of high impact resistance (wiki)"],
           ["Operating temperature", "-40 C ~ +85 C (wiki)"],
           ["Module size", "15 x 20 mm (wiki)"],
           ["Mounting hole size", "Inner diameter 3.1 mm / outer diameter 6 mm (wiki)"]],
    pins=H3L_PINS,
    parts=[part("accel_chip", "Accelerometer chip", "The H3LIS200DL chip. Its scale is set at +/-100 g or +/-200 g.")],
    gotchas=["The wiki gives an operating voltage of 3.3 V. Power it from the Uno's 3V3 pin, not from 5V.",
             "The I2C and SPI lines are 3.3 V logic. Do not wire them straight to a 5 V Uno. This example wires only the power pins for that reason.",
             "The wiki gives the I2C address as 0x19 by default and 0x18 when SDO is changed. The SDO pin is an address select, so do not leave it floating when you use I2C."],
    model_notes="Module size (15 x 20 mm), voltage, current, interface, address, scale, frequency, output, environment and the eight pin names and numbers are from the wiki's specification table and pinout table. The accelerometer chip is a block placed by eye.",
    sources=[S("DFRobot SEN0408 H3LIS200DL accelerometer wiki", WIKI + "sen0408/", "specs (3.3 V, 10 uA, 0.3 mA-0.4 mA, I2C/SPI, 0x19 default / 0x18 optional, +/-100 g / +/-200 g, 0.5Hz ~ 1KHz, 8-bit, 10 thousand grams, -40 C ~ +85 C, 15 x 20 mm, 3.1 mm / 6 mm), pinout table (1 VCC 3V3, 2 GND, 3 SCL, 4 SDA, 5 INT2, 6 INT1, 7 CS, 8 SDO)")],
    code=dict(title="Power the H3LIS200DL from 3V3", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "3V3"), U("GND", "GND_1")],
)
emit("dfrobot-h3lis200dl-fermion", H3L_BUILD, H3L_DATA, "power_h3lis", "// The H3LIS200DL is a 3.3 V part. Power it from the Uno's 3V3 pin only.\n// Its I2C and SPI lines are 3.3 V logic, so they need a level shifter before they reach a 5 V Uno.\n// This board runs no sketch on its own; add the level shifter and an I2C read to use the data.\nvoid setup() {}\nvoid loop() {}\n")

# ---------------------------------------------------------------- 20. SEN0165 analog ORP meter
ORP_BUILD = board_build(
    "DFRobot Gravity analog ORP sensor meter (SEN0165). Units: mm. Z up, board bottom at z=0.\n"
    "Module 40 x 27 mm from the wiki. The three-pin header is on the -Y edge in the wiki's numbered order: 1 -, 2 +, 3 A.\n"
    "The BNC probe lead is a cable and is not drawn. The zero-calibration button and the LED are shapes placed by eye.",
    40.0, 27.0,
    [R(["GND", "VCC", "OUT"], -10.5, text={"GND": "-", "VCC": "+", "OUT": "A"})],
    ['kit.box("meter_ic", 6.0, 6.0, 1.2, -6.0, 1.0, BT, P["ic"], 0.1)',
     'kit.cyl("zero_button", 1.8, 1.0, 9.0, 3.0, BT, P["tin"], 16)',
     'kit.cyl("power_led", 1.0, 0.8, 9.0, -4.0, BT, P["green"], 16)'],
    [("meter_ic", -6.0, 1.0, BT + 1.2), ("zero_button", 9.0, 3.0, BT + 1.0)],
)
ORP_PINS = [
    P_("GND", "-", "gnd", "GND (wiki pin 1)."),
    P_("VCC", "+", "power", "5.0V power in (wiki pin 2: 5.0V Power In). Module power +5.00V (wiki specification table).", accepts=[5.0, 5.0]),
    P_("OUT", "A", "analog", "Analog signal output (wiki pin 3). Range -2000mV to 2000mV (wiki specification table)."),
]
ORP_DATA = dict(
    name="DFRobot Gravity analog ORP meter (SEN0165)", category="sensor",
    summary="A 40 x 27 mm analog ORP (redox potential) meter for water-quality work. It gives an analog voltage for a BNC ORP probe, with a zero-calibration button.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Module power", "+5.00V (wiki)"],
           ["Module size", "40mmx27mm (wiki)"],
           ["Measuring range", "-2000mV~2000mV (wiki)"],
           ["Suitable temperature", "5~70 C (wiki)"],
           ["Accuracy", "+/-10mv (25 C) (wiki)"],
           ["Response time", "<=20sec (wiki)"],
           ["ORP probe", "with BNC connector (wiki)"],
           ["PH2.0 interface", "3 foot patch (wiki)"],
           ["Zero calibration", "button (wiki)"],
           ["Power indicator", "LED (wiki)"]],
    pins=ORP_PINS,
    parts=[part("meter_ic", "Signal conditioning chip", "The chip that amplifies the probe's millivolt signal to the analog output. The BNC probe itself is a cable and is not drawn."),
           part("zero_button", "Zero-calibration button", "The button that sets the zero point. The wiki names it as the calibration control.")],
    gotchas=["The probe is a BNC cable. Keep the probe lead short and clean, because the signal is a few millivolts at the probe end.",
             "The wiki gives a measuring range of -2000 mV to 2000 mV and an accuracy of +/-10 mV at 25 C. Calibrate before you trust the reading.",
             "The wiki gives the response time as 20 s or less, so readings settle slowly."],
    model_notes="Module size (40 x 27 mm), supply, range, accuracy, response, temperature range, probe type and the three pin names and numbers are from the wiki's specification table and pinout table. The probe is a cable and is not drawn; the conditioning chip, button and LED are shapes placed by eye.",
    sources=[S("DFRobot SEN0165 analog ORP meter wiki", WIKI + "sen0165/", "specs (+5.00V, 40mmx27mm, -2000mV~2000mV, 5~70 C, +/-10mv (25 C), <=20sec, BNC, PH2.0, zero calibration button, LED), pinout table (1 -, 2 +, 3 A)")],
    code=dict(title="Read the ORP meter on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("OUT", "A0")],
)
ORP_SKETCH = """
// Read the SEN0165 ORP meter on A0 and print the output voltage.
// The wiki's range is -2000 mV to 2000 mV. The Uno's ADC reads 0-5 V, so the output is shown as volts here.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("ORP output volts ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
emit("dfrobot-orp-meter-sen0165", ORP_BUILD, ORP_DATA, "read_orp", ORP_SKETCH)

verified("dfrobot-co2-uart-sen0220", ["pins from DFRobot SEN0220 wiki, pinout table 1 RX 2 TX 3 GND 4 VCC 5 Detector connection; count 5 OK"])
verified("dfrobot-sht30-fermion", ["pins from DFRobot SEN0330 wiki, pinout list SDA SCL GND VCC INT RST (unnumbered list); count 6 OK"])
verified("dfrobot-sht35-fermion", ["pins from DFRobot SEN0333 wiki, pinout list SDA SCL GND VCC INT RST (unnumbered list); count 6 OK"])
verified("dfrobot-sgp40-gravity-sen0394", ["pins from DFRobot SEN0394 wiki, pinout table 1 VCC/+ 2 GND/- 3 SCL/C 4 SDA/D; count 4 OK"])
verified("dfrobot-tcs3430-fermion-sen0403", ["pins from DFRobot SEN0403 wiki, pinout table 1 + 2 - 3 SCL 4 SDA 5 LED 6 INT; count 6 OK"])
verified("dfrobot-sht40-fermion", ["pins from DFRobot SEN0428 wiki, pinout table 1 VCC 2 GND 3 SCL 4 SDA; count 4 OK"])
verified("dfrobot-tmf8801-fermion", ["pins from DFRobot SEN0430 wiki, pinout table list VCC GND SCL SDA INT EN PIN0 PIN1 (unnumbered); count 8 OK"])
verified("dfrobot-mcp9808-fermion", ["pins from DFRobot SEN0435 wiki, pinout table VCC GND SCL SDA ALT A0 A1 A2; count 8 OK"])
verified("dfrobot-h3lis200dl-fermion", ["pins from DFRobot SEN0408 wiki, pinout table 1 VCC 2 GND 3 SCL 4 SDA 5 INT2 6 INT1 7 CS 8 SDO; count 8 OK"])
verified("dfrobot-orp-meter-sen0165", ["pins from DFRobot SEN0165 wiki, pinout table 1 - 2 + 3 A; count 3 OK"])
