"""Batch digital_7: TM1637 (DIP-20), TM1638 (SOP-28), TJA1050 and TJA1051T (SO8).
Pin numbers from each maker's pin table / pin figure (named in `sources`)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_analog_5 as ba
from batch_analog_5 import P, W, S, ic, note_sketch, UNO
import batch_digital_3  # noqa: F401

ba.DIPFP[20] = "Package_DIP.pretty/DIP-20_W7.62mm.kicad_mod"
ba.SMDFP["SOIC-28W"] = ("Package_SO.pretty/SOIC-28W_7.5x17.9mm_P1.27mm", (7.5, 17.9, 2.3))

TM1637_SKETCH = '''// TM1637: show the digits 1 2 3 4 on a common-anode 4-digit 7-segment display.
// The chip has a 2-wire interface that looks like I2C but has no address (datasheet "Interface interpretation"):
// a start condition, then command bytes, each followed by an ACK from the chip, and a stop condition.
// Commands: 0x40 = auto address increment, 0xC0 = start address (GRID1), 0x88 = display on, brightness 0.
// Wiring: CLK -> D2, DIO -> D3, VDD -> 5V, GND -> GND, segments SEG1..SEG7 and GRID1..GRID4 to the display.

const int CLK = 2;
const int DIO = 3;
const byte DIGITS[] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};   // segments a..g in bits 0..6

void bitDelay() { delayMicroseconds(5); }

void start() { pinMode(DIO, OUTPUT); digitalWrite(DIO, LOW); bitDelay(); }
void stop() {
  pinMode(DIO, OUTPUT); digitalWrite(DIO, LOW); bitDelay();
  digitalWrite(CLK, HIGH); bitDelay();
  pinMode(DIO, INPUT); bitDelay();            // DIO rises through its pull-up: stop condition
}

void writeByte(byte b) {
  for (int i = 0; i < 8; i++) {               // data is sent LSB first
    digitalWrite(CLK, LOW);
    pinMode(DIO, (b & 1) ? INPUT : OUTPUT);   // release for 1, drive low for 0 (open drain style)
    if (!(b & 1)) digitalWrite(DIO, LOW);
    bitDelay();
    digitalWrite(CLK, HIGH); bitDelay();
    b >>= 1;
  }
  digitalWrite(CLK, LOW);                     // 8th clock falling edge: the chip pulls DIO low for the ACK
  pinMode(DIO, INPUT); bitDelay();
  digitalWrite(CLK, HIGH); bitDelay();
  digitalWrite(CLK, LOW);
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, HIGH);
  start(); writeByte(0x40); stop();                       // data command: auto increment
  start(); writeByte(0xC0);                               // address command: GRID1
  for (int i = 1; i <= 4; i++) writeByte(DIGITS[i]);      // 1 2 3 4
  stop();
  start(); writeByte(0x88); stop();                       // display control: on, lowest brightness
}

void loop() {}
'''

TM1638_SKETCH = '''// TM1638: light all segments of the first digit using the 3-wire interface (CLK, DIO, STB).
// STB low starts an instruction; bytes are sent LSB first on the rising edge of CLK (datasheet pin functions).
// 0x40 = write data with auto increment, 0xC0 = start address 00H, 0x88 = display on at the lowest brightness.
// Wiring: STB -> D4, CLK -> D3, DIO -> D2, both VDD -> 5V, both GND -> GND.

const int STB = 4;
const int CLK = 3;
const int DIO = 2;

void sendByte(byte b) {
  for (int i = 0; i < 8; i++) {
    digitalWrite(CLK, LOW);
    digitalWrite(DIO, b & 1);
    digitalWrite(CLK, HIGH);
    b >>= 1;
  }
}

void command(byte c) {
  digitalWrite(STB, LOW);
  sendByte(c);
  digitalWrite(STB, HIGH);
}

void setup() {
  pinMode(STB, OUTPUT);
  pinMode(CLK, OUTPUT);
  pinMode(DIO, OUTPUT);
  digitalWrite(STB, HIGH);
  command(0x40);                       // write data, auto address increment
  digitalWrite(STB, LOW);
  sendByte(0xC0);                      // start at address 00H
  for (int i = 0; i < 16; i++) sendByte(0xFF);   // all 16 register bytes on
  digitalWrite(STB, HIGH);
  command(0x88);                       // display on, brightness 0
}

void loop() {}
'''

CAN_NOTE = "{name}: a CAN transceiver needs a CAN controller (such as the MCP2515) on TXD and RXD."


def can_pins(vcc_lo, vcc_hi, s_text, pin5):
    return [P(1, "TXD", "TXD", "sig_in", "Transmit data input from the CAN controller: low = dominant bus state, high = recessive."),
            P(2, "GND", "GND", "gnd", "Ground."),
            P(3, "VCC", "VCC", "power", f"Supply, {vcc_lo:g} V to {vcc_hi:g} V (datasheet). Put 100 nF close to it.", accepts=[vcc_lo, vcc_hi]),
            P(4, "RXD", "RXD", "sig_out", "Receive data output to the CAN controller: low = dominant, high = recessive.", drives_v="vcc"),
            pin5,
            P(6, "CANL", "CANL", "io", "LOW-level CAN bus line.", drives_v=0),
            P(7, "CANH", "CANH", "io", "HIGH-level CAN bus line.", drives_v="vcc"),
            P(8, "S", "S", "sig_in", s_text)]


def run():
    # ------------------------------------------------------------ TM1637
    p = [P(1, "GND", "GND", "gnd", "Logic ground.")]
    p += [P(1 + i, f"SEG{i}", f"SEG{i} / KS{i}", "sig_out", f"Segment {i} output (also key scan line KS{i}), N-channel open drain: it sinks the LED current.", drives_v=0) for i in range(1, 9)]
    # datasheet pin table: "GRID6~GRID1 ... 10-15", so GRID6 is pin 10 and GRID1 is pin 15
    p += [P(16 - i, f"GRID{i}", f"GRID{i}", "sig_out", f"Digit {i} (grid) output, P-channel open drain: it sources the current of a common-anode digit.", drives_v="vcc") for i in range(6, 0, -1)]
    p += [P(16, "VDD", "VDD", "power", "Logic supply, 4.5 V to 5.5 V (datasheet electrical characteristics). Needs a filter capacitor close to the pin.", accepts=[4.5, 5.5]),
          P(17, "DIO", "DIO", "io", "Serial data input and output. The chip pulls it low for the ACK, so it needs a pull-up resistor.", drives_v=0),
          P(18, "CLK", "CLK", "sig_in", "Serial clock. Data are read on the rising edge."),
          P(19, "K1", "K1", "sig_in", "Key scan data input 1."),
          P(20, "K2", "K2", "sig_in", "Key scan data input 2.")]
    p.sort(key=lambda x: int(x["tags"][0].split()[1]))
    ic("tm1637", "TM1637 LED driver and key scan (DIP-20)", "DIP-20", p, "TM1637", "Titan Micro",
       "The chip behind the common 4-digit 7-segment display modules. It drives up to 6 digits of 8 segments from a 2-wire interface and scans up to 16 keys. The interface looks like I2C but is not.",
       [["Display", "8 segments x 6 digits, common anode (datasheet function features)"], ["Keys", "8 x 2 bit keyboard scan, up to 16 keys (datasheet function features)"],
        ["Supply", "4.5 V to 5.5 V (datasheet electrical characteristics)"], ["Clock", "500 kHz maximum (datasheet switching characteristics)"],
        ["Brightness", "8 duty-cycle levels (datasheet function features)"]],
       ["The two-wire interface is NOT I2C: there is no slave address, so an I2C scan will not find it, and Wire cannot talk to it. Use bit-banging or a TM1637 library.",
        "It drives common-ANODE displays: the grid pins source the current, the segment pins sink it. A common-cathode display will not light.",
        "DIO is bidirectional (it carries the ACK), so it needs a pull-up. The cheap modules already have one.",
        "Pin 1 is GND and pin 16 is VDD. The numbers here are the DIP-20 / SOP-20 drawing."],
       [S("Titan Micro TM1637 datasheet V2.4 (Akizuki Denshi copy)", "https://akizukidenshi.com/goodsaffix/TM1637_V2.4_EN.PDF",
          "pin information and pin functions (pages 1 and 2), electrical characteristics (VDD 4.5 V to 5.5 V, page 9), switching characteristics (page 10)")],
       "Show 1 2 3 4", "tm1637_digits", TM1637_SKETCH,
       "A serial interface, a display RAM, a key scan block and a segment/grid driver.", interfaces=("Serial",),
       wiring=[W("CLK", "D2"), W("DIO", "D3"), W("VDD", "5V"), W("GND", "GND_1"), dict(pin="DIO", to=f"{UNO}:5V", via="10 kOhm")],
       note="DIP-20 outline. Pin numbers from the datasheet's pin information figure and the pin function table.")

    # ------------------------------------------------------------ TM1638
    p = [P(1, "K1", "K1", "sig_in", "Key scan data input 1."), P(2, "K2", "K2", "sig_in", "Key scan data input 2."), P(3, "K3", "K3", "sig_in", "Key scan data input 3."),
         P(4, "VDD_A", "VDD", "power", "Logic power, 5 V +/-10% (datasheet pin functions). Both VDD pins (4 and 15) must be connected.", accepts=[4.5, 5.5])]
    p += [P(4 + i, f"SEG{i}", f"SEG{i} / KS{i}", "sig_out", f"Segment {i} output (also key scan line KS{i}), P-channel open drain: it sources current.", drives_v="vcc") for i in range(1, 9)]
    p += [P(13, "SEG9", "SEG9", "sig_out", "Segment 9 output, P-channel open drain.", drives_v="vcc"),
          P(14, "SEG10", "SEG10", "sig_out", "Segment 10 output, P-channel open drain.", drives_v="vcc"),
          P(15, "VDD_B", "VDD", "power", "Logic power (second VDD pin).", accepts=[4.5, 5.5]),
          P(16, "GRID8", "GRID8", "sig_out", "Grid 8 output, N-channel open drain: it sinks current.", drives_v=0),
          P(17, "GRID7", "GRID7", "sig_out", "Grid 7 output, N-channel open drain.", drives_v=0),
          P(18, "GND_A", "GND", "gnd", "Logic ground. Both GND pins (18 and 25) must be connected."),
          P(19, "GRID6", "GRID6", "sig_out", "Grid 6 output, N-channel open drain.", drives_v=0),
          P(20, "GRID5", "GRID5", "sig_out", "Grid 5 output, N-channel open drain.", drives_v=0),
          P(21, "GRID4", "GRID4", "sig_out", "Grid 4 output, N-channel open drain.", drives_v=0),
          P(22, "GRID3", "GRID3", "sig_out", "Grid 3 output, N-channel open drain.", drives_v=0),
          P(23, "GRID2", "GRID2", "sig_out", "Grid 2 output, N-channel open drain.", drives_v=0),
          P(24, "GRID1", "GRID1", "sig_out", "Grid 1 output, N-channel open drain.", drives_v=0),
          P(25, "GND_B", "GND", "gnd", "Logic ground (second GND pin)."),
          P(26, "DIO", "DIO", "io", "Serial data input and output. The output is N-channel open drain: add a pull-up of 1 kOhm to 10 kOhm (10 kOhm recommended) to read keys.", drives_v=0),
          P(27, "CLK", "CLK", "sig_in", "Serial clock. Data move on the rising edge."),
          P(28, "STB", "STB", "sig_in", "Strobe / chip select: the first byte after STB goes low is the instruction. CLK is ignored while STB is high.")]
    ic("tm1638", "TM1638 LED driver and key scan (SOP-28)", "SOIC-28W", p, "TM1638", "Titan Micro",
       "A 3-wire LED driver and key scanner. It drives 8 digits of 10 segments (common cathode) and scans 24 keys. The chip on the popular 8-digit LED and button modules.",
       [["Display", "10 segments x 8 grids (datasheet features)"], ["Keys", "8 x 3 bit key scan (datasheet features)"],
        ["Supply", "VDD 5 V +/-10% (datasheet pin functions)"], ["Interface", "3-wire: CLK, STB, DIO (datasheet features)"],
        ["Brightness", "8 levels (datasheet features)"], ["Max clock", "1 MHz (datasheet switching feature)"]],
       ["The interface is a plain 3-wire shift interface (CLK, DIO, STB), not SPI and not I2C. STB low starts an instruction.",
        "Both VDD pins (4 and 15) and both GND pins (18 and 25) must be connected.",
        "It drives common-CATHODE displays: the segment outputs source current, the grid outputs sink it. This is the opposite of the TM1637.",
        "DIO is open drain on output, so it needs a pull-up, 10 kOhm recommended by the datasheet."],
       [S("Titan Micro TM1638 datasheet (Shopify-hosted copy)", "https://cdn.shopify.com/s/files/1/2386/9605/files/tm1638.pdf",
          "pin definition (page 1, SOP28), pin function definition (page 2), electrical and switching characteristics (page 16), package size (page 18)")],
       "Light the first digit", "tm1638_digit", TM1638_SKETCH,
       "A 3-wire serial interface, a 16-byte display RAM, a key scan block and the segment and grid drivers.", interfaces=("Serial",),
       wiring=[W("STB", "D4"), W("CLK", "D3"), W("DIO", "D2"), W("VDD_A", "5V"), W("VDD_B", "5V"), W("GND_A", "GND_1"), W("GND_B", "GND_2"),
               dict(pin="DIO", to=f"{UNO}:5V", via="10 kOhm")],
       note="SOP28 body 17.83 to 18.03 mm long and 7.42 to 7.62 mm wide (datasheet package size), matching the KiCad SOIC-28W pad set.")

    # ------------------------------------------------------------ TJA1050 and TJA1051T
    ic("tja1050", "TJA1050 high-speed CAN transceiver (SO8)", "SOIC-8",
       can_pins(4.75, 5.25, "Select input: low (or open) = high-speed mode, high = silent mode (transmitter off).",
                P(5, "VREF", "Vref", "sig_out", "Reference voltage output, 0.5 x VCC.", drives_v="vcc")),
       "TJA1050", "NXP",
       "A 5 V high-speed CAN transceiver (the successor of the PCA82C250) found on many MCP2515 CAN modules. It turns the logic levels of a CAN controller into the differential CANH/CANL bus.",
       [["Supply", "4.75 V to 5.25 V (datasheet quick reference data)"], ["Speed", "up to 1 Mbaud (datasheet features)"], ["Nodes", "at least 110 (datasheet features)"],
        ["Temperature", "-40 to +125 C (datasheet quick reference data)"]],
       ["Pin S (pin 8) selects the mode: tie it to GND for normal operation (the default if left open) or to VCC for silent mode, where the transmitter is off.",
        "It needs a 5 V supply: the supply range is only 4.75 V to 5.25 V. The datasheet says its input levels are compatible with 3.3 V devices, but VCC must still be 5 V.",
        "A TXD dominant time-out disables the driver if TXD stays low too long, so the bus is not blocked by a stuck controller.",
        "A CAN transceiver needs a CAN controller (MCP2515) behind it, and 120 Ohm termination at each end of the bus."],
       [S("Philips/NXP TJA1050 high speed CAN transceiver preliminary specification, 1999 Sep 27 (NXP community copy)",
          "https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/other/8390/1/tja1050.pdf", "pinning (page 3, table and figure), quick reference data (page 2), function table (page 4)")],
       "Not built here (needs a controller)", "tja1050_note", note_sketch("TJA1050 CAN transceiver", "TJA1050: pair it with a CAN controller (MCP2515) on TXD and RXD."),
       "A CAN bus driver and receiver with a dominant time-out timer and thermal protection.", interfaces=("CAN",),
       wiring=[W("VCC", "5V"), W("GND", "GND_1"), dict(pin="S", to=f"{UNO}:GND_2", tie=True)],
       note="Pin numbers from the pinning table and figure of the datasheet.")
    ic("tja1051", "TJA1051T high-speed CAN transceiver (SO8)", "SOIC-8",
       can_pins(4.5, 5.5, "Silent mode control input: low = normal mode, high = silent mode (transmitter off).",
                P(5, "NC", "n.c.", "nc", "Not connected in the plain TJA1051T. (The TJA1051T/E uses pin 5 as EN and the TJA1051T/3 as VIO.)")),
       "TJA1051T", "NXP",
       "A 5 V CAN transceiver of NXP's third generation, with better EMC and ESD behaviour than the TJA1050. This model is the plain TJA1051T; the /3 and /E versions repurpose pin 5.",
       [["Supply", "VCC 4.5 V to 5.5 V (datasheet characteristics)"], ["Speed", "up to 1 Mbit/s (datasheet general description)"],
        ["Suited to", "12 V and 24 V systems (datasheet features)"]],
       ["Pin 5 depends on the version: not connected on the TJA1051T, EN on the TJA1051T/E, VIO on the TJA1051T/3. Check the suffix on your chip.",
        "Pin S (pin 8) is the silent-mode input: low = normal mode, high = receive only.",
        "The plain TJA1051T runs from a 5 V VCC; for direct 3 V logic you need the /3 version with its VIO pin.",
        "Add a CAN controller (MCP2515) behind it and 120 Ohm termination at the ends of the bus."],
       [S("NXP TJA1051 high-speed CAN transceiver datasheet Rev. 6 (Mouser copy)", "https://mouser.com/datasheet/2/302/TJA1051-119511.pdf",
          "pinning and pin description (page 4, table 3, TJA1051T column), features (page 1-2)")],
       "Not built here (needs a controller)", "tja1051_note", note_sketch("TJA1051T CAN transceiver", "TJA1051T: pair it with a CAN controller (MCP2515) on TXD and RXD."),
       "A CAN bus driver and receiver with slope control and thermal protection.", interfaces=("CAN",),
       wiring=[W("VCC", "5V"), W("GND", "GND_1"), dict(pin="S", to=f"{UNO}:GND_2", tie=True)],
       note="Pin numbers are for the plain TJA1051T (SO8), table 3 of the datasheet.")


if __name__ == "__main__":
    run()
