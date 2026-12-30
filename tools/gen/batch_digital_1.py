"""Batch digital_1: memory, I/O expanders and an LED driver. Every pin table was read from the maker's PDF text
(Microchip, TI, Holtek; copies on distributor or SparkFun CDN, see each part's sources). Pad centres and sizes come
from KiCad footprints (gitlab kicad-footprints, Package_SO.pretty / Package_DIP.pretty). Body outlines are nominal.
"""
import re
from pathlib import Path
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
KC = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/scratchpad/agents")
ZL = 0.1  # lead thickness, mm
I2C_PULLUP = "The example wiring adds a 10 kOhm pull-up to 5 V."
MIC = {"24": "Microchip"}


def read_pads(path):
    """Pads from a KiCad .kicad_mod: list of (number, x, y, sx, sy), pad centres in mm (top view)."""
    text = Path(path).read_text(encoding="utf-8")
    rx = re.compile(r'\(pad\s+"?([^"\s)]+)"?\s+smd\s+\w+\s+\(at\s+([-\d.]+)\s+([-\d.]+)[^)]*\)\s+\(size\s+([-\d.]+)\s+([-\d.]+)\)')
    out = []
    for m in rx.finditer(text):
        out.append((int(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5))))
    out.sort()
    return out


# (footprint file, body across pads (x), body along pads (y), body height)
SMD = {
    "TSSOP-24": (KC / "digital/kicad/TSSOP-24_4.4x7.8mm_P0.65mm.kicad_mod", 4.4, 7.8, 1.1, "TSSOP-24_4.4x7.8mm_P0.65mm", "Package_SO.pretty/TSSOP-24_4.4x7.8mm_P0.65mm.kicad_mod"),
    "TSSOP-16": (KC / "digital/kicad/TSSOP-16_4.4x5mm_P0.65mm.kicad_mod", 4.4, 5.0, 1.05, "TSSOP-16_4.4x5mm_P0.65mm", "Package_SO.pretty/TSSOP-16_4.4x5mm_P0.65mm.kicad_mod"),
    "SOIC-16": (KC / "lvc/kicad/SOIC-16_3.9x9.9mm_P1.27mm.kicad_mod", 3.9, 9.9, 1.6, "SOIC-16_3.9x9.9mm_P1.27mm", "Package_SO.pretty/SOIC-16_3.9x9.9mm_P1.27mm.kicad_mod"),
    "SOP-20": (KC / "lvc/kicad/SOIC-20W_7.5x12.8mm_P1.27mm.kicad_mod", 7.5, 12.8, 2.3, "SOIC-20W_7.5x12.8mm_P1.27mm", "Package_SO.pretty/SOIC-20W_7.5x12.8mm_P1.27mm.kicad_mod"),
}


def smd_build(pkg, label, label_size, doc, pin_ids):
    fp, w, l, h, _, _ = SMD[pkg]
    pads = read_pads(fp)
    assert len(pads) == len(pin_ids), (pkg, len(pads), len(pin_ids))
    pads_r = [(n, round(x, 4), round(y, 4), sx, sy) for (n, x, y, sx, sy) in pads]
    p1 = pads_r[0]
    dot_x, dot_y = round(p1[1] * 0.72, 3), round(p1[2] * 0.85, 3)
    return f'''
    """{doc}
    Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
    {SMD[pkg][4].split("/")[-1]} (exact). The body box is the nominal {pkg} outline (approximate); the marking is illustrative."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PIN_IDS = {list(pin_ids)!r}
    PADS = {pads_r!r}
    W, L, H = {w}, {l}, {h}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {ZL}, x, y, 0.0, P["tin"])
    kit.box("body", W, L, H, 0, 0, {ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
    kit.cyl("pin1_dot", 0.2, 0.03, {dot_x}, {dot_y}, {ZL} + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, {label_size}, 0, 0, {ZL} + H + 0.01)
    for n, x, y, sx, sy in PADS:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    kit.part_anchor("die", 0, 0, {ZL} + H + 1.0)
    kit.part_anchor("notch", {dot_x}, {dot_y}, {ZL} + H + 0.2)
    kit.export()
    '''


def pin_list(rows):
    """rows: (pin number, pid, name, kind, text[, extra]) -> component pins with a 'pin N' tag."""
    out = []
    for r in rows:
        num, pid, name, kind, text = r[:5]
        extra = r[5] if len(r) > 5 else {}
        tags = [f"pin {num}"]
        if kind == "vcc":
            lo, hi = extra["accepts"]
            out.append(pin(pid, name, "power", f"Supply, {lo:g} V to {hi:g} V (datasheet recommended range). Put a 100 nF capacitor between this pin and GND.", tags, accepts=[lo, hi]))
        elif kind == "gnd":
            out.append(pin(pid, name, "gnd", "Ground.", tags))
        elif kind == "in":
            out.append(pin(pid, name, "sig_in", text, tags, **extra))
        elif kind == "io":
            out.append(pin(pid, name, "io", text, tags, drives_v=extra.get("drives_v", 0)))
        elif kind == "out":
            out.append(pin(pid, name, "sig_out", text, tags, drives_v=extra.get("drives_v", 0)))
        elif kind == "nc":
            out.append(pin(pid, name, "nc", text or "Not connected inside the chip. Leave it open.", tags))
        else:
            raise ValueError(kind)
    return out


def wire(pid, board, tie=False, via=None):
    d = dict(pin=pid, to=f"{UNO}:{board}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


def smd_part(cid, pkg, name, summary, rows, label, label_size, specs, gotchas, sources, code_title, sketch_name,
             sketch, wiring, interfaces, vcc, doc_notes):
    pin_ids = [r[1] for r in rows]
    data = dict(
        name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
        specs=[["Supply", f"{vcc[0]:g} V to {vcc[1]:g} V (datasheet recommended range)"]] + specs + [["Package", pkg]],
        pins=pin_list(rows),
        parts=[part("die", "Silicon die", "The logic, the port registers and the I2C interface sit on this die."),
               part("notch", "Pin 1 marker", "The dot near pin 1 marks the top left corner. Pin numbers count from it.")],
        gotchas=gotchas,
        model_notes=(f"Pad centres and sizes follow KiCad's {SMD[pkg][5].split('/')[-1][:-10]} footprint (exact pad geometry). "
                     f"The body is the nominal {pkg} outline; the marking and the exact lead shape are approximate. "
                     f"Pin numbers and names follow the datasheet's pin table. {doc_notes}").strip(),
        sources=sources + [kicad(SMD[pkg][5], "pad centres and sizes")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]),
        wiring=wiring,
    )
    emit(cid, smd_build(pkg, label, label_size, name + ".", pin_ids), data, sketch_name, sketch)


def dip_part(cid, name, summary, rows, label, sub, n, specs, gotchas, sources, code_title, sketch_name, sketch,
             wiring, interfaces, vcc, inside, wide=False):
    pin_ids = [r[1] for r in rows]
    data = dict(
        name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
        specs=[["Supply", f"{vcc[0]:g} V to {vcc[1]:g} V (datasheet recommended range)"]] + specs + [["Package", f"DIP-{n}"]],
        pins=pin_list(rows),
        parts=dip_parts(inside),
        gotchas=gotchas,
        model_notes=f"Package outline and pin spacing follow KiCad's DIP-{n} footprint; pin names follow the datasheet. Marking text is illustrative.",
        sources=sources + [kicad(f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod", "package outline, pin spacing")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]),
        wiring=wiring,
    )
    emit(cid, dip_build(f"{name}, DIP-{n}.", pin_ids, label, sub, wide), data, sketch_name, sketch)


# ----------------------------------------------------------------- sketches
SCAN = """// {title}
// Scan the I2C bus and print every address that answers. The chip's address is set by its A pins:
// {addr_note}
// Wiring: SDA -> A4, SCL -> A5 (each with a 10 kOhm pull-up to 5 V), A pins and GND -> GND, VCC -> 5V.

#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
  int found = 0;
  for (byte addr = {lo}; addr <= {hi}; addr++) {{
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {{
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }}
  }}
  if (found == 0) Serial.println("no device: check wiring, pull-ups and the A pins");
}}

void loop() {{}}
"""

I2C_WIRING = [wire("SDA", "A4", via=None), wire("SCL", "A5")]


def i2c_wiring(sda, scl, a_pins, extra=()):
    w = [dict(pin=sda, to=f"{UNO}:SDA"), dict(pin=scl, to=f"{UNO}:SCL"),
         dict(pin=sda, to=f"{UNO}:5V", via="10 kOhm"), dict(pin=scl, to=f"{UNO}:5V", via="10 kOhm")]
    w += [dict(pin=p, to=f"{UNO}:GND_2", tie=True) for p in a_pins]
    w += list(extra)
    return w


# ---- shared TI source helper
def ti(p, label):
    return S(label, TI + p + ".pdf", "pin table, supply range, I2C address, registers")


# ================================================================ DIP parts
# 24LC64 (Microchip, DIP-8): pins from the PIN FUNCTION TABLE (PDIP column).
dip_part(
    "24lc64", "24LC64 EEPROM",
    "8 KB (64 Kbit) of memory that keeps its contents with the power off, over I2C. A bigger sibling of the 24LC256 on this site.",
    [(1, "A0", "A0", "in", "Address bit 0. A0, A1 and A2 set the chip's I2C address (0x50 to 0x57)."),
     (2, "A1", "A1", "in", "Address bit 1."),
     (3, "A2", "A2", "in", "Address bit 2."),
     (4, "VSS", "VSS", "gnd", ""),
     (5, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: 10 kOhm at 100 kHz, 2 kOhm at 400 kHz. The example wiring adds 10 kOhm.", {"drives_v": 0}),
     (6, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC too."),
     (7, "WP", "WP", "in", "Write protect. Tied to VCC blocks writes; tied to VSS allows them."),
     (8, "VCC", "VCC", "vcc", "", {"accepts": [2.5, 5.5]})],
    "24LC64", "-I/P", 8,
    [["Size", "64 Kbit = 8 KB (8,192 x 8)"], ["I2C", "100 kHz and 400 kHz (datasheet clock table)"],
     ["Page write", "32 bytes, 5 ms max (datasheet 'Page Write Time')"], ["Endurance", "1,000,000 write cycles (datasheet)"]],
    ["A write takes up to 5 ms. Wait before the next one, or poll for an ACK.",
     "A page write that crosses the 32-byte page boundary wraps around inside the same page.",
     "The chip is 2.5 V to 5.5 V only. The 24AA64 (1.7 V) and the 24FC64 are separate parts."],
    [S("Microchip 24AA64/24FC64/24LC64 datasheet (DS20001189, copy hosted by Farnell)", "https://www.farnell.com/datasheets/3698046.pdf",
       "pin table, supply range (device selection table), page size, write time, endurance")],
    "Write and read back a byte",
    "eeprom64_rw", '''// 24LC64 over I2C: write a byte at address 1000, wait for the write cycle, read it back.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), A0-A2 and WP -> GND, VCC -> 5V, VSS -> GND

#include <Wire.h>

const byte EEPROM_ADDR = 0x50;   // 1010 A2 A1 A0 with A0-A2 low

void writeByte(unsigned int addr, byte val) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.write(val);
  Wire.endTransmission();
  delay(5);                       // write cycle time, 5 ms max (datasheet)
}

byte readByte(unsigned int addr) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.endTransmission();
  Wire.requestFrom(EEPROM_ADDR, (byte)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  writeByte(1000, 77);
  Serial.print("read back: ");
  Serial.println(readByte(1000));   // 77
}

void loop() {}
''',
    i2c_wiring("SDA", "SCL", ["A0", "A1", "A2", "WP"], [dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]),
    ["I2C"], (2.5, 5.5),
    "A 64-Kbit EEPROM array with an I2C interface and a 32-byte write buffer.")

# 23LC1024 (Microchip, DIP-8, SPI): pins from the PIN FUNCTION TABLE (PDIP column). Read Mode Register = 0x05.
dip_part(
    "23lc1024", "23LC1024 SPI SRAM",
    "1 Mbit (128 KB) of fast RAM on SPI. It forgets everything when power is removed. Use it when a sketch needs far more RAM than the Uno's 2 KB.",
    [(1, "CS", "CS", "in", "Chip select, active low. Pull high when another SPI device is on the bus."),
     (2, "SO", "SO_SIO1", "out", "Serial data out (SO). Tristates when CS is high.", {"drives_v": "vcc"}),
     (3, "SIO2", "SIO2", "in", "Used only in quad (SQI) mode. In SPI mode do not leave it floating: tie it to VCC or GND."),
     (4, "VSS", "VSS", "gnd", ""),
     (5, "SI", "SI_SIO0", "in", "Serial data in (SI) from the Uno's MOSI pin."),
     (6, "SCK", "SCK", "in", "Serial clock from the Uno's SCK pin."),
     (7, "HOLD", "HOLD_SIO3", "in", "Hold pauses the SPI transfer when low. Tie it high in the example wiring."),
     (8, "VCC", "VCC", "vcc", "", {"accepts": [2.5, 5.5]})],
    "23LC1024", "-I/P", 8,
    [["Size", "1 Mbit = 128 KB (128K x 8)"], ["SPI clock", "20 MHz (datasheet, Features)"],
     ["Read Mode Register", "instruction 0x05 (RDMR, datasheet instruction set)"], ["Temperature", "industrial -40 to +85 C"]],
    ["It is RAM, not storage: the contents are lost when the power goes off.",
     "A 2.5 V to 5.5 V part. The 23A1024 (1.7 V to 2.2 V) is a different part and cannot be run from 5 V.",
     "Hold (pin 7) and CS must be held in the right state. Floating them makes the chip ignore or misread commands."],
    [S("Microchip 23A1024/23LC1024 datasheet (DS20005142E, copy hosted by Farnell)", "https://www.farnell.com/datasheets/4009232.pdf",
       "pin table, supply range (device selection table), SPI clock, RDMR instruction")],
    "Read the mode register over SPI",
    "sram_rdmr", '''// 23LC1024 over SPI: read the Mode Register with the RDMR instruction (0x05, datasheet instruction set).
// Wiring: CS -> D10, SI (MOSI) -> D11, SO (MISO) -> D12, SCK -> D13, HOLD -> 5V, VCC -> 5V, VSS -> GND

#include <SPI.h>

const int CS_PIN = 10;

byte readModeRegister() {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x05);            // RDMR
  byte mode = SPI.transfer(0);   // the mode register comes back on the next clock
  digitalWrite(CS_PIN, HIGH);
  return mode;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  Serial.print("mode register: 0x");
  Serial.println(readModeRegister(), HEX);
  SPI.endTransaction();
}

void loop() {}
''',
    [dict(pin="CS", to=f"{UNO}:D10"), dict(pin="SI", to=f"{UNO}:D11"), dict(pin="SO", to=f"{UNO}:D12"),
     dict(pin="SCK", to=f"{UNO}:D13"), dict(pin="HOLD", to=f"{UNO}:5V", tie=True), dict(pin="SIO2", to=f"{UNO}:5V", tie=True),
     dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")],
    ["SPI"], (2.5, 5.5),
    "A 1-Mbit SRAM array with a serial SPI interface and a mode register that selects byte, page or sequential access.")

# MCP23008 (Microchip, DIP-18, I2C): pins from TABLE 1-1 (PDIP/SOIC column). IODIR at 0x00 (datasheet register map).
GP = lambda n: (10 + n, f"GP{n}", f"GP{n}", "io", "Bidirectional I/O. Set it as an input or output with IODIR. Can be an interrupt source and has a weak pull-up (GPPU).", {"drives_v": "vcc"})
dip_part(
    "mcp23008", "MCP23008 I/O expander",
    "Eight more I/O pins over I2C, for a Uno that is out of pins. Each pin can be an input or an output, with interrupt output.",
    [(1, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (2, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (3, "A2", "A2", "in", "Hardware address bit 2. Must be tied to VDD or VSS. Sets the I2C address."),
     (4, "A1", "A1", "in", "Hardware address bit 1."),
     (5, "A0", "A0", "in", "Hardware address bit 0."),
     (6, "RESET", "RESET", "in", "Active-low reset. Tie it high (to VDD) for normal use."),
     (7, "NC", "NC", "nc", "No connect on the MCP23008. Leave it open."),
     (8, "INT", "INT", "out", "Interrupt output: active-high, active-low or open drain (set in the chip's registers). Leave open if not used.", {"drives_v": 0}),
     (9, "VSS", "VSS", "gnd", ""),
     GP(0), GP(1), GP(2), GP(3), GP(4), GP(5), GP(6), GP(7),
     (18, "VDD", "VDD", "vcc", "", {"accepts": [1.8, 5.5]})],
    "MCP23008", "-P", 18,
    [["I2C speed", "100 kHz, 400 kHz, 1.7 MHz (datasheet)"], ["I2C address", "0x20 to 0x27 (A2-A0 pins)"],
     ["IODIR register", "0x00 (datasheet register map)"], ["Per-pin current", "25 mA sink or source (datasheet)"]],
    ["Its inputs and outputs are a register setting: the power-on default is all inputs (IODIR = 0xFF).",
     "A2-A0 must be tied to VDD or VSS. A floating address pin gives an unknown address.",
     "The chip is 1.8 V to 5.5 V. Its I/O pins are 5 V tolerant only at the VDD of the chip."],
    [S("Microchip MCP23X08 datasheet (DS20001919G, copy hosted by Farnell)", "https://www.farnell.com/datasheets/3760863.pdf",
       "pin table, supply range, I2C addresses, IODIR register address")],
    "Scan the bus and read IODIR",
    "mcp23008_iodir", '''// MCP23008 over I2C: find the chip, then write 0xFF to IODIR (register 0x00) and read it back.
// The MCP23008's register map is in the datasheet: IODIR is at address 0x00, and 0xFF means all pins are inputs.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), A0-A2 -> GND, RESET -> 5V, VDD -> 5V, VSS -> GND

#include <Wire.h>

const byte EXPANDER_ADDR = 0x20;   // 0100 A2 A1 A0 with A0-A2 low

void writeReg(byte reg, byte val) {
  Wire.beginTransmission(EXPANDER_ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

byte readReg(byte reg) {
  Wire.beginTransmission(EXPANDER_ADDR);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(EXPANDER_ADDR, (byte)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  writeReg(0x00, 0xF0);            // IODIR: GP0-GP3 outputs, GP4-GP7 inputs
  Serial.print("IODIR = 0x");
  Serial.println(readReg(0x00), HEX);   // expect f0
}

void loop() {}
''',
    i2c_wiring("SDA", "SCL", ["A0", "A1", "A2"], [dict(pin="RESET", to=f"{UNO}:5V", tie=True), dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]),
    ["I2C"], (1.8, 5.5),
    "A 8-bit I/O port register set with an I2C interface, interrupt output and per-pin direction bits.")


# ================================================================ SMD parts (TI expanders, I2C mux, LED driver)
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


TI_EXP_GOTCHA = "The pins are a register setting: at power-up every port pin is an input. Set the configuration register before you read a pin you meant to drive."
TI_WIRE_UNO = [dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL")]


def expander16(rows, addr_pins, reset_pin=None):
    """Common wiring: SDA/SCL with 10 kOhm pull-ups to 5 V, address pins to GND, VCC to 5V."""
    w = [dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL"),
         dict(pin="SDA", to=f"{UNO}:5V", via="10 kOhm"), dict(pin="SCL", to=f"{UNO}:5V", via="10 kOhm")]
    for p in addr_pins:
        w.append(dict(pin=p, to=f"{UNO}:GND_2", tie=True))
    if reset_pin:
        w.append(dict(pin=reset_pin, to=f"{UNO}:5V", tie=True))
    return w


def ports(first, base_pins, prefix="P"):
    """Port pins P0..P7 (or P00..P07) with pin numbers given by base_pins."""
    return [(base_pins[i], f"{prefix}{i}", f"{prefix}{i}", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}) for i in range(len(base_pins))]


TSSOP24_PORT = lambda pin_nums, tag: [(pin_nums[i], f"{tag}{i}", f"{tag}{i}", "io", "", {"drives_v": "vcc"}) for i in range(len(pin_nums))]

# ---- PCF8575 (NXP / TI, TSSOP-24 PW). Pins from the DB/DBQ/DGV/DW/PW column, Figure 4-1 (top view).
smd_part(
    "pcf8575", "TSSOP-24", "PCF8575 I/O expander (16 pins)",
    "Sixteen more I/O pins over I2C. Cheaper than a second Uno, and it talks over the same two wires.",
    [(1, "INT", "INT", "out", "Interrupt output, open drain, active low. Pulls low when an input changes. Needs a pull-up to VCC if used.", {"drives_v": 0}),
     (2, "A1", "A1", "in", "Address bit 1. Connect directly to VCC or GND (no pull-ups needed)."),
     (3, "A2", "A2", "in", "Address bit 2. Connect directly to VCC or GND."),
     (4, "P00", "P00", "io", "P-port input/output, push-pull design (datasheet pin table).", {"drives_v": "vcc"}),
     (5, "P01", "P01", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (6, "P02", "P02", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (7, "P03", "P03", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (8, "P04", "P04", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (9, "P05", "P05", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (10, "P06", "P06", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (11, "P07", "P07", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (12, "GND", "GND", "gnd", ""),
     (13, "P10", "P10", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (14, "P11", "P11", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (15, "P12", "P12", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (16, "P13", "P13", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (17, "P14", "P14", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (18, "P15", "P15", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (19, "P16", "P16", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (20, "P17", "P17", "io", "P-port input/output, push-pull design.", {"drives_v": "vcc"}),
     (21, "A0", "A0", "in", "Address bit 0. Connect directly to VCC or GND."),
     (22, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (23, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (24, "VCC", "VCC", "vcc", "", {"accepts": [2.5, 5.5]})],
    "PCF8575", 1.0,
    [["Interface", "I2C, 400 kHz"], ["Ports", "16 push-pull I/O (P00-P07, P10-P17)"], ["I2C address", "0x20 to 0x27 (A2-A0, datasheet slave address table)"]],
    ["Each P pin is push-pull: when it is an output it drives both HIGH and LOW, so do not tie two outputs together.",
     "INT is open drain: it needs a pull-up resistor to VCC to read HIGH.",
     "A0-A2 must be tied to VCC or GND. They are not internally pulled up."],
    [ti("pcf8575", "TI PCF8575 datasheet (PDF, SCPS123; NXP-designed part)")],
    "Scan the bus", "pcf8575_scan", i2c_scan_sketch("PCF8575 on I2C: find its address", "The address is 0x20 plus A2-A0, from the datasheet slave address table.",
                                                 "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A2 -> GND, VCC -> 5V."),
    expander16(None, ["A0", "A1", "A2"]), ["I2C"], (2.5, 5.5),
    "Pin 1 is INT, then A1, A2 and P00-P07 down the left side; the 12th pin is GND and the right side is P10-P17, A0, SCL, SDA, VCC.")



# ---- TCA9555 / TCA9535 (TI, TSSOP-24 PW): same pin order as the PCF8575 above (TI Pin Configuration figure).
def rows24(port_text, int_text, port_drive="vcc"):
    r = [(1, "INT", "INT", "out", int_text, {"drives_v": 0}),
         (2, "A1", "A1", "in", "Address input 1. Connect directly to VCC or GND."),
         (3, "A2", "A2", "in", "Address input 2. Connect directly to VCC or GND.")]
    r += [(4 + i, f"P0{i}", f"P0{i}", "io", port_text, {"drives_v": port_drive}) for i in range(8)]
    r += [(12, "GND", "GND", "gnd", "")]
    r += [(13 + i, f"P1{i}", f"P1{i}", "io", port_text, {"drives_v": port_drive}) for i in range(8)]
    r += [(21, "A0", "A0", "in", "Address input 0. Connect directly to VCC or GND."),
          (22, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
          (23, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
          (24, "VCC", "VCC", "vcc", "", {"accepts": [1.65, 5.5]})]
    return r


TCA_PORT_PULLUP = "Port pin: an input or an output, set in the configuration register. Each pin has an internal pull-up (TCA9555 only)."
TCA_PORT_PLAIN = "Port pin: an input or an output, set in the configuration register. No internal pull-up (TCA9535)."
TCA_INT = "Interrupt output, open drain, active low. Pulls low when an input changes. Needs a pull-up to VCC if used."

smd_part(
    "tca9555", "TSSOP-24", "TCA9555 I/O expander (16 pins)",
    "Sixteen I/O pins over I2C, with an internal pull-up on every pin. Same pin layout as the TCA9535 and PCF8575.",
    rows24(TCA_PORT_PULLUP, TCA_INT),
    "TCA9555", 1.0,
    [["Interface", "I2C, 400 kHz"], ["Ports", "two 8-bit ports P00-P07, P10-P17"], ["Pull-ups", "internal pull-up on each I/O (datasheet, TCA9555 vs TCA9535)"]],
    [TI_EXP_GOTCHA,
     "The internal pull-ups are weak. A pin pulled low by a button or LED needs enough current; use an external resistor for heavier loads.",
     "A0-A2 must be tied to VCC or GND."],
    [ti("tca9555", "TI TCA9555 datasheet (PDF, SCPS200E)")],
    "Scan the bus", "tca9555_scan", i2c_scan_sketch("TCA9555 on I2C: find its address", "The address is 0x20 plus A2-A0, from the datasheet.",
                                                 "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A2 -> GND, VCC -> 5V."),
    expander16(None, ["A0", "A1", "A2"]) + [dict(pin="GND", to=f"{UNO}:GND_1")], ["I2C"], (1.65, 5.5),
    "Pin 1 is INT, then A1, A2 and P00-P07 down the left side; the 12th pin is GND and the right side is P10-P17, A0, SCL, SDA, VCC.")

smd_part(
    "tca9535", "TSSOP-24", "TCA9535 I/O expander (16 pins)",
    "Sixteen I/O pins over I2C. The TCA9555 without the internal pull-ups. Same pin layout.",
    rows24(TCA_PORT_PLAIN, TCA_INT),
    "TCA9535", 1.0,
    [["Interface", "I2C, 400 kHz"], ["Ports", "two 8-bit ports P00-P07, P10-P17"], ["Pull-ups", "none inside the chip (datasheet, TCA9535 vs TCA9555)"]],
    [TI_EXP_GOTCHA,
     "There are no pull-ups inside. An input left floating reads at random: tie it to VCC or GND, or use an external pull-up.",
     "A0-A2 must be tied to VCC or GND."],
    [ti("tca9535", "TI TCA9535 datasheet (PDF)")],
    "Scan the bus", "tca9535_scan", i2c_scan_sketch("TCA9535 on I2C: find its address", "The address is 0x20 plus A2-A0, from the datasheet.",
                                                 "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A2 -> GND, VCC -> 5V."),
    expander16(None, ["A0", "A1", "A2"]) + [dict(pin="GND", to=f"{UNO}:GND_1")], ["I2C"], (1.65, 5.5),
    "Pin 1 is INT, then A1, A2 and P00-P07 down the left side; the 12th pin is GND and the right side is P10-P17, A0, SCL, SDA, VCC.")

# ---- TCA6408A (TI, TSSOP-16 PW). Pin 1 VCCI, 2 ADDR, 3 RESET, 4-7 P0-P3, 8 GND, 9-12 P4-P7, 13 INT, 14 SCL, 15 SDA, 16 VCCP.
smd_part(
    "tca6408a", "TSSOP-16", "TCA6408A I/O expander (8 pins)",
    "Eight I/O pins over I2C, with its own supply pin for the port side. Works at 1.65 V to 5.5 V.",
    [(1, "VCCI", "VCCI", "vcc", "Supply for the I2C interface, 1.65 V to 5.5 V (datasheet).", {"accepts": [1.65, 5.5]}),
     (2, "ADDR", "ADDR", "in", "Address input. Connect directly to VCCP or GND (datasheet pin description)."),
     (3, "RESET", "RESET", "in", "Active-low reset. Connect to VCCI through a pull-up resistor if not used."),
     (4, "P0", "P0", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (5, "P1", "P1", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (6, "P2", "P2", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (7, "P3", "P3", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (8, "GND", "GND", "gnd", ""),
     (9, "P4", "P4", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (10, "P5", "P5", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (11, "P6", "P6", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (12, "P7", "P7", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (13, "INT", "INT", "out", "Interrupt output, active low. Needs a pull-up if used.", {"drives_v": 0}),
     (14, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (15, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (16, "VCCP", "VCCP", "vcc", "Supply for the port pins, 1.65 V to 5.5 V (datasheet).", {"accepts": [1.65, 5.5]})],
    "TCA6408A", 0.9,
    [["Ports", "8 I/O (P0-P7)"], ["Supply", "1.65 V to 5.5 V on VCCI and VCCP (datasheet, Recommended Operating Conditions)"]],
    [TI_EXP_GOTCHA,
     "VCCI runs the I2C side and VCCP runs the port pins. They can be at different voltages; the example ties both to 5 V.",
     "The reset pin needs a pull-up when it is not driven."],
    [ti("tca6408a", "TI TCA6408A datasheet (PDF)")],
    "Scan the bus", "tca6408a_scan", i2c_scan_sketch("TCA6408A on I2C: find its address", "Address set by the ADDR pin, from the datasheet.",
                                                  "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), ADDR and RESET (via 10k) to GND/5V, VCCI and VCCP -> 5V, GND -> GND."),
    expander16(None, ["ADDR"], reset_pin="RESET") + [dict(pin="VCCI", to=f"{UNO}:5V"), dict(pin="VCCP", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")],
    ["I2C"], (1.65, 5.5),
    "Pin 1 is VCCI, then ADDR, RESET and P0-P3 down the left side; GND is pin 8, and the right side is P4-P7, INT, SCL, SDA, VCCP.")

# ---- PCA9554 (TI, TSSOP-16 PW). 1 A0, 2 A1, 3 A2, 4-7 P0-P3, 8 GND, 9-12 P4-P7, 13 INT, 14 SCL, 15 SDA, 16 VCC.
smd_part(
    "pca9554", "TSSOP-16", "PCA9554 I/O expander (8 pins)",
    "Eight I/O pins over I2C with an interrupt output. Ports can drive LEDs directly.",
    [(1, "A0", "A0", "in", "Address input 0. Connect directly to VCC or GND."),
     (2, "A1", "A1", "in", "Address input 1. Connect directly to VCC or GND."),
     (3, "A2", "A2", "in", "Address input 2. Connect directly to VCC or GND."),
     (4, "P0", "P0", "io", "Port pin: an input or an output, set in the configuration register. Latched outputs with high-current drive (datasheet).", {"drives_v": "vcc"}),
     (5, "P1", "P1", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (6, "P2", "P2", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (7, "P3", "P3", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (8, "GND", "GND", "gnd", ""),
     (9, "P4", "P4", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (10, "P5", "P5", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (11, "P6", "P6", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (12, "P7", "P7", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (13, "INT", "INT", "out", "Interrupt output, open drain, active low. Needs a pull-up to VCC if used.", {"drives_v": 0}),
     (14, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (15, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (16, "VCC", "VCC", "vcc", "", {"accepts": [2.3, 5.5]})],
    "PCA9554", 0.9,
    [["Interface", "I2C, 400 kHz"], ["Ports", "8 I/O (P0-P7)"], ["Interrupt", "open-drain active-low INT"]],
    [TI_EXP_GOTCHA,
     "The datasheet says the outputs can directly drive LEDs, but each pin's current is limited: put a series resistor on every LED.",
     "A0-A2 must be tied to VCC or GND."],
    [ti("pca9554", "TI PCA9554 datasheet (PDF; NXP-designed part)")],
    "Scan the bus", "pca9554_scan", i2c_scan_sketch("PCA9554 on I2C: find its address", "The address is 0x20 plus A2-A0, from the datasheet.",
                                                 "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A2 -> GND, VCC -> 5V."),
    expander16(None, ["A0", "A1", "A2"]) + [dict(pin="GND", to=f"{UNO}:GND_1")], ["I2C"], (2.3, 5.5),
    "Pin 1 is A0, then A1, A2 and P0-P3 down the left side; GND is pin 8, and the right side is P4-P7, INT, SCL, SDA, VCC.")


# ---- PCA9557 (TI, SOIC-16 D/DB/DGV/PW figure): 1 SCL, 2 SDA, 3 A0, 4 A1, 5 A2, 6-7 P0-P1, 8 GND, 9-14 P2-P7, 15 RESET, 16 VCC.
smd_part(
    "pca9557", "SOIC-16", "PCA9557 I/O expander (8 pins)",
    "Eight I/O pins over I2C with a reset pin, in a 16-pin SOIC package. Good for hand-soldering.",
    [(1, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (2, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (3, "A0", "A0", "in", "Address input 0. Connect directly to VCC or GND."),
     (4, "A1", "A1", "in", "Address input 1. Connect directly to VCC or GND."),
     (5, "A2", "A2", "in", "Address input 2. Connect directly to VCC or GND."),
     (6, "P0", "P0", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (7, "P1", "P1", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (8, "GND", "GND", "gnd", ""),
     (9, "P2", "P2", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (10, "P3", "P3", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (11, "P4", "P4", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (12, "P5", "P5", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (13, "P6", "P6", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (14, "P7", "P7", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (15, "RESET", "RESET", "in", "Active-low reset. Tie it high for normal use, or pull it low to reset the port registers."),
     (16, "VCC", "VCC", "vcc", "", {"accepts": [2.3, 5.5]})],
    "PCA9557", 0.9,
    [["Interface", "I2C, 400 kHz"], ["Ports", "8 I/O (P0-P7)"], ["Supply", "2.3 V to 5.5 V (datasheet, Features)"]],
    [TI_EXP_GOTCHA,
     "It has no interrupt pin: to know when an input changed you have to poll it over I2C.",
     "RESET must not float. Tie it high, or it can reset the chip at random."],
    [ti("pca9557", "TI PCA9557 datasheet (PDF)")],
    "Scan the bus", "pca9557_scan", i2c_scan_sketch("PCA9557 on I2C: find its address", "The address comes from the A0-A2 pins, from the datasheet.",
                                                 "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A2 -> GND, RESET -> 5V, VCC -> 5V."),
    expander16(None, ["A0", "A1", "A2"], reset_pin="RESET") + [dict(pin="GND", to=f"{UNO}:GND_1")], ["I2C"], (2.3, 5.5),
    "Pin 1 is SCL, then SDA, A0-A2 and P0-P1 down the left side; GND is pin 8, and the right side is P2-P7, RESET, VCC.")

# ---- PCA9538 (TI, TSSOP-16 PW): 1 A0, 2 A1, 3 RESET, 4-7 P0-P3, 8 GND, 9-12 P4-P7, 13 INT, 14 SCL, 15 SDA, 16 VCC.
smd_part(
    "pca9538", "TSSOP-16", "PCA9538 I/O expander (8 pins)",
    "Eight I/O pins over I2C with an interrupt output and a reset pin. Works from 2.3 V to 5.5 V.",
    [(1, "A0", "A0", "in", "Address input 0. Connect directly to VCC or GND."),
     (2, "A1", "A1", "in", "Address input 1. Connect directly to VCC or GND."),
     (3, "RESET", "RESET", "in", "Active-low reset. Tie it high for normal use."),
     (4, "P0", "P0", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (5, "P1", "P1", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (6, "P2", "P2", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (7, "P3", "P3", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (8, "GND", "GND", "gnd", ""),
     (9, "P4", "P4", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (10, "P5", "P5", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (11, "P6", "P6", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (12, "P7", "P7", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (13, "INT", "INT", "out", "Interrupt output, open drain, active low. Needs a pull-up to VCC if used.", {"drives_v": 0}),
     (14, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (15, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (16, "VCC", "VCC", "vcc", "", {"accepts": [2.3, 5.5]})],
    "PCA9538", 0.9,
    [["Interface", "I2C, 400 kHz"], ["Ports", "8 I/O (P0-P7)"], ["Supply", "2.3 V to 5.5 V (datasheet, Features)"]],
    [TI_EXP_GOTCHA,
     "Only two address pins: the chip has fewer addresses than the PCA9557, so do not put two of them on the same address.",
     "RESET must not float; tie it high."],
    [ti("pca9538", "TI PCA9538 datasheet (PDF)")],
    "Scan the bus", "pca9538_scan", i2c_scan_sketch("PCA9538 on I2C: find its address", "The address comes from the A0 and A1 pins, from the datasheet.",
                                                 "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A1 -> GND, RESET -> 5V, VCC -> 5V."),
    expander16(None, ["A0", "A1"], reset_pin="RESET") + [dict(pin="GND", to=f"{UNO}:GND_1")], ["I2C"], (2.3, 5.5),
    "Pin 1 is A0, then A1, RESET and P0-P3 down the left side; GND is pin 8, and the right side is P4-P7, INT, SCL, SDA, VCC.")

# ---- TCA9538 (TI, TSSOP-16 PW): 1 RESET, 2 A0, 3 A1, 4-7 P0-P3, 8 GND, 9-12 P4-P7, 13 INT, 14 SCL, 15 SDA, 16 VCC.
smd_part(
    "tca9538", "TSSOP-16", "TCA9538 I/O expander (8 pins)",
    "Eight I/O pins over I2C with an interrupt output. The 1.65 V version of the PCA9538.",
    [(1, "RESET", "RESET", "in", "Active-low reset. Tie it high for normal use."),
     (2, "A0", "A0", "in", "Address input 0. Connect directly to VCC or GND."),
     (3, "A1", "A1", "in", "Address input 1. Connect directly to VCC or GND."),
     (4, "P0", "P0", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (5, "P1", "P1", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (6, "P2", "P2", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (7, "P3", "P3", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (8, "GND", "GND", "gnd", ""),
     (9, "P4", "P4", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (10, "P5", "P5", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (11, "P6", "P6", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (12, "P7", "P7", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (13, "INT", "INT", "out", "Interrupt output, open drain, active low. Needs a pull-up to VCC if used.", {"drives_v": 0}),
     (14, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (15, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (16, "VCC", "VCC", "vcc", "", {"accepts": [1.65, 5.5]})],
    "TCA9538", 0.9,
    [["Interface", "I2C, 400 kHz"], ["Ports", "8 I/O (P0-P7)"], ["Supply", "1.65 V to 5.5 V (datasheet, Features)"]],
    [TI_EXP_GOTCHA,
     "The TCA9538 runs from 1.65 V, the PCA9538 does not: the two parts are not drop-in equal below 2.3 V.",
     "RESET must not float; tie it high."],
    [ti("tca9538", "TI TCA9538 datasheet (PDF, SCPS199D)")],
    "Scan the bus", "tca9538_scan", i2c_scan_sketch("TCA9538 on I2C: find its address", "The address comes from the A0 and A1 pins, from the datasheet.",
                                                 "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A1 -> GND, RESET -> 5V, VCC -> 5V."),
    expander16(None, ["A0", "A1"], reset_pin="RESET") + [dict(pin="GND", to=f"{UNO}:GND_1")], ["I2C"], (1.65, 5.5),
    "Pin 1 is RESET, then A0, A1 and P0-P3 down the left side; GND is pin 8, and the right side is P4-P7, INT, SCL, SDA, VCC.")

# ---- PCA9548A (TI, TSSOP-24 PW): 1 A0, 2 A1, 3 RESET, 4-11 SD/SC pairs, 12 GND, 13-20 pairs, 21 A2, 22 SCL, 23 SDA, 24 VCC.
def mux_pairs():
    order = [(4, "SD0", "SC0"), (6, "SD1", "SC1"), (8, "SD2", "SC2"), (10, "SD3", "SC3")]
    rows = []
    for num, sd, sc in order:
        rows.append((num, sd, sd, "io", "Channel data line (open drain). Pull up to the channel's VCC, not to the Uno's pin.", {"drives_v": 0}))
        rows.append((num + 1, sc, sc, "io", "Channel clock line (open drain). Pull up to the channel's VCC.", {"drives_v": 0}))
    rows.append((12, "GND", "GND", "gnd", ""))
    order2 = [(13, "SD4", "SC4"), (15, "SD5", "SC5"), (17, "SD6", "SC6"), (19, "SD7", "SC7")]
    for num, sd, sc in order2:
        rows.append((num, sd, sd, "io", "Channel data line (open drain). Pull up to the channel's VCC, not to the Uno's pin.", {"drives_v": 0}))
        rows.append((num + 1, sc, sc, "io", "Channel clock line (open drain). Pull up to the channel's VCC.", {"drives_v": 0}))
    return rows


smd_part(
    "pca9548a", "TSSOP-24", "PCA9548A I2C multiplexer (8 channels)",
    "One I2C bus becomes eight. Each channel is switched on and off by a register, so two sensors with the same address can share a board.",
    [(1, "A0", "A0", "in", "Address input 0. Connect directly to VCC or GND."),
     (2, "A1", "A1", "in", "Address input 1. Connect directly to VCC or GND."),
     (3, "RESET", "RESET", "in", "Active-low reset. Tie it high for normal use.")] + mux_pairs() + [
     (21, "A2", "A2", "in", "Address input 2. Connect directly to VCC or GND."),
     (22, "SCL", "SCL", "in", "I2C clock from the Uno. Needs a pull-up to VCC."),
     (23, "SDA", "SDA", "io", "I2C data from the Uno, open drain. Needs a pull-up to VCC.", {"drives_v": 0}),
     (24, "VCC", "VCC", "vcc", "", {"accepts": [2.3, 5.5]})],
    "PCA9548A", 0.9,
    [["Interface", "I2C in, eight I2C channels out"], ["Channels", "SD0/SC0 to SD7/SC7"], ["Supply", "2.3 V to 5.5 V (datasheet, Features)"]],
    ["A channel that is switched on has its own pull-ups: each downstream bus needs pull-ups to its own VCC.",
     "All channels are off after reset. Write the channel-select register before you talk to a device behind the mux.",
     "A0-A2 choose the chip's address: two PCA9548As on one bus need different address pins."],
    [ti("pca9548a", "TI PCA9548A datasheet (PDF)")],
    "Scan the bus", "pca9548a_scan", i2c_scan_sketch("PCA9548A on I2C: find its address", "The address comes from A0-A2, from the datasheet.",
                                                  "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), A0-A2 -> GND, RESET -> 5V, VCC -> 5V."),
    expander16(None, ["A0", "A1", "A2"], reset_pin="RESET") + [dict(pin="GND", to=f"{UNO}:GND_1")], ["I2C"], (2.3, 5.5),
    "Pin 1 is A0, then A1, RESET, SD0/SC0 and so on down the left side; GND is pin 12. Right side: SD4/SC4 to SD7/SC7, A2, SCL, SDA, VCC.")

# ---- HT16K33 (Holtek, 20-pin SOP-A 300 mil). Datasheet Pin Assignment drawing: 1 VSS, 2-9 COM0-COM7, 10 ROW7/K8/INT,
#      11 ROW6/K7 ... 17 ROW0/K1, 18 SCL, 19 SDA, 20 VDD (the right side counts upward). 20-pin = 8 ROW lines.
HT_ROWS = [
    (1, "VSS", "VSS", "gnd", ""),
    (2, "COM0_AD", "COM0/AD", "io", "Common output for the LED matrix (active low while displaying). Also the device-address output at power-on and during key scan (datasheet pin description).", {"drives_v": 0}),
    (3, "COM1_KS0", "COM1/KS0", "io", "Common output (active low when displaying). Also key source output during key scan.", {"drives_v": 0}),
    (4, "COM2_KS1", "COM2/KS1", "io", "Common output (active low when displaying). Also key source output during key scan.", {"drives_v": 0}),
    (5, "COM3_KS2", "COM3/KS2", "io", "Common output (active low when displaying). Also key source output during key scan.", {"drives_v": 0}),
    (6, "COM4", "COM4", "io", "Common output, active low when displaying.", {"drives_v": 0}),
    (7, "COM5", "COM5", "io", "Common output, active low when displaying.", {"drives_v": 0}),
    (8, "COM6", "COM6", "io", "Common output, active low when displaying.", {"drives_v": 0}),
    (9, "COM7", "COM7", "io", "Common output, active low when displaying.", {"drives_v": 0}),
    (10, "ROW7_K8_INT", "ROW7/K8/INT", "io", "Row line and key input, and the interrupt output (datasheet pin description).", {"drives_v": 0}),
    (11, "ROW6_K7", "ROW6/K7", "io", "Row line and key input (datasheet pin description).", {"drives_v": 0}),
    (12, "ROW5_K6", "ROW5/K6", "io", "Row line and key input (datasheet pin description).", {"drives_v": 0}),
    (13, "ROW4_K5", "ROW4/K5", "io", "Row line and key input (datasheet pin description).", {"drives_v": 0}),
    (14, "ROW3_K4", "ROW3/K4", "io", "Row line and key input (datasheet pin description).", {"drives_v": 0}),
    (15, "ROW2_K3", "ROW2/K3", "io", "Row line and key input (datasheet pin description).", {"drives_v": 0}),
    (16, "ROW1_K2", "ROW1/K2", "io", "Row line and key input (datasheet pin description).", {"drives_v": 0}),
    (17, "ROW0_K1", "ROW0/K1", "io", "Row line and key input (datasheet pin description).", {"drives_v": 0}),
    (18, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
    (19, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
    (20, "VDD", "VDD", "vcc", "", {"accepts": [4.5, 5.5]}),
]
smd_part(
    "ht16k33", "SOP-20", "HT16K33 LED driver (20-pin SOP, 8 x 8 LEDs)",
    "Drives up to 64 LEDs (8 ROW lines x 8 COM lines in this 20-pin package) over I2C, and scans a key matrix. Uses 4.5 V to 5.5 V. The 24- and 28-pin versions have more ROW lines.",
    HT_ROWS, "HT16K33", 0.9,
    [["Interface", "I2C"], ["Outputs", "8 COM lines and 8 ROW lines in the 20-pin SOP; 12 and 16 ROW lines in the 24- and 28-pin SOPs (datasheet pin assignment)"], ["Supply", "4.5 V to 5.5 V (datasheet Rev. 1.20, Features)"]],
    ["The COM and ROW lines sink or source LED current: never connect them straight to the Uno's pins.",
     "Its key-scan inputs share pins with the display rows. Use the key-scan setup from the datasheet, not the Uno's pins.",
     "It needs 5 V, not 3.3 V: the chip's supply range is 4.5 V to 5.5 V."],
    [S("Holtek HT16K33 datasheet Rev. 1.20 (PDF, copy on SparkFun CDN)", "https://cdn.sparkfun.com/assets/3/f/8/6/2/HT16K33v120.pdf",
       "pin description, 20-pin SOP pin assignment, supply range (features)")],
    "Scan the bus", "ht16k33_scan", i2c_scan_sketch("HT16K33 on I2C: find its address", "The HT16K33 address is set by the chip (see the datasheet's I2C section).",
                                                  "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), VDD -> 5V, VSS -> GND. COM and ROW lines are left open."),
    [dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL"),
     dict(pin="SDA", to=f"{UNO}:5V", via="10 kOhm"), dict(pin="SCL", to=f"{UNO}:5V", via="10 kOhm"),
     dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")],
    ["I2C"], (4.5, 5.5),
    "Pin 1 is VSS, then COM0 to COM7 and ROW7/INT (pin 10) down the left side; the right side counts upward from ROW6/K7 (pin 11) to ROW0/K1 (17), SCL (18), SDA (19) and VDD (20), as in the datasheet's 20 SOP-A drawing.")


# ---- TCA6416A (TI, TSSOP-24 PW): 1 INT, 2 VCCI, 3 RESET, 4-11 P00-P07, 12 GND, 13-20 P10-P17, 21 ADDR, 22 SCL, 23 SDA, 24 VCCP.
smd_part(
    "tca6416a", "TSSOP-24", "TCA6416A I/O expander (16 pins)",
    "Sixteen I/O pins over I2C, with separate supply pins for the I2C side and the port side. Works from 1.65 V to 5.5 V.",
    [(1, "INT", "INT", "out", "Interrupt output, active low. Needs a pull-up to VCCI if used.", {"drives_v": 0}),
     (2, "VCCI", "VCCI", "vcc", "Supply for the I2C interface, 1.65 V to 5.5 V (datasheet, Recommended Operating Conditions).", {"accepts": [1.65, 5.5]}),
     (3, "RESET", "RESET", "in", "Active-low reset. Tie it high for normal use."),
     (4, "P00", "P00", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (5, "P01", "P01", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (6, "P02", "P02", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (7, "P03", "P03", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (8, "P04", "P04", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (9, "P05", "P05", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (10, "P06", "P06", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (11, "P07", "P07", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (12, "GND", "GND", "gnd", ""),
     (13, "P10", "P10", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (14, "P11", "P11", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (15, "P12", "P12", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (16, "P13", "P13", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (17, "P14", "P14", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (18, "P15", "P15", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (19, "P16", "P16", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (20, "P17", "P17", "io", "Port pin: an input or an output, set in the configuration register.", {"drives_v": "vcc"}),
     (21, "ADDR", "ADDR", "in", "Address input. Connect directly to VCCP or GND (datasheet pin description)."),
     (22, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (23, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the example wiring adds 10 kOhm.", {"drives_v": 0}),
     (24, "VCCP", "VCCP", "vcc", "Supply for the port pins, 1.65 V to 5.5 V (datasheet).", {"accepts": [1.65, 5.5]})],
    "TCA6416A", 1.0,
    [["Interface", "I2C, 400 kHz"], ["Ports", "two 8-bit ports P00-P07, P10-P17"], ["Supply", "1.65 V to 5.5 V on VCCI and VCCP (datasheet)"]],
    [TI_EXP_GOTCHA,
     "VCCI runs the I2C side and VCCP runs the port pins. Both are set to 5 V in the example wiring.",
     "The reset pin needs a pull-up when it is not driven."],
    [ti("tca6416a", "TI TCA6416A datasheet (PDF)")],
    "Scan the bus", "tca6416a_scan", i2c_scan_sketch("TCA6416A on I2C: find its address", "Address set by the ADDR pin, from the datasheet.",
                                                  "SDA -> SDA, SCL -> SCL (10 kOhm pull-ups to 5V), ADDR -> GND, RESET -> 5V, VCCI and VCCP -> 5V, GND -> GND."),
    expander16(None, ["ADDR"], reset_pin="RESET") + [dict(pin="VCCI", to=f"{UNO}:5V"), dict(pin="VCCP", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")],
    ["I2C"], (1.65, 5.5),
    "Pin 1 is INT, then VCCI, RESET and P00-P07 down the left side; GND is pin 12, and the right side is P10-P17, ADDR, SCL, SDA, VCCP.")
