"""Batch wireless_11: Digi XBee 3 through-hole (802.15.4 / Zigbee / DigiMesh module) and HopeRF RFM97W.

XBee3: Digi XBee3 RF Module Hardware Reference Manual (pin signals table for the through-hole module, mechanical drawing
rendered and read: 2.0 mm pitch, 22 mm row spacing). RFM97W: the RFM95/96/97/98 datasheet already used in batch_wireless_3.
"""
from batch_wireless_1 import *
import batch_wireless_3 as W3

XB = "https://mouser.com/pdfDocs/Digi_XBee3_HRM.pdf"


def P(n, pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"] + list(kw.pop("tags", [])), _pad=str(n), **kw)


XBSK = '''// XBee 3 through-hole: AT-command pass-through. 3.3 V part (2.1 V to 3.6 V): use a 3.3 V board (ESP32 here), not a 5 V Uno.
// Wiring: XBee DOUT (pin 2) to ESP32 GPIO16 (RX2), XBee DIN (pin 3) to GPIO17 (TX2), VCC (pin 1) to 3V3, GND (pin 10) to GND.
// Open the Serial Monitor at 115200 with "No line ending", type +++ and wait for OK, then type AT commands such as ATID or ATVR.
HardwareSerial xbee(2);

void setup() {
  Serial.begin(115200);
  xbee.begin(9600, SERIAL_8N1, 16, 17);   // XBee default baud rate is 9600
}

void loop() {
  while (Serial.available()) xbee.write(Serial.read());
  while (xbee.available()) Serial.write(xbee.read());
}
'''


def build_all():
    # ------------------------------------------------------------------ XBee3 through-hole
    spec = [(1, "VCC", "VCC", "power", "Power supply, 2.1 V to 3.6 V (hardware reference manual specifications). Put 1.0 uF and 8.2 pF capacitors close to this pin, plus 10 uF recommended.", dict(accepts=[2.1, 3.6], tags=["2.1-3.6 V"])),
            (2, "DOUT", "DOUT / DIO13", "sig_out", "UART data out of the module (to your host's RX) or GPIO. Level 3.3 V.", dict(drives_v=3.3)),
            (3, "DIN", "DIN / CONFIG / DIO14", "sig_in", "UART data into the module (from your host's TX) or GPIO. Not 5 V tolerant.", {}),
            (4, "DIO12", "DIO12 / SPI_MISO", "io", "GPIO or SPI data out.", dict(drives_v=3.3)),
            (5, "RESET", "RESET", "ctl", "Device reset (input)."),
            (6, "DIO10", "RSSI PWM / DIO10", "io", "RX signal strength indicator (PWM) or GPIO.", dict(drives_v=3.3)),
            (7, "DIO11", "PWM1 / DIO11", "io", "Pulse width modulator or GPIO; disabled by default.", dict(drives_v=3.3)),
            (8, "RSVD_8", "reserved", "nc", "Reserved: do not connect.", {}),
            (9, "DTR", "DTR / SLEEP_RQ / DIO8", "sig_in", "Pin sleep control line or GPIO.", {}),
            (10, "GND", "GND", "gnd", "Ground.", {}),
            (11, "DIO4", "DIO4 / SPI_MOSI", "io", "GPIO or SPI data in; disabled by default.", dict(drives_v=3.3)),
            (12, "CTS", "CTS / DIO7", "sig_out", "Clear-to-send flow control or GPIO.", dict(drives_v=3.3)),
            (13, "ON_SLEEP", "ON / SLEEP / DIO9", "sig_out", "Device status indicator or GPIO.", dict(drives_v=3.3)),
            (14, "RSVD_14", "reserved", "nc", "Reserved: do not connect, or connect to ground (manual).", {}),
            (15, "ASSOC", "ASSOCIATE / DIO5", "sig_out", "Associate indicator (network joined) or GPIO.", dict(drives_v=3.3)),
            (16, "RTS", "RTS / DIO6", "sig_in", "Request-to-send flow control or GPIO.", {}),
            (17, "AD3", "AD3 / DIO3 / SPI_SSEL", "io", "Analog input, GPIO or SPI not-select.", dict(drives_v=3.3)),
            (18, "AD2", "AD2 / DIO2 / SPI_CLK", "io", "Analog input, GPIO or SPI clock.", dict(drives_v=3.3)),
            (19, "AD1", "AD1 / DIO1 / SPI_ATTN", "io", "Analog input, GPIO or SPI attention.", dict(drives_v=3.3)),
            (20, "AD0", "AD0 / DIO0", "io", "Analog input, GPIO or the commissioning button.", dict(drives_v=3.3))]
    pins = []
    for row in spec:
        n, pid, nm, kind, txt = row[:5]
        kw = dict(row[5]) if len(row) > 5 else {}
        tags = kw.pop("tags", [])
        pins.append(P(n, pid, nm, kind, txt + " (hardware reference manual, through-hole pin table.)" if kind not in ("gnd",) else txt, tags=tags, **kw))
    pads = []
    for k in range(10):
        y = round(6.096 - 2.0 * k, 3)
        pads.append(dict(n=str(1 + k), t="thru_hole", x=-11.0, y=y, w=1.4, h=1.4, drill=0.8))
        pads.append(dict(n=str(20 - k), t="thru_hole", x=11.0, y=y, w=1.4, h=1.4, drill=0.8))
    pinpad = {p["id"]: p["_pad"] for p in pins}
    build = rf_build("Digi XBee 3 through-hole.", pads, pinpad, (-12.19, -13.8, 12.19, 13.8, 1.0, 4.0), (-5.9, -12.5, 5.9, 1.8), ("pcb", -9.5, 2.4, 9.5, 13.4), "XBee 3", pcb="pcb_blue", th_len=3.0)
    data, _ = module("xbee3-th", "Digi XBee 3 (through-hole, 20 pins)", "wireless",
                     "The classic 2 x 10 pin 2 mm XBee footprint with the XBee 3: 802.15.4, Zigbee 3.0 or DigiMesh (by firmware), a UART and a 3.3 V supply. PCB antenna, U.FL or RPSMA versions.",
                     ["UART", "SPI", "Zigbee", "802.15.4"],
                     [["Supply", "2.1 V to 3.6 V (hardware reference manual specifications)"],
                      ["Size", "Through-hole: 2.438 x 2.761 cm (hardware reference manual dimensions)"],
                      ["Current", "40 mA at 3.3 V, +8 dBm transmit; 17 mA receive; 2 uA power-down typical (manual specifications)"],
                      ["Temperature", "-40 to 85 C industrial (manual specifications)"],
                      ["Pin pitch", "2.0 mm, 22 mm between the two rows (mechanical drawing, read from the figure in inches)"]],
                     pins,
                     {"can": ("Shield can", "The metal shield over the radio chip."),
                      "antenna": ("Embedded antenna area", "The printed antenna at the top. The U.FL and RPSMA versions replace it with a connector."),
                      "pads": ("Through-hole pins", "Two rows of ten pins at 2 mm pitch, 22 mm apart: pins 1 to 10 down the left, 11 to 20 up the right. Pin 1 (VCC) is top left.")},
                     ["3.3 V part: VCC is 2.1 V to 3.6 V (manual). No Uno wiring is given: the DIN pin is not 5 V tolerant, and the manual lists 135 mA at +19 dBm transmit, more than the Uno's 3V3 pin can supply. Use a 3.3 V board or an XBee adapter board with level shifting.",
                      "The 2 mm pitch is NOT breadboard-compatible (2.54 mm): you need an XBee breakout or socket adapter.",
                      "Only VCC, GND, DOUT and DIN are needed for two-way serial communication; for firmware updates also connect RTS and DTR (manual 'Recommended pin connections').",
                      "Pins 8 and 14 are reserved: do not connect (14 may be tied to ground)."],
                     [S("Digi XBee3 RF Module Hardware Reference Manual (PDF, Mouser-hosted copy)", XB, "Pin signals for the XBee3 through-hole module (pins 1 to 20), specifications table, through-hole mechanical drawing (rendered, in inches)")],
                     "esp32:esp32:esp32", "AT-command pass-through", "xbee3_th_passthrough", XBSK, build,
                     "Pin positions: 2.0 mm pitch, 22 mm between rows (0.433 in half-spacing), first pin 6.1 mm above the centre line, read from the mechanical drawing of the through-hole module; the 24.38 x 27.61 mm outline is from the manual's dimensions row. Hole diameter, board thickness, body height and the shield can size are approximate.", size=30)
    emit("xbee3-th", build, data, "xbee3_th_passthrough", XBSK)

    # ------------------------------------------------------------------ RFM97W
    pins = W3.lora_pins("3.7", "RFM97W")
    W3.hope_module(
        "rfm97w", "RFM97W LoRa module (868/915 MHz, SF6-9)", pins,
        "The 868/915 MHz RFM97W LoRa module: the same 16 x 16 mm board and pinout as the RFM95W but with a spreading factor limit of 9, so a lower maximum range.",
        [["Frequency", "868/915 MHz (datasheet Table 48)"],
         ["Spreading factor", "6 - 9 (datasheet Table 48; the RFM95 goes to 12)"],
         ["Supply", "1.8 V to 3.7 V (datasheet Table 50 operating range)"],
         ["Sensitivity", "-111 to -139 dBm (datasheet Table 48)"],
         ["Temperature", "-20 to +70 C (datasheet Table 50)"],
         ["Size", "16 x 16 mm, 1.8 mm high (datasheet features and package outline)"]],
        ["3.3 V part: no Uno wiring is given. The SPI pins are not 5 V tolerant and the supply tops out at 3.7 V (datasheet Table 50).",
         "The RFM97 only supports spreading factors 6 to 9 (datasheet Table 48): it cannot reach the long range of an RFM95W at SF12, and it will not talk to a node that uses SF10 to SF12.",
         "Never power the module without an antenna on ANT (pin 9).",
         "Pins 1 to 8 run down the left side and 9 to 16 run UP the right side: ANT (9) is bottom right."],
        [S("HopeRF RFM95/96/97/98 datasheet (PDF, Seeed-hosted copy)", W3.SEEED_RFM95, "Pin Description table 1.4 (16 pins), Figure 2 pin diagram, Table 48 variants (RFM97 row), Tables 49-50 ratings, package outline"),
         kicad("RF_Module.pretty/HOPERF_RFM9XW_SMD.kicad_mod", "pad centres and sizes (16 pads, 2 mm pitch)")],
        "rfm97w_version", W3.LORA_SKETCH.format(name="RFM97W"), ["SPI", "LoRa"],
        "Pad positions from KiCad's HOPERF_RFM9XW_SMD footprint (exact). The 16 x 16 mm outline and 1.8 mm height are from the datasheet package outline; the chip, crystal and passive boxes are illustrative.", "RFM97W")


if __name__ == "__main__":
    build_all()
