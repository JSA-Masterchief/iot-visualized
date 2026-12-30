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


# ================================================================ batch 2 (run 2 of the digital group)
SMD["SOIC-8"] = (KC / "digital/kicad/SOIC-8_3.9x4.9mm_P1.27mm.kicad_mod", 3.9, 4.9, 1.6, "SOIC-8_3.9x4.9mm_P1.27mm", "Package_SO.pretty/SOIC-8_3.9x4.9mm_P1.27mm.kicad_mod")
MCH_23K = "https://www.farnell.com/datasheets/4016863.pdf"
MCH_25 = "https://ww1.microchip.com/downloads/en/DeviceDoc/21822F.pdf"
MCH_24 = "https://ww1.microchip.com/downloads/en/DeviceDoc/21754M.pdf"
FRAM = "https://www.waveshare.com/w/upload/0/08/FM24CL64B.pdf"
NO_UNO = "The chip is 3.3 V only. Its signals must stay at 3.3 V, so it is not wired to the Uno (5 V logic). Use a 3.3 V board."


def spi_scan_sketch(title, cs_note, instr_note):
    return f'''// {title}
// Read the STATUS register over SPI (instruction 0x05, RDSR, datasheet instruction set).
// {instr_note}
// {cs_note}

#include <SPI.h>

const int CS_PIN = 10;

byte readStatus() {{
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x05);            // RDSR
  byte s = SPI.transfer(0);      // the status byte comes back on the next clock
  digitalWrite(CS_PIN, HIGH);
  return s;
}}

void setup() {{
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  Serial.print("status register: 0x");
  Serial.println(readStatus(), HEX);
  SPI.endTransaction();
}}

void loop() {{}}
'''


def eeprom_rw_sketch(title, addr_hex, note):
    return f'''// {title}
// Write a byte at address 1000 (two address bytes), wait for the write cycle, read it back.
// {note}
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), A0-A2 and WP -> GND, VCC -> 5V, VSS -> GND

#include <Wire.h>

const byte EEPROM_ADDR = {addr_hex};   // 1010 A2 A1 A0 with A0-A2 low

void writeByte(unsigned int addr, byte val) {{
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.write(val);
  Wire.endTransmission();
  delay(5);                       // write cycle time, 5 ms max (datasheet)
}}

byte readByte(unsigned int addr) {{
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.endTransmission();
  Wire.requestFrom(EEPROM_ADDR, (byte)1);
  return Wire.available() ? Wire.read() : 0xFF;
}}

void setup() {{
  Serial.begin(9600);
  Wire.begin();
  writeByte(1000, 77);
  Serial.print("read back: ");
  Serial.println(readByte(1000));   // 77
}}

void loop() {{}}
'''


SPI_UNO = [dict(pin="CS", to=f"{UNO}:D10"), dict(pin="SI", to=f"{UNO}:D11"), dict(pin="SO", to=f"{UNO}:D12"),
           dict(pin="SCK", to=f"{UNO}:D13")]

# ---- 23K256 (Microchip, DIP-8). Pin Function Table / PDIP drawing, DS20002100H (copy bundled in Microchip PCN, Farnell 4016863).
dip_part(
    "23k256", "23K256 SPI SRAM",
    "32 KB (256 Kbit) of fast RAM on SPI. It forgets everything when power is removed. A 3.3 V part: use it with a 3.3 V board.",
    [(1, "CS", "CS", "in", "Chip select, active low. Pull high when another SPI device is on the bus."),
     (2, "SO", "SO", "out", "Serial data out. Tristates when CS is high.", {"drives_v": "vcc"}),
     (3, "NC", "NC", "nc", "No connect. Leave it open."),
     (4, "VSS", "VSS", "gnd", ""),
     (5, "SI", "SI", "in", "Serial data in from the host's MOSI pin."),
     (6, "SCK", "SCK", "in", "Serial clock from the host's SCK pin."),
     (7, "HOLD", "HOLD", "in", "Hold pauses the SPI transfer when low. Tie it high (to VCC) when not used."),
     (8, "VCC", "VCC", "vcc", "", {"accepts": [2.7, 3.6]})],
    "23K256", "-I/P", 8,
    [["Size", "256 Kbit = 32 KB (32,768 x 8) (datasheet, Features)"], ["SPI clock", "20 MHz max (datasheet, Features)"],
     ["STATUS register", "read with 0x05 (RDSR), Table 2-1 instruction set"], ["Temperature", "I: -40 to +85 C, E: -40 to +125 C (Device Selection Table)"]],
    ["It is RAM, not storage: the contents are lost when the power goes off.",
     "2.7 V to 3.6 V only. The 23A256 is 1.5 V to 1.95 V, a different part. " + NO_UNO,
     "CS and HOLD must be held in the right state. A floating CS makes the chip ignore or misread commands."],
    [S("Microchip 23A256/23K256 datasheet DS20002100H (bundled with the 2023 PCN, Farnell copy)", MCH_23K,
       "pin table (PDIP/SOIC/TSSOP), supply range (Device Selection Table), RDSR 0x05 (Table 2-1), 20 MHz")],
    "Read the status register over SPI",
    "sram23k256_rdsr", spi_scan_sketch("23K256 over SPI: read the STATUS register", "Wiring: CS -> D10, SI -> D11, SO -> D12, SCK -> D13, HOLD -> 3.3 V, VCC -> 3.3 V, VSS -> GND. Do not wire to a 5 V Uno.", "The 23K256 is 2.7 V to 3.6 V: run this sketch on a 3.3 V SPI board."),
    [], ["SPI"], (2.7, 3.6),
    "A 256-Kbit SRAM array with a serial SPI interface and a STATUS register that selects byte, page or sequential access.")

# ---- 24LC512 (Microchip, DIP-8). Pin Function Table and package drawing, DS21754M.
dip_part(
    "24lc512", "24LC512 EEPROM",
    "64 KB (512 Kbit) of memory that keeps its contents with the power off, over I2C. The big sibling of the 24LC64 on this site.",
    [(1, "A0", "A0", "in", "Address bit 0. A0, A1 and A2 set the chip's I2C address (0x50 to 0x57). They must be tied to VCC or VSS."),
     (2, "A1", "A1", "in", "Address bit 1."),
     (3, "A2", "A2", "in", "Address bit 2."),
     (4, "VSS", "VSS", "gnd", ""),
     (5, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: 10 kOhm at 100 kHz, 2 kOhm at 400 kHz (datasheet 2.1). The example wiring adds 10 kOhm.", {"drives_v": 0}),
     (6, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC too."),
     (7, "WP", "WP", "in", "Write protect. Tied to VCC blocks writes; tied to VSS allows them (datasheet 2.4)."),
     (8, "VCC", "VCC", "vcc", "", {"accepts": [2.5, 5.5]})],
    "24LC512", "-I/P", 8,
    [["Size", "512 Kbit = 64 KB (64K x 8) (datasheet, Description)"], ["I2C", "100 kHz and 400 kHz (datasheet, Features)"],
     ["Page write", "128 bytes, 5 ms max (datasheet, Features)"], ["Endurance", "More than 1 Million erase/write cycles (datasheet, Features)"]],
    ["A write takes up to 5 ms. Wait before the next one, or poll for an ACK.",
     "The 24LC512 is 2.5 V to 5.5 V. The 24AA512 (1.7 V) and 24FC512 (1 MHz) are separate parts in the same datasheet.",
     "A page write that crosses the 128-byte page boundary wraps around inside the same page."],
    [S("Microchip 24AA512/24LC512/24FC512 datasheet DS21754M", MCH_24,
       "pin function table, supply range (Device Selection Table), I2C speeds, page size, write time")],
    "Write and read back a byte",
    "eeprom512_rw", eeprom_rw_sketch("24LC512 over I2C", "0x50", "Address bytes are 16 bits wide, so the chip is addressed with two bytes."),
    i2c_wiring("SDA", "SCL", ["A0", "A1", "A2", "WP"], [dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]),
    ["I2C"], (2.5, 5.5),
    "A 512-Kbit EEPROM array with an I2C interface and a 128-byte write buffer.")

# ---- 25LC256 (Microchip, DIP-8). Pin Function Table, DS21822F.
dip_part(
    "25lc256", "25LC256 SPI EEPROM",
    "32 KB (256 Kbit) of memory on SPI that keeps its contents with the power off. Fast enough for logging and settings.",
    [(1, "CS", "CS", "in", "Chip select, active low. Pull high when another SPI device is on the bus."),
     (2, "SO", "SO", "out", "Serial data out. Tristates when CS is high.", {"drives_v": "vcc"}),
     (3, "WP", "WP", "in", "Write protect. Low blocks writes to the protected part of the array; tie it high for normal use."),
     (4, "VSS", "VSS", "gnd", ""),
     (5, "SI", "SI", "in", "Serial data in from the host's MOSI pin."),
     (6, "SCK", "SCK", "in", "Serial clock from the host's SCK pin."),
     (7, "HOLD", "HOLD", "in", "Hold pauses the SPI transfer when low. Tie it high when not used."),
     (8, "VCC", "VCC", "vcc", "", {"accepts": [2.5, 5.5]})],
    "25LC256", "-I/P", 8,
    [["Size", "256 Kbit = 32 KB (32,768 x 8) (datasheet, Features)"], ["SPI clock", "10 MHz max (datasheet, Features)"],
     ["Page size", "64 bytes (Device Selection Table)"], ["Write time", "5 ms max (datasheet, Features)"],
     ["STATUS register", "read with 0x05 (RDSR), Table 2-1"]],
    ["The 25LC256 is 2.5 V to 5.5 V. The 25AA256 (1.8 V) is a different part.",
     "Writes take up to 5 ms. Check the write-in-progress bit (WIP) in the STATUS register before the next write.",
     "Tie HOLD and WP high (to VCC) in normal use; a floating HOLD pauses the transfer."],
    [S("Microchip 25AA256/25LC256 datasheet DS21822F", MCH_25,
       "pin function table, supply range (Device Selection Table), 10 MHz, 64-byte page, RDSR 0x05 (Table 2-1)")],
    "Read the status register over SPI",
    "eeprom25lc256_rdsr", spi_scan_sketch("25LC256 over SPI: read the STATUS register", "Wiring: CS -> D10, SI -> D11, SO -> D12, SCK -> D13, HOLD and WP -> 5V, VCC -> 5V, VSS -> GND.", "The 25LC256 is 2.5 V to 5.5 V and works from the Uno's 5 V."),
    SPI_UNO + [dict(pin="HOLD", to=f"{UNO}:5V", tie=True), dict(pin="WP", to=f"{UNO}:5V", tie=True),
               dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")],
    ["SPI"], (2.5, 5.5),
    "A 256-Kbit serial EEPROM array with an SPI interface, block write protection and a HOLD pin.")

# ---- FM24CL64B (Infineon/Ramtron F-RAM, SOIC-8). Pin Configuration and Pin Names, Rev 1.2.
smd_part(
    "fm24cl64b", "SOIC-8", "FM24CL64B F-RAM (64 Kbit, I2C)",
    "64 Kbit of nonvolatile F-RAM over I2C. It writes at bus speed with no write delay, and it is a 3.3 V part.",
    [(1, "A0", "A0", "in", "Device select address bit 0. Tie it to VDD or VSS."),
     (2, "A1", "A1", "in", "Device select address bit 1."),
     (3, "A2", "A2", "in", "Device select address bit 2."),
     (4, "VSS", "VSS", "gnd", "Ground."),
     (5, "SDA", "SDA", "io", "Serial data/address, open drain. Needs a pull-up to VDD.", {"drives_v": 0}),
     (6, "SCL", "SCL", "in", "Serial clock. Needs a pull-up to VDD."),
     (7, "WP", "WP", "in", "Write protect. High protects the whole memory; low allows writes. Pulled down inside the chip when open."),
     (8, "VDD", "VDD", "vcc", "", {"accepts": [2.7, 3.6]})],
    "FM24CL64B", 0.5,
    [["Size", "64 Kbit = 8,192 x 8 (datasheet, Features)"], ["Bus", "I2C, up to 1 MHz (datasheet, Features)"],
     ["Endurance", "1014 read/write cycles (datasheet, Features)"], ["Standby current", "3 µA (typ.) (datasheet, Features)"]],
    ["It is 2.7 V to 3.6 V only. " + NO_UNO,
     "There is no write delay: each write is done at bus speed, so there is no need to poll for an ACK after a write.",
     "The 'G' and 'DG' suffixes are different packages (SOIC-8 and TDFN-8). The pins are the same."],
    [S("Ramtron (Infineon) FM24CL64B datasheet Rev. 1.2, Feb 2011 (Waveshare copy)", FRAM,
       "pin configuration (SOIC-8), pin names, VDD range (Features and DC characteristics)")],
    "Scan the bus",
    "fm24cl64b_scan", i2c_scan_sketch("FM24CL64B on I2C: find its address", "The address is 1010 A2 A1 A0, so with A0-A2 low it answers at 0x50.",
                                      "SDA and SCL to a 3.3 V board with 4.7 kOhm pull-ups to 3.3 V; A0-A2 and WP -> GND; VDD -> 3.3 V."),
    [], ["I2C"], (2.7, 3.6),
    "Pin 1 is A0, then A1, A2, VSS and SDA, SCL, WP and VDD down the right side (top view).")


# ---- Winbond W25Q SPI NOR flash, SOIC-8 208-mil (Package Code SS / S). Pin Assignments Figure 1a and Pin Description 3.3, all three parts.
W25_ROWS = [(1, "CS", "/CS", "in", "Chip select, active low. Pull high when another SPI device is on the bus."),
            (2, "DO", "DO (IO1)", "io", "Data out in standard SPI (IO1 in dual and quad modes).", {"drives_v": "vcc"}),
            (3, "WP", "/WP (IO2)", "io", "Write protect, active low (IO2 in quad mode). Tie it high (to VCC) when not used.", {"drives_v": "vcc"}),
            (4, "GND", "GND", "gnd", ""),
            (5, "DI", "DI (IO0)", "in", "Data in from the host's MOSI pin (IO0 in dual and quad modes)."),
            (6, "CLK", "CLK", "in", "Serial clock from the host's SCK pin."),
            (7, "HOLD", "/HOLD or /RESET (IO3)", "in", "Hold pauses the SPI transfer when low (or reset in some modes). Tie it high (to VCC) when not used."),
            (8, "VCC", "VCC", "vcc", "", {"accepts": [2.7, 3.6]})]


def w25_sketch(part, jedec, mf_dev):
    return f'''// {part} over SPI: read the JEDEC ID (opcode 0x9F). The datasheet's Device ID table gives {mf_dev}.
// Expect manufacturer EF (Winbond) and device ID {jedec}. This part is 3.3 V only.
// Wiring (3.3 V board): /CS -> pin 10, DI -> MOSI, DO -> MISO, CLK -> SCK, /WP and /HOLD -> 3.3 V, VCC -> 3.3 V, GND -> GND.

#include <SPI.h>

const int CS_PIN = 10;

void setup() {{
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x9F);                 // JEDEC ID
  byte mfr = SPI.transfer(0);         // manufacturer, EF = Winbond
  byte memType = SPI.transfer(0);     // 0x40 for the JV family
  byte capacity = SPI.transfer(0);    // density code
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  Serial.print("ID: ");
  Serial.print(mfr, HEX); Serial.print(" ");
  Serial.print(memType, HEX); Serial.print(" ");
  Serial.println(capacity, HEX);
}}

void loop() {{}}
'''


def w25_part(cid, part, size_txt, pages_txt, mbit_txt, jedec, mf_dev, pid_txt, src_url, src_label, specs_extra):
    smd_part(
        cid, "SOIC-8", f"{part} serial NOR flash ({mbit_txt})",
        f"{mbit_txt} of Winbond SPI NOR flash: {size_txt} for code and data that stays put with the power off. A 3.3 V part.",
        W25_ROWS, part, 0.6,
        [["Size", f"{mbit_txt} = {size_txt} (datasheet, General Description)"], ["Array", pages_txt],
         ["SPI clock", "133MHz (datasheet, Features)"], ["JEDEC ID", f"EFh, device {jedec} (datasheet, Device ID table)"]] + specs_extra,
        ["Erase before write: a page can only be programmed from 1 to 0. Erase a sector (4 KB) or a block first.",
         "It is 2.7 V to 3.6 V only. " + NO_UNO,
         "/WP and /HOLD (pins 3 and 7) float to the wrong state if left open on some boards: tie them high in normal use."],
        [S(src_label, src_url, "pin assignments (Figure 1a), pin description table, supply range, JEDEC ID table")],
        "Read the JEDEC ID", f"{cid}_id", w25_sketch(part, jedec, mf_dev),
        [], ["SPI"], (2.7, 3.6),
        f"{part}: 8-pin SOIC 208-mil. Pin 1 is /CS, with the pins counting down the left side (DO, /WP, GND), and back up the right side (VCC, /HOLD, CLK, DI).")


w25_part("w25q32", "W25Q32JV", "4 MB", "16,384 programmable pages of 256-bytes each (datasheet, General Description)",
         "32M-bit", "4016h", "device ID 16h", "", "https://store.comet.bg/download-file.php?id=23239",
         "Winbond W25Q32JV datasheet, Revision I, May 2021 (comet.bg copy)", [["Page program", "256 bytes (datasheet, General Description)"]])
w25_part("w25q64", "W25Q64JV", "8 MB", "32,768 programmable pages of 256-bytes each (datasheet, General Description)",
         "64M-bit", "4017h", "device ID 17h", "", "https://cdn-shop.adafruit.com/product-files/5678/5678_ds.pdf",
         "Winbond W25Q64JV datasheet, Revision I, Nov 2017 (Adafruit copy)", [["Page program", "256 bytes (datasheet, General Description)"]])
w25_part("w25q128", "W25Q128JV", "16 MB", "65,536 programmable pages of 256-bytes each (datasheet, General Description)",
         "128M-bit", "4018h", "device ID 17h", "", "https://cdn.sparkfun.com/assets/7/2/4/9/e/w25q128jv.pdf",
         "Winbond W25Q128JV datasheet, Revision F, March 2018 (SparkFun copy)", [["Page program", "256 bytes (datasheet, General Description)"]])


# ---- MCP23S08 (Microchip, DIP-18, SPI). Package Types (Continued) PDIP/SOIC drawing, DS20001919G (MCP23008/MCP23S08).
SPI_IO_SPEC = "1.8 V to 5.5 V (SPI at 5 MHz); 2.7 V to 5.5 V (SPI at 10 MHz) (datasheet, Features)"
MCP23S08_SRC = "https://www.farnell.com/datasheets/3760863.pdf"
dip_part(
    "mcp23s08", "MCP23S08 I/O expander (SPI)",
    "Eight more I/O pins on SPI. The SPI sibling of the MCP23008, for when the bus is SPI and the Uno's I2C pins are busy.",
    [(1, "SCK", "SCK", "in", "SPI clock from the host's SCK pin."),
     (2, "SI", "SI", "in", "SPI data in from the host's MOSI pin."),
     (3, "SO", "SO", "out", "SPI data out to the host's MISO pin. Tristates when CS is high.", {"drives_v": "vcc"}),
     (4, "A1", "A1", "in", "Hardware address bit 1. Tie it to VDD or VSS."),
     (5, "A0", "A0", "in", "Hardware address bit 0. Tie it to VDD or VSS."),
     (6, "RESET", "RESET", "in", "Active-low reset. Tie it high (to VDD) for normal use."),
     (7, "CS", "CS", "in", "Chip select, active low. Pull it high when another SPI device uses the bus."),
     (8, "INT", "INT", "out", "Interrupt output, active high or active low or open drain (set in the chip's registers). Leave open if not used.", {"drives_v": 0}),
     (9, "VSS", "VSS", "gnd", ""),
     (10, "GP0", "GP0", "io", "Bidirectional I/O. Set it as an input or output with IODIR.", {"drives_v": "vcc"}),
     (11, "GP1", "GP1", "io", "Bidirectional I/O.", {"drives_v": "vcc"}),
     (12, "GP2", "GP2", "io", "Bidirectional I/O.", {"drives_v": "vcc"}),
     (13, "GP3", "GP3", "io", "Bidirectional I/O.", {"drives_v": "vcc"}),
     (14, "GP4", "GP4", "io", "Bidirectional I/O.", {"drives_v": "vcc"}),
     (15, "GP5", "GP5", "io", "Bidirectional I/O.", {"drives_v": "vcc"}),
     (16, "GP6", "GP6", "io", "Bidirectional I/O.", {"drives_v": "vcc"}),
     (17, "GP7", "GP7", "io", "Bidirectional I/O.", {"drives_v": "vcc"}),
     (18, "VDD", "VDD", "vcc", "", {"accepts": [1.8, 5.5]})],
    "MCP23S08", "-P", 18,
    [["Interface", "SPI, mode 0 and mode 3 (datasheet, Features)"], ["Supply", SPI_IO_SPEC],
     ["IODIR register", "address 0x00 (datasheet register map)"], ["Opcode", "0100 A1 A0 R/W (SPI write 0x40, read 0x41 with A1 = A0 = 0)"]],
    ["It is a register setting: at power-up every GP pin is an input. Set IODIR before you use the pins as outputs.",
     "A1 and A0 must be tied to VDD or VSS. With the hardware address enable off, the chip answers to address 0.",
     "The Uno's 5 V SPI signals are fine: the chip accepts 1.8 V to 5.5 V on VDD."],
    [S("Microchip MCP23008/MCP23S08 datasheet DS20001919G (Farnell copy)", MCP23S08_SRC,
       "Package Types (PDIP/SOIC pin drawing), supply range (Features), SPI speeds, IODIR address 0x00")],
    "Set IODIR over SPI",
    "mcp23s08_iodir", '''// MCP23S08 over SPI: write IODIR (register 0x00) and read it back.
// Opcode: 0100 A1 A0 R/W. With A1 = A0 = 0, a write is 0x40 and a read is 0x41.
// Wiring: SCK -> D13, SI -> D11, SO -> D12, CS -> D10, RESET -> 5V, A0 and A1 -> GND, VDD -> 5V, VSS -> GND.

#include <SPI.h>

const int CS_PIN = 10;

void writeReg(byte reg, byte val) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x40);     // write, device address 0
  SPI.transfer(reg);
  SPI.transfer(val);
  digitalWrite(CS_PIN, HIGH);
}

byte readReg(byte reg) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x41);     // read, device address 0
  SPI.transfer(reg);
  byte v = SPI.transfer(0);
  digitalWrite(CS_PIN, HIGH);
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  writeReg(0x00, 0xF0);                 // IODIR: GP0-GP3 outputs, GP4-GP7 inputs
  Serial.print("IODIR = 0x");
  Serial.println(readReg(0x00), HEX);   // expect f0
  SPI.endTransaction();
}

void loop() {}
''',
    [dict(pin="SCK", to=f"{UNO}:D13"), dict(pin="SI", to=f"{UNO}:D11"), dict(pin="SO", to=f"{UNO}:D12"),
     dict(pin="CS", to=f"{UNO}:D10"), dict(pin="RESET", to=f"{UNO}:5V", tie=True),
     dict(pin="A0", to=f"{UNO}:GND_2", tie=True), dict(pin="A1", to=f"{UNO}:GND_2", tie=True),
     dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")],
    ["SPI"], (1.8, 5.5),
    "Pin 1 is SCK, then SI, SO, A1, A0, RESET, CS and INT down the left side; VSS is pin 9, and the right side counts up from GP0 (pin 10) to GP7 (17) and VDD (18).")


# ---- MCP23S17 (Microchip, SPDIP-28 300 mil, SPI). Package Types drawing, DS20001952C (the SOIC/SPDIP column).
dip_part(
    "mcp23s17", "MCP23S17 I/O expander (16 pins, SPI)",
    "Sixteen I/O pins on SPI, in two 8-bit ports (GPA and GPB), with two interrupt outputs. The SPI sibling of the MCP23017.",
    [(1, "GPB0", "GPB0", "io", "Port B bit 0: an input or an output, set with IODIRB.", {"drives_v": "vcc"}),
     (2, "GPB1", "GPB1", "io", "Port B bit 1.", {"drives_v": "vcc"}),
     (3, "GPB2", "GPB2", "io", "Port B bit 2.", {"drives_v": "vcc"}),
     (4, "GPB3", "GPB3", "io", "Port B bit 3.", {"drives_v": "vcc"}),
     (5, "GPB4", "GPB4", "io", "Port B bit 4.", {"drives_v": "vcc"}),
     (6, "GPB5", "GPB5", "io", "Port B bit 5.", {"drives_v": "vcc"}),
     (7, "GPB6", "GPB6", "io", "Port B bit 6.", {"drives_v": "vcc"}),
     (8, "GPB7", "GPB7", "io", "Port B bit 7.", {"drives_v": "vcc"}),
     (9, "VDD", "VDD", "vcc", "", {"accepts": [1.8, 5.5]}),
     (10, "VSS", "VSS", "gnd", ""),
     (11, "CS", "CS", "in", "Chip select, active low. Pull it high when another SPI device uses the bus."),
     (12, "SCK", "SCK", "in", "SPI clock from the host's SCK pin."),
     (13, "SI", "SI", "in", "SPI data in from the host's MOSI pin."),
     (14, "SO", "SO", "out", "SPI data out to the host's MISO pin. Tristates when CS is high.", {"drives_v": "vcc"}),
     (15, "A0", "A0", "in", "Hardware address bit 0 (used only when the HAEN bit is set)."),
     (16, "A1", "A1", "in", "Hardware address bit 1 (used only when HAEN is set)."),
     (17, "A2", "A2", "in", "Hardware address bit 2 (used only when HAEN is set)."),
     (18, "RESET", "RESET", "in", "Active-low reset. Tie it high (to VDD) for normal use."),
     (19, "INTB", "INTB", "out", "Interrupt output for port B. Active high, active low or open drain (set in IOCON). Leave open if not used.", {"drives_v": 0}),
     (20, "INTA", "INTA", "out", "Interrupt output for port A. Active high, active low or open drain (set in IOCON). Leave open if not used.", {"drives_v": 0}),
     (21, "GPA0", "GPA0", "io", "Port A bit 0: an input or an output, set with IODIRA.", {"drives_v": "vcc"}),
     (22, "GPA1", "GPA1", "io", "Port A bit 1.", {"drives_v": "vcc"}),
     (23, "GPA2", "GPA2", "io", "Port A bit 2.", {"drives_v": "vcc"}),
     (24, "GPA3", "GPA3", "io", "Port A bit 3.", {"drives_v": "vcc"}),
     (25, "GPA4", "GPA4", "io", "Port A bit 4.", {"drives_v": "vcc"}),
     (26, "GPA5", "GPA5", "io", "Port A bit 5.", {"drives_v": "vcc"}),
     (27, "GPA6", "GPA6", "io", "Port A bit 6.", {"drives_v": "vcc"}),
     (28, "GPA7", "GPA7", "io", "Port A bit 7.", {"drives_v": "vcc"})],
    "MCP23S17", "-SP", 28,
    [["Interface", "SPI, up to 10 MHz (datasheet, Features)"], ["Supply", "1.8 V to 5.5 V @ -40 C to +85 C; 2.7 V to 5.5 V @ -40 C to +85 C; 4.5 V to 5.5 V @ -40 C to +125 C (datasheet, Features)"],
     ["Ports", "two 8-bit ports, GPA0-GPA7 and GPB0-GPB7 (datasheet, Features)"], ["Opcode", "0100 A2 A1 A0 R/W (SPI write 0x40, read 0x41 with the address pins low)"]],
    ["Each port has its own direction register (IODIRA and IODIRB). All pins power up as inputs, so set the direction before you drive a pin.",
     "The Uno's 5 V SPI works: the chip accepts 1.8 V to 5.5 V on VDD. Use 5 V so that the 4.5 V to 5.5 V range at +125 C is met.",
     "The MCP23017 (I2C) has the same register map. Do not mix the two on one bus: a SPI part does not answer on I2C."],
    [S("Microchip MCP23017/MCP23S17 datasheet DS20001952C (16-Bit I/O Expander with Serial Interface)", "https://ww1.microchip.com/downloads/en/DeviceDoc/20001952C.pdf",
       "Package Types drawing (SPDIP/SOIC pin numbers), operating voltage (Features), SPI speed, opcode (SPI section)")],
    "Set IODIRA over SPI",
    "mcp23s17_iodira", '''// MCP23S17 over SPI: write IODIRA (register 0x00) and read it back.
// Opcode: 0100 A2 A1 A0 R/W. With the address pins at GND, a write is 0x40 and a read is 0x41.
// Wiring: SCK -> D13, SI -> D11, SO -> D12, CS -> D10, RESET -> 5V, A0-A2 -> GND, VDD -> 5V, VSS -> GND.

#include <SPI.h>

const int CS_PIN = 10;

void writeReg(byte reg, byte val) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x40);     // write, device address 0
  SPI.transfer(reg);
  SPI.transfer(val);
  digitalWrite(CS_PIN, HIGH);
}

byte readReg(byte reg) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x41);     // read, device address 0
  SPI.transfer(reg);
  byte v = SPI.transfer(0);
  digitalWrite(CS_PIN, HIGH);
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  writeReg(0x00, 0x0F);                 // IODIRA: GPA0-GPA3 outputs, GPA4-GPA7 inputs
  Serial.print("IODIRA = 0x");
  Serial.println(readReg(0x00), HEX);   // expect f
  SPI.endTransaction();
}

void loop() {}
''',
    [dict(pin="SCK", to=f"{UNO}:D13"), dict(pin="SI", to=f"{UNO}:D11"), dict(pin="SO", to=f"{UNO}:D12"),
     dict(pin="CS", to=f"{UNO}:D10"), dict(pin="RESET", to=f"{UNO}:5V", tie=True),
     dict(pin="A0", to=f"{UNO}:GND_2", tie=True), dict(pin="A1", to=f"{UNO}:GND_2", tie=True), dict(pin="A2", to=f"{UNO}:GND_2", tie=True),
     dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")],
    ["SPI"], (1.8, 5.5),
    "Pin 1 is GPB0, down the left side to SO (pin 14); the right side counts up from A0 (15) through INTA (20) to GPA7 (28), opposite pin 1.")


# ================================================================ RTCs (SO-8 and I2C)
def rtc_sketch(part, addr, note, extra=""):
    return f'''// {part} over I2C: read the seconds register and print the time-of-second in BCD.
// Address {addr} (7-bit). The seconds register is at {note}.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), VCC -> 5V, GND -> GND. Needs a 32.768 kHz crystal on the X/OSC pins.

#include <Wire.h>

const byte RTC_ADDR = {addr};

byte bcdToDec(byte b) {{
  return (b >> 4) * 10 + (b & 0x0F);
}}

void setup() {{
  Serial.begin(9600);
  Wire.begin();
  Wire.beginTransmission(RTC_ADDR);
  Wire.write(0x{note.split()[0][2:] if note.startswith('0x') else '02'});   // seconds register
  Wire.endTransmission(false);
  Wire.requestFrom(RTC_ADDR, (byte)1);
  byte raw = Wire.available() ? Wire.read() : 0;
  Serial.print("seconds: ");
  Serial.println(bcdToDec(raw & 0x7F));   // mask the flag bit
{extra}}}

void loop() {{}}
'''


PCF_SRC = "https://people.ece.cornell.edu/land/courses/ece4760/FinalProjects/s2012/aab85_tz54/aab85_tz54/datasheets/PCF8563.pdf"
MCP7940_SRC = "https://ww1.microchip.com/downloads/en/DeviceDoc/20005010H.pdf"
MCP79410_SRC = "https://forge.codesys.com/drv/mcp7941x/code/3/tree//trunk/datasheet/MCP7941x.pdf?format=raw"
RTC_XTAL = "The chip needs a 32.768 kHz crystal across its oscillator pins: the example wiring leaves them open, so the clock does not run without one."

smd_part(
    "pcf8563", "SOIC-8", "PCF8563 real-time clock/calendar",
    "A real-time clock and calendar on I2C. It counts seconds to years and keeps time with a coin cell or a battery on VDD.",
    [(1, "OSCI", "OSCI", "in", "Oscillator input. Connect a 32.768 kHz crystal between OSCI and OSCO; the load capacitors are inside the chip."),
     (2, "OSCO", "OSCO", "out", "Oscillator output. The other side of the 32.768 kHz crystal.", {"drives_v": 0}),
     (3, "INT", "INT", "out", "Interrupt output, open drain, active low. Needs a pull-up to VDD if used.", {"drives_v": 0}),
     (4, "VSS", "VSS", "gnd", "Ground."),
     (5, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VDD.", {"drives_v": 0}),
     (6, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VDD."),
     (7, "CLKOUT", "CLKOUT", "out", "Programmable clock output, open drain. Leave open if not used.", {"drives_v": 0}),
     (8, "VDD", "VDD", "vcc", "", {"accepts": [1.8, 5.5]})],
    "PCF8563", 0.55,
    [["Clock", "1.0 V to 5.5 V at room temperature (datasheet, Features)"], ["I2C", "400 kHz at VDD = 1.8 V to 5.5 V (datasheet, Features)"],
     ["Backup current", "typical 0.25 A at VDD = 3.0 V (datasheet, Features)"], ["I2C address", "read A3h, write A2h (datasheet, General description)"]],
    [RTC_XTAL, "The I2C pull-ups go to VDD, not to a different supply. Use 5 V on the Uno.",
     "The seconds register has a VL flag in bit 7 (voltage low). Mask it off before you read the time."],
    [S("NXP PCF8563 datasheet Rev. 10, 3 April 2012 (Cornell copy)", PCF_SRC,
       "Pinning (DIP8/SO8 pin order, section 7.1), Table 3 pin description, supply (Features), I2C address (General description), VL_seconds (02h)")],
    "Read the seconds", "pcf8563_seconds", rtc_sketch("PCF8563", "0x51", "0x02"),
    i2c_wiring("SDA", "SCL", [], [dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]),
    ["I2C"], (1.8, 5.5),
    "Pin 1 is OSCI and pin 4 is VSS on the left; the right side counts up from VDD (pin 8) with SCL, SDA, and CLKOUT and INT near the bottom, as in the DIP8/SO8 drawing.")

smd_part(
    "mcp7940n", "SOIC-8", "MCP7940N real-time clock/calendar (SRAM)",
    "A battery-backed real-time clock on I2C with 64 bytes of battery-backed SRAM and two alarms. A 1.8 V to 5.5 V part.",
    [(1, "X1", "X1", "in", "Crystal pin. Connect a 32.768 kHz tuning-fork crystal between X1 and X2 (6 to 9 pF crystals)."),
     (2, "X2", "X2", "out", "Crystal pin. The other side of the 32.768 kHz crystal.", {"drives_v": 0}),
     (3, "VBAT", "VBAT", "vcc", "Backup supply input, 1.3 V to 5.5 V (datasheet, Low-Power Features). Connect a backup cell or leave open for no backup.", {"accepts": [1.3, 5.5]}),
     (4, "VSS", "VSS", "gnd", "Ground."),
     (5, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC.", {"drives_v": 0}),
     (6, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (7, "MFP", "MFP", "out", "Multi-function output, open drain: alarm, square-wave clock or general-purpose output. Needs a pull-up if used.", {"drives_v": 0}),
     (8, "VCC", "VCC", "vcc", "", {"accepts": [1.8, 5.5]})],
    "MCP7940N", 0.5,
    [["Operating voltage", "1.8 V to 5.5 V (datasheet, Low-Power Features)"], ["Backup voltage", "1.3 V to 5.5 V (datasheet, Low-Power Features)"],
     ["I2C clock", "up to 400 kHz (datasheet, Operating Ranges)"], ["SRAM", "64-byte battery-backed SRAM (datasheet, User Memory)"],
     ["Control byte", "1101111X: write 0xDE, read 0xDF (datasheet, Device Addressing)"]],
    [RTC_XTAL, "The clock runs from its crystal, and the ST bit in RTCSEC (bit 7) must be set to start it on a new chip.",
     "The control byte is 0xDE/0xDF, and the SRAM and the RTC registers share one address space."],
    [S("Microchip MCP7940N datasheet DS20005010H (2011-2019)", MCP7940_SRC,
       "pin layout (SOIC/MSOP/TSSOP package types, page 1), operating and backup voltage (page 1), I2C control byte (page 10-11), RTCSEC register at 0x00")],
    "Read the seconds", "mcp7940n_seconds", rtc_sketch("MCP7940N", "0x6F", "0x00", "  // the ST bit (bit 7) must be set to run the clock\n"),
    i2c_wiring("SDA", "SCL", [], [dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]),
    ["I2C"], (1.8, 5.5),
    "Pin 1 is X1 and pin 4 is VSS on the left side; the right side counts up from VCC (pin 8) to SDA, SCL and MFP.")

smd_part(
    "mcp79410", "SOIC-8", "MCP79410 real-time clock with SRAM and EEPROM",
    "The MCP7940N clock plus 64 bytes of SRAM, a 1 Kbit EEPROM and a 64-bit unique ID, on one I2C bus.",
    [(1, "X1", "X1", "in", "Crystal pin. Connect a 32.768 kHz crystal between X1 and X2."),
     (2, "X2", "X2", "out", "Crystal pin. The other side of the 32.768 kHz crystal.", {"drives_v": 0}),
     (3, "VBAT", "VBAT", "vcc", "Backup supply input (battery). Connect a backup cell, or leave it open if no backup is needed.", {"accepts": [1.3, 5.5]}),
     (4, "VSS", "VSS", "gnd", "Ground."),
     (5, "SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC.", {"drives_v": 0}),
     (6, "SCL", "SCL", "in", "I2C clock. Needs a pull-up to VCC."),
     (7, "MFP", "MFP", "out", "Multi-function output, open drain. Needs a pull-up if used.", {"drives_v": 0}),
     (8, "VCC", "VCC", "vcc", "", {"accepts": [1.8, 5.5]})],
    "MCP79410", 0.5,
    [["Operating voltage", "1.8 V to 5.5 V on VCC (datasheet, General Description)"], ["Backup voltage", "1.3 V to 5.5 V (datasheet, General Description)"],
     ["EEPROM", "1 Kbit (128 x 8), 8 bytes per page (datasheet, Features)"], ["Control bytes", "RTCC 1101111X (0xDE/0xDF); EEPROM 1010111X (0xAE/0xAF) (datasheet, device addressing)"]],
    [RTC_XTAL, "The EEPROM and the RTC are separate control bytes: 0xAE/0xAF for the EEPROM, 0xDE/0xDF for the clock and SRAM.",
     "The 64-bit unique ID is in a protected area; the MCP79411 and MCP79412 are the same chip with the ID preset."],
    [S("Microchip MCP79410/MCP79411/MCP79412 datasheet DS22266D (2010-2011, codesys copy)", MCP79410_SRC,
       "pin layout (Package Types, page 1), supply and backup range (page 1), EEPROM size (Features), control bytes (page 9)")],
    "Read the seconds", "mcp79410_seconds", rtc_sketch("MCP79410", "0x6F", "0x00", "  // the ST bit (bit 7) must be set to run the clock\n"),
    i2c_wiring("SDA", "SCL", [], [dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")]),
    ["I2C"], (1.8, 5.5),
    "Pin 1 is X1 and pin 4 is VSS on the left side; the right side counts up from VCC (pin 8) to SDA, SCL and MFP.")
