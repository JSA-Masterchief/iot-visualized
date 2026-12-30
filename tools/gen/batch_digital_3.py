"""Batch digital_3 (third digital run): helpers shared with digital_4.., then RV-3028-C7, PCA9685, TLC59711, TLC5947,
IS31FL3731, MAX7219, WS2811 and SK6812.

Pin numbers: the pin table / package drawing of each datasheet (named in each part's `sources`), PDF text extracted with
PyMuPDF and the drawings rendered and read. Pad centres of SMD parts come from KiCad footprints (scratchpad copy) except
the two parts whose pads were read from the maker's own drawing (RV-3028-C7, SK6812); model_notes say so.
Importing this module does not generate anything: call run() (or run the file).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_analog_5 as ba
from batch_analog_5 import P, W, S, ic, note_sketch, pin, part, kicad, emit, UNO

SCR = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/scratchpad/agents/digital")
ba.KMOD = SCR / "kicad2"
TI = ba.TI
MCH = ba.MCH
ZL = 0.1
NO_UNO = "The chip is 3.3 V only. Its signals must stay at 3.3 V, so it is not wired to the Uno (5 V logic). Use a 3.3 V board."


def add_smd(key, name, body):
    ba.SMDFP[key] = ("Package_SO.pretty/" + name, body)


add_smd("TSSOP-28", "TSSOP-28_4.4x9.7mm_P0.65mm", (4.4, 9.7, 1.1))
add_smd("SSOP-28", "SSOP-28_5.3x10.2mm_P0.65mm", (5.3, 10.2, 1.9))
add_smd("HTSSOP-20", "HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_Mask2.96x2.96mm", (4.4, 6.5, 1.1))
add_smd("HTSSOP-32", "HTSSOP-32-1EP_6.1x11mm_P0.65mm_EP5.2x11mm_Mask4.11x4.36mm", (6.1, 11.0, 1.1))
ba.DIPFP[24] = "Package_DIP.pretty/DIP-24_W7.62mm.kicad_mod"


def patch(cid, fn):
    from common import COMP
    p = COMP / cid / "component.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    fn(d)
    p.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


def set_libs(cid, libs):
    patch(cid, lambda d: d["code"].__setitem__("libraries", libs))


def i2c_wiring(sda, scl, tied=(), extra=()):
    w = [dict(pin=sda, to=f"{UNO}:SDA"), dict(pin=scl, to=f"{UNO}:SCL"),
         dict(pin=sda, to=f"{UNO}:5V", via="10 kOhm"), dict(pin=scl, to=f"{UNO}:5V", via="10 kOhm")]
    w += [dict(pin=p, to=f"{UNO}:GND_2", tie=True) for p in tied]
    return w + list(extra)


def i2c_scan_sketch(title, note, wiring_note):
    return f'''// {title}
// Scan the I2C bus (0x08 to 0x77) and print every address that answers.
// {note}
// Wiring: {wiring_note}

#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
  int found = 0;
  for (byte addr = 0x08; addr <= 0x77; addr++) {{
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {{
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }}
  }}
  if (found == 0) Serial.println("no device: check wiring, the pull-ups and the supply");
}}

void loop() {{}}
'''


def custom_smd(cid, name, pads, body, dot, label, ids, vendor, summary, specs, gotchas, sources, code_title,
               sketch_name, sketch, inside, pad_note, category="ic", interfaces=("I2C",), wiring=None, pins=None,
               pkg="", label_size=0.5):
    """SMD part whose pads come from the maker's drawing (no KiCad footprint). pads: [(n, x, y, sx, sy)]."""
    w, l, h = body
    assert len(pads) == len(ids) == len(pins), cid
    build = f'''
    """{name}. Units: mm, Z up, top view. Pad centres and sizes: {pad_note}. The body box is the nominal size (approximate)."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PIN_IDS = {list(ids)!r}
    PADS = {[tuple(p) for p in pads]!r}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {ZL}, x, y, 0.0, P["tin"])
    kit.box("body", {w}, {l}, {h}, 0, 0, {ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.05)
    kit.cyl("pin1_dot", 0.12, 0.03, {dot[0]}, {dot[1]}, {ZL} + {h}, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, {label_size}, 0, 0, {ZL} + {h} + 0.01)
    for n, x, y, sx, sy in PADS:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    kit.part_anchor("die", 0, 0, {ZL} + {h} + 1.0)
    kit.part_anchor("notch", {dot[0]}, {dot[1]}, {ZL} + {h} + 0.2)
    kit.export()
    '''
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                specs=specs + [["Package", pkg]], pins=pins,
                parts=[part("die", "Silicon die", inside),
                       part("notch", "Pin 1 marker", "The mark at one corner shows pin 1. Pin numbers count from it.")],
                gotchas=gotchas,
                model_notes=(f"Pad positions and sizes are {pad_note}. The body is the nominal outline and the marking is "
                             f"illustrative. Pin numbers and names follow the {vendor} datasheet."),
                sources=sources, code=dict(title=code_title, fqbn=ba.FQBN, libraries=[]))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


# ------------------------------------------------------------------ sketches
RV_SKETCH = '''// RV-3028-C7 over I2C: read the clock registers and print the time.
// The I2C address is 0x52 (7-bit, datasheet "Slave Address": 1010010b). Registers 0x00 to 0x06 hold
// seconds, minutes, hours, weekday, date, month, year, all in BCD.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VDD -> 5V, VSS -> GND, VBACKUP -> VSS through 10 kOhm
// (datasheet: tie it that way when no backup supply is used), EVI -> GND, INT and CLKOUT left open.

#include <Wire.h>

const byte RTC_ADDR = 0x52;

byte bcd(byte v) { return (v >> 4) * 10 + (v & 0x0F); }

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  Wire.beginTransmission(RTC_ADDR);
  Wire.write(0x00);                       // start at the seconds register
  if (Wire.endTransmission() != 0) {
    Serial.println("no answer at 0x52: check wiring and pull-ups");
    delay(1000);
    return;
  }
  Wire.requestFrom(RTC_ADDR, (byte)3);
  byte sec = Wire.read() & 0x7F;
  byte min = Wire.read() & 0x7F;
  byte hr  = Wire.read() & 0x3F;
  Serial.print(bcd(hr)); Serial.print(':');
  Serial.print(bcd(min)); Serial.print(':');
  Serial.println(bcd(sec));
  delay(1000);
}
'''

PCA_SKETCH = '''// PCA9685 over I2C: fade channel 0 up and down.
// Default address 0x40 with A0-A5 low. Registers (datasheet section 7.3): MODE1 0x00, LED0_ON_L 0x06, PRE_SCALE 0xFE.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VDD -> 5V, VSS -> GND, A0-A5 -> GND, OE -> GND,
// an LED with a 330 Ohm resistor from LED0 to GND is not enough for a sink: put the LED between VDD and LED0 instead
// (the output can sink 25 mA, so use a series resistor of about 330 Ohm at 5 V).

#include <Wire.h>

const byte PCA = 0x40;

void write8(byte reg, byte val) {
  Wire.beginTransmission(PCA);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setPWM(byte ch, uint16_t on, uint16_t off) {
  Wire.beginTransmission(PCA);
  Wire.write(0x06 + 4 * ch);
  Wire.write(on & 0xFF);
  Wire.write(on >> 8);
  Wire.write(off & 0xFF);
  Wire.write(off >> 8);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  write8(0x00, 0x10);        // MODE1: sleep, so PRE_SCALE can be written
  write8(0xFE, 121);         // prescale 121 -> about 50 Hz (25 MHz / (4096 x 50) - 1, datasheet 7.3.5)
  write8(0x00, 0x20);        // MODE1: wake up, auto-increment on
  delay(5);
}

void loop() {
  for (int v = 0; v <= 4095; v += 64) { setPWM(0, 0, v); delay(5); }
  for (int v = 4095; v >= 0; v -= 64) { setPWM(0, 0, v); delay(5); }
}
'''

TLC59711_SKETCH = '''// TLC59711: set the red, green and blue groups of OUT0 with a bit-banged 224-bit frame.
// Frame (datasheet "Register and Data Latch Configuration"): 6-bit write command 100101b, then 5 function bits
// (OUTTMG, EXTGCK, TMGRST, DSPRPT, BLANK), 3 x 7 bits of global brightness (B, G, R), then twelve 16-bit grayscale
// values, OUTB3 first and OUTR0 last, most significant bit first. The chip latches after the clock stays idle.
// Wiring: SDTI -> D11, SCKI -> D13, VCC and VREG -> 5V, GND -> GND, a resistor from IREF to GND (24 kOhm = 2 mA, datasheet).

const int SDTI = 11;
const int SCKI = 13;

void sendBits(uint32_t value, int count) {
  for (int i = count - 1; i >= 0; i--) {
    digitalWrite(SDTI, (value >> i) & 1);
    digitalWrite(SCKI, HIGH);
    digitalWrite(SCKI, LOW);
  }
}

void setup() {
  pinMode(SDTI, OUTPUT);
  pinMode(SCKI, OUTPUT);
  uint16_t gs[12] = {0};            // gs[0] = OUTR0, gs[1] = OUTG0, gs[2] = OUTB0, gs[3] = OUTR1, ...
  gs[0] = 0xFFFF;                   // red channel of the first group full on
  gs[1] = 0x2000;                   // a little green
  sendBits(0x25, 6);                // write command
  sendBits(0b10110, 5);             // OUTTMG=1, EXTGCK=0, TMGRST=1, DSPRPT=1, BLANK=0
  sendBits(0x7F, 7);                // BC blue
  sendBits(0x7F, 7);                // BC green
  sendBits(0x7F, 7);                // BC red
  for (int i = 11; i >= 0; i--) sendBits(gs[i], 16);
  delay(1);                         // clock idle: the frame is latched
}

void loop() {}
'''

TLC5947_SKETCH = '''// TLC5947: light OUT0 to OUT3 at different brightness levels.
// 24 channels x 12 bits = 288 bits, shifted in on SIN with SCLK (OUT23 first, OUT0 last), then XLAT is pulsed to latch.
// BLANK low enables the outputs (datasheet pin functions).
// Wiring: SIN -> D11, SCLK -> D13, XLAT -> D10, BLANK -> D9, VCC -> 5V, GND -> GND, a resistor from IREF to GND.
// Put LEDs between V+ (the LED supply) and OUTn: the outputs sink current.

const int SIN = 11;
const int SCLK = 13;
const int XLAT = 10;
const int BLANK = 9;

void setup() {
  pinMode(SIN, OUTPUT);
  pinMode(SCLK, OUTPUT);
  pinMode(XLAT, OUTPUT);
  pinMode(BLANK, OUTPUT);
  digitalWrite(BLANK, HIGH);
  uint16_t gs[24] = {0};
  gs[0] = 4095; gs[1] = 2048; gs[2] = 1024; gs[3] = 256;
  for (int ch = 23; ch >= 0; ch--) {
    for (int b = 11; b >= 0; b--) {
      digitalWrite(SIN, (gs[ch] >> b) & 1);
      digitalWrite(SCLK, HIGH);
      digitalWrite(SCLK, LOW);
    }
  }
  digitalWrite(XLAT, HIGH);
  digitalWrite(XLAT, LOW);
  digitalWrite(BLANK, LOW);
}

void loop() {}
'''

MAX7219_SKETCH = '''// MAX7219: show the digits 1 to 8 on an 8-digit 7-segment display (BCD decode mode).
// Each command is 16 bits: an address byte then a data byte, latched by LOAD going high (datasheet Table 1 and 2).
// Registers: 0x09 decode mode, 0x0A intensity, 0x0B scan limit, 0x0C shutdown, 0x0F display test, 0x01..0x08 digits.
// Wiring: DIN -> D11, CLK -> D13, LOAD -> D10, V+ -> 5V, both GND pins -> GND, ISET -> V+ through 9.53 kOhm.

#include <SPI.h>

const int LOAD_PIN = 10;

void send(byte reg, byte val) {
  digitalWrite(LOAD_PIN, LOW);
  SPI.transfer(reg);
  SPI.transfer(val);
  digitalWrite(LOAD_PIN, HIGH);
}

void setup() {
  pinMode(LOAD_PIN, OUTPUT);
  digitalWrite(LOAD_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  send(0x0F, 0x00);   // display test off
  send(0x0B, 0x07);   // scan all 8 digits
  send(0x09, 0xFF);   // BCD decode on every digit
  send(0x0A, 0x08);   // medium brightness
  send(0x0C, 0x01);   // leave shutdown
  for (byte d = 1; d <= 8; d++) send(d, d);
}

void loop() {}
'''

NEOPIXEL_SKETCH = '''// {title}
// One-wire LED chain driven with the Adafruit NeoPixel library: cycle the first pixel through red, green and blue.
// {note}

#include <Adafruit_NeoPixel.h>

const int DATA_PIN = 6;
const int COUNT = 1;
Adafruit_NeoPixel strip(COUNT, DATA_PIN, {mode});

void setup() {{
  strip.begin();
  strip.setBrightness(40);
  strip.show();
}}

void loop() {{
  uint32_t colors[3] = {{strip.Color(255, 0, 0), strip.Color(0, 255, 0), strip.Color(0, 0, 255)}};
  for (int i = 0; i < 3; i++) {{
    strip.setPixelColor(0, colors[i]);
    strip.show();
    delay(500);
  }}
}}
'''


def run():
    # ------------------------------------------------------------ RV-3028-C7
    pins = [
        P(1, "CLKOUT", "CLKOUT", "sig_out", "Clock output, push-pull. Square wave 32.768 kHz (default), 8192, 1024, 64, 32 or 1 Hz, or the countdown timer interrupt. LOW in the VBACKUP state (pin description).", drives_v="vcc"),
        P(2, "INT", "INT", "io", "Interrupt output, open drain, active low. Needs a pull-up resistor. It keeps working on VBACKUP (pin description).", drives_v=0),
        P(3, "SCL", "SCL", "sig_in", "I2C clock. Needs a pull-up resistor. Disabled in the VBACKUP state."),
        P(4, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up resistor.", drives_v=0),
        P(5, "VSS", "VSS", "gnd", "Ground. The metal lid is also connected to VSS (package drawing)."),
        P(6, "VBACKUP", "VBACKUP", "power", "Backup supply for a supercap or battery, 1.1 V to 5.5 V (operating parameters). With no backup supply, tie it to VSS through 10 kOhm (pin description).", accepts=[1.1, 5.5]),
        P(7, "VDD", "VDD", "power", "Main supply. Timekeeping works from 1.1 V to 5.5 V; I2C needs 1.2 V (100 kHz) or 2.0 V (400 kHz) up to 5.5 V (operating parameters 6.2).", accepts=[1.2, 5.5]),
        P(8, "EVI", "EVI", "sig_in", "External event input for interrupts and time stamps. It must not be left floating (pin description): tie it to VSS if unused."),
    ]
    ids = [p["id"] for p in pins]
    x = [-1.35, -0.45, 0.45, 1.35]
    pads = [(1, x[0], -0.6, 0.5, 0.8), (2, x[1], -0.6, 0.5, 0.8), (3, x[2], -0.6, 0.5, 0.8), (4, x[3], -0.6, 0.5, 0.8),
            (5, x[3], 0.6, 0.5, 0.8), (6, x[2], 0.6, 0.5, 0.8), (7, x[1], 0.6, 0.5, 0.8), (8, x[0], 0.6, 0.5, 0.8)]
    custom_smd(
        "rv-3028-c7", "RV-3028-C7 real-time clock module", pads, (3.2, 1.5, 0.8), (-1.35, -0.15), "3028", ids, "Micro Crystal",
        "A battery-backed real-time clock on I2C with a built-in 32.768 kHz crystal, a 32-bit UNIX time counter, alarms and 43 bytes of EEPROM. It draws about 45 nA keeping time.",
        [["Supply (VDD)", "1.1 V to 5.5 V timekeeping; I2C from 1.2 V at 100 kHz and 2.0 V at 400 kHz (App Manual table 6.2)"],
         ["Backup supply (VBACKUP)", "1.1 V to 5.5 V (App Manual table 6.2)"],
         ["Timekeeping current", "45 nA typical at 25 C, 3.0 V, I2C idle (App Manual table 6.2)"],
         ["Accuracy", "factory calibrated, +/-1 ppm at 25 C (App Manual features)"],
         ["I2C address", "7-bit 1010010b = 0x52 (App Manual, Slave Address)"],
         ["Interface", "I2C up to 400 kHz (App Manual features)"]],
        ["The pads are all under the package, so this part cannot be hand-soldered with a normal iron: it is meant for reflow or a breakout board.",
         "VBACKUP has no default: with no battery, tie it to VSS through 10 kOhm as the manual says, or the switchover logic may behave oddly.",
         "EVI must not be left floating. Tie it to VSS if you do not use the event input.",
         "INT is open drain, so it needs a pull-up, and the manual suggests tying that pull-up to VBACKUP if you want INT to keep working on battery."],
        [S("Micro Crystal RV-3028-C7 Application Manual Rev. 1.1 (SparkFun copy)", "https://cdn.sparkfun.com/assets/6/8/2/b/3/RV-3028-C7_App-Manual.pdf",
           "pinout and pin description (section 2), operating parameters (table 6.2), slave address (section 4.11), package drawing and solder pads (section 8.1)")],
        "Read the time over I2C", "rv3028_time", RV_SKETCH,
        "A 32.768 kHz crystal and an I2C RTC circuit in one 3.2 x 1.5 mm module, with an EEPROM for the settings.",
        "taken from the recommended solder pad layout of the Application Manual, section 8.1 (0.9 mm pitch, 0.5 x 0.8 mm pads, 1.2 mm between the rows)",
        pins=pins, pkg="C7, 8 pads, 3.2 x 1.5 x 0.8 mm",
        wiring=i2c_wiring("SDA", "SCL", ["EVI"], [dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]))

    # ------------------------------------------------------------ PCA9685
    pins = [P(i + 1, f"A{i}", f"A{i}", "sig_in", f"Address bit {i}. Tie it to VDD or VSS: the chip has no internal pull-ups on the address pins.") for i in range(5)]
    pins[0]["text"] = "Address bit 0. Six address pins (A0 to A5) allow up to 62 devices; tie each to VDD or VSS, they have no internal pull-ups."
    for i in range(8):
        pins.append(P(6 + i, f"LED{i}", f"LED{i}", "sig_out", "PWM output. Totem pole by default (sinks 25 mA, sources 10 mA at 5 V), or open drain if set. LOW at power-up.", drives_v="vcc"))
    pins.append(P(14, "VSS", "VSS", "gnd", "Ground."))
    for i in range(8, 16):
        pins.append(P(7 + i, f"LED{i}", f"LED{i}", "sig_out", "PWM output. Totem pole by default (sinks 25 mA, sources 10 mA at 5 V), or open drain if set. LOW at power-up.", drives_v="vcc"))
    pins += [P(23, "OE", "OE", "sig_in", "Output enable, active low. Pull it low to enable the outputs; high forces them to their programmed OE state."),
             P(24, "A5", "A5", "sig_in", "Address bit 5. Tie it to VDD or VSS."),
             P(25, "EXTCLK", "EXTCLK", "sig_in", "External clock input (up to 50 MHz) in place of the internal 25 MHz oscillator. The datasheet says to ground it when it is not used."),
             P(26, "SCL", "SCL", "sig_in", "I2C clock, up to 1 MHz. Needs a pull-up."),
             P(27, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up.", drives_v=0),
             P(28, "VDD", "VDD", "power", "Supply, 2.3 V to 5.5 V (datasheet features). Put 100 nF close to this pin.", accepts=[2.3, 5.5])]
    ic("pca9685", "PCA9685 16-channel PWM controller (TSSOP-28)", "TSSOP-28", pins, "PCA9685", "NXP",
       "16 PWM outputs, 12 bits each, on one I2C bus. It drives servos and LEDs; this is the chip on the popular 16-channel servo driver boards.",
       [["Supply", "2.3 V to 5.5 V (datasheet features)"], ["PWM resolution", "12-bit, 4096 steps (datasheet general description)"],
        ["PWM frequency", "24 Hz to 1526 Hz (datasheet general description)"], ["Output drive", "25 mA sink, 10 mA source at 5 V totem pole (datasheet general description)"],
        ["I2C", "up to 1 MHz Fast-mode Plus (datasheet general description)"], ["I2C address", "6 address pins, up to 62 devices (datasheet general description)"]],
       ["The outputs are 25 mA at most, with a limit on the total current of the whole chip. A servo needs a separate 5 V supply, not this chip's pins; the servo board puts the signal on LEDn and its V+ rail beside it.",
        "A0 to A5 must be tied high or low (no internal pull-ups). All six low gives the address 0x40, and the LED All Call address 0x70 also answers at power-up.",
        "The pin numbers here are for the TSSOP-28 package. In HVQFN-28 the numbers differ (table 3 of the datasheet).",
        "Set the PWM frequency with PRE_SCALE while the chip sleeps (MODE1 SLEEP bit): changes made while it runs are ignored."],
       [S("NXP PCA9685 datasheet Rev. 4 (Adafruit copy)", "https://cdn-shop.adafruit.com/datasheets/PCA9685.pdf",
          "pin description table 3 (TSSOP28 column), features (2.3 V to 5.5 V, 24 Hz to 1526 Hz, 12 bit), I2C address section 7.1")],
       "Fade an LED on channel 0", "pca9685_fade", PCA_SKETCH,
       "A 25 MHz oscillator, a prescaler and sixteen 12-bit PWM counters, all set through I2C registers.",
       interfaces=("I2C", "PWM"), logic_v=None,
       wiring=i2c_wiring("SDA", "SCL", ["A0", "A1", "A2", "A3", "A4", "A5", "OE", "EXTCLK"],
                         [dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]))

    # ------------------------------------------------------------ TLC59711
    pins = [P(1, "IREF", "IREF", "analog", "Current set pin: a resistor from IREF to GND sets the maximum output current of every channel (24 kOhm gives 2 mA in the datasheet test). Shorting it to GND turns all outputs off."),
            P(2, "GND", "GND", "gnd", "Power ground."),
            P(3, "OUTR0", "OUTR0", "analog", "Red constant-current sink 0. Wire the LED cathode here and the anode to the LED supply."),
            P(4, "OUTG0", "OUTG0", "analog", "Green constant-current sink 0."),
            P(5, "OUTB0", "OUTB0", "analog", "Blue constant-current sink 0."),
            P(6, "OUTR1", "OUTR1", "analog", "Red constant-current sink 1."),
            P(7, "OUTG1", "OUTG1", "analog", "Green constant-current sink 1."),
            P(8, "OUTB1", "OUTB1", "analog", "Blue constant-current sink 1."),
            P(9, "SDTI", "SDTI", "sig_in", "Serial data input into the 224-bit shift register."),
            P(10, "SCKI", "SCKI", "sig_in", "Serial clock input, up to 10 MHz. Data are taken on the rising edge."),
            P(11, "SCKO", "SCKO", "sig_out", "Clock output to the next chip in a chain.", drives_v="vcc"),
            P(12, "SDTO", "SDTO", "sig_out", "Data output (shift register MSB) to the next chip in a chain.", drives_v="vcc"),
            P(13, "OUTR2", "OUTR2", "analog", "Red constant-current sink 2."),
            P(14, "OUTG2", "OUTG2", "analog", "Green constant-current sink 2."),
            P(15, "OUTB2", "OUTB2", "analog", "Blue constant-current sink 2."),
            P(16, "OUTR3", "OUTR3", "analog", "Red constant-current sink 3."),
            P(17, "OUTG3", "OUTG3", "analog", "Green constant-current sink 3."),
            P(18, "OUTB3", "OUTB3", "analog", "Blue constant-current sink 3."),
            P(19, "VCC", "VCC", "power", "Supply. 4 V to 17 V when the internal regulator is used, or 3.0 V to 5.5 V when VCC is tied to VREG (recommended operating conditions).", accepts=[3.0, 17.0]),
            P(20, "VREG", "VREG", "power", "Internal 3.3 V regulator output (needs a 1 uF capacitor), or an input from 3.0 V to 5.5 V when tied to VCC.", accepts=[3.0, 5.5])]
    ic("tlc59711", "TLC59711 12-channel 16-bit PWM LED driver (HTSSOP-20)", "HTSSOP-20", pins, "TLC59711", "TI",
       "A constant-current LED driver with 12 channels, arranged as four RGB groups, 16-bit PWM on each and 7-bit global brightness per colour. It is a 2-wire (clock and data) chain; there is no chip select.",
       [["Supply", "4 V to 17 V with the internal regulator, or 3.0 V to 5.5 V with VCC tied to VREG (datasheet recommended operating conditions)"],
        ["Output current", "up to 60 mA per channel (datasheet features)"], ["Output voltage", "up to 17 V on the outputs (datasheet recommended operating conditions)"],
        ["PWM", "16-bit (65536 steps) per channel (datasheet features)"], ["Clock", "up to 10 MHz (datasheet features)"]],
       ["There is no latch pin: the chip latches the frame when the clock stays idle for a short time (eight clock periods), so pause the clock after each frame.",
        "The first six bits of every frame must be the write command 100101b (0x25). Any other value and the frame is ignored.",
        "The chip powers up with BLANK set, so nothing lights until a frame with BLANK = 0 is sent.",
        "The LEDs are sinks: the anode goes to the LED supply, the cathode to OUTxn. The output current is set by one resistor from IREF to GND."],
       [S("TI TLC59711 datasheet SBVS181A (PDF)", TI + "tlc59711.pdf",
          "pin configuration and terminal functions (PWP package, page 8), recommended operating conditions (page 4), write command 25h and data latch (pages 20, 21)")],
       "Light the first RGB group", "tlc59711_frame", TLC59711_SKETCH,
       "A 224-bit shift register, a 218-bit data latch, and twelve constant-current sinks with 16-bit PWM.",
       interfaces=("Serial", "PWM"), note="The thermal pad under the package is part of the footprint's pads (KiCad HTSSOP-20-1EP).",
       wiring=[W("SDTI", "D11"), W("SCKI", "D13"), W("VCC", "5V"), W("VREG", "5V"), W("GND", "GND_1")])

    # ------------------------------------------------------------ TLC5947
    outs = [P(5 + i, f"OUT{i}", f"OUT{i}", "analog", "Constant-current sink output. Wire the LED cathode here and the anode to the LED supply.") for i in range(24)]
    pins = [P(1, "GND", "GND", "gnd", "Power ground."),
            P(2, "BLANK", "BLANK", "sig_in", "Blank: high turns every output off and resets the grayscale counter; low lets the outputs follow the grayscale data."),
            P(3, "SCLK", "SCLK", "sig_in", "Serial clock (Schmitt input). Data on SIN are shifted in on the rising edge."),
            P(4, "SIN", "SIN", "sig_in", "Serial data input for the grayscale data.")] + outs + [
            P(29, "SOUT", "SOUT", "sig_out", "Serial data out for chaining another TLC5947.", drives_v="vcc"),
            P(30, "XLAT", "XLAT", "sig_in", "Latch: a rising edge copies the shift register into the grayscale register."),
            P(31, "IREF", "IREF", "analog", "Current set pin: a resistor from IREF to GND sets the sink current of all 24 outputs."),
            P(32, "VCC", "VCC", "power", "Supply, 3.0 V to 5.5 V (datasheet features).", accepts=[3.0, 5.5])]
    ic("tlc5947", "TLC5947 24-channel 12-bit PWM LED driver (HTSSOP-32)", "HTSSOP-32", pins, "TLC5947", "TI",
       "A constant-current driver with 24 channels and 12-bit PWM on each, on a simple shift-register interface (the chip on Adafruit's 24-channel LED driver breakout).",
       [["Supply", "3.0 V to 5.5 V (datasheet features)"], ["Output current", "up to 30 mA per channel (datasheet features)"],
        ["PWM", "12-bit (4096 steps) per channel (datasheet description)"]],
       ["The outputs sink current: an LED goes between its own supply and OUTn, not between OUTn and GND.",
        "The current is the same for all 24 outputs and is set by the single IREF resistor. Brightness differences come from the 12-bit PWM data.",
        "A frame is 288 bits (24 x 12) with OUT23 sent first; pulse XLAT after the last bit.",
        "BLANK is high at power-up in most circuits: drive it low only after the first frame is latched, or the LEDs flash random data."],
       [S("TI TLC5947 datasheet SBVS114B (PDF)", TI + "tlc5947.pdf",
          "pin configuration and pin functions (DAP package column, pages 3 and 4), features (3.0 V to 5.5 V, 30 mA)")],
       "Light four channels", "tlc5947_frame", TLC5947_SKETCH,
       "A 288-bit shift register, a 24 x 12-bit grayscale latch and 24 constant-current sinks.",
       interfaces=("Serial", "PWM"), note="Pin numbers are the DAP (HTSSOP-32) column of the datasheet. The thermal pad is part of the footprint.",
       wiring=[W("SIN", "D11"), W("SCLK", "D13"), W("XLAT", "D10"), W("BLANK", "D9"), W("VCC", "5V"), W("GND", "GND_1")])

    # ------------------------------------------------------------ IS31FL3731
    pins = [P(1, "CA9", "CA9", "analog", "LED matrix A, line 9 (current output or input in cross-plexing)."),
            P(2, "VCC", "VCC", "power", "Supply, 2.7 V to 5.5 V (datasheet features).", accepts=[2.7, 5.5]),
            P(3, "SDB", "SDB", "sig_in", "Shutdown: the chip is shut down when this pin is pulled low. Tie it high to run."),
            P(4, "INTB", "INTB", "io", "Interrupt output, open drain, active low.", drives_v=0),
            P(5, "GND", "GND", "gnd", "Ground."),
            P(6, "R_EXT", "R_EXT", "analog", "A 20 kOhm resistor to ground sets the LED current (datasheet pin description).")]
    pins += [P(6 + i, f"CB{i}", f"CB{i}", "analog", f"LED matrix B, line {i} (current output or input).") for i in range(1, 10)]
    pins += [P(16, "C_FILT", "C_FILT", "analog", "Capacitor pin for the audio modulation filter."),
             P(17, "IN", "IN", "analog", "Audio input for the audio-modulated display modes."),
             P(18, "AD", "AD", "sig_in", "I2C address select: connect to GND (0x74), SCL (0x75), SDA (0x76) or VCC (0x77)."),
             P(19, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up.", drives_v=0),
             P(20, "SCL", "SCL", "sig_in", "I2C clock, up to 400 kHz. Needs a pull-up.")]
    pins += [P(20 + i, f"CA{i}", f"CA{i}", "analog", f"LED matrix A, line {i} (current output or input).") for i in range(1, 9)]
    ic("is31fl3731", "IS31FL3731 144-LED matrix driver (SSOP-28)", "SSOP-28", pins, "IS31FL3731", "Lumissil",
       "An I2C LED matrix driver for up to 144 single LEDs (two 9 x 8 blocks, or 16 x 9), with 8-bit PWM per LED and 8 stored frames for animations. It is the chip on Adafruit's 16x9 Charlieplex boards.",
       [["Supply", "2.7 V to 5.5 V (datasheet features)"], ["LEDs", "144 single LEDs in dot matrix (datasheet features)"],
        ["Dimming", "8-bit, 256 steps per LED (datasheet general description)"], ["I2C", "400 kHz (datasheet features)"],
        ["Frames", "8 frames of memory (datasheet features)"]],
       ["The matrix is cross-plexed: each pin is both an anode line and a cathode line. Wire LEDs exactly as the datasheet's matrix figure shows or the wrong LED lights.",
        "AD picks the address: GND = 0x74, VCC = 0x77 (also SCL = 0x75, SDA = 0x76). Check against the table in the datasheet.",
        "Pin numbering here is the SSOP-28 drawing, which matches the QFN-28 numbers. The QFN-28 has a thermal pad to connect to GND.",
        "R_EXT is fixed at 20 kOhm in the datasheet circuit; a different value changes the LED current."],
       [S("Lumissil IS31FL3731 datasheet Rev. G (2024)", "https://www.lumissil.com/assets/pdf/core/IS31FL3731_DS.pdf",
          "pin configuration (SSOP-28 and QFN-28, page 2), pin description (page 3), slave address (page 7), features (2.7 V to 5.5 V)")],
       "Scan for the chip", "is31fl3731_scan",
       i2c_scan_sketch("IS31FL3731 on I2C: find its address", "AD to GND gives 0x74; AD to VCC gives 0x77 (datasheet slave address table).",
                       "SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VCC and SDB -> 5V, AD and GND -> GND, R_EXT -> GND through 20 kOhm."),
       "A matrix driver with an 8-frame memory, a PWM engine and an audio modulation input.",
       interfaces=("I2C",), note="Pins 1 to 28 follow the datasheet pin description (CB1 to CB9 are pins 7 to 15, CA1 to CA8 pins 21 to 28).",
       wiring=i2c_wiring("SDA", "SCL", ["AD"], [dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="SDB", to=f"{UNO}:5V", tie=True),
                                                dict(pin="GND", to=f"{UNO}:GND_1")]))

    # ------------------------------------------------------------ MAX7219
    pins = [P(1, "DIN", "DIN", "sig_in", "Serial data input. Data are loaded into the 16-bit shift register on the rising edge of CLK."),
            P(2, "DIG0", "DIG0", "sig_out", "Digit 0 drive line: sinks the common-cathode current of that digit. Pulled to V+ when off.", drives_v=0),
            P(3, "DIG4", "DIG4", "sig_out", "Digit 4 drive line (note: pin 3 is DIG4, not DIG1).", drives_v=0),
            P(4, "GND_A", "GND", "gnd", "Ground. Both GND pins (4 and 9) must be connected."),
            P(5, "DIG6", "DIG6", "sig_out", "Digit 6 drive line.", drives_v=0),
            P(6, "DIG2", "DIG2", "sig_out", "Digit 2 drive line.", drives_v=0),
            P(7, "DIG3", "DIG3", "sig_out", "Digit 3 drive line.", drives_v=0),
            P(8, "DIG7", "DIG7", "sig_out", "Digit 7 drive line.", drives_v=0),
            P(9, "GND_B", "GND", "gnd", "Ground (second ground pin)."),
            P(10, "DIG5", "DIG5", "sig_out", "Digit 5 drive line.", drives_v=0),
            P(11, "DIG1", "DIG1", "sig_out", "Digit 1 drive line.", drives_v=0),
            P(12, "LOAD", "LOAD", "sig_in", "Load: the last 16 bits shifted in are latched on the rising edge of LOAD. This is the chip select of a normal SPI wiring."),
            P(13, "CLK", "CLK", "sig_in", "Serial clock, 10 MHz maximum."),
            P(14, "SEGA", "SEG A", "sig_out", "Segment A drive: sources current to the display; pulled to GND when off.", drives_v="vcc"),
            P(15, "SEGF", "SEG F", "sig_out", "Segment F drive.", drives_v="vcc"),
            P(16, "SEGB", "SEG B", "sig_out", "Segment B drive.", drives_v="vcc"),
            P(17, "SEGG", "SEG G", "sig_out", "Segment G drive.", drives_v="vcc"),
            P(18, "ISET", "ISET", "analog", "Connect to V+ through a resistor R_SET to set the peak segment current (9.53 kOhm in the datasheet circuit)."),
            P(19, "VPLUS", "V+", "power", "Positive supply, 4.0 V to 5.5 V (datasheet electrical characteristics).", accepts=[4.0, 5.5]),
            P(20, "SEGC", "SEG C", "sig_out", "Segment C drive.", drives_v="vcc"),
            P(21, "SEGE", "SEG E", "sig_out", "Segment E drive.", drives_v="vcc"),
            P(22, "SEGDP", "SEG DP", "sig_out", "Decimal point drive.", drives_v="vcc"),
            P(23, "SEGD", "SEG D", "sig_out", "Segment D drive.", drives_v="vcc"),
            P(24, "DOUT", "DOUT", "sig_out", "Serial data out for daisy chaining; data appear 16.5 clocks after DIN. Never high impedance.", drives_v="vcc")]
    ic("max7219", "MAX7219 8-digit LED display driver (DIP-24)", "DIP-24", pins, "MAX7219", "Maxim",
       "A serial LED driver for eight 7-segment digits or a 64-LED 8x8 matrix. It scans the display itself, with a code-B decoder, brightness control and a single resistor for the current.",
       [["Supply", "4.0 V to 5.5 V (datasheet electrical characteristics)"], ["Serial clock", "10 MHz maximum (datasheet features)"],
        ["Outputs", "8 digit lines and 8 segment lines (datasheet pin description)"]],
       ["The wide-looking order of the digit pins is real: pin 2 is DIG0, pin 3 is DIG4, pin 5 DIG6, pin 6 DIG2, pin 7 DIG3, pin 8 DIG7, pin 10 DIG5, pin 11 DIG1. Do not wire a display by pin order.",
        "Both GND pins (4 and 9) must be connected. Only one resistor, from ISET to V+, sets the segment current: too small a value overdrives the LEDs.",
        "LOAD works as chip select: the data latch only on the rising edge of LOAD, so send the whole 16 bits with LOAD low.",
        "The chip starts in shutdown with the display blank and in test-off state: write the shutdown register (0x0C = 1) before expecting a picture.",
        "A MAX7221 (SPI compatible, low-EMI segments) has the same pins; pin 12 is called CS."],
       [S("Maxim MAX7219/MAX7221 datasheet 19-4452 Rev 4 (Adafruit copy)", "https://cdn-shop.adafruit.com/datasheets/MAX7219.pdf",
          "pin configuration (DIP/SO, page 1), pin description (page 5), operating supply voltage (page 2, 4.0 V to 5.5 V), 10 MHz")],
       "Show the digits 1 to 8", "max7219_digits", MAX7219_SKETCH,
       "A shift register, eight registers, an 8x8 dual-port RAM, a multiplex scanner and the segment and digit drivers.",
       interfaces=("SPI",), note="DIP-24 narrow (0.3 inch) is used. Pin order from the datasheet pin configuration and pin description table.",
       wiring=[W("DIN", "D11"), W("CLK", "D13"), W("LOAD", "D10"), W("VPLUS", "5V"), W("GND_A", "GND_1"), W("GND_B", "GND_2"),
               dict(pin="ISET", to=f"{UNO}:5V", via="9.53 kOhm")])

    # ------------------------------------------------------------ WS2811
    pins = [P(1, "OUTR", "OUTR", "analog", "Red output: a constant-current sink (about 18.5 mA) with PWM. The LED cathode goes here."),
            P(2, "OUTG", "OUTG", "analog", "Green output, constant-current sink."),
            P(3, "OUTB", "OUTB", "analog", "Blue output, constant-current sink."),
            P(4, "GND", "GND", "gnd", "Ground."),
            P(5, "DOUT", "DOUT", "sig_out", "Data out to the next WS2811 in the chain (re-shaped).", drives_v="vcc"),
            P(6, "DIN", "DIN", "sig_in", "Data input, one-wire NRZ at 400 kHz or 800 kHz."),
            P(7, "SET", "SET", "sig_in", "Speed select: connect to VDD for the low-speed (400 kHz) mode, leave it open for the high-speed mode (800 kHz)."),
            P(8, "VDD", "VDD", "power", "Supply, 4.5 V to 5.5 V (datasheet electrical characteristics).", accepts=[4.5, 5.5])]
    ic("ws2811", "WS2811 3-channel LED driver (DIP-8)", "DIP-8", pins, "WS2811", "Worldsemi",
       "A one-wire LED driver with three constant-current outputs and 256 gray levels each. It is the chip inside many 12 V pixel strings and in the common 5 V pixel nodes.",
       [["Supply", "4.5 V to 5.5 V (datasheet electrical characteristics)"], ["Output voltage", "up to 12 V on the outputs (datasheet features)"],
        ["Data rate", "400 kbps and 800 kbps (datasheet features)"], ["Reset", "low for more than 50 us (datasheet)"]],
       ["The outputs sink current to ground: connect the LED anodes to the LED supply (up to 12 V) and the cathodes to OUTR, OUTG, OUTB.",
        "The input threshold is 0.7 x VDD, which is 3.5 V at 5 V: a 3.3 V board needs a level shifter.",
        "The colour order of the 24-bit data is R, G, B for the chip, but the wiring on a strip (which LED is on which output) decides the real order.",
        "This is only the driver. On a pixel strip, the 12 V versions have a resistor in series with the VDD pin so the chip runs from 12 V; do not feed the bare chip 12 V."],
       [S("Worldsemi WS2811 datasheet (Adafruit copy)", "https://cdn-shop.adafruit.com/datasheets/WS2811.pdf",
          "pin function table (DIP8/SOP8, page 2), electrical characteristics (4.5 V to 5.5 V, VIH 0.7 VDD, 18.5 mA), data rate and timing (page 3)")],
       "Drive one pixel (Adafruit NeoPixel)", "ws2811_pixel",
       NEOPIXEL_SKETCH.format(title="WS2811 driver chip with one RGB LED", note="Wiring: DIN -> D6, VDD -> 5V, GND -> GND, SET open (800 kHz mode). LEDs between 5V and OUTR/OUTG/OUTB with a resistor.", mode="NEO_RGB + NEO_KHZ800"),
       "A signal re-shaping stage, a 24-bit shift register and three PWM constant-current drivers.",
       interfaces=("Serial", "PWM"), note="DIP-8 outline. Pin function table from the datasheet; the SOP8 package has the same numbers.",
       wiring=[W("DIN", "D6"), W("VDD", "5V"), W("GND", "GND_1")])
    set_libs("ws2811", ["Adafruit NeoPixel"])

    # ------------------------------------------------------------ SK6812
    pins = [pin("VSS", "VSS", "gnd", "Ground for signal and power (datasheet pin function table).", ["pin 1"]),
            pin("DIN", "DIN", "sig_in", "Control signal data input, one-wire NRZ at up to 800 kHz.", ["pin 2"]),
            pin("VDD", "VDD", "power", "Power supply. The datasheet's electrical table is for VDD 4.5 V to 5.5 V.", ["pin 3"], accepts=[4.5, 5.5]),
            pin("DOUT", "DOUT", "sig_out", "Data output to the next pixel (re-shaped).", ["pin 4"], drives_v="vcc")]
    ids = [p["id"] for p in pins]
    pads = [(1, 2.55, -1.5, 0.7, 0.9), (2, 2.55, 1.5, 0.7, 0.9), (3, -2.55, 1.5, 0.7, 0.9), (4, -2.55, -1.5, 0.7, 0.9)]
    custom_smd(
        "sk6812", "SK6812 addressable RGB LED (5050, 4-pin)", pads, (5.0, 5.0, 1.5), (2.0, -2.0), "SK6812", ids, "LED COLOR (Opsco SK6812)",
        "A 5 x 5 mm RGB LED with a one-wire driver chip inside. Chain many of them on one data line and set each colour with a 24-bit frame.",
        [["Supply", "4.5 V to 5.5 V (datasheet electrical parameters)"], ["Data rate", "800 kHz (datasheet dynamic parameters)"],
         ["Input threshold", "VIH 3.4 V, VIL 1.6 V at VDD = 5.0 V (datasheet electrical parameters)"],
         ["Reset", "low for 80 us (datasheet data transmission time)"]],
       ["Pin 1 is the cut corner and is GND, not the data pin: bottom right in the datasheet's top-view drawing. DIN is pin 2 (top right), VDD pin 3 (top left), DOUT pin 4 (bottom left).",
        "With VDD at 5 V the input is high above 3.4 V, so a 3.3 V board must be level-shifted or the first pixel gets power from 4.5 V or below.",
        "Put a 100 nF capacitor across each pixel's VDD and GND on long chains and a 300 to 500 ohm resistor in series with DIN of the first pixel.",
        "This datasheet shows the four-pin 5.0 mm part. Other SK6812 variants (RGBW, 3535, six-pin) have a different pinout."],
        [S("LED COLOR SK6812 Technical Data Sheet Rev. 01 (Adafruit copy)", "https://cdn-shop.adafruit.com/product-files/1138/SK6812+LED+datasheet+.pdf",
           "mechanical size and pin map (page 3), pin function table, electrical and dynamic parameters (pages 4, 5)")],
        "Cycle one pixel (Adafruit NeoPixel)", "sk6812_pixel",
        NEOPIXEL_SKETCH.format(title="SK6812 with the Adafruit NeoPixel library", note="Wiring: DIN -> D6, VDD -> 5V, VSS -> GND (100 nF across VDD and VSS).", mode="NEO_GRB + NEO_KHZ800"),
        "A built-in constant-current driver and three LED dies in a 5050 package.",
        "read from the datasheet's top-view drawing (page 3): a 5.0 mm body with two pads on each side; the pad size and spacing are estimated from the drawing's proportions and are approximate",
        category="output", interfaces=("Serial",), pins=pins, pkg="SMD 5050 (5.0 mm), 4 pins",
        wiring=[W("DIN", "D6"), W("VDD", "5V"), W("VSS", "GND_1")])
    set_libs("sk6812", ["Adafruit NeoPixel"])


if __name__ == "__main__":
    run()
