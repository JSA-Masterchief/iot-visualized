"""Batch wireless_6: u-blox GNSS receiver modules MAX-M10S, NEO-M9N-00B, NEO-M8N and SAM-M10Q.

Pin numbers, names, voltages and sizes: each u-blox data sheet (pin assignment table, top-view pin figure rendered and read,
mechanical drawing and dimension table). Pad positions are built from the dimension tables (pitch E, edge distances D / G,
pad width K or M): no KiCad footprint exists for these modules.
"""
from batch_wireless_1 import *

CS = "https://content.u-blox.com/sites/default/files/"
URL_M10S = CS + "MAX-M10S_DataSheet_UBX-20035208.pdf"
URL_M9N = CS + "NEO-M9N-00B_DataSheet_UBX-19014285.pdf"
URL_M8 = CS + "NEO-M8-FW3_DataSheet_UBX-15031086.pdf"
URL_SAM = "https://cdn.sparkfun.com/assets/1/1/d/f/4/SAM-M10Q_DataSheet_UBX-22013293.pdf"


def P(n, pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"] + list(kw.pop("tags", [])), _pad=str(n), **kw)


def gnd(n):
    return P(n, f"GND_{n}", "GND", "gnd", f"Ground (pin {n}). Connect every GND pin to the ground plane.")


NMEA = '''// {name}: print the NMEA sentences the GNSS receiver sends on its UART. 3.3 V part: use a 3.3 V board (ESP32 here).
// Wiring: module TXD to ESP32 GPIO16 (RX2), module RXD to GPIO17 (TX2), VCC and V_IO to 3.3 V, GND to GND, an active GNSS antenna on RF_IN.
// The default baud rate is {baud} (datasheet default). Outdoors with a clear sky, a first fix can take minutes.
HardwareSerial gnss(2);

void setup() {{
  Serial.begin(115200);
  gnss.begin({baud}, SERIAL_8N1, 16, 17);
}}

void loop() {{
  while (gnss.available()) {{
    Serial.write(gnss.read());
  }}
}}
'''


def lcc_module(cid, name, pins, pads, body, can, dims, specs, summary, gotchas, srcs, interfaces, notes, label, baud, size, ant_note):
    pinpad = {p["id"]: p["_pad"] for p in pins}
    build = rf_build(f"{name}.", pads, pinpad, body, can, None, label, pcb="pcb_blue")
    parts_text = {"can": ("Metal shield can", f"The metal shield over the GNSS receiver chip, SAW filter and LNA. {ant_note}"),
                  "pads": ("Castellated edge pads", f"The {len(pins)} numbered pads on the board edges, counted counter-clockwise from the bottom right when you look at the top (pin 1 is at the bottom right, as in the data sheet's top-view pin figure).")}
    sk = NMEA.format(name=name, baud=baud)
    data, _ = module(cid, name, "wireless", summary, interfaces, specs, pins, parts_text, gotchas, srcs, "esp32:esp32:esp32",
                     "Print the NMEA stream", cid.replace("-", "_") + "_nmea", sk, build, notes, size=size)
    emit(cid, build, data, cid.replace("-", "_") + "_nmea", sk)


def neo_pads(first_group):
    """NEO-M8 / M9: 12 pads per long side; right column pins 1-7 | gap | 8-12, left column 13-17 | gap | 18-24."""
    pads = []
    for k in range(1, 13):
        y = -7.0 + 1.1 * (k - 1) if k <= 7 else 2.6 + 1.1 * (k - 8)
        pads.append(dict(n=str(k), t="smd", x=6.1, y=round(y, 3), w=1.0, h=0.8, drill=0))
    for k in range(13, 25):
        y = 7.0 - 1.1 * (k - 13) if k <= 17 else -0.4 - 1.1 * (k - 18)
        pads.append(dict(n=str(k), t="smd", x=-6.1, y=round(y, 3), w=1.0, h=0.8, drill=0))
    return pads


def build_all():
    # ------------------------------------------------------------------ MAX-M10S
    pins = [gnd(1),
            P(2, "TXD", "TXD", "sig_out", "UART TX (PIO 1): NMEA/UBX data out of the module. Leave open if not used (data sheet Table 10). Level = V_IO.", drives_v=3.3),
            P(3, "RXD", "RXD", "sig_in", "UART RX (PIO 0): commands into the module. Leave open if not used."),
            P(4, "TIMEPULSE", "TIMEPULSE", "sig_out", "Time pulse signal, shared with the SAFEBOOT_N pin (PIO 4). Data sheet: the receiver enters safeboot mode if this pin is low at start-up.", drives_v=3.3),
            P(5, "EXTINT", "EXTINT", "sig_in", "External interrupt (PIO 5). Leave open if not used."),
            P(6, "V_BCKP", "V_BCKP", "power", "Backup voltage supply (1.65 V to 3.6 V, Table 13). Keeps the clock and the satellite almanac alive so a restart is a fast hot start.", accepts=[1.65, 3.6], tags=["1.65-3.6 V"]),
            P(7, "V_IO", "V_IO", "power", "IO voltage supply: 1.76 V to 1.98 V when VIO_SEL is tied to GND, 2.7 V to 3.6 V when VIO_SEL is open (Table 13).", accepts=[1.76, 3.6], tags=["1.76-3.6 V"]),
            P(8, "VCC", "VCC", "power", "Main supply, 1.76 V to 3.6 V (Table 13).", accepts=[1.76, 3.6], tags=["1.76-3.6 V"]),
            P(9, "RESET_N", "RESET_N", "ctl", "System reset, active low. Hold it low for at least 1 ms to reset (Table 10)."),
            gnd(10),
            P(11, "RF_IN", "RF_IN", "analog", "GNSS signal input, 50 ohm. Connect an active or passive GNSS antenna; DC-block it if the antenna bias is not wanted."),
            gnd(12),
            P(13, "LNA_EN", "LNA_EN", "sig_out", "On/Off control of an external LNA or active antenna (PIO 7). Default output high in continuous mode (Table 11).", drives_v=3.3),
            P(14, "VCC_RF", "VCC_RF", "analog", "Output voltage of the RF section: it can bias an active antenna through a suitable inductor (Table 10: output)."),
            P(15, "VIO_SEL", "VIO_SEL", "ctl", "Voltage selector for the V_IO supply: connect to GND for a 1.8 V supply, or leave open for 3.3 V (Table 10)."),
            P(16, "SDA", "SDA", "io", "I2C data (PIO 2). Leave open if not used.", drives_v=3.3),
            P(17, "SCL", "SCL", "sig_in", "I2C clock (PIO 3). Leave open if not used."),
            P(18, "SAFEBOOT_N", "SAFEBOOT_N", "sig_in", "Safeboot mode, active low. Leave open if not used; it is tied to TIMEPULSE through a 1 kohm resistor.")]
    pads = []
    for k in range(1, 10):
        pads.append(dict(n=str(k), t="smd", x=4.85, y=round(-4.4 + 1.1 * (k - 1), 3), w=1.0, h=0.8, drill=0))
    for k in range(10, 19):
        pads.append(dict(n=str(k), t="smd", x=-4.85, y=round(4.4 - 1.1 * (k - 10), 3), w=1.0, h=0.8, drill=0))
    lcc_module("max-m10s", "u-blox MAX-M10S (GNSS receiver module)", pins, pads, (-4.85, -5.05, 4.85, 5.05, 0.8, 2.5), (-4.4, -4.6, 4.4, 4.6), None,
               [["Supply", "VCC 1.76 V to 3.6 V; V_IO 1.76-1.98 V or 2.7-3.6 V; V_BCKP 1.65 V to 3.6 V (data sheet Table 13)"],
                ["GNSS", "Concurrent reception of four GNSSs (GPS, GLONASS, Galileo, BeiDou) (data sheet)"],
                ["Size", "9.7 x 10.1 x 2.5 mm typical (data sheet Table 21)"],
                ["Pad pitch", "1.1 mm (data sheet Table 21, symbol E)"],
                ["Temperature", "-40 to +85 C operating (data sheet Table 13)"]],
               "A 9.7 x 10.1 mm u-blox M10 GNSS receiver with 18 castellated pads, low power (25 mW in continuous tracking), UART and I2C.",
               ["3.3 V / 1.8 V part: no Uno wiring is given. Its inputs are not 5 V tolerant (data sheet: V_PIO max V_IO + 0.3 V, max 3.6 V). Use a 3.3 V board or a level shifter.",
                "Pin 15 VIO_SEL decides the I/O level: left open it needs 2.7 V to 3.6 V on V_IO, tied to GND it needs 1.76 V to 1.98 V. Setting it wrong makes the serial lines unreadable.",
                "TIMEPULSE and SAFEBOOT_N are tied together through 1 kohm (pins 4 and 18): do not pull TIMEPULSE low at power-up or the receiver boots into safeboot mode.",
                "It needs an antenna: a passive patch directly on RF_IN, or an active antenna with the LNA_EN and VCC_RF pins; without a clear sky view it will not get a fix."],
               [S("u-blox MAX-M10S data sheet UBX-20035208 R08 (PDF)", URL_M10S, "Table 10 pin assignment (18 pins), Figure 2 top view, Tables 11 and 13 electrical, Table 21 and Figure 4 mechanical, features")],
               ["UART", "I2C", "GNSS"], "Pad pitch, pad width, edge distances and the 9.7 x 10.1 x 2.5 mm outline come from the data sheet's Table 21 and Figure 4; pad length and the shield can are approximate. Pin numbering is from the top-view pin figure (pin 1 bottom right, counter-clockwise).", "MAX-M10S", 9600, 14,
               "It has no antenna on board: you connect one to RF_IN.")

    # ------------------------------------------------------------------ NEO-M9N and NEO-M8N
    def neo_pins(m9):
        vb = (1.65, 3.6) if m9 else (1.4, 3.6)
        vcc = (2.7, 3.6)
        usb = (3.0, 3.6)
        nm = "NEO-M9N-00B" if m9 else "NEO-M8N"
        tbl = "Table 9" if m9 else "Table 6"
        reserved = [15, 16, 17] if m9 else [15, 16, 17]
        p = [P(1, "SAFEBOOT_N", "SAFEBOOT_N", "sig_in", f"Used for firmware updates and reconfiguration: leave it open ({tbl})."),
             P(2, "D_SEL", "D_SEL", "ctl", f"Interface select: open or VCC = UART + I2C (DDC); GND = SPI ({tbl})."),
             P(3, "TIMEPULSE", "TIMEPULSE", "sig_out", "Time pulse, 1 PPS.", drives_v=3.3),
             P(4, "EXTINT", "EXTINT", "sig_in", "External interrupt."),
             P(5, "USB_DM", "USB_DM", "io", "USB data minus."),
             P(6, "USB_DP", "USB_DP", "io", "USB data plus."),
             P(7, "V_USB", "V_USB" if m9 else "VDD_USB", "power", f"USB supply, {usb[0]} V to {usb[1]} V. Tie it to VCC if USB is not used.", accepts=list(usb), tags=[f"{usb[0]}-{usb[1]} V"]),
             P(8, "RESET_N", "RESET_N", "ctl", "Reset, active low (internal pull-up)."),
             P(9, "VCC_RF", "VCC_RF", "analog", "Voltage for an external LNA / active antenna (output, about VCC)."),
             gnd(10),
             P(11, "RF_IN", "RF_IN", "analog", "GNSS signal input, 50 ohm."),
             gnd(12), gnd(13),
             P(14, "LNA_EN", "LNA_EN", "sig_out", "Antenna / LNA control output.", drives_v=3.3)]
        for r in reserved:
            p.append(P(r, f"RSVD_{r}", "Reserved", "nc", f"Reserved: do not connect (data sheet {tbl})."))
        p += [P(18, "SDA", "SDA / SPI CS_N", "io", "I2C (DDC) data if D_SEL is open or VCC; SPI chip select if D_SEL is GND.", drives_v=3.3),
              P(19, "SCL", "SCL / SPI SCK", "io", "I2C (DDC) clock if D_SEL is open or VCC; SPI clock if D_SEL is GND.", drives_v=3.3),
              P(20, "TXD", "TXD / SPI MISO", "sig_out", "UART output if D_SEL is open or VCC; SPI MISO if D_SEL is GND.", drives_v=3.3),
              P(21, "RXD", "RXD / SPI MOSI", "sig_in", "UART input if D_SEL is open or VCC; SPI MOSI if D_SEL is GND."),
              P(22, "V_BCKP", "V_BCKP", "power", f"Backup supply, {vb[0]} V to {vb[1]} V: keeps the real-time clock and satellite data for fast restarts.", accepts=list(vb), tags=[f"{vb[0]}-{vb[1]} V"]),
              P(23, "VCC", "VCC", "power", f"Supply voltage, {vcc[0]} V to {vcc[1]} V.", accepts=list(vcc), tags=[f"{vcc[0]}-{vcc[1]} V"]),
              gnd(24)]
        return p
    for cid, name, m9, urlx, ver, summ in (("neo-m9n", "u-blox NEO-M9N-00B (GNSS receiver module)", True, URL_M9N, "UBX-19014285 R08", "A 12.2 x 16.0 mm u-blox M9 GNSS module with 24 castellated pads: concurrent reception of up to four GNSS, UART, I2C, SPI and USB."),
                                           ("neo-m8n", "u-blox NEO-M8N (GNSS receiver module)", False, URL_M8, "UBX-15031086", "A 12.2 x 16.0 mm u-blox M8 GNSS module with 24 castellated pads: up to three concurrent GNSS, UART, DDC (I2C), SPI and USB.")):
        pins = neo_pins(m9)
        tbl = "Table 9" if m9 else "Table 6"
        lcc_module(cid, name, pins, neo_pads(None), (-6.1, -8.0, 6.1, 8.0, 0.8, 2.4), (-5.6, -7.5, 5.6, 7.5), None,
                   [["Supply", "VCC 2.7 V to 3.6 V, typical 3.0 V (data sheet operating conditions)"],
                    ["Size", "12.2 x 16.0 x 2.4 mm typical (data sheet mechanical dimensions)"],
                    ["Pad pitch", "1.1 mm (data sheet symbol E)"],
                    ["GNSS", "Up to four concurrent GNSS (GPS, GLONASS, BeiDou, Galileo) (data sheet)" if m9 else "Up to three GNSS systems at once (GPS/Galileo with BeiDou or GLONASS) (data sheet)"],
                    ["Temperature", "-40 to +85 C operating (data sheet operating conditions)"]],
                   summ,
                   ["3.0 V part: VCC is 2.7 V to 3.6 V (data sheet). No Uno wiring is given; the I/O is not 5 V tolerant (input pin voltage max 3.6 V). Use a 3.3 V board.",
                    "Leave SAFEBOOT_N (pin 1) open and keep the 'Reserved' pads (15, 16, 17) unconnected. D_SEL (pin 2) open = UART and I2C; tied to GND = SPI, which changes the meaning of pins 18 to 21.",
                    "Pins 12 and 13 and pin 10 are ground, plus pin 24: tie them all to ground. Pin 14 (LNA_EN) is the antenna control output used with active antennas.",
                    "Pin 1 is at the bottom right in the top view and the pins count counter-clockwise, which is the opposite of a DIP: on a footprint, compare with the data sheet's top-view pin figure."],
                   [S(f"u-blox {name.split(' ')[1]} data sheet {ver} (PDF)", urlx, f"{tbl} pin assignment (24 pins), Figure 2 top view (rendered), operating conditions, mechanical dimension table and Figure 4/5")],
                   ["UART", "I2C", "SPI", "USB", "GNSS"], "Pad pitch (1.1 mm), edge distances (1.0 mm), the 3.0 mm gap between the groups of 5 and 7 pads and the 12.2 x 16.0 x 2.4 mm outline come from the data sheet's mechanical table; pad length and the shield can are approximate. Pin 1 bottom right, counter-clockwise, from the top-view pin figure.",
                   "NEO-M9N" if m9 else "NEO-M8N", 9600, 18, "It has no antenna on board: connect one to RF_IN.")

    # ------------------------------------------------------------------ SAM-M10Q
    pins = [gnd(1), P(2, "V_IO", "V_IO", "power", "IO voltage supply, 2.7 V to VCC (max 3.6 V) (Table 11).", accepts=[2.7, 3.6], tags=["2.7-3.6 V"]),
            P(3, "V_BCKP", "V_BCKP", "power", "Backup voltage supply, 1.65 V to 3.6 V (Table 11).", accepts=[1.65, 3.6], tags=["1.65-3.6 V"]),
            gnd(4), gnd(5), gnd(6),
            P(7, "TIMEPULSE", "TIMEPULSE", "sig_out", "Time pulse signal (PIO 4), shared with SAFEBOOT_N: if low at start-up the receiver enters safeboot mode.", drives_v=3.3),
            P(8, "SAFEBOOT_N", "SAFEBOOT_N", "sig_in", "Safeboot mode, leave open (tied to TIMEPULSE through 1 kohm)."),
            P(9, "SDA", "SDA", "io", "I2C data (PIO 2).", drives_v=3.3),
            gnd(10), gnd(11),
            P(12, "SCL", "SCL", "sig_in", "I2C clock (PIO 3)."),
            P(13, "TXD", "TXD", "sig_out", "UART TX (PIO 1).", drives_v=3.3),
            P(14, "RXD", "RXD", "sig_in", "UART RX (PIO 0)."),
            gnd(15), gnd(16),
            P(17, "VCC", "VCC", "power", "Main voltage supply, 2.7 V to 3.6 V (Table 11).", accepts=[2.7, 3.6], tags=["2.7-3.6 V"]),
            P(18, "RESET_N", "RESET_N", "ctl", "System reset, active low; hold low at least 1 ms."),
            P(19, "EXTINT", "EXTINT", "sig_in", "External interrupt (PIO 5)."),
            gnd(20)]
    pads = []
    pitch, cen = 1.52, 5.7
    for k in range(5):
        o = (k - 2) * pitch
        pads.append(dict(n=str(1 + k), t="smd", x=-cen, y=round(o * -1, 3), w=1.8, h=1.2, drill=0))     # left, top to bottom
        pads.append(dict(n=str(6 + k), t="smd", x=round(o, 3), y=-cen, w=1.2, h=1.8, drill=0))          # bottom, left to right
        pads.append(dict(n=str(11 + k), t="smd", x=cen, y=round(o, 3), w=1.8, h=1.2, drill=0))          # right, bottom to top
        pads.append(dict(n=str(16 + k), t="smd", x=round(-o, 3), y=cen, w=1.2, h=1.8, drill=0))         # top, right to left
    extra = ["kit.box('patch', 12.5, 12.5, 2.5, 0, 0, 5.2, kit.mat('ceramic_patch', (0.45, 0.4, 0.3), 0, .5), 0.2)",
             "kit.part_anchor('patch', 0, 0, 8.2)"]
    pinpad = {p["id"]: p["_pad"] for p in pins}
    build = rf_build("u-blox SAM-M10Q.", pads, pinpad, (-7.75, -7.75, 7.75, 7.75, 0.8, 5.2), None, None, "SAM-M10Q", pcb="pcb_blue", extra=extra)
    sk = NMEA.format(name="SAM-M10Q", baud=9600)
    data, _ = module("sam-m10q", "u-blox SAM-M10Q (GNSS module with patch antenna)", "wireless",
                     "A 15.5 x 15.5 mm GNSS module with the antenna built in (a ceramic patch on top): 20 pads, UART and I2C, concurrent GPS, Galileo, GLONASS and BeiDou.",
                     ["UART", "I2C", "GNSS"],
                     [["Supply", "VCC 2.7 V to 3.6 V, V_IO 2.7 V to 3.6 V, V_BCKP 1.65 V to 3.6 V (data sheet Table 11)"],
                      ["GNSS", "Concurrent reception of four GNSS (GPS, Galileo, GLONASS, BeiDou) (data sheet)"],
                      ["Temperature", "-40 to +85 C operating (data sheet Table 11)"]],
                     pins, {"patch": ("Patch antenna", "The ceramic patch antenna that faces the sky (the 'patch antenna side' of the top view). The module needs no antenna cable."),
                            "pads": ("LCC edge pads", "20 pads, 5 on each side. Pad 1 is at the left end of the left column; numbers run 1-5 down the left, 6-10 left to right along the bottom, 11-15 up the right and 16-20 right to left along the top.")},
                     ["3.3 V part: no Uno wiring is given. VCC and V_IO are 2.7 V to 3.6 V (data sheet) and the pins are not 5 V tolerant; use a 3.3 V board or a level shifter.",
                      "Unlike the MAX-M10S there is no VIO_SEL pin: V_IO must be 2.7 V to 3.6 V (and not above VCC) (data sheet Table 11).",
                      "The module has a patch antenna on one face only: mount the patch side facing the sky with a ground plane under it and no metal over it.",
                      "Pin numbering goes around the four sides (1-5, 6-10, 11-15, 16-20); the TIMEPULSE (7) / SAFEBOOT_N (8) pair is on the bottom side."],
                     [S("u-blox SAM-M10Q data sheet UBX-22013293 R03 (PDF, SparkFun-hosted copy)", URL_SAM, "Table 9 pin assignment (20 pins), Figure 2 top view (rendered), Tables 10 and 11, Figure 3 and table mechanical")],
                     "esp32:esp32:esp32", "Print the NMEA stream", "sam_m10q_nmea", sk, build,
                     "Outline 15.5 x 15.5 mm and height 6.3 mm are the typical values of the data sheet's mechanical table (an image in the PDF, read from the rendered page); the pad pitch (1.52 mm) and pad size are derived from the dimension table values (B 7.6, I 1.5, J 13.2) and the numbering from the top-view pin figure: approximate (the exact pad geometry is only in the drawing). The patch is a simple slab.", size=22)
    emit("sam-m10q", build, data, "sam_m10q_nmea", sk)


if __name__ == "__main__":
    build_all()
