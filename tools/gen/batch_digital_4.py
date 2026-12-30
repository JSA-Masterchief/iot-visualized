"""Batch digital_4: CH340G, CH340C, MAX485, SN65HVD3082E, THVD1500, SN65HVD230, MCP2551, TXS0108E, TXB0108, PCA9306.
Pin numbers from each maker's pin table / package drawing (named in `sources`); helpers come from batch_digital_3."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_digital_3 as b3
import batch_analog_5 as ba
from batch_analog_5 import P, W, S, ic, note_sketch, UNO
from batch_digital_3 import TI, i2c_wiring, i2c_scan_sketch

ba.SMDFP["VSSOP-8"] = ("Package_SO.pretty/VSSOP-8_2.3x2mm_P0.5mm", (2.0, 2.3, 0.9))
ba.SMDFP["TSSOP-20"] = ("Package_SO.pretty/TSSOP-20_4.4x6.5mm_P0.65mm", (4.4, 6.5, 1.1))
WCH = "https://www.wch-ic.com/download/file?id=79"

CH340_SKETCH = '''// {title}
// A USB-to-serial chip has no code of its own: the PC sees a COM port and the Uno talks to the chip's TXD/RXD pins.
// This sketch runs on the Uno and echoes back every byte that arrives from the chip, so a terminal on the PC
// shows what you type. SoftwareSerial is used so the Uno's own USB serial stays free.
// Wiring: chip TXD -> D10 (Uno RX), chip RXD -> D11 (Uno TX), GND to GND, {power}

#include <SoftwareSerial.h>

SoftwareSerial link(10, 11);   // RX, TX

void setup() {{
  link.begin(9600);
}}

void loop() {{
  if (link.available()) {{
    link.write(link.read());
  }}
}}
'''

RS485_SKETCH = '''// {title}
// Half-duplex RS-485: DE and RE are tied together and driven by one pin. High = transmit, low = receive.
// Wiring: RO -> D10 (Uno RX), DI -> D11 (Uno TX), DE and RE -> D2, VCC -> 5V, GND -> GND, A and B to the bus
// (a 120 Ohm resistor across A and B at each end of the cable).

#include <SoftwareSerial.h>

SoftwareSerial bus(10, 11);   // RX, TX
const int DIR_PIN = 2;

void setup() {{
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(DIR_PIN, LOW);   // listen
  bus.begin(9600);
}}

void loop() {{
  digitalWrite(DIR_PIN, HIGH);  // talk
  bus.println("hello from the Uno");
  bus.flush();
  delay(2);                     // let the last bit leave before releasing the bus
  digitalWrite(DIR_PIN, LOW);   // listen again
  delay(1000);
}}
'''

LEVEL_SKETCH = '''// {title}
// Toggle pin D2 once a second. With the Uno (5 V) on the {hv} side and a 3.3 V supply on the {lv} side,
// a meter or a 3.3 V board on {lvpin} sees a 3.3 V square wave.
// Wiring: D2 -> {hvpin}, {lv} supply (VCCA) -> 3V3, {hv} supply (VCCB) -> 5V, OE -> VCCA (3V3), GND -> GND.

void setup() {{
  pinMode(2, OUTPUT);
}}

void loop() {{
  digitalWrite(2, HIGH);
  delay(500);
  digitalWrite(2, LOW);
  delay(500);
}}
'''


def run():
    # ------------------------------------------------------------ CH340G
    def ch340_pins(c):
        xi = (P(7, "XI", "XI", "analog", "Crystal oscillator input: connect a 12 MHz crystal between XI and XO, with a load capacitor from each pin to ground (datasheet 5.1).")
              if not c else P(7, "NC", "NC", "nc", "CH340C: empty pin, it must be left open (pin table)."))
        xo = (P(8, "XO", "XO", "analog", "Crystal oscillator output: the other side of the 12 MHz crystal.")
              if not c else P(8, "OUT", "OUT#", "sig_out", "CH340C: general MODEM output, software defined, active low. Some lots of the CH340C can be switched to a second DTR# (pin table).", drives_v="vcc"))
        return [
            P(1, "GND", "GND", "gnd", "Ground, connected to the ground of the USB bus."),
            P(2, "TXD", "TXD", "sig_out", "Serial data output. Goes to the RX pin of the board you talk to.", drives_v="vcc"),
            P(3, "RXD", "RXD", "sig_in", "Serial data input, with built-in controllable pull-up and pull-down. Goes to the TX pin of the board."),
            P(4, "V3", "V3", "analog", "At 5 V supply: connect a 0.1 uF capacitor from V3 to ground. At 3.3 V supply: connect V3 directly to VCC."),
            P(5, "UDP", "UD+", "io", "USB D+: connect directly to the D+ wire of the USB socket, no series resistor.", drives_v=3.3),
            P(6, "UDM", "UD-", "io", "USB D-: connect directly to the D- wire of the USB socket, no series resistor.", drives_v=3.3),
            xi, xo,
            P(9, "CTS", "CTS#", "sig_in", "MODEM input, clear to send, active low."),
            P(10, "DSR", "DSR#", "sig_in", "MODEM input, data set ready, active low."),
            P(11, "RI", "RI#", "sig_in", "MODEM input, ring indicator, active low."),
            P(12, "DCD", "DCD#", "sig_in", "MODEM input, carrier detect, active low."),
            P(13, "DTR", "DTR#", "sig_out", "MODEM output, data terminal ready, active low. Through a 100 nF capacitor to a board's RESET pin it gives auto-reset for programming.", drives_v="vcc"),
            P(14, "RTS", "RTS#", "sig_out", "MODEM output, request to send, active low.", drives_v="vcc"),
            P(15, "R232", "R232", "sig_in", "Auxiliary RS232 enable, active high, built-in pull-down. Leave open or low for 3.3 V/5 V UART levels."),
            P(16, "VCC", "VCC", "power", "Supply: 4.0 V to 5.3 V in 5 V mode, " + ("3.1" if c else "2.9") + " V to 3.6 V in 3.3 V mode (datasheet 6.2 and 6.3). Needs a 0.1 uF decoupling capacitor.", accepts=[3.1 if c else 2.9, 5.3]),
        ]

    for cid, name, c in (("ch340g", "CH340G USB to serial bridge (SOP-16)", False), ("ch340c", "CH340C USB to serial bridge (SOP-16)", True)):
        ic(cid, name, "SOIC-16", ch340_pins(c), "CH340C" if c else "CH340G", "WCH",
           ("A USB to serial UART bridge with an internal 12 MHz clock: no crystal needed. The 16-pin chip behind most cheap Nano and USB-serial adapters." if c else
            "A USB to serial UART bridge in the 16-pin SOP package. It needs a 12 MHz crystal, and it is the chip on most cheap Nano clones and USB-serial adapters."),
           [["Supply 5 V mode", "VCC 4.0 V to 5.3 V (datasheet table 6.2)"],
            ["Supply 3.3 V mode", ("3.1 V to 3.6 V (CH340C)" if c else "2.9 V to 3.6 V (CH340G)") + ", V3 tied to VCC (datasheet table 6.3)"],
            ["Baud rate", "50 bps to 2 Mbps (datasheet features)"], ["Clock", "internal, no crystal (datasheet 5.1)" if c else "external 12 MHz crystal on XI and XO (datasheet 5.1)"],
            ["Operating temperature", ("-20 to 70 C (CH340C)" if c else "-40 to 85 C (CH340G)") + " (datasheet table 6.1)"]],
           (["The CH340C has an internal clock: pins 7 and 8 are NC and OUT#. The CH340G needs a 12 MHz crystal on pins 7 and 8. The two chips have the same footprint but are not drop-in equal.",
             "Pin 4 (V3) is a capacitor pin at 5 V and a supply input at 3.3 V: at 5 V connect 0.1 uF to ground; at 3.3 V connect it to VCC.",
             "TXD and RXD are the chip's own signals: TXD goes to the RX pin of the target and RXD to its TX pin.",
             "Install the WCH driver on old Windows and macOS versions; Linux and newer systems have it built in."] if c else
            ["The CH340G needs a 12 MHz crystal with two 22 pF load capacitors on pins 7 and 8. The CH340C does not.",
             "Pin 4 (V3) is a capacitor pin at 5 V and a supply input at 3.3 V: at 5 V connect 0.1 uF to ground; at 3.3 V connect it to VCC.",
             "TXD and RXD are the chip's own signals: TXD goes to the RX pin of the target and RXD to its TX pin.",
             "The DTR# pin through a 100 nF capacitor to RESET gives the auto-reset that Arduino IDE upload expects."]),
           [S("WCH CH340 datasheet V3D", WCH, "SOP-16 pin numbers (pin table, section 4), supply and electrical parameters (tables 6.1 to 6.3), package list (section 3), clock (section 5.1)")],
           "Echo bytes from the chip", f"{cid}_echo",
           CH340_SKETCH.format(title=f"{name.split(' ')[0]} on the Uno's SoftwareSerial", power="VCC -> 5V and V3 -> 0.1 uF to GND."),
           "A full-speed USB device engine, a UART and a MODEM-signal block.", interfaces=("UART", "USB"),
           wiring=[W("GND", "GND_1"), W("VCC", "5V"), W("TXD", "D10"), W("RXD", "D11")],
           note="Pin numbers are the SOP16 column of the datasheet's pin table.")

    # ------------------------------------------------------------ MAX485 (HTC copy of the datasheet)
    rs485 = [P(1, "RO", "RO", "sig_out", "Receiver output: the bus data, as 5 V logic. High when A is above B (idle).", drives_v="vcc"),
             P(2, "RE", "RE#", "sig_in", "Receiver enable, active low. Low = receiver on."),
             P(3, "DE", "DE", "sig_in", "Driver enable, active high. High = driver on, the chip drives the bus."),
             P(4, "DI", "DI", "sig_in", "Driver input: the data to put on the bus."),
             P(5, "GND", "GND", "gnd", "Ground."),
             P(6, "A", "A", "io", "Non-inverting driver output and receiver input. Bus line A.", drives_v="vcc"),
             P(7, "B", "B", "io", "Inverting driver output and receiver input. Bus line B.", drives_v="vcc"),
             P(8, "VCC", "VCC", "power", "Supply, 4.75 V to 5.25 V (datasheet recommended operating conditions).", accepts=[4.75, 5.25])]
    ic("max485", "MAX485 RS-485 transceiver (SOIC-8)", "SOIC-8", rs485, "MAX485", "HTC (MAX485 compatible)",
       "A half-duplex RS-485 transceiver on a single 5 V supply. DE and RE decide whether it talks or listens, so one pin can switch it.",
       [["Supply", "4.75 V to 5.25 V (datasheet recommended operating conditions)"], ["Data rate", "up to 5 Mbps under load (datasheet description)"],
        ["Supply type", "single +5 V (datasheet features)"], ["Temperature", "-40 to 85 C (datasheet recommended operating conditions)"]],
       ["Tie DE and RE together and drive them from one pin: high to transmit, low to listen. Switch back to listen right after the last bit leaves.",
        "A is the non-inverting side and B the inverting one, but makers disagree on how they mark them, so if a bus does not talk, swap the two wires.",
        "The supply is 5 V only (4.75 V to 5.25 V). On a 3.3 V board use a 3.3 V part such as the SN65HVD72 or a level shifter.",
        "Add a 120 Ohm termination resistor across A and B at each end of the cable, and bias resistors at one end for idle-state failsafe."],
       [S("HTC MAX485 RS-485/RS-422 Transceiver datasheet Apr. 2019 R1.1 (Akizuki Denshi copy)", "https://akizukidenshi.com/goodsaffix/max485.pdf",
          "pin description (page 4, SOP-8 / DIP-8), recommended operating conditions (page 3), features and data rate (page 1)")],
       "Send a line on the RS-485 bus", "max485_send", RS485_SKETCH.format(title="MAX485 transceiver: send text on an RS-485 bus"),
       "A differential line driver and a receiver with shared A/B pins, enabled by DE and RE.", interfaces=("RS-485", "UART"),
       wiring=[W("RO", "D10"), W("DI", "D11"), W("DE", "D2"), W("RE", "D2"), W("VCC", "5V"), W("GND", "GND_1")],
       note="The datasheet copy used is a MAX485-compatible data sheet from HTC; the Maxim original has the same pin order.")

    # ------------------------------------------------------------ SN65HVD3082E and THVD1500
    def rs485_ti(vcc_text, rng):
        return [P(1, "R", "R", "sig_out", "Receiver data output (the bus data as logic).", drives_v="vcc"),
                P(2, "RE", "RE#", "sig_in", "Receiver enable, active low."),
                P(3, "DE", "DE", "sig_in", "Driver enable, active high."),
                P(4, "D", "D", "sig_in", "Driver data input."),
                P(5, "GND", "GND", "gnd", "Local device ground."),
                P(6, "A", "A", "io", "Bus input/output A (complementary to B).", drives_v="vcc"),
                P(7, "B", "B", "io", "Bus input/output B (complementary to A).", drives_v="vcc"),
                P(8, "VCC", "VCC", "power", vcc_text, accepts=rng)]
    ic("sn65hvd3082e", "SN65HVD3082E RS-485 transceiver (SOIC-8)", "SOIC-8",
       rs485_ti("Supply, 4.5 V to 5.5 V (datasheet recommended operating conditions).", [4.5, 5.5]), "HVD3082E", "TI",
       "A half-duplex RS-485 transceiver with 15 kV ESD on the bus pins and a fail-safe receiver. Slew-rate limited for up to 200 kbps, and it fits the old SN75176 footprint.",
       [["Supply", "4.5 V to 5.5 V (datasheet 6.3)"], ["Signaling rate", "up to 200 kbps for the 3082E (datasheet 6.3)"],
        ["Bus load", "1/8 unit load, up to 256 nodes (datasheet features)"], ["Bus ESD", "up to 15 kV (datasheet features)"],
        ["Active current", "0.3 mA (datasheet features)"]],
       ["This is the 200 kbps part. For faster links look at the SN65HVD3085E (1 Mbps) or SN65HVD3088E (20 Mbps): same pins in the 8-pin packages.",
        "DE high drives the bus, RE low enables the receiver. Tie them together to switch with one pin.",
        "5 V supply only. A 3.3 V board needs a 3.3 V transceiver.",
        "The SOIC-8 D package is modelled here; the PDIP (P) and VSSOP (DGK) packages have the same pin numbers (datasheet figure 5-1)."],
       [S("TI SN65HVD3082E datasheet SLLS562O (PDF)", TI + "sn65hvd3082e.pdf", "pin configuration and functions (D/P/DGK 8-pin, page 4), recommended operating conditions (6.3), features")],
       "Send a line on the RS-485 bus", "hvd3082e_send", RS485_SKETCH.format(title="SN65HVD3082E: send text on an RS-485 bus"),
       "A low-power differential driver and receiver with a fail-safe bias and ESD protection.", interfaces=("RS-485", "UART"),
       wiring=[W("R", "D10"), W("D", "D11"), W("DE", "D2"), W("RE", "D2"), W("VCC", "5V"), W("GND", "GND_1")])
    ic("thvd1500", "THVD1500 RS-485 transceiver (SOIC-8)", "SOIC-8",
       rs485_ti("5 V supply, 4.5 V to 5.5 V (datasheet features).", [4.5, 5.5]), "THVD1500", "TI",
       "A 500 kbps half-duplex RS-485 transceiver with 8 kV IEC ESD protection on the bus pins and extended temperature range.",
       [["Supply", "4.5 V to 5.5 V (datasheet features)"], ["Data rate", "500 kbps (datasheet title)"],
        ["Bus load", "1/8 unit load options, up to 256 nodes (datasheet features)"], ["Temperature", "-40 to 125 C (datasheet features)"],
        ["Standby current", "below 1 uA (datasheet features)"]],
       ["RE has an internal 2 MOhm pull-up and DE an internal 2 MOhm pull-down (pin table): left open the chip stays in standby with the receiver off and the driver off.",
        "Bus pins tolerate +/-18 V, but the logic pins D, DE and RE only 5.7 V, so a 5 V board is fine and a 12 V signal is not.",
        "5 V supply only.",
        "Terminate the bus with 120 Ohm at each end."],
       [S("TI THVD1500 datasheet SLLSEY4A (PDF)", TI + "thvd1500.pdf", "pin configuration and functions (D 8-pin SOIC, page 3), features, absolute maximum ratings (page 4)")],
       "Send a line on the RS-485 bus", "thvd1500_send", RS485_SKETCH.format(title="THVD1500: send text on an RS-485 bus"),
       "A differential driver and receiver with IEC ESD protection.", interfaces=("RS-485", "UART"),
       wiring=[W("R", "D10"), W("D", "D11"), W("DE", "D2"), W("RE", "D2"), W("VCC", "5V"), W("GND", "GND_1")])

    # ------------------------------------------------------------ SN65HVD230
    ic("sn65hvd230", "SN65HVD230 3.3 V CAN transceiver (SOIC-8)", "SOIC-8",
       [P(1, "D", "D (TXD)", "sig_in", "CAN transmit data input: low = dominant, high = recessive. Connect to the TX pin of the CAN controller."),
        P(2, "GND", "GND", "gnd", "Ground."),
        P(3, "VCC", "VCC", "power", "3.3 V supply, 3.0 V to 3.6 V (datasheet 8.3).", accepts=[3.0, 3.6]),
        P(4, "R", "R (RXD)", "sig_out", "CAN receive data output: low = dominant, high = recessive. Connect to the RX pin of the controller.", drives_v="vcc"),
        P(5, "VREF", "Vref", "sig_out", "VCC / 2 reference output (SN65HVD230 and 231).", drives_v="vcc"),
        P(6, "CANL", "CANL", "io", "Low level CAN bus line.", drives_v=0),
        P(7, "CANH", "CANH", "io", "High level CAN bus line.", drives_v="vcc"),
        P(8, "RS", "RS", "sig_in", "Mode select: strong pull to GND = high speed, strong pull to VCC = low-power standby, 10 kOhm to 100 kOhm to GND = slope control.")],
       "HVD230", "TI",
       "A 3.3 V CAN transceiver, the chip on many MCP2515 breakout boards for 3.3 V boards, and on the ESP32 CAN examples. It is a low-power replacement for the PCA82C250 footprint.",
       [["Supply", "3.0 V to 3.6 V (datasheet 8.3)"], ["Data rate", "up to 1 Mbps (datasheet features)"], ["Bus nodes", "up to 120 (datasheet features)"],
        ["Standby current", "370 uA typical (datasheet features)"]],
       ["This is a 3.3 V part. D and R are 3.3 V logic: do not connect it to a 5 V controller's pins without level shifting (the D input limit is VCC + 0.5 V).",
        "The RS pin must be set: to GND for full speed. Left floating, the mode is undefined. A 10 to 100 kOhm resistor to GND gives slope control.",
        "CAN needs a 120 Ohm termination resistor at each end of the bus.",
        "The SN65HVD232 in the same datasheet has no RS and Vref pins (pins 5 and 8 are NC)."],
       [S("TI SN65HVD23x datasheet SLOS346O (PDF)", TI + "sn65hvd230.pdf", "pin configuration and functions (D 8-pin SOIC, page 5), recommended operating conditions (page 6), features (page 1)")],
       "Not wired (3.3 V part)", "hvd230_note", note_sketch("SN65HVD230 CAN transceiver", "SN65HVD230: 3.3 V CAN transceiver, use with a 3.3 V CAN controller."),
       "A CAN bus driver and receiver with slope control and a Vref output.", interfaces=("CAN",),
       note="Pin numbers follow the datasheet pin functions table. A 3.3 V part, so it has no Uno wiring.")

    # ------------------------------------------------------------ MCP2551
    ic("mcp2551", "MCP2551 high-speed CAN transceiver (DIP-8)", "DIP-8",
       [P(1, "TXD", "TXD", "sig_in", "Transmitter data input from the CAN controller. Low = dominant. Internal 25 kOhm pull-up to VDD."),
        P(2, "VSS", "VSS", "gnd", "Ground."),
        P(3, "VDD", "VDD", "power", "Supply, 4.5 V to 5.5 V (datasheet table 1-2).", accepts=[4.5, 5.5]),
        P(4, "RXD", "RXD", "sig_out", "Receiver data output to the CAN controller. CMOS level.", drives_v="vcc"),
        P(5, "VREF", "VREF", "sig_out", "Reference output, VDD / 2.", drives_v="vcc"),
        P(6, "CANL", "CANL", "io", "CAN low bus line.", drives_v=0),
        P(7, "CANH", "CANH", "io", "CAN high bus line.", drives_v="vcc"),
        P(8, "RS", "RS", "sig_in", "Slope control: to ground for high speed, a resistor to ground for slope control, or high for standby.")],
       "MCP2551", "Microchip",
       "A 5 V high-speed CAN transceiver: the standard partner of the MCP2515 CAN controller on Arduino CAN shields. Microchip lists it as not recommended for new designs; the MCP2561 replaces it.",
       [["Supply", "4.5 V to 5.5 V (datasheet table 1-2)"], ["Data rate", "up to 1 Mb/s (datasheet features)"], ["Bus nodes", "up to 112 (datasheet features)"],
        ["Temperature", "-40 to 85 C (I) or -40 to 125 C (E) (datasheet features)"]],
       ["Microchip marks the MCP2551 as 'not recommended for new designs'. The MCP2561 has the same pin order.",
        "RS decides the mode: 0 V to 0.3 VDD (pin to ground) = high speed; a resistor to ground = slope control; above 0.75 VDD = standby.",
        "TXD held low for more than 1.25 ms disables the driver (permanent dominant detection).",
        "The transceiver needs a CAN controller (such as the MCP2515) to make frames. It only turns logic into the differential bus."],
       [S("Microchip MCP2551 datasheet DS20001667G", ba.MCH + "20001667G.pdf", "package types drawing (PDIP/SOIC, page 1), modes of operation (table 1-1, page 4), features, supply range")],
       "Not wired (needs a controller)", "mcp2551_note", note_sketch("MCP2551 CAN transceiver", "MCP2551: pair it with a CAN controller (MCP2515) on the TXD and RXD pins."),
       "A CAN bus driver with slope control, a receiver and dominant detection.", interfaces=("CAN",),
       wiring=[W("VDD", "5V"), W("VSS", "GND_1"), dict(pin="RS", to=f"{UNO}:GND_2", tie=True)],
       note="Pin numbers from the Package Types drawing (rendered).")

    # ------------------------------------------------------------ TXS0108E / TXB0108
    def level_pins2(vcca_lo, vcca_txt):
        nums = {1: "A1", 2: "VCCA", 3: "A2", 4: "A3", 5: "A4", 6: "A5", 7: "A6", 8: "A7", 9: "A8", 10: "OE", 11: "GND",
                12: "B8", 13: "B7", 14: "B6", 15: "B5", 16: "B4", 17: "B3", 18: "B2", 19: "VCCB", 20: "B1"}
        out = []
        for n in range(1, 21):
            nm = nums[n]
            if nm == "VCCA":
                out.append(P(n, nm, nm, "power", f"A-port supply, {vcca_lo:g} V to 3.6 V and never above VCCB ({vcca_txt}).", accepts=[vcca_lo, 3.6]))
            elif nm == "VCCB":
                out.append(P(n, nm, nm, "power", "B-port supply, 1.65 V to 5.5 V.", accepts=[1.65, 5.5]))
            elif nm == "OE":
                out.append(P(n, nm, nm, "sig_in", "Output enable, referenced to VCCA. Low puts all outputs in the high-impedance state; tie it to VCCA to run."))
            elif nm == "GND":
                out.append(P(n, nm, nm, "gnd", "Ground."))
            else:
                side = "VCCA" if nm[0] == "A" else "VCCB"
                out.append(P(n, nm, nm, "io", f"{nm[0]}-port input/output {nm[1]}, referenced to {side}.", drives_v="vcc"))
        return out

    ic("txs0108e", "TXS0108E 8-bit level translator (TSSOP-20)", "TSSOP-20", level_pins2(1.4, "datasheet 5.3"), "TXS0108E", "TI",
       "An 8-channel bidirectional level translator with auto direction sensing and one-shot edge accelerators. It works with push-pull and open-drain signals, such as I2C.",
       [["A-port supply", "1.4 V to 3.6 V, VCCA <= VCCB (datasheet 5.3)"], ["B-port supply", "1.65 V to 5.5 V (datasheet 5.3)"],
        ["Speed", "110 Mbps push-pull, 1.2 Mbps open-drain (datasheet features)"], ["Channels", "8 (datasheet features)"]],
       ["The lower voltage must be on VCCA (the A side, 1.4 V to 3.6 V) and the higher on VCCB. VCCA must never exceed VCCB.",
        "OE is referenced to VCCA. With OE low all outputs are in a high-impedance state; tie it to VCCA, not to VCCB.",
        "Do not put a heavy load or a strong pull-up on the lines: the one-shot accelerators struggle with loads below about 50 kOhm, and the part cannot pass a signal driven by a strong external source in both directions at once.",
        "Pin numbers here are the PW (TSSOP-20) column. The RGY (VQFN) has the same numbers and a thermal pad."],
       [S("TI TXS0108E datasheet SCES642L (PDF)", TI + "txs0108e.pdf", "pin functions (PW/RGY/DGS column, page 4), recommended operating conditions (5.3, page 6), features")],
       "Toggle a pin through the translator", "txs0108e_toggle",
       LEVEL_SKETCH.format(title="TXS0108E: 5 V to 3.3 V on one channel", hv="B", lv="A", hvpin="B1", lvpin="A1"),
       "Eight bidirectional channels, each a pass gate with edge-rate accelerators.", interfaces=("Logic",),
       wiring=[W("B1", "D2"), W("VCCB", "5V"), W("VCCA", "3V3"), W("OE", "3V3", tie=True), W("GND", "GND_1")])
    ic("txb0108", "TXB0108 8-bit level translator (TSSOP-20)", "TSSOP-20", level_pins2(1.2, "datasheet 5.3"), "TXB0108", "TI",
       "An 8-channel bidirectional level translator with automatic direction sensing. For push-pull signals only: it does not work for open-drain buses like I2C.",
       [["A-port supply", "1.2 V to 3.6 V, VCCA <= VCCB (datasheet 5.3)"], ["B-port supply", "1.65 V to 5.5 V (datasheet 5.3)"],
        ["Channels", "8 (datasheet pin functions)"]],
       ["For push-pull signals only. If a pull-up or pull-down is needed it must be larger than 50 kOhm (datasheet figure note), so it is a poor choice for I2C: use the TXS0108E or a PCA9306.",
        "The lower voltage goes on VCCA (A side), the higher on VCCB. OE is referenced to VCCA: low puts the outputs in high-impedance state.",
        "A channel can fight an output with a stronger driver: do not connect two outputs to the same line.",
        "Pin numbers here are the PW (TSSOP-20) column. The RGY package uses the same numbers."],
       [S("TI TXB0108 datasheet SCES643L (PDF)", TI + "txb0108.pdf", "pin functions (PW, RGY column, page 4), recommended operating conditions (5.3, page 5), package drawings (page 3)")],
       "Toggle a pin through the translator", "txb0108_toggle",
       LEVEL_SKETCH.format(title="TXB0108: 5 V to 3.3 V on one channel", hv="B", lv="A", hvpin="B1", lvpin="A1"),
       "Eight bidirectional channels with automatic direction sensing.", interfaces=("Logic",),
       wiring=[W("B1", "D2"), W("VCCB", "5V"), W("VCCA", "3V3"), W("OE", "3V3", tie=True), W("GND", "GND_1")])

    # ------------------------------------------------------------ PCA9306
    ic("pca9306", "PCA9306 I2C level translator (VSSOP-8)", "VSSOP-8",
       [P(1, "GND", "GND", "gnd", "Ground, 0 V."),
        P(2, "VREF1", "VREF1", "power", "Low-voltage side reference supply for SCL1 and SDA1: 1.2 V up to VREF2 - 0.6 V (datasheet 6.3 note).", accepts=[1.2, 5.5]),
        P(3, "SCL1", "SCL1", "io", "I2C clock, low-voltage side. Needs a pull-up to VREF1.", drives_v=0),
        P(4, "SDA1", "SDA1", "io", "I2C data, low-voltage side. Needs a pull-up to VREF1.", drives_v=0),
        P(5, "SDA2", "SDA2", "io", "I2C data, high-voltage side. Needs a pull-up to VREF2.", drives_v=0),
        P(6, "SCL2", "SCL2", "io", "I2C clock, high-voltage side. Needs a pull-up to VREF2.", drives_v=0),
        P(7, "VREF2", "VREF2", "power", "High-voltage side reference supply for SCL2 and SDA2: VREF1 + 0.6 V up to 5.5 V (datasheet 6.3 note).", accepts=[1.8, 5.5]),
        P(8, "EN", "EN", "sig_in", "Switch enable. Tie it to VREF2 (through a 200 kOhm resistor in the datasheet circuit) to turn the translator on.")],
       "PCA9306", "TI",
       "A two-channel bidirectional I2C and SMBus level translator. Put a 3.3 V sensor on a 5 V Uno's bus with it. No direction pin: it works by a pass transistor.",
       [["VREF1 (low side)", "0 V to 5.5 V; 1.2 V to VREF2 - 0.6 V for translation (datasheet 6.3)"], ["VREF2 (high side)", "VREF1 + 0.6 V up to 5.5 V (datasheet 6.3)"],
        ["Pass switch current", "64 mA max (datasheet 6.3)"], ["Channels", "2: SCL and SDA (datasheet features)"]],
       ["Both sides need their own pull-ups: one to VREF1 on SCL1/SDA1 and one to VREF2 on SCL2/SDA2. Without them the bus floats.",
        "EN must be high for the switch to pass signals. In the datasheet circuit it is tied to VREF2 through 200 kOhm.",
        "The high side (VREF2) must be at least 0.6 V above VREF1: 3.3 V and 5 V works, but 3.3 V to 3.3 V does not.",
        "The chip is a pass gate, not an amplifier: the lowest I2C voltage can be pulled only as low as the weaker side allows."],
       [S("TI PCA9306 datasheet SCPS113O (PDF)", TI + "pca9306.pdf", "pin configuration and functions (DCT/DCU 8-pin, page 4), recommended operating conditions (6.3, page 5)")],
       "Scan the 3.3 V side from the Uno", "pca9306_scan",
       i2c_scan_sketch("PCA9306: scan a 3.3 V I2C device through the translator", "The Uno's bus (5 V) goes to SDA2/SCL2; the 3.3 V device sits on SDA1/SCL1.",
                       "Uno SDA -> SDA2, SCL -> SCL2 (10 kOhm pull-ups to 5V); the 3.3 V device on SDA1/SCL1 (pull-ups to 3.3 V); VREF1 -> 3V3, VREF2 -> 5V, EN -> 5V."),
       "A pass transistor per line, with a bias network from the reference pins.", interfaces=("I2C",),
       wiring=[W("VREF1", "3V3"), W("VREF2", "5V"), W("EN", "5V", tie=True), W("GND", "GND_1"), W("SDA2", "SDA"), W("SCL2", "SCL"),
               dict(pin="SDA2", to=f"{UNO}:5V", via="10 kOhm"), dict(pin="SCL2", to=f"{UNO}:5V", via="10 kOhm")],
       note="DCU (VSSOP-8) footprint used. The DCT (SSOP-8) and DQE (X2SON) packages have the same pin numbers.")


if __name__ == "__main__":
    run()
