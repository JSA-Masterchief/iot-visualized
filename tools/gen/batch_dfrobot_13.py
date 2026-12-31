"""Batch: DFRobot Gravity and Fermion modules, part 13 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table (or, where the wiki gives only an image with labels, those labels as read from the image).
Where the wiki gives no board size the model uses a PLACEHOLDER outline and says so in model_notes. Headers, chips and
fittings are simple shapes placed by eye.

    python tools/gen/batch_dfrobot_13.py      (from the repo root; writes components/<id>/)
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

POWER_ONLY_NOTE = "// The wiki gives a 3.3 V supply and 3.3 V logic. This example powers the board from 3V3 only.\n// Add a level shifter on SDA and SCL before you connect the bus to a 5 V Uno, then use the scan sketch.\n"

# ---------------------------------------------------------------- 31. DFR0998 SD3031 precision RTC (Fermion, 3.3 V)
SD3031_BUILD = board_build(
    "DFRobot Fermion SD3031 precision RTC breakout (DFR0998). Units: mm. Z up, board bottom at z=0.\n"
    "Board 22.5 x 21 mm from the wiki. The five-pin header is on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND,\n"
    "3 SCL, 4 SDA, 5 INT. The clock chip and crystal are blocks placed by eye.",
    22.5, 21.0,
    [R(["VCC", "GND", "SCL", "SDA", "INT"], -8.0, text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "INT": "INT"})],
    ['kit.box("rtc_ic", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("crystal", 1.5, 0.8, 6.5, -4.0, BT, P["crystal"], 16)'],
    [("rtc_chip", 0.0, 2.0, BT + 1.2), ("crystal", 6.5, -4.0, BT + 0.8)],
)
SD3031_PINS = [
    P_("VCC", "VCC", "power", "Power + (wiki pin 1). Supply voltage 3.3V (wiki specification table).", accepts=[3.3, 3.3]),
    P_("GND", "GND", "gnd", "Power - (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
    P_("INT", "INT", "sig_out", "Active-low interrupt, or 1Hz square-wave output (wiki pin 5)."),
]
SD3031_DATA = dict(
    name="DFRobot Fermion SD3031 precision RTC breakout (DFR0998)", category="module",
    summary="A 22.5 x 21 mm SD3031 real-time clock for 3.3 V boards. It has 70 bytes of SRAM, a +/-3.8 ppm accuracy and an interrupt pin.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Supply voltage", "3.3V (wiki)"],
           ["I2C address", "0x32 (wiki)"],
           ["SRAM", "70 Byte (0x2C-0x71) (wiki)"],
           ["Timing range", "2000 - 2099 year (wiki)"],
           ["Operating temperature", "-10 C to +70 C (wiki)"],
           ["Timing accuracy", "+/-3.8ppm @ 25 C (wiki)"],
           ["Dimension", "22.5x21mm/0.89x0.83 in (wiki)"]],
    pins=SD3031_PINS,
    parts=[part("rtc_chip", "RTC chip", "The SD3031 clock chip with its SRAM. The wiki gives the I2C address as 0x32."),
           part("crystal", "Crystal", "The timing crystal, drawn as a small cylinder placed by eye.")],
    gotchas=["The wiki gives 3.3V as the supply. Power it from the Uno's 3V3 pin, not 5V.",
             "The I2C address is 0x32 (wiki), not the 0x68 used by the DS3231. Both can share a bus only if the addresses differ.",
             "The wiki's timing range ends at 2099, and the accuracy is +/-3.8 ppm at 25 C. Keep the board away from heat sources to hold that accuracy."],
    model_notes="Board size (22.5 x 21 mm), supply, address, SRAM, timing range, temperature, accuracy and the five pin names and numbers are from the wiki's specification table and pinout table. The clock chip and crystal are blocks placed by eye.",
    sources=[S("DFRobot DFR0998 SD3031 Fermion RTC wiki", WIKI + "dfr0998/", "specs (3.3V, 0x32, 70 Byte (0x2C-0x71), 2000 - 2099 year, -10 C to +70 C, +/-3.8ppm @ 25 C, 22.5x21mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA, 5 INT)")],
    code=dict(title="Scan the I2C bus for the SD3031", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "3V3"), U("GND", "GND_1")],
)
emit("dfrobot-sd3031-fermion", SD3031_BUILD, SD3031_DATA, "scan_sd3031", POWER_ONLY_NOTE.replace("\n", "\n") + I2C_SCAN)

# ---------------------------------------------------------------- 32. DFR0469 SD2405AL RTC (Gravity)
SD2405_BUILD = board_build(
    "DFRobot Gravity I2C SD2405AL real-time clock module (DFR0469). Units: mm. Z up, board bottom at z=0.\n"
    "Board 35.5 x 22 mm from the wiki's specification table. The five-pin XH2.54 header is on the -Y edge in the wiki's\n"
    "order: SDA, SCL, GND, VCC, INT. The Gravity connector repeats the four signals and is not drawn. The clock chip is a block.",
    35.5, 22.0,
    [R(["SDA", "SCL", "GND", "VCC", "INT"], -8.0, text={"SDA": "SDA", "SCL": "SCL", "GND": "GND", "VCC": "VCC", "INT": "INT"})],
    ['kit.box("rtc_ic", 5.0, 5.0, 1.2, 4.0, 2.0, BT, P["ic"], 0.1)'],
    [("rtc_chip", 4.0, 2.0, BT + 1.2)],
)
SD2405_PINS = [
    P_("SDA", "SDA", "io", "IIC data (wiki pinout table, XH2.54 row: SDA: IIC Data)."),
    P_("SCL", "SCL", "io", "IIC clock (wiki pinout table, XH2.54 row: SCL: IIC Clock)."),
    P_("GND", "GND", "gnd", "Ground (wiki pinout table, XH2.54 row: GND)."),
    P_("VCC", "VCC", "power", "Power, 3.3V~5V (wiki pinout table: VCC: 3.3~5V). Operation voltage range 3.3V~5.5V (wiki specification table).", accepts=[3.3, 5.5]),
    P_("INT", "INT", "sig_out", "Interrupt (wiki pinout table, XH2.54 row: INT: Interrupt). The wiki's table lists it on the XH2.54 pins only."),
]
SD2405_DATA = dict(
    name="DFRobot Gravity I2C SD2405AL RTC module (DFR0469)", category="module",
    summary="A 35.5 x 22 mm SD2405AL real-time clock on a Gravity board. It runs from 3.3 V to 5.5 V, uses about 1 uA on its battery, and has a programmable square-wave output.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Operation voltage range", "3.3V~5.5V (wiki)"],
           ["Low-power", "typical 1uA (inner battery, Ta=25 C) (wiki)"],
           ["Timing range", "To 2099 (with leap year compensation) (wiki)"],
           ["I2C interface", "Fast (400kHz) (4.5~5.5V) (wiki)"],
           ["Programmable square-wave output", "32768hz, 4096hz...1hz..1/16hz (wiki)"],
           ["Time trimming circuit", "High precision (wiki)"],
           ["Dimension", "35.50 x 22.00(mm) (wiki)"],
           ["Weight", "6g (wiki)"]],
    pins=SD2405_PINS,
    parts=[part("rtc_chip", "RTC chip", "The SD2405AL clock chip. The wiki gives its timing range to 2099 with leap-year compensation.")],
    gotchas=["The wiki gives the I2C bus as 400 kHz fast mode only at 4.5 V to 5.5 V. Run it from 5V for the full-speed bus.",
             "The wiki's table gives the same four signals on the Gravity connector and the XH2.54 pins. Use one of them; the model draws the XH2.54 row.",
             "The INT pin is listed on the XH2.54 pins only. The Gravity connector has no interrupt line."],
    model_notes="Board size (35.50 x 22.00 mm), supply range, low-power figure, timing range, I2C speed, square-wave options, trimming and weight are from the wiki's specification table. The five pins are the XH2.54 row of the wiki's pinout table (SDA, SCL, GND, VCC, INT). The clock chip is a block placed by eye.",
    sources=[S("DFRobot DFR0469 SD2405AL RTC wiki", WIKI + "dfr0469/", "specs (3.3V~5.5V, typical 1uA, To 2099, Fast (400kHz) (4.5~5.5V), 32768hz..1/16hz, 35.50 x 22.00(mm), 6g), pinout table (XH2.54 row: SDA, SCL, GND, VCC 3.3~5V, INT)")],
    code=dict(title="Scan the I2C bus for the SD2405", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-sd2405-rtc", SD2405_BUILD, SD2405_DATA, "scan_sd2405", I2C_SCAN)

# ---------------------------------------------------------------- 33-35. GP8211S, GP8413, GP8503 I2C DAC modules
def dac_build(doc, rows_pins, body, parts_at):
    return board_build(doc, 40.0, 30.0,
                       [R(rows_pins, -11.0, text={"VCC": "+", "PWR_GND": "-", "SCL": "C", "SDA": "D", "VOUT0": "VOUT0", "VOUT1": "VOUT1", "VOUT": "VOUT", "OUT_GND": "GND"})],
                       body, parts_at)


DAC_PWR = [
    P_("VCC", "+", "power", "Positive terminal of the power supply, 3.3V-5V (wiki I2C interface row: +, Positive terminal of the power supply (3.3V-5V)).", accepts=[3.3, 5.0]),
    P_("PWR_GND", "-", "gnd", "Negative terminal of the power supply (wiki I2C interface row: -)."),
    P_("SCL", "C", "io", "I2C clock, SCL (wiki I2C interface row: C = SCL)."),
    P_("SDA", "D", "io", "I2C data, SDA (wiki I2C interface row: D = SDA)."),
]
DAC_PLACEHOLDER = "PLACEHOLDER OUTLINE: the wiki's specification table gives no board size on this page, so the 40 x 30 mm outline is a placeholder, not a measured size.\n"

GP8211_BUILD = dac_build(
    "DFRobot Gravity GP8211S I2C 15-bit DAC module (DFR1071). Units: mm. Z up, board bottom at z=0.\n" + DAC_PLACEHOLDER +
    "The six-pin header is on the -Y edge in the wiki's order: +, -, C, D (I2C), then VOUT and GND (output). The DAC chip is a block.",
    ["VCC", "PWR_GND", "SCL", "SDA", "VOUT", "OUT_GND"],
    ['kit.box("dac_ic", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("dac_chip", 0.0, 2.0, BT + 1.2)],
)
GP8211_PINS = DAC_PWR + [
    P_("VOUT", "VOUT", "analog", "Positive terminal of the voltage output signal (wiki voltage signal output port: VOUT). 0-5V or 0-10V (wiki)."),
    P_("OUT_GND", "GND", "gnd", "Negative terminal of the output voltage signal (wiki voltage signal output port: GND)."),
]
GP8211_DATA = dict(
    name="DFRobot Gravity GP8211S I2C DAC module (DFR1071)", category="module",
    summary="A GP8211S 15-bit I2C DAC that outputs 0 to 5 V or 0 to 10 V from a 3.3 V or 5 V supply. It gives a clean analog control voltage for industrial inputs.",
    interfaces=["I2C", "Analog"], camera=CAM,
    specs=[["Chip type", "GP8211S (wiki)"],
           ["Operating voltage", "3.3V-5V (wiki)"],
           ["Output voltage", "0-5V or 0-10V (wiki)"],
           ["Number of channels", "1 channel (wiki)"],
           ["Communication method", "I2C (wiki)"],
           ["Resolution", "15-bit (wiki)"],
           ["Value range", "0 - 32767 corresponding to 0-5V or 0-10V (wiki)"],
           ["Output voltage linearity error", "0.01% (wiki)"]],
    pins=GP8211_PINS,
    parts=[part("dac_chip", "DAC chip", "The GP8211S DAC. It writes a 15-bit code to the output as 0 to 5 V or 0 to 10 V.")],
    gotchas=["The output range is 0-5V or 0-10V (wiki). Check the module's output selection before you wire the load.",
             "The wiki's value range is 0 to 32767 for the full output span. Send a 15-bit value, not a 12-bit or 8-bit one.",
             "The board outline here is a placeholder; the wiki page gives no size."],
    model_notes="Chip, supply, output range, channels, interface, resolution, value range and linearity are from the wiki's specification table. The six pins are from the wiki's interface and output tables (+, -, C, D, VOUT, GND). The board outline is a PLACEHOLDER. The DAC chip is a block placed by eye.",
    sources=[S("DFRobot DFR1071 GP8211S DAC wiki", WIKI + "dfr1071/", "specs (GP8211S, 3.3V-5V, 0-5V or 0-10V, 1 channel, I2C, 15-bit, 0 - 32767, 0.01%), interface tables (+, -, C, D; VOUT, GND)")],
    code=dict(title="Write a 2.5 V code to the DAC", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("PWR_GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-gp8211s-dac-dfr1071", GP8211_BUILD, GP8211_DATA, "scan_gp8211", I2C_SCAN)

GP8413_BUILD = dac_build(
    "DFRobot Gravity GP8413 2-channel 15-bit I2C DAC module (DFR1073). Units: mm. Z up, board bottom at z=0.\n" + DAC_PLACEHOLDER +
    "The seven-pin header is on the -Y edge in the wiki's order: +, -, C, D (I2C), then VOUT0, VOUT1 and GND (outputs).",
    ["VCC", "PWR_GND", "SCL", "SDA", "VOUT0", "VOUT1", "OUT_GND"],
    ['kit.box("dac_ic", 6.0, 6.0, 1.2, 0.0, 3.0, BT, P["ic"], 0.1)'],
    [("dac_chip", 0.0, 3.0, BT + 1.2)],
)
GP8413_PINS = DAC_PWR + [
    P_("VOUT0", "VOUT0", "analog", "Positive terminal of voltage output signal 0 (wiki voltage signal output port: VOUT0)."),
    P_("VOUT1", "VOUT1", "analog", "Positive terminal of voltage output signal 1 (wiki voltage signal output port: VOUT1)."),
    P_("OUT_GND", "GND", "gnd", "Negative terminal of the output voltage signals (wiki voltage signal output port: GND)."),
]
GP8413_DATA = dict(
    name="DFRobot Gravity GP8413 2-channel I2C DAC module (DFR1073)", category="module",
    summary="A GP8413 two-channel 15-bit I2C DAC. Each channel outputs 0 to 5 V or 0 to 10 V, and eight I2C addresses let up to 16 modules share one bus.",
    interfaces=["I2C", "Analog"], camera=CAM,
    specs=[["Chip type", "GP8413 (wiki)"],
           ["Operating voltage", "3.3V-5V (wiki)"],
           ["Output voltage", "0-5V or 0-10V (wiki)"],
           ["Number of channels", "2 channels (wiki)"],
           ["Communication method", "I2C (wiki)"],
           ["Resolution", "15-bit (wiki)"],
           ["Value range", "0 - 32767 corresponding to 0-5V or 0-10V (wiki)"],
           ["Output voltage linearity error", "0.01% (wiki)"],
           ["I2C addresses", "8 adjustable I2C addresses, up to 16 devices (wiki)"]],
    pins=GP8413_PINS,
    parts=[part("dac_chip", "DAC chip", "The GP8413 two-channel DAC. Each output is 0 to 5 V or 0 to 10 V.")],
    gotchas=["The wiki gives 8 adjustable I2C addresses, so up to 16 of these can share one bus. Set each board's address switch to a different value before you scan.",
             "The outputs are 0-5V or 0-10V (wiki). Check the module's range setting before you connect a load.",
             "The board outline here is a placeholder; the wiki page gives no size."],
    model_notes="Chip, supply, output range, channels, interface, resolution, value range, linearity and address count are from the wiki's specification table and text. The seven pins are from the wiki's interface and output tables. The board outline is a PLACEHOLDER. The DAC chip is a block placed by eye.",
    sources=[S("DFRobot DFR1073 GP8413 DAC wiki", WIKI + "dfr1073/", "specs (GP8413, 3.3V-5V, 0-5V or 0-10V, 2 channels, I2C, 15-bit, 0 - 32767, 0.01%, 8 adjustable I2C addresses, up to 16 devices), interface tables (+, -, C, D; VOUT0, VOUT1, GND)")],
    code=dict(title="Write codes to both DAC channels", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("PWR_GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-gp8413-dac-dfr1073", GP8413_BUILD, GP8413_DATA, "scan_gp8413", I2C_SCAN)

GP8503_BUILD = dac_build(
    "DFRobot Gravity GP8503 2-channel 12-bit I2C DAC module (DFR1034). Units: mm. Z up, board bottom at z=0.\n" + DAC_PLACEHOLDER +
    "The seven-pin header is on the -Y edge in the wiki's order: +, -, C, D (I2C), then VOUT0, VOUT1 and GND. The 0-2.5V /\n"
    "0-VCC range switch is a board jumper the wiki lists as a switch, not a header pin, so it is not drawn as a pin.",
    ["VCC", "PWR_GND", "SCL", "SDA", "VOUT0", "VOUT1", "OUT_GND"],
    ['kit.box("dac_ic", 6.0, 6.0, 1.2, 0.0, 3.0, BT, P["ic"], 0.1)',
     'kit.box("range_jumper", 4.0, 2.0, 1.0, -10.0, -6.0, BT, P["gold"], 0.1)'],
    [("dac_chip", 0.0, 3.0, BT + 1.2), ("range_jumper", -10.0, -6.0, BT + 1.0)],
)
GP8503_PINS = DAC_PWR + [
    P_("VOUT0", "VOUT0", "analog", "Positive terminal of voltage output signal 0 (wiki voltage signal output port: VOUT0)."),
    P_("VOUT1", "VOUT1", "analog", "Positive terminal of voltage output signal 1 (wiki voltage signal output port: VOUT1)."),
    P_("OUT_GND", "GND", "gnd", "Negative terminal of the output voltage signals (wiki voltage signal output port: GND)."),
]
GP8503_DATA = dict(
    name="DFRobot Gravity GP8503 2-channel I2C DAC module (DFR1034)", category="module",
    summary="A GP8503 two-channel 12-bit I2C DAC. Each output is 0 to 2.5 V or 0 to VCC, selected on the board, so it works from a 3.3 V or 5 V supply.",
    interfaces=["I2C", "Analog"], camera=CAM,
    specs=[["Chip type", "GP8503 (wiki)"],
           ["Operating voltage", "3.3V-5V (wiki)"],
           ["Output voltage", "0-2.5V or 0-VCC (wiki)"],
           ["Number of channels", "2 channels (wiki)"],
           ["Communication method", "I2C (wiki)"],
           ["Resolution", "12-bit (wiki)"],
           ["Value range", "0 - 4095 corresponding to 0-2.5V or 0-VCC (wiki)"],
           ["Output voltage linearity error", "0.1% (wiki)"]],
    pins=GP8503_PINS,
    parts=[part("dac_chip", "DAC chip", "The GP8503 two-channel DAC. Its output range is set by the 0-2.5V / 0-VCC switch on the board."),
           part("range_jumper", "Range switch", "The 0-2.5V / 0-VCC range switch the wiki lists. It is a board setting, not a header pin.")],
    gotchas=["The output range depends on the 0-2.5V / 0-VCC switch (wiki). Set it before you calibrate the output, because the same code gives a different voltage in each range.",
             "The wiki's value range is 0 to 4095 (12-bit). Do not send a 15-bit value to this module.",
             "The board outline here is a placeholder; the wiki page gives no size."],
    model_notes="Chip, supply, output range, channels, interface, resolution, value range and linearity are from the wiki's specification table. The seven pins are from the wiki's interface and output tables. The 0-2.5V / 0-VCC switch is listed in the wiki's table as a switch with no pin number; it is drawn as a board jumper and not as a header pin. The board outline is a PLACEHOLDER.",
    sources=[S("DFRobot DFR1034 GP8503 DAC wiki", WIKI + "dfr1034/", "specs (GP8503, 3.3V-5V, 0-2.5V or 0-VCC, 2 channels, I2C, 12-bit, 0 - 4095, 0.1%), interface tables (+, -, C, D; 0-2.5V / 0-VCC switch; VOUT0, VOUT1, GND)")],
    code=dict(title="Write a code to DAC channel 0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("PWR_GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-gp8503-dac-dfr1034", GP8503_BUILD, GP8503_DATA, "scan_gp8503", I2C_SCAN)

# ---------------------------------------------------------------- 36. DFR0722 8421 BCD encoder (horizontal)
ENC_BUILD = board_build(
    "DFRobot Fermion 8421 BCD rotary encoder, horizontal (DFR0722). Units: mm. Z up, board bottom at z=0.\n"
    "Module 14 x 19 mm from the wiki. Six pins on the -Y edge in the wiki's numbered order: 1 '8', 2 '4', 3 '2', 4 '1' (BCD outputs),\n"
    "5 C (common, to VCC), 6 X (common, to GND). The rotary switch body is a cylinder placed by eye.",
    14.0, 19.0,
    [R(["B8", "B4", "B2", "B1", "COMV", "COMG"], -7.0, text={"B8": "8", "B4": "4", "B2": "2", "B1": "1", "COMV": "C", "COMG": "X"})],
    ['kit.cyl("selector", 5.0, 4.0, 0.0, 3.0, BT, P["plastic"], 24)'],
    [("selector", 0.0, 3.0, BT + 4.0)],
)
ENC_PINS = [
    P_("B8", "8", "sig_out", "8421 BCD code, bit 8 (wiki pin 1: 8421 BCD code 8 port)."),
    P_("B4", "4", "sig_out", "8421 BCD code, bit 4 (wiki pin 2: 8421 BCD code 4 port)."),
    P_("B2", "2", "sig_out", "8421 BCD code, bit 2 (wiki pin 3: 8421 BCD code 2 port)."),
    P_("B1", "1", "sig_out", "8421 BCD code, bit 1 (wiki pin 4: 8421 BCD code 1 port)."),
    P_("COMV", "C", "power", "Common port, connect to VCC (wiki pin 5: Common Port-Connect to VCC). The wiki gives no supply range for this pin; the example ties it to the Uno's 5V pin.", accepts=[5.0, 5.0]),
    P_("COMG", "X", "gnd", "Common port, connect to GND (wiki pin 6: Common Port-Connect to GND)."),
]
ENC_DATA = dict(
    name="DFRobot Fermion 8421 BCD rotary encoder, horizontal (DFR0722)", category="sensor",
    summary="A 14 x 19 mm 16-position BCD rotary switch. Four code lines (8, 4, 2, 1) give a value from 0 to F, and a common pin ties them to VCC.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Current", "150mA, 42V (wiki)"],
           ["8421 encode", "16-gear (0~F) (wiki)"],
           ["Service life", "10000 steps (wiki)"],
           ["Operating temperature", "-40~85 C (wiki)"],
           ["Module size", "14x19mm/0.55x0.75 in (wiki)"],
           ["Mounting aperture", "2.0mm (wiki)"],
           ["Mounting hole pitch", "15mm (wiki)"]],
    pins=ENC_PINS,
    parts=[part("selector", "Rotary selector", "The rotary switch with 16 positions. Each position closes a set of the 8, 4, 2 and 1 contacts.")],
    gotchas=["The common pin C goes to VCC and X goes to GND (wiki). The four code pins are then high when a contact closes, so read them as active high.",
             "The wiki gives 150mA and 42V for the contacts. Use it only as a switch; do not drive a load from the code pins.",
             "The four code pins are not pulled up or down on the module. Add pull-down resistors on the Uno side if the pins float between positions."],
    model_notes="Module size (14 x 19 mm), current and voltage rating, 16 positions, service life, temperature range, mounting aperture and pitch, and the six pin names and numbers are from the wiki's specification table and pinout table. The selector is a cylinder placed by eye.",
    sources=[S("DFRobot DFR0722 8421 encoder horizontal wiki", WIKI + "dfr0722/", "specs (150mA, 42V, 16-gear (0~F), 10000 steps, -40~85 C, 14x19mm, 2.0mm, 15mm), pinout table (1 8, 2 4, 3 2, 4 1, 5 C common to VCC, 6 X common to GND)")],
    code=dict(title="Read the 8421 code", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("COMV", "5V"), U("COMG", "GND_1"), U("B8", "D5"), U("B4", "D4"), U("B2", "D3"), U("B1", "D2")],
)
ENC_SKETCH = """
// Read the 8421 BCD rotary switch: bits 8, 4, 2, 1 on D5, D4, D3, D2. The common pin is tied to 5V (wiki pin 5).
// The contacts are active high, so the code is the four bits read as one number (0 to 15).
const int BIT_PINS[4] = {5, 4, 3, 2};   // bit 8, bit 4, bit 2, bit 1

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(BIT_PINS[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  int code = 0;
  for (int i = 0; i < 4; i++) {
    code = (code << 1) | digitalRead(BIT_PINS[i]);
  }
  Serial.print("position ");
  Serial.println(code, HEX);
  delay(200);
}
"""
emit("dfrobot-8421-encoder-dfr0722", ENC_BUILD, ENC_DATA, "read_8421", ENC_SKETCH)

# ---------------------------------------------------------------- 37. DFR0423 self-locking switch (Gravity)
SLS_BUILD = board_build(
    "DFRobot Gravity digital self-locking switch (DFR0423). Units: mm. Z up, board bottom at z=0.\n"
    "Board 30 x 22 mm from the wiki. The three-pin header is on the -Y edge in the wiki's order from its pinout image:\n"
    "1 GND, 2 VCC, 3 DIGITAL. The red push button and the indicator LEDs are shapes placed by eye.",
    30.0, 22.0,
    [R(["GND", "VCC", "DO"], -8.5, text={"GND": "GND", "VCC": "VCC", "DO": "DIGITAL"})],
    ['kit.cyl("push_button", 4.0, 3.0, 0.0, 1.0, BT, P["red"], 24)',
     'kit.box("latch_ic", 4.0, 4.0, 1.0, 9.0, 3.0, BT, P["ic"], 0.1)',
     'kit.cyl("indicator_led", 1.0, 0.8, -8.0, 4.0, BT, P["red"], 16)'],
    [("switch", 0.0, 1.0, BT + 3.0), ("latch_ic", 9.0, 3.0, BT + 1.0), ("indicator_led", -8.0, 4.0, BT + 1.0)],
)
SLS_PINS = [
    P_("GND", "GND", "gnd", "Ground (wiki pinout image label 1: GND)."),
    P_("VCC", "VCC", "power", "Power, +3.3-5V (wiki specification table: Operating Voltage +3.3-5V).", accepts=[3.3, 5.0]),
    P_("DO", "DIGITAL", "io", "Digital output (wiki specification table: Output Type Digital; pinout image label 3: DIGITAL)."),
]
SLS_DATA = dict(
    name="DFRobot Gravity digital self-locking switch (DFR0423)", category="sensor",
    summary="A 30 x 22 mm push switch with a latching output. One press sets the digital output, the next press clears it, so it holds its state without a held button.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "+3.3-5V (wiki)"],
           ["Output type", "Digital (wiki)"],
           ["Interface mode", "PH2.0-3P (wiki)"],
           ["Dimension", "30*22mm/1.18*0.86 inches (wiki)"]],
    pins=SLS_PINS,
    parts=[part("switch", "Self-locking push button", "The red push button that latches. The wiki says it records the button's status."),
           part("latch_ic", "Latch circuit", "The chip that holds the output between presses."),
           part("indicator_led", "Indicator LED", "The small LED that shows the latch state.")],
    gotchas=["The wiki describes the output as digital and the button as self-locking. Read the output state, not the press, because a press changes the latch.",
             "The wiki gives 3.3V to 5V. The Uno's 5V pin is inside that range.",
             "The pin order follows the wiki's pinout image (GND, VCC, DIGITAL), which differs from the usual signal-first order on other Gravity boards. Check the labels on your board."],
    model_notes="Board size (30 x 22 mm), supply, output type, connector and the three pin names are from the wiki's specification table and pinout image. The pin order is read from that image. The button, latch chip and LED are shapes placed by eye.",
    sources=[S("DFRobot DFR0423 self-locking switch wiki", WIKI + "dfr0423/", "specs (+3.3-5V, Digital, PH2.0-3P, 30*22mm), pinout image (1 GND, 2 VCC, 3 DIGITAL)")],
    code=dict(title="Print the latch state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("DO", "D2")],
)
SLS_SKETCH = """
// Print the DFR0423 latch state on D2 each time it changes. One press sets it, the next press clears it.
const int LATCH_PIN = 2;
int last = -1;

void setup() {
  pinMode(LATCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int state = digitalRead(LATCH_PIN);
  if (state != last) {
    Serial.println(state == HIGH ? "latched on" : "latched off");
    last = state;
  }
  delay(20);
}
"""
emit("dfrobot-self-locking-switch-dfr0423", SLS_BUILD, SLS_DATA, "read_latch", SLS_SKETCH)

# ---------------------------------------------------------------- 38. DFR0438 bright LED module (Gravity)
BLED_BUILD = board_build(
    "DFRobot Gravity bright LED module (DFR0438). Units: mm. Z up, board bottom at z=0.\n"
    "Board 30 x 22 mm from the wiki. The three-pin header is on the -Y edge in the wiki's pinout-image order: 1 Signal,\n"
    "2 Vcc, 3 GND. The high-power LED and its series driver are shapes placed by eye.",
    30.0, 22.0,
    [R(["SIG", "VCC", "GND"], -8.5, text={"SIG": "S", "VCC": "+", "GND": "-"})],
    ['kit.box("driver_fet", 3.0, 3.0, 1.2, -4.0, 0.0, BT, P["ic"], 0.1)',
     'kit.cyl("bright_led", 2.5, 3.0, 6.0, 0.0, BT, P["white"], 24)'],
    [("bright_led", 6.0, 0.0, BT + 3.0), ("driver_fet", -4.0, 0.0, BT + 1.2)],
)
BLED_PINS = [
    P_("SIG", "Signal", "sig_in", "Signal input (wiki pinout image label 1: Signal). A high level turns the LED on."),
    P_("VCC", "Vcc", "power", "Power, 5VDC (wiki specification table: Operating Voltage 5VDC).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pinout image label 3: GND)."),
]
BLED_DATA = dict(
    name="DFRobot Gravity bright LED module (DFR0438)", category="output",
    summary="A 30 x 22 mm module with one very bright LED on a Gravity connector. It takes a single digital or PWM signal to switch it on or dim it.",
    interfaces=["Digital", "PWM"], camera=CAM,
    specs=[["Operating voltage", "5VDC (wiki)"],
           ["Operating current", "20mA (Max) (wiki)"],
           ["Dimension", "30*22(mm)/1.18*0.86 (in) (wiki)"]],
    pins=BLED_PINS,
    parts=[part("bright_led", "Bright LED", "The high-brightness LED the module is built around. Its current is 20 mA maximum (wiki)."),
           part("driver_fet", "Driver transistor", "The transistor that switches the LED from the signal pin.")],
    gotchas=["The wiki gives 20 mA as the maximum operating current. Do not expect the LED to run brighter than that by feeding it more signal.",
             "The wiki gives 5 V as the operating voltage. Use the Uno's 5V pin, not 3V3.",
             "The wiki's pinout image labels the pins Signal, Vcc and GND in that order. Keep that order when you wire a different Gravity cable."],
    model_notes="Board size (30 x 22 mm), supply, current and the three pin names and their image order are from the wiki's specification table and pinout image. The LED and the driver transistor are shapes placed by eye.",
    sources=[S("DFRobot DFR0438 bright LED module wiki", WIKI + "dfr0438/", "specs (5VDC, 20mA (Max), 30*22(mm)), pinout image (1 Signal, 2 Vcc, 3 GND)")],
    code=dict(title="Fade the bright LED on D9", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D9")],
)
BLED_SKETCH = """
// Fade the DFR0438 bright LED on D9 with PWM. The wiki gives 20 mA maximum, so keep the duty low.
const int LED_PIN = 9;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  for (int level = 0; level <= 255; level++) {
    analogWrite(LED_PIN, level);
    delay(4);
  }
  for (int level = 255; level >= 0; level--) {
    analogWrite(LED_PIN, level);
    delay(4);
  }
}
"""
emit("dfrobot-bright-led-dfr0438", BLED_BUILD, BLED_DATA, "fade_bright_led", BLED_SKETCH)

# ---------------------------------------------------------------- 39. DFR0052 piezo disk vibration sensor V2
PZ_BUILD = board_build(
    "DFRobot piezo disk vibration sensor V2 (DFR0052). Units: mm. Z up, board bottom at z=0.\n"
    "PLACEHOLDER OUTLINE: the wiki gives no board size on the page, so this 30 x 22 mm outline is a placeholder.\n"
    "The three-pin header is on the -Y edge in the wiki's pinout-image order: GND, NC (empty), Analog. The piezo disk is\n"
    "a separate disk on two leads, drawn as a cylinder placed by eye, and it wires to the screw terminal.",
    30.0, 22.0,
    [R(["GND", "NC", "AOUT"], -8.5, text={"GND": "GND", "NC": "NC", "AOUT": "Analog"})],
    ['kit.cyl("piezo_disk", 9.0, 0.6, -12.0, 0.0, BT, P["gold"], 32)',
     'kit.box("screw_terminal", 6.0, 6.0, 4.0, 2.0, 0.0, BT, P["plastic"], 0.3)',
     'kit.box("buffer_ic", 4.0, 4.0, 1.0, 8.0, 3.0, BT, P["ic"], 0.1)'],
    [("piezo_disk", -12.0, 0.0, BT + 0.6), ("screw_terminal", 2.0, 0.0, BT + 4.0), ("buffer_ic", 8.0, 3.0, BT + 1.0)],
)
PZ_PINS = [
    P_("GND", "GND", "gnd", "Ground (wiki pinout image label: GND)."),
    P_("NC", "NC", "nc", "Not connected (wiki pinout image label: NC (empty))."),
    P_("AOUT", "Analog", "analog", "Analog output (wiki pinout image label: Analog). The piezo voltage rises with vibration strength (wiki)."),
]
PZ_DATA = dict(
    name="DFRobot piezo disk vibration sensor V2 (DFR0052)", category="sensor",
    summary="A piezo disk on a small board that turns vibration into an analog voltage. It needs no supply, so the output moves only when the disk is shaken or tapped.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Power supply", "Not necessary to power the module (wiki)"],
           ["Interface", "Analog (wiki)"],
           ["Supply voltage", "3.3V to 5V (wiki)"],
           ["Current", "less than 1mA (wiki)"],
           ["Weight", "10g (wiki)"]],
    pins=PZ_PINS,
    parts=[part("piezo_disk", "Piezo disk", "The piezoelectric disk. It is wired to the screw terminal by two leads; the wiki says it needs no power."),
           part("screw_terminal", "Screw terminal", "The two-screw terminal that takes the disk's leads."),
           part("buffer_ic", "Buffer", "The buffer circuit on the board that feeds the analog pin.")],
    gotchas=["The wiki says the module needs no power. Read the analog pin with the Uno's ADC; do not expect a steady output at rest.",
             "The piezo output is a voltage spike, not a level. Read peaks over a short window, not one sample.",
             "The board outline here is a placeholder; the wiki page gives no size."],
    model_notes="Supply, interface, current and weight are from the wiki's specification table. The three pins follow the wiki's pinout image (GND, NC, Analog). The board outline is a PLACEHOLDER. The piezo disk, screw terminal and buffer are shapes placed by eye.",
    sources=[S("DFRobot DFR0052 piezo disk vibration sensor V2 wiki", WIKI + "dfr0052/", "specs (not necessary to power the module, Analog, 3.3V to 5V, less than 1mA, 10g), pinout image (GND, NC (empty), Analog)")],
    code=dict(title="Read vibration peaks on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("AOUT", "A0"), U("GND", "GND_1")],
)
PZ_SKETCH = """
// Track the peak of the DFR0052 piezo output on A0 over half a second, then print it.
// The output needs no supply, but the Uno's analog reference is still 5 V, so the peak is printed in volts.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int peak = 0;
  unsigned long start = millis();
  while (millis() - start < 500) {
    int v = analogRead(A0);
    if (v > peak) {
      peak = v;
    }
  }
  Serial.print("peak volts ");
  Serial.println(peak * 5.0 / 1023.0, 3);
}
"""
emit("dfrobot-piezo-disk-vibration-dfr0052", PZ_BUILD, PZ_DATA, "read_piezo", PZ_SKETCH)

# ---------------------------------------------------------------- 40. SEN0171 pyroelectric PIR motion sensor (Gravity)
PIR_BUILD = board_build(
    "DFRobot Gravity digital pyroelectric infrared (PIR) motion sensor (SEN0171). Units: mm. Z up, board bottom at z=0.\n"
    "Module 30 x 22 mm from the wiki's specification table. The three-pin PH2.0 header is on the -Y edge in the wiki's\n"
    "pinout-image order: D (output), + (power), - (ground). The pyroelectric sensor is a dome placed by eye.",
    30.0, 22.0,
    [R(["D", "VCC", "GND"], -8.5, text={"D": "D", "VCC": "+", "GND": "-"})],
    ['kit.box("pir_ic", 5.0, 5.0, 1.2, -6.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("fresnel_dome", 10.0, 9.0, 6.0, 9.0, 2.0, BT, P["white"], 1.5)'],
    [("pir_chip", -6.0, 2.0, BT + 1.2), ("fresnel_dome", 9.0, 2.0, BT + 6.0)],
)
PIR_PINS = [
    P_("D", "D", "sig_out", "Digital output. High 3V, low 0V (wiki specification table: Output Voltage High 3V, low 0V).", drives_v=3.0),
    P_("VCC", "+", "power", "Power input, 3.3 ~ 5V, 6V maximum (wiki specification table: Input Voltage).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Ground (wiki pinout image label: -)."),
]
PIR_DATA = dict(
    name="DFRobot Gravity digital PIR motion sensor (SEN0171)", category="sensor",
    summary="A 30 x 22 mm pyroelectric infrared motion sensor that gives a high output when a warm body moves in its field. It is a digital output with an LED that lights when the output is high.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Input voltage", "3.3 ~ 5V, 6V Maximum (wiki)"],
           ["Working current", "15uA (wiki)"],
           ["Working temperature", "-20 ~ 85 C (wiki)"],
           ["Output voltage", "High 3V, low 0V (wiki)"],
           ["Output delay time (high level)", "About 2.3 to 3 Seconds (wiki)"],
           ["Output indicator LED", "When output HIGH, it will be ON (wiki)"],
           ["Pin limit current", "100mA (wiki)"],
           ["Connection interface", "PH2.0-3 (wiki)"],
           ["Module size", "30mm x 22mm (wiki)"]],
    pins=PIR_PINS,
    parts=[part("pir_chip", "PIR signal chip", "The chip that reads the pyroelectric detector and sets the output high for about 2.3 to 3 seconds (wiki)."),
           part("fresnel_dome", "Detector dome", "The lens dome over the pyroelectric detector. The wiki gives a 2.3 to 3 second output delay.")],
    gotchas=["The output goes high for about 2.3 to 3 seconds after motion (wiki). Re-triggering happens while the motion continues.",
             "The wiki gives 3.3 V to 5 V with 6 V as the maximum. The Uno's 5V pin is inside that range.",
             "The pin limit current is 100 mA (wiki). Do not put a relay coil directly on the output."],
    model_notes="Module size (30 x 22 mm), input voltage, current, temperature range, output levels and delay, indicator, pin limit current and the three pin names and order are from the wiki's specification table and pinout image. The chip and dome are shapes placed by eye.",
    sources=[S("DFRobot SEN0171 PIR motion sensor wiki", WIKI + "sen0171/", "specs (3.3 ~ 5V, 6V Maximum, 15uA, -20 ~ 85 C, High 3V low 0V, About 2.3 to 3 Seconds, 100mA, PH2.0-3, 30mm x 22mm), pinout image (D, +, -)")],
    code=dict(title="Print PIR motion", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "D2")],
)
PIR_SKETCH = """
// Print a message each time the SEN0171 PIR output goes high on D2.
// The wiki gives the output as high for about 2.3 to 3 seconds after motion.
const int PIR_PIN = 2;
int last = LOW;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(PIR_PIN);
  if (now == HIGH && last == LOW) {
    Serial.println("motion");
  }
  last = now;
  delay(100);
}
"""
emit("dfrobot-pir-sen0171", PIR_BUILD, PIR_DATA, "read_pir", PIR_SKETCH)

verified("dfrobot-sd3031-fermion", ["pins from DFRobot DFR0998 wiki, pinout table 1 VCC 2 GND 3 SCL 4 SDA 5 INT; count 5 OK"])
verified("dfrobot-sd2405-rtc", ["pins from DFRobot DFR0469 wiki, XH2.54 pinout row SDA SCL GND VCC INT; count 5 OK"])
verified("dfrobot-gp8211s-dac-dfr1071", ["pins from DFRobot DFR1071 wiki, interface and output tables + - C D VOUT GND; count 6 OK (placeholder board)"])
verified("dfrobot-gp8413-dac-dfr1073", ["pins from DFRobot DFR1073 wiki, interface and output tables + - C D VOUT0 VOUT1 GND; count 7 OK (placeholder board)"])
verified("dfrobot-gp8503-dac-dfr1034", ["pins from DFRobot DFR1034 wiki, interface and output tables + - C D VOUT0 VOUT1 GND (switch not a pin); count 7 OK (placeholder board)"])
verified("dfrobot-8421-encoder-dfr0722", ["pins from DFRobot DFR0722 wiki, pinout table 1 8 2 4 3 2 4 1 5 C 6 X; count 6 OK"])
verified("dfrobot-self-locking-switch-dfr0423", ["pins from DFRobot DFR0423 wiki, pinout image 1 GND 2 VCC 3 DIGITAL; count 3 OK"])
verified("dfrobot-bright-led-dfr0438", ["pins from DFRobot DFR0438 wiki, pinout image 1 Signal 2 Vcc 3 GND; count 3 OK"])
verified("dfrobot-piezo-disk-vibration-dfr0052", ["pins from DFRobot DFR0052 wiki, pinout image GND NC Analog; count 3 OK (placeholder board)"])
verified("dfrobot-pir-sen0171", ["pins from DFRobot SEN0171 wiki, pinout image D + -; count 3 OK"])
