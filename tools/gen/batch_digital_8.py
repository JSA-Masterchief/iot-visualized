"""Batch digital_8: MCP2515 (DIP-18), CH9102F (QFN-24), CP2102N (QFN-28), FT232RL (SSOP-28), ATtiny84A (DIP-14).
Pin numbers from each maker's pin table / pinout figure (named in `sources`)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_analog_5 as ba
from batch_analog_5 import P, W, S, ic, note_sketch, UNO
import batch_digital_3  # noqa: F401  (registers SSOP-28 and the footprint folder)
from batch_digital_3 import patch

MCH = ba.MCH
ba.SMDFP["QFN-24"] = ("Package_DFN_QFN.pretty/QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm", (4.0, 4.0, 0.8))

MCP2515_SKETCH = '''// MCP2515 over SPI: reset the chip and read the CANSTAT register.
// Instructions (datasheet table 12-1): RESET = 0xC0, READ = 0x03 followed by the register address.
// After a reset the chip is in Configuration mode, so CANSTAT (address 0x0E) reads back 0x80.
// Wiring: CS -> D10, SI -> D11, SO -> D12, SCK -> D13, INT -> D2, RESET -> 5V, VDD -> 5V, VSS -> GND,
// and a crystal (8 or 16 MHz) with two load capacitors on OSC1/OSC2. TXCAN/RXCAN go to a CAN transceiver (TJA1050, MCP2551).

#include <SPI.h>

const int CS_PIN = 10;

byte readRegister(byte addr) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x03);              // READ
  SPI.transfer(addr);
  byte v = SPI.transfer(0);
  digitalWrite(CS_PIN, HIGH);
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0xC0);              // RESET
  digitalWrite(CS_PIN, HIGH);
  delay(10);
  Serial.print("CANSTAT = 0x");
  Serial.println(readRegister(0x0E), HEX);   // expect 0x80
}

void loop() {}
'''

SERIAL_ECHO = '''// {title}
// A USB-to-serial chip has no code of its own: the PC sees a COM port and the Uno talks to the chip's TXD/RXD pins.
// This sketch echoes back every byte that arrives from the chip, so a terminal on the PC shows what you type.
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

TINY_BLINK = '''// ATtiny84A: blink an LED on PA0 (physical pin 13).
// Wiring: VCC -> 5V, GND -> GND, PA0 -> 330 Ohm -> LED -> GND, RESET (pin 4) with a 10 kOhm pull-up to VCC.
// Program it with an ISP programmer through ATTinyCore (board ATtiny24/44/84(a), 8 MHz internal clock).

const int LED = PIN_PA0;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  digitalWrite(LED, HIGH);
  delay(500);
  digitalWrite(LED, LOW);
  delay(500);
}
'''


def usb(n, pid, name, text):
    return P(n, pid, name, "io", text, drives_v=3.3)


def run():
    # ------------------------------------------------------------ MCP2515
    p = [P(1, "TXCAN", "TXCAN", "sig_out", "Transmit output to the CAN bus: connect to the TXD pin of a CAN transceiver.", drives_v="vcc"),
         P(2, "RXCAN", "RXCAN", "sig_in", "Receive input from the CAN bus: connect to the RXD pin of the transceiver."),
         P(3, "CLKOUT", "CLKOUT / SOF", "sig_out", "Clock output with programmable prescaler, or the start-of-frame signal.", drives_v="vcc"),
         P(4, "TX0RTS", "TX0RTS", "sig_in", "Request-to-send for transmit buffer 0, or a general purpose input. 100 kOhm internal pull-up to VDD."),
         P(5, "TX1RTS", "TX1RTS", "sig_in", "Request-to-send for transmit buffer 1. 100 kOhm internal pull-up to VDD."),
         P(6, "TX2RTS", "TX2RTS", "sig_in", "Request-to-send for transmit buffer 2. 100 kOhm internal pull-up to VDD."),
         P(7, "OSC2", "OSC2", "analog", "Oscillator output: one side of the crystal."),
         P(8, "OSC1", "OSC1", "analog", "Oscillator input, or an external clock input."),
         P(9, "VSS", "VSS", "gnd", "Ground reference for logic and I/O pins."),
         P(10, "RX1BF", "RX1BF", "sig_out", "Receive buffer 1 interrupt pin, or a general purpose output.", drives_v="vcc"),
         P(11, "RX0BF", "RX0BF", "sig_out", "Receive buffer 0 interrupt pin, or a general purpose output.", drives_v="vcc"),
         P(12, "INT", "INT", "sig_out", "Interrupt output, active low. Goes to a pin of the host MCU.", drives_v="vcc"),
         P(13, "SCK", "SCK", "sig_in", "SPI clock input, up to 10 MHz."),
         P(14, "SI", "SI", "sig_in", "SPI data input: the host's MOSI."),
         P(15, "SO", "SO", "sig_out", "SPI data output: the host's MISO.", drives_v="vcc"),
         P(16, "CS", "CS", "sig_in", "SPI chip select, active low."),
         P(17, "RESET", "RESET", "sig_in", "Active-low device reset. Tie it high for normal use (or drive it from the host)."),
         P(18, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V (datasheet features). Put 100 nF close to it.", accepts=[2.7, 5.5])]
    ic("mcp2515", "MCP2515 stand-alone CAN controller (DIP-18)", "DIP-18", p, "MCP2515", "Microchip",
       "A CAN 2.0B controller you talk to over SPI. It handles the CAN framing, filters and buffers, so an Arduino can get on a CAN bus. It is the chip on the usual Arduino CAN modules, paired with a transceiver.",
       [["CAN", "CAN V2.0B at 1 Mb/s (datasheet features)"], ["SPI", "up to 10 MHz, modes 0,0 and 1,1 (datasheet features)"],
        ["Supply", "2.7 V to 5.5 V (datasheet features)"], ["Buffers", "two receive buffers and three transmit buffers (datasheet features)"],
        ["Filters", "six 29-bit filters and two masks (datasheet features)"]],
       ["The MCP2515 is only the controller: it needs a CAN transceiver (TJA1050, MCP2551, SN65HVD230) between TXCAN/RXCAN and the bus.",
        "It needs a crystal or clock on OSC1/OSC2 (8 MHz or 16 MHz on the usual modules). The CAN bit timing you set must match that clock.",
        "After power-up it is in Configuration mode: set the bit timing and then switch to Normal mode before it will send or receive.",
        "Send a RESET instruction (0xC0) or pull RESET low at start-up: the datasheet recommends it."],
       [S("Microchip MCP2515 datasheet DS20001801J", MCH + "MCP2515-Stand-Alone-CAN-Controller-with-SPI-20001801J.pdf",
          "package types and pinout description (table 1-1, PDIP/SOIC column, page 4), features, SPI instruction set (table 12-1)")],
       "Reset and read CANSTAT", "mcp2515_status", MCP2515_SKETCH,
       "A CAN protocol engine with message buffers, filters and an SPI interface.", interfaces=("SPI", "CAN"),
       wiring=[W("CS", "D10"), W("SI", "D11"), W("SO", "D12"), W("SCK", "D13"), W("INT", "D2"), W("RESET", "5V", tie=True),
               W("VDD", "5V"), W("VSS", "GND_1")],
       note="Pin numbers from the PDIP/SOIC column of table 1-1 and the package drawing.")

    # ------------------------------------------------------------ CH9102F
    rows = {1: ("RI", "RI#", "sig_in", "MODEM input, ring indicator, active low."),
            2: ("GND", "GND", "gnd", "Ground, connected to the ground of the USB bus."),
            5: ("VIO", "VIO", "power", "Power for the serial port I/O and the RST pin, 1.7 V to 5.5 V (datasheet 6.2). Use the same supply as the MCU. Needs a decoupling capacitor."),
            6: ("V3", "V3", "analog", "Internal 3.3 V regulator output and core/USB supply input. With VDD5 above 3.6 V connect a 0.1 uF capacitor; below 3.6 V connect it to VDD5."),
            7: ("VDD5", "VDD5", "power", "Supply input: 4.0 V to 5.5 V with V3 on a capacitor, or 3.0 V to 3.6 V with V3 tied to it (datasheet 6.2). Needs a decoupling capacitor."),
            8: ("VBUS", "VBUS", "sig_in", "USB VBUS status detection input, with a built-in pull-down."),
            9: ("RST", "RST#", "sig_in", "External reset input, active low, built-in pull-up."),
            10: ("ACT", "ACT#", "sig_out", "USB configuration complete status output, active low."),
            11: ("WAKEUP", "WAKEUP / GPIO3", "io", "USB wake-up event input (active low, built-in pull-up) or GPIO3 set by the driver."),
            12: ("TNOW", "TNOW / GPIO2", "io", "Serial transmit in progress (active high): the RS-485 direction signal. Or GPIO2."),
            13: ("RXS", "RXS / GPIO1", "io", "RXD receive status output, or GPIO1."),
            14: ("TXS", "TXS / GPIO0", "io", "TXD transmit status output, or GPIO0."),
            15: ("SUSPENDN", "SUSPEND#", "sig_out", "USB suspend state output, active low: high in normal operation."),
            16: ("GPIO4", "GPIO4", "io", "General purpose I/O set by the driver software."),
            17: ("SUSPEND", "SUSPEND", "sig_out", "USB suspend state output, active high: low in normal operation."),
            18: ("CTS", "CTS#", "sig_in", "MODEM input, clear to send, active low."),
            19: ("RTS", "RTS#", "sig_out", "MODEM output, request to send, active low."),
            20: ("RXD", "RXD", "sig_in", "UART receive data input, with an internal pull-up. Goes to the TX pin of the target."),
            21: ("TXD", "TXD", "sig_out", "UART transmit data output, idle high. Goes to the RX pin of the target."),
            22: ("DSR", "DSR#", "sig_in", "MODEM input, data set ready, active low."),
            23: ("DTR", "DTR#", "sig_out", "MODEM output, data terminal ready, active low."),
            24: ("DCD", "DCD#", "sig_in", "MODEM input, data carrier detect, active low.")}
    p = []
    for n in range(1, 25):
        if n in (3, 4):
            p.append(usb(n, "UDP" if n == 3 else "UDM", "UD+" if n == 3 else "UD-", "USB " + ("D+" if n == 3 else "D-") + ": connect directly to the USB socket, with no series resistor."))
            continue
        pid, nm, kind, text = rows[n]
        if kind == "power":
            p.append(P(n, pid, nm, "power", text, accepts=[3.0, 5.5] if pid == "VDD5" else [1.7, 5.5]))
        elif kind == "sig_out":
            p.append(P(n, pid, nm, "sig_out", text, drives_v="vcc"))
        elif kind == "io":
            p.append(P(n, pid, nm, "io", text, drives_v="vcc"))
        else:
            p.append(P(n, pid, nm, kind, text))
    ic("ch9102f", "CH9102F USB to serial bridge (QFN-24)", "QFN-24", p, "CH9102F", "WCH",
       "A USB to UART bridge with an internal clock, 4 Mbaud serial and a separate I/O supply (1.8 V to 5 V), in a 4 x 4 mm package. It is the chip on newer ESP32 boards and on Adafruit's CH9102F friend.",
       [["Baud rate", "50 bps to 4 Mbps (datasheet features)"], ["Supply (VDD5)", "4.0 V to 5.5 V, or 3.0 V to 3.6 V with V3 tied to it (datasheet 6.2)"],
        ["I/O supply (VIO)", "1.7 V to 5.5 V (datasheet 6.2)"], ["Clock", "internal, no crystal (datasheet features)"],
        ["Package", "QFN24, 4 x 4 mm, 0.5 mm pitch (datasheet section 3)"]],
       ["The serial I/O voltage comes from VIO, not VDD5: connect VIO to the same supply as your MCU (1.8 V to 5 V) and the signals match it. UD+, UD- and VBUS use the internal V3 supply instead.",
        "V3 needs a 0.1 uF capacitor when VDD5 is 5 V, and is tied to VDD5 when VDD5 is 3.3 V.",
        "The pad under the package is GND (pin 0 in the datasheet): optional but recommended. The other GND pin is required.",
        "TXD and RXD cross: TXD goes to the target's RX pin and RXD to its TX pin. TNOW can drive an RS-485 direction pin."],
       [S("WCH CH9102 datasheet V1C (Akizuki Denshi copy)", "https://akizukidenshi.com/goodsaffix/ch9102.pdf",
          "pin definitions (section 4, QFN24 column, pages 2 to 4), features and packages (pages 1 and 2), electrical parameters (table 6.2, page 8)")],
       "Echo bytes from the chip", "ch9102f_echo", SERIAL_ECHO.format(title="CH9102F on the Uno's SoftwareSerial", power="VDD5 -> 5V, VIO -> 5V, V3 -> 0.1 uF to GND."),
       "A USB full-speed device engine, a UART with flow control and an EEPROM for the USB descriptors.", interfaces=("UART", "USB"),
       wiring=[W("GND", "GND_1"), W("VDD5", "5V"), W("VIO", "5V"), W("TXD", "D10"), W("RXD", "D11")],
       note="QFN24 numbering from the datasheet's pin definition table; the exposed pad (pin 0) is GND. Pin 1 is at the top left of the footprint.")

    # ------------------------------------------------------------ CP2102N (QFN-28)
    p = [P(1, "DCD", "DCD", "sig_in", "Data carrier detect input, active low."),
         P(2, "RI", "RI / CLK", "io", "Ring indicator input (active low), or a clock output on this pin.", drives_v="vcc"),
         P(3, "GND", "GND", "gnd", "Ground."),
         usb(4, "DP", "D+", "USB data positive."), usb(5, "DM", "D-", "USB data negative."),
         P(6, "VDD", "VDD", "power", "Supply input, 3.0 V to 3.6 V (datasheet), or the 3.3 V regulator output when VREGIN is used.", accepts=[3.0, 3.6]),
         P(7, "VREGIN", "VREGIN", "power", "Input of the internal regulator, 3.0 V to 5.25 V (datasheet features).", accepts=[3.0, 5.25]),
         P(8, "VBUS", "VBUS", "sig_in", "VBUS sense input: connect to the USB VBUS line. A 5 V signal means a USB host is connected."),
         P(9, "RSTB", "RSTb", "sig_in", "Active-low reset."),
         P(10, "NC", "NC", "nc", "No connect: leave it open."),
         P(11, "SUSPENDB", "SUSPENDb", "sig_out", "Driven low when the device enters USB suspend.", drives_v="vcc"),
         P(12, "SUSPEND", "SUSPEND", "sig_out", "Driven high when the device enters USB suspend.", drives_v="vcc"),
         P(13, "CHREN", "CHREN", "sig_out", "Charging circuit enable (100 mA).", drives_v="vcc"),
         P(14, "CHR1", "CHR1", "sig_out", "Enable the highest charge current (1.5 A).", drives_v="vcc"),
         P(15, "CHR0", "CHR0", "sig_out", "Enable the higher charge current (500 mA).", drives_v="vcc"),
         P(16, "GPIO3", "GPIO.3 / WAKEUP", "io", "General purpose I/O, or the remote USB wake-up interrupt input.", drives_v="vcc"),
         P(17, "GPIO2", "GPIO.2 / RS485", "io", "General purpose I/O, or the RS-485 direction control output.", drives_v="vcc"),
         P(18, "GPIO1", "GPIO.1 / RXT", "io", "General purpose I/O, or the receive LED toggle output.", drives_v="vcc"),
         P(19, "GPIO0", "GPIO.0 / TXT", "io", "General purpose I/O, or the transmit LED toggle output.", drives_v="vcc"),
         P(20, "GPIO6", "GPIO.6", "io", "General purpose I/O.", drives_v="vcc"),
         P(21, "GPIO5", "GPIO.5", "io", "General purpose I/O.", drives_v="vcc"),
         P(22, "GPIO4", "GPIO.4", "io", "General purpose I/O.", drives_v="vcc"),
         P(23, "CTS", "CTS", "sig_in", "Clear to send input, active low."),
         P(24, "RTS", "RTS", "sig_out", "Ready to send output, active low.", drives_v="vcc"),
         P(25, "RXD", "RXD", "sig_in", "UART receive data input. Goes to the TX pin of the target."),
         P(26, "TXD", "TXD", "sig_out", "UART transmit data output. Goes to the RX pin of the target.", drives_v="vcc"),
         P(27, "DSR", "DSR", "sig_in", "Data set ready input, active low."),
         P(28, "DTR", "DTR", "sig_out", "Data terminal ready output, active low.", drives_v="vcc")]
    ic("cp2102n", "CP2102N USB to UART bridge (QFN-28)", "QFN-28", p, "CP2102N", "Silicon Labs",
       "A USB 2.0 full-speed to UART bridge with an internal clock and no external USB parts, up to 3 Mbaud. This is the 28-pin 5 x 5 mm package; the chip is also made in QFN24 and QFN20.",
       [["Data rate", "up to 3 Mbaud (datasheet key features)"], ["Supply", "single supply of 3.0 V to 3.6 V or 3.0 V to 5.25 V (datasheet features)"],
        ["Operating current", "9.5 mA (datasheet key features)"], ["Clock", "integrated, no crystal (datasheet key features)"]],
       ["The chip has an internal regulator: feed 3.6 V to 5.25 V into VREGIN and take 3.3 V from VDD, or feed 3.0 V to 3.6 V straight into both pins. Do not feed 5 V to VDD.",
        "The UART pins are at VDD level (3.3 V): a 5 V board needs level shifting or a 5 V tolerant input (check the target's datasheet).",
        "VBUS must be connected to the USB VBUS line (through a divider for some designs): the chip uses it to detect the host.",
        "TXD goes to the target's RX pin and RXD to its TX pin. Pin 10 is NC and must be left open."],
       [S("Silicon Labs CP2102N data sheet Rev. 1.1 (Farnell copy)", "https://www.farnell.com/datasheets/2245279.pdf",
          "QFN28 pin definitions (section 5.1, table 5.1, pages 22 and 23), key features (page 1), operating supply voltages (page 8)")],
       "Not wired (3.3 V logic)", "cp2102n_note", note_sketch("CP2102N USB bridge", "CP2102N: UART pins are 3.3 V; use it with a 3.3 V board."),
       "A USB device engine, a 48 MHz oscillator and a UART with a battery charger detector.", interfaces=("UART", "USB"),
       note="QFN28 pins 1 to 28 from table 5.1; the exposed centre pad is GND. Pin 1 is at the top left of the footprint.")

    # ------------------------------------------------------------ FT232RL (SSOP-28)
    p = [P(1, "TXD", "TXD", "sig_out", "Transmit asynchronous data output, at VCCIO level. Goes to the RX pin of the target.", drives_v="vcc"),
         P(2, "DTR", "DTR#", "sig_out", "Data terminal ready output / handshake. Through a 100 nF capacitor to a board's reset pin it gives auto-reset.", drives_v="vcc"),
         P(3, "RTS", "RTS#", "sig_out", "Request to send output / handshake.", drives_v="vcc"),
         P(4, "VCCIO", "VCCIO", "power", "Supply for the UART and CBUS pins, +1.8 V to +5.25 V (datasheet). Connect to 3V3OUT for 3.3 V levels or to VCC for 5 V levels.", accepts=[1.8, 5.25]),
         P(5, "RXD", "RXD", "sig_in", "Receive asynchronous data input. Goes to the TX pin of the target."),
         P(6, "RI", "RI#", "sig_in", "Ring indicator input; pulled low it can wake a suspended host when remote wake-up is on."),
         P(7, "GND_A", "GND", "gnd", "Ground (pin 7)."),
         P(8, "NC_A", "NC", "nc", "No internal connection."),
         P(9, "DSR", "DSR#", "sig_in", "Data set ready input / handshake."),
         P(10, "DCD", "DCD#", "sig_in", "Data carrier detect input."),
         P(11, "CTS", "CTS#", "sig_in", "Clear to send input / handshake."),
         P(12, "CBUS4", "CBUS4", "io", "Configurable I/O set in the internal EEPROM (default SLEEP#).", drives_v="vcc"),
         P(13, "CBUS2", "CBUS2", "io", "Configurable I/O set in the internal EEPROM (default TXDEN, an RS-485 direction signal).", drives_v="vcc"),
         P(14, "CBUS3", "CBUS3", "io", "Configurable I/O set in the internal EEPROM (default PWREN#).", drives_v="vcc"),
         usb(15, "USBDP", "USBDP", "USB D+. It has an internal series resistor and a 1.5 kOhm pull-up to 3.3 V: connect directly to the USB socket."),
         usb(16, "USBDM", "USBDM", "USB D-, with an internal series resistor: connect directly to the USB socket."),
         pin_3v3(),
         P(18, "GND_B", "GND", "gnd", "Ground (pin 18)."),
         P(19, "RESET", "RESET#", "sig_in", "Reset input from an external device. Leave it open or pull it up to VCCIO if unused."),
         P(20, "VCC", "VCC", "power", "Supply for the device core, 3.3 V to 5.25 V (datasheet). Put 100 nF close to it.", accepts=[3.3, 5.25]),
         P(21, "GND_C", "GND", "gnd", "Ground (pin 21)."),
         P(22, "CBUS1", "CBUS1", "io", "Configurable I/O set in the internal EEPROM (default RXLED#).", drives_v="vcc"),
         P(23, "CBUS0", "CBUS0", "io", "Configurable I/O set in the internal EEPROM (default TXLED#).", drives_v="vcc"),
         P(24, "NC_B", "NC", "nc", "No internal connection."),
         P(25, "AGND", "AGND", "gnd", "Analog ground for the internal clock multiplier."),
         P(26, "TEST", "TEST", "sig_in", "Test mode input. It must be tied to GND for normal operation."),
         P(27, "OSCI", "OSCI", "analog", "12 MHz oscillator input: optional, leave it open when using the internal oscillator."),
         P(28, "OSCO", "OSCO", "analog", "12 MHz oscillator output: optional, leave it open when using the internal oscillator.")]
    ic("ft232rl", "FT232RL USB to UART bridge (SSOP-28)", "SSOP-28", p, "FT232RL", "FTDI",
       "The classic USB to serial chip: full UART with handshake lines, an internal oscillator and EEPROM, and VCCIO so the serial side can run at 1.8 V to 5 V. This is the chip on the FTDI breakout boards.",
       [["Supply (VCC)", "3.3 V to 5.25 V (datasheet features)"], ["I/O supply (VCCIO)", "1.8 V to 5.25 V (datasheet pin table)"],
        ["Logic levels", "5 V, 3.3 V, 2.8 V or 1.8 V CMOS drive output (datasheet features)"], ["3V3OUT", "up to 50 mA for external logic (datasheet pin table)"],
        ["Package", "28-lead SSOP (datasheet features)"]],
       ["VCCIO sets the level of the serial pins: connect it to 3V3OUT for 3.3 V logic or to VCC for 5 V logic. Many boards have a jumper for this, and the wrong choice damages a 3.3 V target.",
        "TEST must be tied to GND for normal operation (the datasheet says so).",
        "There are three GND pins (7, 18, 21) plus AGND (25): connect all of them.",
        "This pinout follows datasheet version 1.04 (2005) for the SSOP package; newer versions show the same SSOP pins."],
       [S("FTDI FT232R USB UART I.C. datasheet Version 1.04 (SparkFun copy)", "https://cdn.sparkfun.com/assets/2/5/b/9/e/FT232R_v104.pdf",
          "28-pin SSOP pin out (figure 2, page 7) and signal descriptions (table 1, page 8), features (page 2)")],
       "Echo bytes from the chip", "ft232rl_echo",
       SERIAL_ECHO.format(title="FT232RL on the Uno's SoftwareSerial", power="VCC and VCCIO -> 5V, TEST -> GND, 100 nF from 3V3OUT to GND."),
       "A USB 2.0 device engine, a UART with handshaking, an EEPROM and a 3.3 V regulator.", interfaces=("UART", "USB"),
       wiring=[W("GND_A", "GND_1"), W("GND_B", "GND_2"), W("GND_C", "GND_3"), W("AGND", "GND_1"), W("VCC", "5V"), W("VCCIO", "5V"),
               W("TEST", "GND_1", tie=True), W("TXD", "D10"), W("RXD", "D11")],
       note="Pin numbers from the SSOP-28 package pin out (figure 2) and table 1.")

    # ------------------------------------------------------------ ATtiny84A (DIP-14)
    from batch_digital_6 import io, vcc, gnd
    p = [vcc(1, 1.8),
         P(2, "PB0", "XTAL1 (PB0)", "io", "Port pin PB0. Alternate functions: XTAL1 / CLKI (crystal or clock input), PCINT8.", drives_v="vcc"),
         io(3, "PB1", "PB1", "XTAL2, PCINT9"),
         P(4, "PB3", "RESET (PB3)", "ctl", "Reset, active low (with a 10 kOhm pull-up), and port pin PB3 when the reset fuse is changed. It is also the debugWIRE pin."),
         io(5, "PB2", "PB2", "INT0, OC0A, CKOUT, PCINT10"),
         io(6, "PA7", "PA7", "ADC7, ICP, OC0B, PCINT7"), io(7, "PA6", "PA6", "ADC6, MOSI / DI / SDA, OC1A, PCINT6"),
         io(8, "PA5", "PA5", "ADC5, MISO / DO, OC1B, PCINT5"), io(9, "PA4", "PA4", "ADC4, SCK / USCK / SCL, T1, PCINT4"),
         io(10, "PA3", "PA3", "ADC3, T0, PCINT3"), io(11, "PA2", "PA2", "ADC2, AIN1, PCINT2"), io(12, "PA1", "PA1", "ADC1, AIN0, PCINT1"),
         io(13, "PA0", "PA0", "ADC0, AREF, PCINT0"), gnd(14)]
    ic("attiny84a", "ATtiny84A (DIP-14)", "DIP-14", p, "ATTINY84A", "Microchip",
       "A 14-pin AVR with 8 KB of flash, 12 I/O lines, a 10-bit ADC and a USI. A step up from the ATtiny85 when you need more pins.",
       [["Flash / EEPROM / SRAM", "8 KB / 512 bytes / 512 bytes (the 84A is the largest of the 2K/4K/8K and 128/256/512 family in the datasheet)"],
        ["Supply", "1.8 V to 5.5 V (datasheet features)"], ["Clock", "0 to 4 MHz at 1.8 V, 10 MHz at 2.7 V, 20 MHz at 4.5 V to 5.5 V (datasheet features)"],
        ["I/O lines", "12 general purpose (datasheet)"]],
       ["RESET is on PB3 (pin 4): with the reset fuse set (the default) you only get 11 I/O pins, and programming over ISP needs that pin.",
        "The ISP pins are PA4 (SCK), PA5 (MISO), PA6 (MOSI) and RESET: keep these free when using the in-circuit programmer.",
        "It has a USI, not a hardware I2C or SPI port: TinyWireM and similar libraries emulate them.",
        "Use ATTinyCore (board ATtiny24/44/84(a)) to program it from the Arduino IDE."],
       [S("Microchip ATtiny24A/44A/84A datasheet DS40002269A (PDF)", MCH + "ATtiny24A-44A-84A-DataSheet-DS40002269A.pdf",
          "pinout figure 1-1 (PDIP/SOIC, page 8, rendered), features (memory, supply, speed)")],
       "Blink an LED on PA0", "attiny84a_blink", TINY_BLINK,
       "An AVR CPU, 8 KB of flash, 512 bytes of SRAM, a 10-bit ADC and a USI.", interfaces=("ADC", "PWM"), logic_v=5.0,
       note="Pin numbers from the PDIP/SOIC drawing of the datasheet (rendered).")
    patch("attiny84a", lambda d: d["code"].__setitem__("fqbn", "ATTinyCore:avr:attinyx4:chip=84,clock=8internal"))


def pin_3v3():
    return P(17, "V3V3OUT", "3V3OUT", "power", "3.3 V output of the internal regulator: decouple with 100 nF; up to 50 mA can power external logic. It can feed VCCIO.", volts=3.3)


if __name__ == "__main__":
    run()
