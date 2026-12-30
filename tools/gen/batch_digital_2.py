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
     ["Page write", "128 bytes, 5 ms max (datasheet, Features)"], ["Endurance", "more than 1,000,000 erase/write cycles (datasheet, Features)"]],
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
     ["Endurance", "10^14 read/write cycles (datasheet, Features)"], ["Standby current", "3 uA typical (datasheet, Features)"]],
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
