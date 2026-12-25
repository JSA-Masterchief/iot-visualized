"""Batch: Pimoroni boards (round 6, group pimoroni, batch 1).

Facts come from the Pimoroni product pages (shop.pimoroni.com), the Pimoroni schematics (PDF) and dimensional
drawing (PNG), the Tiny 2040 pinout picture, and the Bosch BME688 / BME280 and Raspberry Pi RP2040 datasheets
(downloaded, text checked for each register and voltage used here).

Breakout Garden boards (BME688, BME280) share one 5-pin header. The BME688 has a dimensional drawing: its pad
positions and outline are measured from it. The BME280 has no drawing, so its outline and pads are taken from the
BME688 drawing (same 19 x 19 mm family and header) and are approximate.

    python tools/gen/batch_pimoroni_1.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PIM = "https://shop.pimoroni.com/products/"
CDN = "https://cdn.shopify.com/s/files/1/0174/1800/files/"
UNO = "arduino-uno-r3"
BT = 1.6
GOLD = "gold"

# Breakout Garden outline: 19 x 19 mm with a 15.2 mm wide stub carrying the header (BME688 drawing).
BG_OUTLINE = "[(-9.5, 9.5), (9.5, 9.5), (9.5, -3.5), (7.6, -3.5), (7.6, -9.5), (-7.6, -9.5), (-7.6, -3.5), (-9.5, -3.5)]"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def U(pid, to):
    return dict(pin=pid, to=f"{UNO}:{to}")


def fill(template, **subs):
    out = template
    for k, v in subs.items():
        out = out.replace(f"%{k}%", v)
    return out


def pads_code(pads):
    """pads: (pin id, x, y). Gold through-hole pad plus the pin anchor for each."""
    out = []
    for pid, x, y in pads:
        out.append(f'kit.cyl("pad", 0.6, 0.04, {x}, {y}, BT, P["{GOLD}"], 20)')
        out.append(f'kit.pin_anchor("{pid}", {x}, {y}, BT + 0.8)')
    return "\n".join(out)


# The 5-pin header pads, left to right (BME688 drawing labels 5, 4, 3 on the first three pads; pad 5 is
# labelled 1 and pad 4 is blank). The schematic J2 has 5V = pin 5, SDA_5V = pin 4, SCL_5V = pin 3, pin 2 not
# connected, GND = pin 1.
BG_HEADER = [("5V", -5.08, -8.0), ("SDA", -2.54, -8.0), ("SCL", 0.0, -8.0), ("NC2", 2.54, -8.0), ("GND", 5.08, -8.0)]

BG_PINS = [
    P_("5V", "5V", "power", "Power in, 3.3 V or 5 V (product page: 3.3V or 5V compatible). The onboard regulator makes the 1.8 V the sensor runs on. This is the 5V pin of the schematic.", accepts=[3.3, 5.0]),
    P_("SDA", "SDA", "io", "I2C data on the 5 V side (schematic net SDA_5V, pulled up to 5 V by 10 kOhm resistors). Two FETs (EM6K34) shift it to the sensor's 1.8 V side.", drives_v=0),
    P_("SCL", "SCL", "sig_in", "I2C clock on the 5 V side (schematic net SCL_5V, pulled up to 5 V by 10 kOhm resistors). Two FETs shift it to the sensor side."),
    P_("NC2", "NC (pin 2)", "nc", "Pin 2 of the header. The schematic leaves it unconnected, so do not wire it."),
    P_("GND", "GND", "gnd", "Ground."),
]

BG_GOTCHAS = [
    "The header is 5 V. The SDA and SCL pins are 5 V I2C lines (pulled up to 5 V), and the sensor itself runs at 1.8 V from the onboard regulator. Do not feed 1.8 V or 3.3 V logic from the sensor side.",
    "The I2C address is 0x76 by default. Cutting the address trace (or moving the solder bridge) gives 0x77, which is the same address as a BMP280. Two sensors on one bus need one of them changed.",
    "Pin 2 of the header is not connected on this board. Only 5V, SDA, SCL and GND carry signals.",
]

# ------------------------------------------------------------------ 1. BME688
BME688_BUILD = fill('''
"""Pimoroni BME688 4-in-1 air quality breakout (PIM575). Units: mm. Z up, board bottom at z=0, sensor side up.
Top view: +Y is the top of the board, the 5-pad header is on the bottom edge.
Outline, mounting holes (2.7 mm from the top and sides, about 2.5 mm across), header pad row (2.54 mm pitch, 1.5 mm
from the bottom edge) and the 19 x 19 mm size all come from BME688_mechanical_drawing.png. The sensor package is
drawn at the position in that drawing. The Qwiic connector, the LDO and the level shifter are simplified boxes placed
from the same drawing; their sizes are approximate. The drawing's header labels (5, 4, 3) and the schematic's J2
pin names give the pad order."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
pcb = kit.outline_board("pcb", %OUTLINE%, BT, kit.mat("pcb_bme688", (0.02, 0.02, 0.025), 0, .5))
for (x, y) in [(-6.8, 6.8), (6.8, 6.8)]:
    kit.drill(pcb, 1.3, x, y)
    kit.torus("hole_ring", 1.65, 0.16, x, y, BT, P["tin"])
kit.box("sensor_body", 3.0, 3.0, 0.9, 0.0, 6.5, BT, kit.mat("bme688_can", (0.08, 0.08, 0.09), 0.2, .4), 0.1)
kit.box("qwiic", 4.35, 5.9, 2.5, -7.0, 0.4, BT, P["white"], 0.2)
kit.box("ldo", 2.0, 2.0, 0.9, -2.0, -1.0, BT, P["ic"], 0.1)
kit.box("level_shifter", 2.0, 1.4, 0.9, 4.7, -1.5, BT, P["ic"], 0.1)
%PADS%
kit.part_anchor("chip", 0.0, 6.5, BT + 1.5)
kit.part_anchor("qwiic", -7.0, 0.4, BT + 1.5)
kit.part_anchor("regulator", -2.0, -1.0, BT + 1.0)
kit.part_anchor("level_shifter", 4.7, -1.5, BT + 1.0)
kit.export()
''', OUTLINE=BG_OUTLINE, PADS=pads_code(BG_HEADER))

BME688_SKETCH = """
// Scan the I2C bus for the BME688 at 0x76 or 0x77 and read its chip ID register (0xD0).
// The BME688 datasheet gives chip_id at 0xD0 with a reset value of 0x61.
// Wiring (Uno): 5V -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL.
#include <Wire.h>

const uint8_t CHIP_ID_REG = 0xD0;

uint8_t readRegister(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(addr, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (uint8_t addr = 0x76; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      uint8_t id = readRegister(addr, CHIP_ID_REG);
      Serial.print("Found a sensor at 0x");
      Serial.print(addr, HEX);
      Serial.print(", chip ID 0x");
      Serial.println(id, HEX);
    }
  }
  delay(2000);
}
"""

BME688_DATA = dict(
    name="Pimoroni BME688 4-in-1 air quality breakout (PIM575)", category="sensor",
    summary="Gas, temperature, pressure and humidity in one sensor on a Breakout Garden board, with a 5-pin header and a Qwiic/STEMMA QT connector.",
    interfaces=["I2C", "Qwiic/STEMMA QT"],
    specs=[["Sensor", "BME688 (Bosch): gas, temperature, pressure, humidity (product page)"],
           ["I2C address", "0x76, or 0x77 with the address trace cut (product page; the BME688 datasheet gives 0x76 with SDO to GND)"],
           ["Supply", "3.3 V or 5 V compatible (product page)"],
           ["Size", "19 x 19 x 5 mm including connectors (product page)"],
           ["Chip ID", "register 0xD0, reset value 0x61 (BME688 datasheet)"]],
    pins=BG_PINS,
    parts=[part("chip", "BME688 sensor", "The Bosch BME688 sensor: gas, temperature, pressure and humidity in one chip. It is the square package in the middle of the top edge."),
           part("qwiic", "Qwiic / STEMMA QT connector", "A 4-pin connector (SCL, SDA, VCC, GND) for Qwiic and STEMMA QT cables. It runs off the same I2C bus as the header."),
           part("regulator", "1.8 V regulator", "A small LDO (schematic U2, TCR2EE18) that makes the 1.8 V the sensor runs on from the 5 V pin."),
           part("level_shifter", "I2C level shifter", "Two FETs (schematic U1, EM6K34) that shift the I2C lines between the 5 V header side and the 1.8 V sensor side.")],
    gotchas=BG_GOTCHAS,
    model_notes="Outline, mounting holes, pad positions and the 2.54 mm header pitch are from the BME688 dimensional drawing (exact to the drawing, about 0.1 mm). The pad order is from the drawing's header labels checked against the schematic's J2 pin names. The sensor package position is from the drawing; its body is a 3 x 3 mm box. The Qwiic connector is a box of the drawn size. The LDO and level shifter are approximate boxes placed by eye from the same drawing; their outlines are not exact.",
    sources=[S("Pimoroni BME688 breakout product page", PIM + "bme688-breakout", "name, I2C address options (0x76 / 0x77 cut trace), 3.3 V or 5 V compatible, 19 x 19 x 5 mm size, Breakout Garden header"),
             S("Pimoroni BME688 schematic (PIM575, PDF)", CDN + "bme688_schematic_PIM575.pdf?v=1621249477", "J2 header net names: 5V (pin 5), SDA_5V (pin 4), SCL_5V (pin 3), pin 2 not connected, GND (pin 1); LDO and level shifter nets"),
             S("Pimoroni BME688 dimensional drawing (PNG)", CDN + "BME688_mechanical_drawing.png?v=1675690969", "outline, holes, pad positions and pitch, header labels 5, 4, 3, component positions"),
             S("Bosch BME688 datasheet (copy on Pimoroni CDN)", CDN + "bst-bme688-ds000.pdf?v=1620834794", "chip_id register 0xD0 with reset value 0x61; I2C address 0x76 (SDO to GND) and 0x77 (SDO to VDDIO)")],
    code=dict(title="Find the BME688 on the I2C bus and read its chip ID", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[dict(pin="5V", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
            dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL")],
)
emit("pimoroni-bme688", BME688_BUILD, BME688_DATA, "bme688_id", BME688_SKETCH)


# ------------------------------------------------------------------ 2. BME280
BME280_BUILD = fill('''
"""Pimoroni BME280 temperature, pressure and humidity breakout (PIM472). Units: mm. Z up, board bottom at z=0.
Top view: +Y is the top of the board, the 5-pad header is on the bottom edge.
APPROXIMATE: this board has no dimensional drawing on its product page. The outline (19 x 19 mm, stub with the
header), the mounting holes and the header pad row are copied from the BME688 breakout's drawing (Pimoroni's
same-size Breakout Garden board with the same 5-pin header, from the same schematic family). The sensor, the
Qwiic connector and the regulator are placed by eye, so their positions are not measured.
The pad order is from the schematic's J2 pin names (5V, SDA_5V, SCL_5V, pin 2 not connected, GND)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
pcb = kit.outline_board("pcb", %OUTLINE%, BT, kit.mat("pcb_bme280", (0.02, 0.02, 0.025), 0, .5))
for (x, y) in [(-6.8, 6.8), (6.8, 6.8)]:
    kit.drill(pcb, 1.3, x, y)
    kit.torus("hole_ring", 1.65, 0.16, x, y, BT, P["tin"])
kit.box("sensor_body", 2.5, 2.5, 0.9, 0.0, 6.5, BT, kit.mat("bme280_can", (0.08, 0.08, 0.09), 0.2, .4), 0.1)
kit.box("qwiic", 4.35, 5.9, 2.5, -7.0, 0.4, BT, P["white"], 0.2)
kit.box("regulator", 2.0, 2.0, 0.9, -2.0, -1.0, BT, P["ic"], 0.1)
%PADS%
kit.part_anchor("chip", 0.0, 6.5, BT + 1.5)
kit.part_anchor("qwiic", -7.0, 0.4, BT + 1.5)
kit.part_anchor("regulator", -2.0, -1.0, BT + 1.0)
kit.export()
''', OUTLINE=BG_OUTLINE, PADS=pads_code(BG_HEADER))

BME280_SKETCH = """
// Scan the I2C bus for the BME280 at 0x76 or 0x77 and read its chip ID register (0xD0).
// The BME280 datasheet says the chip ID register reads 0x60 on a BME280.
// Wiring (Uno): 5V -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL.
#include <Wire.h>

const uint8_t CHIP_ID_REG = 0xD0;

uint8_t readRegister(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(addr, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (uint8_t addr = 0x76; addr <= 0x77; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      uint8_t id = readRegister(addr, CHIP_ID_REG);
      Serial.print("Found a sensor at 0x");
      Serial.print(addr, HEX);
      Serial.print(", chip ID 0x");
      Serial.println(id, HEX);
    }
  }
  delay(2000);
}
"""

BME280_DATA = dict(
    name="Pimoroni BME280 temperature, pressure and humidity breakout", category="sensor",
    summary="Temperature, pressure and humidity in one sensor on a Breakout Garden board, with a 5-pin header and a Qwiic/STEMMA QT connector.",
    interfaces=["I2C", "Qwiic/STEMMA QT"],
    specs=[["Sensor", "BME280 (Bosch): temperature, pressure, humidity (product page)"],
           ["I2C address", "0x76, or 0x77 with the address trace cut (product page; BME280 datasheet: 0x76 with SDO to GND)"],
           ["Supply", "3.3 V or 5 V compatible (product page)"],
           ["Size", "19 x 19 x 4.7 mm including connectors (product page)"],
           ["Chip ID", "register 0xD0 reads 0x60 on a BME280 (BME280 datasheet)"],
           ["Burn-in", "at least 20 minutes before readings settle (product page)"]],
    pins=BG_PINS,
    parts=[part("chip", "BME280 sensor", "The Bosch BME280 sensor: temperature, pressure and humidity in one chip. It sits in the top part of the board."),
           part("qwiic", "Qwiic / STEMMA QT connector", "A 4-pin connector (SCL, SDA, VCC, GND) for Qwiic and STEMMA QT cables, on the same I2C bus as the header."),
           part("regulator", "1.8 V regulator", "A small LDO (schematic U2, TCR2EE18) that makes the 1.8 V the sensor runs on from the 5 V pin.")],
    gotchas=BG_GOTCHAS[:2] + ["The sensor needs a burn-in of at least 20 minutes, and readings can take a couple of minutes to settle (product page). A reading taken right after power-up is not wrong, just not settled."],
    model_notes="APPROXIMATE geometry. The outline, mounting holes and header pad positions are copied from the BME688 breakout drawing, not measured on this board (this product page has no drawing). The pad order is from the BME280 schematic's J2 pin names. The sensor, Qwiic connector and regulator are boxes placed by eye.",
    sources=[S("Pimoroni BME280 breakout product page", PIM + "bme280-breakout", "name, I2C address options (0x76 / 0x77 cut trace), 3.3 V or 5 V compatible, 19 x 19 x 4.7 mm size, burn-in note"),
             S("Pimoroni BME280 schematic (PIM472, PDF)", CDN + "BME280_breakout_schematic.pdf?v=1650376945", "J2 header net names: 5V (pin 5), SDA_5V (pin 4), SCL_5V (pin 3), pin 2 not connected, GND (pin 1)"),
             S("Bosch BME280 datasheet (copy on Pimoroni CDN)", CDN + "bst-bme280-ds002.pdf?v=1662743150", "chip ID register 0xD0 reads 0x60 on a BME280; I2C address 0x76 / 0x77 by SDO"),
             S("Pimoroni BME688 dimensional drawing (used for geometry only)", CDN + "BME688_mechanical_drawing.png?v=1675690969", "outline, holes and header pad positions copied for this approximate model")],
    code=dict(title="Find the BME280 on the I2C bus and read its chip ID", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[dict(pin="5V", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
            dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL")],
)
emit("pimoroni-bme280", BME280_BUILD, BME280_DATA, "bme280_id", BME280_SKETCH)


# ------------------------------------------------------------------ 3. Tiny 2040
# Pad grid from the Tiny 2040 pinout picture (top view, USB at the top): 8 pads per side, 2.54 mm pitch, the
# top pad 8.4 mm above the centre, the side pads 8.1 mm either side of the centre line.
T_LEFT = ["VBUS", "GND_1", "3V3", "GP29", "GP28", "GP27", "GP26", "GND_2"]
T_RIGHT = ["GP0", "GP1", "GP2", "GP3", "GP4", "GP5", "GP6", "GP7"]
T_PADS = []
for i, pid in enumerate(T_LEFT):
    T_PADS.append((pid, -8.1, round(8.4 - 2.54 * i, 2)))
for i, pid in enumerate(T_RIGHT):
    T_PADS.append((pid, 8.1, round(8.4 - 2.54 * i, 2)))
T_PADS += [("SWCLK", -2.54, -8.9), ("GND_3", 0.0, -8.9), ("SWDIO", 2.54, -8.9)]

TINY_BUILD = fill('''
"""Pimoroni Tiny 2040 (RP2040 board). Units: mm. Z up, board bottom at z=0, top side up.
Top view: +Y is the top of the board, where the USB-C port is.
Board 18 x 21.3 mm (pinout picture). The 16 header pads (8 per side, 2.54 mm pitch) and the three debug pads are
placed from the pinout picture's top view, to about 0.5 mm. The board thickness is not on the pinout: 1.6 mm is
assumed. The USB-C port, the RP2040 package and the two buttons are simplified boxes placed by eye from the picture."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 18.0, 21.3, BT, 0, 0, 0, kit.mat("pcb_tiny2040", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("usb_c", 8.5, 3.2, 2.6, 0, 9.05, BT, P["steel"], 0.5)
kit.box("rp2040", 7.0, 7.0, 1.0, 0, -2.5, BT, kit.mat("rp2040_chip", (0.03, 0.03, 0.035), 0, .4), 0.1)
kit.box("reset_button", 3.0, 3.0, 1.6, -3.3, -1.0, BT, P["steel"], 0.2)
kit.box("boot_button", 3.0, 3.0, 1.6, 3.3, -1.0, BT, P["steel"], 0.2)
%PADS%
kit.part_anchor("chip", 0.0, -2.5, BT + 1.5)
kit.part_anchor("usb", 0.0, 9.05, BT + 1.5)
kit.part_anchor("reset", -3.3, -1.0, BT + 1.6)
kit.part_anchor("boot", 3.3, -1.0, BT + 1.6)
kit.export()
''', PADS=pads_code(T_PADS))

TINY_PINS = [
    P_("VBUS", "VBUS (5V)", "power", "USB 5 V in. The silkscreen says 5V and the pinout's power table says VBUS. The pinout gives the board input as 3 V to 5.5 V.", accepts=[3.0, 5.5]),
    P_("GND_1", "GND", "gnd", "Ground (pinout power table: pin 2)."),
    P_("3V3", "3V3", "power", "3.3 V output from the board's regulator (pinout power table: pin 3).", volts=3.3),
    P_("GP29", "GP29 (A3)", "analog", "GPIO 29, ADC channel 3 (pinout ADC column: ADC3). Also usable as a digital pin."),
    P_("GP28", "GP28 (A2)", "analog", "GPIO 28, ADC channel 2 (pinout ADC column: ADC2)."),
    P_("GP27", "GP27 (A1)", "analog", "GPIO 27, ADC channel 1 (pinout ADC column: ADC1)."),
    P_("GP26", "GP26 (A0)", "analog", "GPIO 26, ADC channel 0 (pinout ADC column: ADC0)."),
    P_("GND_2", "GND", "gnd", "Ground (pinout power table: pin 8)."),
    P_("GP0", "GP0", "gpio", "GPIO 0. Pinout: I2C0 SDA, SPI0 RX, UART0 TX. This is the pin the sketch uses for I2C SDA."),
    P_("GP1", "GP1", "gpio", "GPIO 1. Pinout: I2C0 SCL, SPI0 CSn, UART0 RX. This is the pin the sketch uses for I2C SCL."),
    P_("GP2", "GP2", "gpio", "GPIO 2. Pinout: I2C1 SDA, SPI0 SCK."),
    P_("GP3", "GP3", "gpio", "GPIO 3. Pinout: I2C1 SCL, SPI0 TX."),
    P_("GP4", "GP4", "gpio", "GPIO 4. Pinout: I2C0 SDA, SPI0 RX, UART1 TX."),
    P_("GP5", "GP5", "gpio", "GPIO 5. Pinout: I2C0 SCL, SPI0 CSn, UART1 RX."),
    P_("GP6", "GP6", "gpio", "GPIO 6. Pinout: I2C1 SDA, SPI0 SCK."),
    P_("GP7", "GP7", "gpio", "GPIO 7. Pinout: I2C1 SCL, SPI0 TX."),
    P_("SWCLK", "CLK (SWCLK)", "ctl", "Debug clock pad (pinout: CLK, under SWC). Used for SWD programming and debugging; leave it alone in a normal project."),
    P_("GND_3", "GND (debug)", "gnd", "Ground pad for the debug connection (pinout: GND)."),
    P_("SWDIO", "DIO (SWDIO)", "ctl", "Debug data pad (pinout: DIO, under SWD). Used for SWD programming and debugging; leave it alone in a normal project."),
]

TINY_SKETCH = """
// Scan the I2C bus on GP0 (SDA) and GP1 (SCL), the I2C0 pins in the Tiny 2040 pinout.
// Prints every address that answers. Open the serial monitor at 115200 baud.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 3000) {
  }
  Wire.setSDA(0);
  Wire.setSCL(1);
  Wire.begin();
}

void loop() {
  Serial.println("Scanning...");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No devices found.");
  }
  delay(5000);
}
"""

TINY_DATA = dict(
    name="Pimoroni Tiny 2040 (RP2040 board)", category="board",
    summary="A small RP2040 board: USB-C, 16 pins in two rows, three debug pads, in an 18 x 21.3 mm outline.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PIO", "USB"],
    specs=[["Chip", "RP2040 (pinout picture)"],
           ["Flash", "8 MB (pinout picture)"],
           ["Input", "3 V to 5.5 V on VBUS (pinout picture)"],
           ["3V3 output", "3.3 V (pinout picture)"],
           ["Size", "18 x 21.3 mm (pinout picture)"],
           ["USB", "USB-C (pinout picture)"],
           ["I/O supply limit", "IOVDD absolute maximum 3.63 V (RP2040 datasheet)"]],
    pins=TINY_PINS,
    parts=[part("chip", "RP2040 microcontroller", "The RP2040 chip, which runs the code and drives all the pins. The 8 MB flash is on the board too."),
           part("usb", "USB-C port", "Powers the board and carries the program upload and the serial link."),
           part("reset", "RESET button", "Resets the chip when pressed."),
           part("boot", "BOOT button", "Hold it while plugging in the board to put it into the USB bootloader for uploading new code.")],
    gotchas=[
        "The pads are the RP2040's GPIO pins, and the RP2040 I/O supply is 3.63 V at most (RP2040 datasheet). Feeding 5 V into a pad can damage the chip, so keep signals at 3.3 V.",
        "The top-left pad is labelled 5V on the silkscreen. It is VBUS, the USB 5 V input, not a regulated 5 V output.",
        "The I2C pins in the pinout are not the Arduino defaults: I2C0 is GP0 (SDA) and GP1 (SCL) here. Call Wire.setSDA and Wire.setSCL before Wire.begin.",
        "CLK and DIO are the SWD debug pads. Do not use them as normal pins when you are programming through them.",
    ],
    model_notes="Board outline (18 x 21.3 mm), pad rows and the 2.54 mm pitch are from the Tiny 2040 pinout picture's top view, to about 0.5 mm. The board thickness is assumed (1.6 mm), since it is not stated. The USB-C port, RP2040 package, both buttons and their positions are simplified boxes placed by eye from the same picture; the RGB LED is not modelled. Pin names and the GPIO / ADC / I2C / SPI / UART labels are from the pinout picture; the RP2040 datasheet gives the I/O supply limit.",
    sources=[S("Pimoroni Tiny 2040 product page", PIM + "tiny-2040", "name, USB-C, 18 x 21.3 mm size and approximate size, reset and boot buttons, 8 MB flash"),
             S("Pimoroni Tiny 2040 pinout and dimensions (PNG)", CDN + "tiny-2040-pinout-diagram_4dd9e9ab-6f6f-4b63-82d4-16793d109f17.png?v=1614260173", "pin names, ADC/I2C/SPI/UART labels per pad row, power table (VBUS, GND, 3V3), debug pads CLK / GND / DIO, 3 V to 5.5 V input, pad positions"),
             S("Raspberry Pi RP2040 datasheet", "https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf", "I/O supply (IOVDD) absolute maximum 3.63 V")],
    code=dict(title="Scan the I2C bus on GP0 and GP1", fqbn="rp2040:rp2040:pimoroni_tiny2040", libraries=[]),
    logic_v=3.3, max_input_v=3.3,
)
emit("pimoroni-tiny-2040", TINY_BUILD, TINY_DATA, "i2c_scan", TINY_SKETCH)
