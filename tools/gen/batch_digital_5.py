"""Batch digital_5: Microchip 24LC01B, 24LC02B, 24LC04B, 24LC08B, 24LC16B, 24LC32A (DIP-8).
Pin numbers: Table 2-1 PIN FUNCTION TABLE (PDIP column) and the Package Types drawing of each datasheet (page 1 and 5)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_analog_5 as ba
from batch_analog_5 import P, W, S, ic, UNO
from batch_digital_3 import i2c_wiring

MCH = ba.MCH

SK_1BYTE = '''// {title}
// Write one byte at address 100 and read it back. This chip has a 1-byte word address
// {addrnote}
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), WP -> GND, VCC -> 5V, VSS -> GND

#include <Wire.h>

const byte BASE = 0x50;   // control code 1010, then the block/address bits

void writeByte(unsigned int addr, byte val) {{
  Wire.beginTransmission((uint8_t)(BASE | ((addr >> 8) & {blockmask})));
  Wire.write(addr & 0xFF);
  Wire.write(val);
  Wire.endTransmission();
  delay(6);               // write cycle: wait it out (3 ms typical, 5 ms max)
}}

byte readByte(unsigned int addr) {{
  Wire.beginTransmission((uint8_t)(BASE | ((addr >> 8) & {blockmask})));
  Wire.write(addr & 0xFF);
  Wire.endTransmission();
  Wire.requestFrom((byte)(BASE | ((addr >> 8) & {blockmask})), (byte)1);
  return Wire.available() ? Wire.read() : 0xFF;
}}

void setup() {{
  Serial.begin(9600);
  Wire.begin();
  writeByte(100, 42);
  Serial.print("read back: ");
  Serial.println(readByte(100));   // 42
}}

void loop() {{}}
'''

SK_32A = '''// 24LC32A over I2C: write a byte at address 1000 (two address bytes) and read it back.
// Wiring: SDA -> A4, SCL -> A5 (10 kOhm pull-ups to 5V), A0-A2 and WP -> GND, VCC -> 5V, VSS -> GND

#include <Wire.h>

const byte EEPROM_ADDR = 0x50;   // 1010 A2 A1 A0 with A0-A2 low

void writeByte(unsigned int addr, byte val) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.write(val);
  Wire.endTransmission();
  delay(6);                       // 5 ms max write cycle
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
'''


def pins(addr_used):
    a = "Chip address input. Tie it to VCC or VSS (the 24LC32A compares it with the slave address)." if addr_used else \
        "Not used inside the chip (datasheet): it may be left open or tied to VSS or VCC."
    kind = "sig_in" if addr_used else "nc"
    out = [P(i + 1, f"A{i}", f"A{i}", kind, a) for i in range(3)]
    out += [P(4, "VSS", "VSS", "gnd", "Ground."),
            P(5, "SDA", "SDA", "io", "Serial address and data, open drain. Needs a pull-up to VCC: 10 kOhm at 100 kHz, 2 kOhm at 400 kHz (datasheet 2.2).", drives_v=0),
            P(6, "SCL", "SCL", "sig_in", "Serial clock. Needs a pull-up to VCC too."),
            P(7, "WP", "WP", "sig_in", "Write protect. It must be tied to VSS (writes allowed) or VCC (writes blocked, reads still work)."),
            P(8, "VCC", "VCC", "power", "Supply, 2.5 V to 5.5 V for the 24LC part (datasheet device selection table). Put 100 nF close to it.", accepts=[2.5, 5.5])]
    return out


def part_def(cid, name, kbit, size_txt, org, page, wtime, wspec, doc, doc_no, blocks, note, sketch, sname, addr_used=False):
    wiring = i2c_wiring("SDA", "SCL", ["WP"] + (["A0", "A1", "A2"] if addr_used else []),
                        [dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")])
    ic(cid, f"{name} {kbit} I2C EEPROM", "DIP-8", pins(addr_used), name, "Microchip",
       f"{size_txt} of memory that keeps its contents with the power off, over I2C. 2.5 V to 5.5 V, so it runs from a 5 V Uno. {note}",
       [["Size", f"{kbit} = {size_txt} ({org}) (datasheet, description)"], ["Supply", "2.5 V to 5.5 V for the 24LC part (datasheet device selection table)"],
        ["I2C", "100 kHz and 400 kHz (datasheet features)"], ["Page write", f"{page} bytes (datasheet features)"],
        ["Write time", wspec or wtime], ["Endurance", "More than 1 Million erase/write cycles (datasheet features)"]],
       [blocks,
        "A write takes a few milliseconds. Wait or poll for an ACK before the next write, and keep a page write inside one page: a write that crosses the page boundary wraps around.",
        "WP must be tied to VSS or VCC, not left open. Tied to VCC it blocks all writes.",
        "The 24AA variant in the same datasheet runs from 1.7 V and has the same pins. This model is the 24LC part, 2.5 V minimum."],
       [S(f"Microchip {doc} datasheet {doc_no}", MCH + doc_no + ".pdf", "Package Types drawing and Table 2-1 pin function table (PDIP column), supply range (device selection table), features")],
       "Write and read back a byte", sname, sketch,
       "A serial EEPROM array with an I2C interface, page latches and a write-protect pin.", interfaces=("I2C",), wiring=wiring,
       note=f"Pin numbers are the PDIP column of the pin function table ({doc_no}).")


def run():
    s = lambda t, a, m: SK_1BYTE.format(title=t, addrnote=a, blockmask=m)
    part_def("24lc01b", "24LC01B", "1 Kbit", "128 bytes", "128 x 8", 8, "3 ms page write time, typical (datasheet features)", None,
             "24AA01/24LC01B", "21711J", "A0 to A2 are not connected inside this chip: you cannot choose its address with them. It always answers at 0x50, so two of them cannot share one bus.",
             "The smallest of the family.", s("24LC01B over I2C", "(7 bits, 0 to 127), so the high bits of the control byte are not used.", "0x00"), "eeprom24lc01b_rw")
    part_def("24lc02b", "24LC02B", "2 Kbit", "256 bytes", "256 x 8", 8, "3 ms page write time, typical (datasheet features)", None,
             "24AA02/24LC02B", "21709J", "A0 to A2 are not connected inside this chip: it always answers at 0x50 and two of them cannot share one bus.",
             "A common size on RAM modules and old boards (SPD chips).", s("24LC02B over I2C", "(256 bytes).", "0x00"), "eeprom24lc02b_rw")
    part_def("24lc04b", "24LC04B", "4 Kbit", "512 bytes", "two blocks of 256 x 8", 16, "3 ms page write time, typical (datasheet features)", None,
             "24AA04/24LC04B", "21708K", "The array is two 256-byte blocks. Address bit 8 goes into bit 0 of the control byte, so the chip answers at both 0x50 and 0x51. A0 to A2 are not used.",
             "Needs the control byte's block bit for the upper half.", s("24LC04B over I2C", "plus one block bit B0 in the control byte (addresses 0x50 and 0x51).", "0x01"), "eeprom24lc04b_rw")
    part_def("24lc08b", "24LC08B", "8 Kbit", "1,024 bytes", "four blocks of 256 x 8", 16, "3 ms page write time, typical (datasheet features)", None,
             "24AA08/24LC08B", "21710K", "The array is four 256-byte blocks selected by two block bits in the control byte, so the chip answers at 0x50 to 0x53. A0 to A2 are not used.",
             "Uses four I2C addresses.", s("24LC08B over I2C", "plus two block bits B1 B0 in the control byte (addresses 0x50 to 0x53).", "0x03"), "eeprom24lc08b_rw")
    part_def("24lc16b", "24LC16B", "16 Kbit", "2,048 bytes", "eight blocks of 256 x 8", 16, "5 ms page write time, max (datasheet features)", None,
             "24AA16/24LC16B", "21703L", "The array is eight 256-byte blocks selected by three block bits, so the chip answers at 0x50 to 0x57 and uses the whole 0x50 range on its own. A0 to A2 are not used.",
             "Uses eight I2C addresses: no other 0x50-range device can share its bus.", s("24LC16B over I2C", "plus three block bits B2 B1 B0 in the control byte (addresses 0x50 to 0x57).", "0x07"), "eeprom24lc16b_rw")
    part_def("24lc32a", "24LC32A", "32 Kbit", "4,096 bytes", "4K x 8", 32, "5 ms page write time, max (datasheet features)", None,
             "24AA32A/24LC32A", "21713M", "Unlike the smaller chips, A0 to A2 are used: they set the address (0x50 to 0x57), so up to eight chips share a bus. The address is two bytes wide.",
             "Two address bytes and three address pins.", SK_32A, "eeprom24lc32a_rw", addr_used=True)


if __name__ == "__main__":
    run()
