"""Batch: Pololu parts (part 5): DRV8835 dual motor driver carrier (2135), DRV8874 single brushed DC motor
driver carrier (4035), MinIMU-9 v5 (2738, LSM6DS33 + LIS3MDL) and MinIMU-9 v6 (2862, LSM6DSO + LIS3MDL).

Facts (pin names, ratings, board sizes, behaviour) come from the Pololu product pages (text read with curl).
Pin positions come from Pololu's LABELLED TOP VIEW photos: DRV8835 picture 0J4056, DRV8874 picture 0J11426,
MinIMU-9 v5 picture 0J7068, MinIMU-9 v6 picture 0J12178. Pin pitch is 2.54 mm; pad columns are read from those
photos (DRV8835: 0.3 in apart, DRV8874: 0.5 in apart, MinIMU: first column on the 0.1 in grid next to the board edge).
Chips and sensor packages are placed by eye: approximate.

    python tools/gen/batch_pololu_5.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PRODUCT = "https://www.pololu.com/product/"
IMG = "https://a.pololu-files.com/picture/"
BT = 1.6
PCB_GREEN = (0.04, 0.32, 0.10)
UNO = "arduino-uno-r3"


def build(W, H, pads, chips=(), labels=(), parts_at=(), doc=""):
    """pads: (pid, x, y, ax, ay, male). (ax, ay) is the anchor the wire attaches to, outside the pad.
    chips: (name, w, h, d, x, y, label). labels: (text, size, x, y). parts_at: (part id, x, y, z)."""
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb_green", {PCB_GREEN}, 0, .5), 0.0)']
    for k, (pid, x, y, ax, ay, male) in enumerate(pads):
        L.append(f'kit.cyl("pad", 0.85, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        if male:
            L.append(f'kit.male_pin("h{k}", {x:.3f}, {y:.3f}, BT, P["gold"], P["plastic"])')
        L.append(f'kit.pin_anchor("{pid}", {ax:.3f}, {ay:.3f}, BT + 0.8)')
    for nm, w, h, d, x, y, label in chips:
        L.append(f'kit.box("{nm}", {w}, {h}, {d}, {x}, {y}, BT, P["ic"], 0.05)')
        if label:
            L.append(f'fam.chip_text("{label}", {min(w, h) * 0.2:.2f}, {x}, {y}, BT + {d} + 0.01)')
    for text, size, x, y in labels:
        L.append(f'kit.text("{text}", {size}, {x}, {y}, BT + 0.02, P["silk"])')
    for pid, x, y, z in parts_at:
        L.append(f'kit.part_anchor("{pid}", {x}, {y}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def two_columns(left, right, xl, xr, y0=7.62, pitch=2.54, dl=-3.0, dr=3.0):
    """Pads for a 7-row, two-column DIP-style carrier. left/right: names top to bottom."""
    out = []
    for i, nm in enumerate(left):
        y = y0 - i * pitch
        out.append((nm, xl, y, xl + dl, y, True))
    for i, nm in enumerate(right):
        y = y0 - i * pitch
        out.append((nm, xr, y, xr + dr, y, True))
    return out


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


# ================================================================ DRV8835 dual motor driver carrier (Pololu 2135)
DRV8835_SKETCH = """
// DRV8835 test in IN/IN mode: ramp channel A forward, then channel B forward, one at a time.
// Wiring: VCC -> 5V, GND_1 -> GND, AIN1 -> D5 (PWM), AIN2 -> D6 (held low), MODE tied to GND.
// The motor runs from a separate supply on VIN, never from the Uno.

const int AIN1_PIN = 5;
const int AIN2_PIN = 6;

void ramp_forward() {
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(AIN1_PIN, s);
    delay(40);
  }
  analogWrite(AIN1_PIN, 0);
  delay(1000);
}

void setup() {
  pinMode(AIN1_PIN, OUTPUT);
  pinMode(AIN2_PIN, OUTPUT);
  digitalWrite(AIN2_PIN, LOW);
  analogWrite(AIN1_PIN, 0);
}

void loop() {
  ramp_forward();
}
"""

DRV8835_PADS = two_columns(
    ["GND_1", "VCC", "BIN2_BENABLE", "BIN1_BPHASE", "AIN2_AENABLE", "AIN1_APHASE", "MODE"],
    ["GND_2", "VIN", "BOUT2", "BOUT1", "AOUT2", "AOUT1", "VMM"],
    -3.81, 3.81)
DRV8835_BUILD = build(10.16, 17.78, DRV8835_PADS,
                      chips=[("driver", 4.0, 4.0, 0.9, 0.0, 0.0, "DRV8835")],
                      labels=[("DRV8835", 1.0, 0.0, -7.6)],
                      parts_at=[("driver", 0.0, 0.0, BT + 0.9 + 0.6)],
                      doc="DRV8835 dual motor driver carrier (Pololu 2135). Pad positions from Pololu's labelled top view (picture 0J4056).")

DRV8835_PINS = [
    P_("GND_1", "GND", "gnd", "Ground for the motor and logic supplies (product page: GND connection points for the motor and logic supplies)."),
    P_("VCC", "VCC", "power", "Logic supply, 1.8 V to 7 V (product page). Current draw is only a few milliamps.", accepts=[1.8, 7.0]),
    P_("BIN2_BENABLE", "BIN2/BENABLE", "sig_in", "Motor B logic input 2. In IN/IN mode it is the second input of channel B. In PHASE/ENABLE mode (MODE high) it is the enable (PWM) input. Pulled low by about 100 kOhm (product page)."),
    P_("BIN1_BPHASE", "BIN1/BPHASE", "sig_in", "Motor B logic input 1. In IN/IN mode it is the first input of channel B. In PHASE/ENABLE mode it is the direction (phase) input. Pulled low by about 100 kOhm (product page)."),
    P_("AIN2_AENABLE", "AIN2/AENABLE", "sig_in", "Motor A logic input 2. In IN/IN mode it is the second input of channel A. In PHASE/ENABLE mode it is the enable (PWM) input. Pulled low by about 100 kOhm (product page)."),
    P_("AIN1_APHASE", "AIN1/APHASE", "sig_in", "Motor A logic input 1. In IN/IN mode it is the first input of channel A. In PHASE/ENABLE mode it is the direction (phase) input. Pulled low by about 100 kOhm (product page)."),
    P_("MODE", "MODE", "sig_in", "Selects the control interface. Low (or open, pulled down) gives IN/IN mode; high gives PHASE/ENABLE mode (product page). Tie it low to GND for IN/IN mode."),
    P_("GND_2", "GND", "gnd", "Ground, the second GND pin on the board (same net as GND_1)."),
    P_("VIN", "VIN", "power", "Reverse-protected motor supply input. Operating range 0 V to 11 V; 1.5 V is the lowest voltage the reverse-protected VIN pin can use (product page). Do not power the motor from the Uno's 5V pin.", accepts=[0.0, 11.0]),
    P_("BOUT2", "BOUT2", "lead", "Motor B half-bridge 2 output. One motor terminal of channel B (IN/IN mode uses BIN2 to set this output)."),
    P_("BOUT1", "BOUT1", "lead", "Motor B half-bridge 1 output. The other motor terminal of channel B."),
    P_("AOUT2", "AOUT2", "lead", "Motor A half-bridge 2 output. One motor terminal of channel A."),
    P_("AOUT1", "AOUT1", "lead", "Motor A half-bridge 1 output. The other motor terminal of channel A."),
    P_("VMM", "VMM", "lead", "Motor supply after the reverse-voltage protection MOSFET. Intended as an output for powering other parts; it is not a second input (product page)."),
]

DRV8835_DATA = dict(
    name="DRV8835 dual motor driver carrier (Pololu)", category="output",
    summary="Drives two small brushed DC motors both ways at up to 1.2 A per channel, from 0 to 11 V, in a 14-pin DIP-size board.",
    interfaces=["PWM", "digital direction"], camera=[16, 22, 34],
    specs=[["Motor supply (VIN)", "0 V to 11 V; 1.5 V is the lower limit of the VIN pin (product page)"],
           ["Output current", "1.2 A continuous per channel, 1.5 A peak (product page)"],
           ["Logic supply (VCC)", "1.8 V to 7 V (product page)"],
           ["Control modes", "IN/IN or PHASE/ENABLE, selected by MODE (product page)"],
           ["Board", "0.7 in x 0.4 in (0.7″×0.4″), 14-pin DIP form factor (product page)"]],
    parts=[part("driver", "DRV8835 driver IC", "Texas Instruments' dual H-bridge. It can drive two brushed DC motors or one bipolar stepper coil pair (product page: dual motor driver).")],
    gotchas=["Keep the motor on VIN and VMM, not the Uno's 5V pin. The Uno's supply cannot give the motor its current (product page: the motor supply is separate from VCC).",
             "MODE is pulled low, so the driver is in IN/IN mode and its outputs are disabled until an input is driven. Leave MODE low or tie it to GND for the IN/IN sketch.",
             "The carrier gets hot at high current: the product page says it can overheat long before the chip does, so keep the current near the 1.2 A continuous rating."],
    model_notes="Pin names and their order come from Pololu's labelled top view (picture 0J4056) and the pinout table on the product page. Board size 0.7 in x 0.4 in is from the product page text. Pad columns are 0.3 in apart and rows 0.1 in apart (14-pin DIP form). The DRV8835 chip, the reverse-protection MOSFET and the board regulators are placed by eye: approximate. The 1x7 header strips shipped loose are drawn as pins.",
    sources=[S("Pololu product 2135: DRV8835 Dual Motor Driver Carrier", PRODUCT + "2135", "pin table, ratings, MODE pull-down, board size"),
             S("Pololu DRV8835 carrier, labelled top view (picture 0J4056)", IMG + "0J4056.1200.jpg", "pin names and positions")],
    code=dict(title="Ramp channel A forward in IN/IN mode", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND_1", "GND_1"), UNO_W("MODE", "GND_1", True),
            UNO_W("AIN1_APHASE", "D5"), UNO_W("AIN2_AENABLE", "D6")],
)
emit("pololu-drv8835", DRV8835_BUILD, dict(DRV8835_DATA, pins=DRV8835_PINS, parts=DRV8835_DATA["parts"]), "ramp_forward", DRV8835_SKETCH)


# ================================================================ DRV8874 single brushed DC motor driver carrier (Pololu 4035)
DRV8874_SKETCH = """
// DRV8874 test in PHASE/ENABLE mode: ramp the motor forward, coast, ramp it back, coast. Repeats.
// Wiring: VIN -> motor supply (4.5 V to 37 V, separate battery), GND_1 -> GND,
//         EN_IN1 -> D9 (PWM speed), PH_IN2 -> D8 (direction), PMODE tied to GND, SLEEP tied to 5V.
// PMODE must be low when SLEEP goes high, or the driver latches a different control mode.

const int PH_PIN = 8;
const int EN_PIN = 9;

void ramp(bool forward) {
  digitalWrite(PH_PIN, forward ? HIGH : LOW);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(EN_PIN, s);
    delay(40);
  }
  analogWrite(EN_PIN, 0);
  delay(1000);
}

void setup() {
  pinMode(PH_PIN, OUTPUT);
  pinMode(EN_PIN, OUTPUT);
  analogWrite(EN_PIN, 0);
}

void loop() {
  ramp(true);
  ramp(false);
}
"""

DRV8874_PADS = two_columns(
    ["VM", "GND_1", "EN_IN1", "PH_IN2", "PMODE", "SLEEP", "VREF"],
    ["VIN", "GND_2", "OUT1", "OUT2", "IMODE", "FAULT", "CS"],
    -6.35, 6.35)
DRV8874_BUILD = build(15.24, 17.78, DRV8874_PADS,
                      chips=[("driver", 5.0, 4.5, 0.9, 0.0, 0.0, "DRV8874")],
                      labels=[("DRV8874", 1.0, 0.0, -7.9)],
                      parts_at=[("driver", 0.0, 0.0, BT + 0.9 + 0.6)],
                      doc="DRV8874 single brushed DC motor driver carrier (Pololu 4035). Pad positions from Pololu's labelled top view (picture 0J11426).")

DRV8874_PINS = [
    P_("VM", "VM", "lead", "Motor supply after the reverse-voltage protection MOSFET. Intended as an output for other parts (product page)."),
    P_("GND_1", "GND", "gnd", "Ground for the motor and logic supplies (product page)."),
    P_("EN_IN1", "EN/IN1", "sig_in", "Motor control input 1. In PHASE/ENABLE mode it is the enable input (use PWM for speed). In PWM (IN/IN) mode it is input 1 (product page)."),
    P_("PH_IN2", "PH/IN2", "sig_in", "Motor control input 2. In PHASE/ENABLE mode it is the direction input. In PWM (IN/IN) mode it is input 2 (product page)."),
    P_("PMODE", "PMODE", "sig_in", "Selects the control interface when the driver is enabled through SLEEP. Low gives PHASE/ENABLE, high gives PWM (IN/IN), floating gives independent half-bridge control (product page)."),
    P_("SLEEP", "SLEEP", "sig_in", "Sleep input. Driven low, the driver is in low-power sleep and its outputs are high-impedance (coast). The board pulls VREF up to SLEEP (product page)."),
    P_("VREF", "VREF", "analog", "Current-limit reference voltage. The board pulls it up to SLEEP through 10 kOhm (product page)."),
    P_("VIN", "VIN", "power", "Motor supply, 4.5 V to 37 V board power supply input (product page).", accepts=[4.5, 37.0]),
    P_("GND_2", "GND", "gnd", "Ground, the second GND pin (same net as GND_1)."),
    P_("OUT1", "OUT1", "lead", "Motor output 1. One motor terminal."),
    P_("OUT2", "OUT2", "lead", "Motor output 2. The other motor terminal."),
    P_("IMODE", "IMODE", "sig_in", "Four-state input for current regulation and over-current mode. The board pulls it down to GND through 20 kOhm, which sets cycle-by-cycle current chopping (product page)."),
    P_("FAULT", "FAULT", "io", "Open-drain, active-low fault output. It goes low on over-current, over-temperature or under-voltage. An external pull-up resistor is required (product page)."),
    P_("CS", "CS", "analog", "Current-sense output, about 1.1 V per amp on the DRV8874 by default (product page)."),
]

DRV8874_DATA = dict(
    name="DRV8874 single brushed DC motor driver carrier (Pololu)", category="output",
    summary="Drives one brushed DC motor both ways from 4.5 to 37 V, with a current limit, a sense output and a fault pin.",
    interfaces=["PWM", "digital direction", "analog"], camera=[16, 22, 34],
    specs=[["Motor supply (VIN)", "4.5 V to 37 V (product page)"],
           ["Peak current", "6 A peak for the DRV8874 chip; the carrier's default current limit is 4.4 A (product page)"],
           ["Current sense", "about 1.1 V per amp on the DRV8874 (product page)"],
           ["Control modes", "PHASE/ENABLE, PWM (IN/IN) or independent half-bridge, selected by PMODE (product page)"],
           ["Board", "0.6 in x 0.7 in (0.6″×0.7″) (product page)"]],
    parts=[part("driver", "DRV8874 driver IC", "Texas Instruments' brushed DC motor driver with current regulation and fault reporting. The product page covers the DRV8874 and DRV8876 carriers; this entry is the DRV8874 pinout.")],
    gotchas=["PMODE selects the control mode only when the driver is enabled through SLEEP. Tie it to GND before SLEEP goes high for PHASE/ENABLE mode, or it stays in the wrong mode.",
             "FAULT is open-drain and needs an external pull-up resistor before it reads high (product page). The sketch leaves it unwired.",
             "The DRV8874 is rated for a 6 A peak but overheats at high current; the product page says the default 4.4 A limit lasts only a few seconds before thermal shutdown.",
             "The motor supply on VIN is 4.5 V to 37 V. Do not power the motor from the Uno's 5V pin."],
    model_notes="Pin names and their order come from Pololu's labelled top view (picture 0J11426, which shows the DRV8874 board). Board size 0.6 in x 0.7 in is from the product page text. Pad columns are 0.5 in apart and rows 0.1 in apart. The DRV8874 chip is placed by eye and shown as a block; the current-limit resistor and capacitors are not modelled.",
    sources=[S("Pololu product 4035: DRV8874 Single Brushed DC Motor Driver Carrier", PRODUCT + "4035", "pin table, VIN range, current ratings, PMODE, FAULT, CS, board size"),
             S("Pololu DRV8874 carrier, labelled top view (picture 0J11426)", IMG + "0J11426.1200.jpg", "pin names and positions")],
    code=dict(title="Ramp the motor forward and back with PWM", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("PMODE", "GND_1", True), UNO_W("SLEEP", "5V", True), UNO_W("GND_1", "GND_1"),
            UNO_W("EN_IN1", "D9"), UNO_W("PH_IN2", "D8")],
)
emit("pololu-drv8874", DRV8874_BUILD, dict(DRV8874_DATA, pins=DRV8874_PINS, parts=DRV8874_DATA["parts"]), "ramp_both_ways", DRV8874_SKETCH)


# ================================================================ MinIMU-9 v5 and v6 (Pololu 2738 and 2862)
IMU_SKETCH = """
// I2C scan for the MinIMU-9 boards. Prints every device address found on the bus.
// Wiring: VIN -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL. SA0 is left unwired (pulled high on the board).
// No library is needed: it uses the Wire library that ships with the Uno core.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("No I2C devices found");
  Serial.println("---");
  delay(2000);
}
"""

IMU_CONNECTIONS = dict(
    SCL=("io", "Level-shifted I2C clock line. HIGH is VIN, LOW is 0 V (product page). Connect it to an I2C bus at the same logic level as VIN."),
    SDA=("io", "Level-shifted I2C data line. HIGH is VIN, LOW is 0 V (product page)."),
    GND=("gnd", "Ground (0 V). Your I2C controller must share this ground."),
    VIN=("power", "Main supply, 2.5 V to 5.5 V (product page). The SCL and SDA level shifters pull the bus up to this voltage.", dict(accepts=[2.5, 5.5])),
    VDD=("power", "Regulated 3.3 V output when VIN is above 3.3 V, up to about 150 mA (product page). Alternatively, leave VIN open and feed 2.5 V to 3.3 V directly to VDD; never feed VDD while VIN is connected.", dict(volts=3.3)),
    SA0=("sig_in", "3.3 V-logic input that sets the I2C addresses of the two chips. Pulled high through 10 kOhm by default. Not level-shifted and not 5 V-tolerant (product page)."),
)


def imu_pins(gyro_name):
    pins = []
    for pid, spec in IMU_CONNECTIONS.items():
        kind, text = spec[0], spec[1]
        extra = spec[2] if len(spec) > 2 else {}
        pins.append(P_(pid, pid, kind, text, [], **extra))
    return pins


IMU_PADS = [("SCL", -9.06, 5.08, -12.06, 5.08, True),
            ("SDA", -9.06, 2.54, -12.06, 2.54, True),
            ("GND", -9.06, 0.0, -12.06, 0.0, True),
            ("VIN", -9.06, -2.54, -12.06, -2.54, True),
            ("VDD", -9.06, -5.08, -12.06, -5.08, True),
            ("SA0", -6.52, 0.0, -9.52, 0.0, True)]


def imu_build(doc):
    return build(20.32, 12.7, IMU_PADS,
                 chips=[("gyro_accel", 3.0, 3.0, 0.9, 0.8, 3.0, ""),
                        ("mag", 2.0, 2.0, 0.9, 6.5, -1.25, "")],
                 labels=[],
                 parts_at=[("gyro_accel", 0.8, 3.0, BT + 0.9 + 0.8), ("mag", 6.5, -1.25, BT + 0.9 + 0.8)],
                 doc=doc)


IMU_PINS_NAMES = {"SCL": "SCL", "SDA": "SDA", "GND": "GND", "VIN": "VIN", "VDD": "VDD", "SA0": "SA0"}

IMU_V5_PINS = imu_pins("LSM6DS33")
IMU_V6_PINS = imu_pins("LSM6DSO")

IMU_WIRING = [UNO_W("VIN", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]

IMU_V5_DATA = dict(
    name="MinIMU-9 v5 gyro, accelerometer and compass (Pololu)", category="sensor",
    summary="A 0.8 by 0.5 inch board with an LSM6DS33 gyro and accelerometer and an LIS3MDL compass, read over I2C.",
    interfaces=["I2C"], camera=[16, 22, 34],
    specs=[["Supply (VIN)", "2.5 V to 5.5 V (product page)"],
           ["VDD output", "regulated 3.3 V, up to about 150 mA (product page)"],
           ["Sensors", "LSM6DS33 3-axis gyro and accelerometer; LIS3MDL 3-axis magnetometer (product page)"],
           ["I2C address pin", "SA0, pulled high through 10 kOhm (product page)"],
           ["Board", "0.8″ × 0.5″ (product page)"]],
    parts=[part("gyro_accel", "LSM6DS33 gyro and accelerometer", "ST's 3-axis gyroscope and 3-axis accelerometer. Its CS, data-ready and interrupt pins are not brought out on this board (product page)."),
           part("mag", "LIS3MDL magnetometer", "ST's 3-axis magnetometer (compass), on the same I2C bus as the LSM6DS33 (product page).")],
    gotchas=["Only four connections are needed: VIN, GND, SCL and SDA. The I2C lines must match VIN's logic level (product page).",
             "The board has no SPI: the CS, data-ready and interrupt pins of the LSM6DS33 and LIS3MDL are not accessible on the MinIMU-9 v5 (product page).",
             "Do not feed VDD while VIN is connected. VDD is a regulator output when VIN is supplied (product page)."],
    model_notes="Pin names and order come from Pololu's labelled pinout picture (0J7068): one column of five pins (SCL, SDA, GND, VIN, VDD) and SA0 beside GND. Board size 0.8 x 0.5 in is from the product page. The LSM6DS33 and LIS3MDL packages are placed by eye and drawn as blocks: approximate. Header pins are drawn as shipped.",
    sources=[S("Pololu product 2738: MinIMU-9 v5 (LSM6DS33 and LIS3MDL carrier)", PRODUCT + "2738", "pinout table, VIN and VDD ranges, SA0, board size, sensor names"),
             S("Pololu MinIMU-9 v5 pinout picture (picture 0J7068)", IMG + "0J7068.1200.jpg", "pin names and positions")],
    code=dict(title="I2C bus scan", fqbn="arduino:avr:uno", libraries=[]),
    wiring=IMU_WIRING,
)
emit("pololu-minimu-9-v5", imu_build("MinIMU-9 v5 (Pololu 2738). Pin layout from Pololu's labelled pinout picture (0J7068)."),
     dict(IMU_V5_DATA, pins=IMU_V5_PINS, parts=IMU_V5_DATA["parts"]), "i2c_scan", IMU_SKETCH)

IMU_V6_DATA = dict(
    name="MinIMU-9 v6 gyro, accelerometer and compass (Pololu)", category="sensor",
    summary="A 0.8 by 0.5 inch board with an LSM6DSO gyro and accelerometer and an LIS3MDL compass, read over I2C.",
    interfaces=["I2C"], camera=[16, 22, 34],
    specs=[["Supply (VIN)", "2.5 V to 5.5 V (product page)"],
           ["VDD output", "regulated 3.3 V, up to about 150 mA (product page)"],
           ["Sensors", "LSM6DSO 3-axis gyro and accelerometer; LIS3MDL 3-axis magnetometer (product page)"],
           ["I2C address pin", "SA0, pulled high through 10 kOhm (product page)"],
           ["Board", "0.8″ × 0.5″ (product page)"]],
    parts=[part("gyro_accel", "LSM6DSO gyro and accelerometer", "ST's 3-axis gyroscope and 3-axis accelerometer. The v6 replaces the LSM6DS33 of the v5 board with this chip (product page). Its CS, data-ready and interrupt pins are not brought out (product page)."),
           part("mag", "LIS3MDL magnetometer", "ST's 3-axis magnetometer (compass), on the same I2C bus as the LSM6DSO (product page).")],
    gotchas=["The v6 uses the LSM6DSO, not the LSM6DS33 of the v5. Its I2C addresses and register map differ, so check the sketch against the chip you have.",
             "Only four connections are needed: VIN, GND, SCL and SDA. The I2C lines must match VIN's logic level (product page).",
             "The board has no SPI: the CS, data-ready and interrupt pins of the LSM6DSO and LIS3MDL are not accessible on the MinIMU-9 v6 (product page)."],
    model_notes="Pin names and order come from Pololu's labelled pinout picture (0J12178), which matches the v5 layout: one column of five pins (SCL, SDA, GND, VIN, VDD) and SA0 beside GND. Board size 0.8 x 0.5 in is from the product page. The LSM6DSO and LIS3MDL packages are placed by eye and drawn as blocks: approximate.",
    sources=[S("Pololu product 2862: MinIMU-9 v6 (LSM6DSO and LIS3MDL carrier)", PRODUCT + "2862", "pinout table, VIN and VDD ranges, SA0, board size, sensor names"),
             S("Pololu MinIMU-9 v6 pinout picture (picture 0J12178)", IMG + "0J12178.1200.jpg", "pin names and positions")],
    code=dict(title="I2C bus scan", fqbn="arduino:avr:uno", libraries=[]),
    wiring=IMU_WIRING,
)
emit("pololu-minimu-9-v6", imu_build("MinIMU-9 v6 (Pololu 2862). Pin layout from Pololu's labelled pinout picture (0J12178)."),
     dict(IMU_V6_DATA, pins=IMU_V6_PINS, parts=IMU_V6_DATA["parts"]), "i2c_scan", IMU_SKETCH)
