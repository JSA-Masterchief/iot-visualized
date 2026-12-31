"""Batch wireless_12: Quectel L80-R (GPS module with patch antenna, 12 pads) and Quectel L76-L (GNSS module, 18 LCC pins).

Pins: Quectel L80-R Hardware Design (Table 3 and Figure 2 rendered) and L76 & L76-L Hardware Design V3.2 (Table 4, Figure 2 rendered).
Geometry from the dimension figures of each document (pads positions approximate where the figure does not give all offsets)."""
from batch_wireless_1 import *
import batch_wireless_6 as W6

L80 = "https://atta.szlcsc.com/upload/public/pdf/source/20220527/3A05E11B37A3891E2217B4B1159372B8.pdf"
L76 = "https://www.quectel.com/content/uploads/2024/02/Quectel_L76L76-L_Hardware_Design_V3.2-3.pdf"
P = W6.P


def build_all():
    # ------------------------------------------------------------------ L80-R
    pins = [P(1, "RXD1", "RXD1", "sig_in", "UART receive data (commands into the module). Input high level 2.0 V to 3.6 V (Table 3). Default 9600 baud."),
            P(2, "TXD1", "TXD1", "sig_out", "UART transmit data (NMEA out of the module). Output high level 2.4 V to 3.1 V (Table 3).", drives_v=3.1),
            P(3, "GND_3", "GND", "gnd", "Ground (pin 3)."),
            P(4, "VCC", "VCC", "power", "Main power supply, 3.0 V to 4.3 V, nominal 3.3 V; supply current not less than 100 mA (Table 3).", accepts=[3.0, 4.3], tags=["3.0-4.3 V"]),
            P(5, "V_BCKP", "V_BCKP", "power", "Backup power for the RTC domain, 1.5 V to 4.3 V, nominal 3.3 V: connect a battery, or tie it to VCC (Table 3).", accepts=[1.5, 4.3], tags=["1.5-4.3 V"]),
            P(6, "PPS", "1PPS", "sig_out", "One pulse per second, 100 ms wide, synchronized on the rising edge; leave open if unused (Table 3).", drives_v=3.1),
            P(7, "RSVD_7", "RESERVED", "nc", "Reserved: keep this pin open."),
            P(8, "RSVD_8", "RESERVED", "nc", "Reserved: keep this pin open."),
            P(9, "NC_9", "NC", "nc", "Not connected."),
            P(10, "RESET", "RESET", "ctl", "System reset, active low; VIL max 0.8 V, VIH min 2.0 V. If unused keep it open or connect it to VCC (Table 3)."),
            P(11, "RSVD_11", "RESERVED", "nc", "Reserved: keep this pin open."),
            P(12, "GND_12", "GND", "gnd", "Ground (pin 12).")]
    pads = []
    for k in range(6):
        y = round(-6.35 + 2.54 * k, 3)
        pads.append(dict(n=str(1 + k), t="smd", x=6.5, y=y, w=1.9, h=1.0, drill=0))
        pads.append(dict(n=str(12 - k), t="smd", x=-6.5, y=y, w=1.9, h=1.0, drill=0))
    pinpad = {p["id"]: p["_pad"] for p in pins}
    extra = ["kit.box('patch', 12.0, 12.0, 2.2, 0, 0, 4.25, kit.mat('ceramic_patch', (0.45, 0.4, 0.3), 0, .5), 0.2)",
             "kit.part_anchor('patch', 0, 0, 6.6)"]
    build = rf_build("Quectel L80-R.", pads, pinpad, (-8.0, -8.0, 8.0, 8.0, 0.8, 6.45), None, None, "L80-R", pcb="pcb_blue", extra=extra)
    sk = W6.NMEA.format(name="L80-R", baud=9600)
    data, _ = module("l80-r", "Quectel L80-R (GPS module with patch antenna)", "wireless",
                     "A 16 x 16 mm GPS module with a built-in patch antenna and 12 solder pads at 2.54 mm pitch: UART NMEA output at 9600 baud, 1PPS, 22 tracking channels.",
                     ["UART", "GPS"],
                     [["Supply", "VCC 3.0 V to 4.3 V, typical 3.3 V; V_BCKP 1.5 V to 4.3 V (Table 3)"],
                      ["Size", "16 x 16 x 6.45 mm (key features table)"],
                      ["Receiver", "GPS L1 1575.42 MHz C/A code, 66 search channels, 22 simultaneous tracking channels (key features table)"],
                      ["Sensitivity", "-148 dBm acquisition, -165 dBm tracking (key features table)"],
                      ["Current", "25 mA acquisition, 20 mA tracking at 3.3 V (key features table)"],
                      ["Temperature", "-40 to +85 C normal operation (key features table)"]],
                     pins, {"patch": ("Patch antenna", "The ceramic patch antenna on top: it faces the sky. The incision of the patch does not indicate pin 1 (datasheet note)."),
                            "pads": ("Edge pads", "12 pads on the long sides: 1 to 6 up the right side (RXD1 bottom), 7 to 12 down the left; pin 1 is at the bottom right of the top view.")},
                     ["3.3 V part: VCC is 3.0 V to 4.3 V and the UART inputs allow 2.0 V to 3.6 V high level (Table 3), so an Uno's 5 V TX must not be wired to RXD1. No Uno wiring is given; use a 3.3 V board or a level shifter.",
                      "Pin numbering goes counter-clockwise starting at the bottom right of the top view; the patch antenna's incision does not mark pin 1 (datasheet note).",
                      "It needs a clear view of the sky and at least 100 mA of supply current; a first fix after a cold start is typically 15 s or more (datasheet TTFF table) outdoors.",
                      "Pins 7, 8 and 11 are reserved: keep them open; pin 9 is NC."],
                     [S("Quectel L80-R Hardware Design (PDF, LCSC-hosted copy)", L80, "Section 3.1 pin assignment figure 2 (rendered), Table 3 pin description (12 pins), key features table, Section 6 dimensions")],
                     "esp32:esp32:esp32", "Print the NMEA stream", "l80_r_nmea", sk, build,
                     "The 16 x 16 x 6.45 mm outline and 2.54 mm pad pitch are from the document (Figures 21 and 22); the pad offsets (6.5 mm from the centre line) and pad size are read from the figure and approximate; the patch is a simple slab.", size=22)
    emit("l80-r", build, data, "l80_r_nmea", sk)

    # ------------------------------------------------------------------ L76-L
    pins = [P(1, "GND_1", "GND", "gnd", "Ground (pin 1)."),
            P(2, "TXD", "TXD", "sig_out", "UART transmit: NMEA output, PMTK/PQ command input and firmware upgrade (Table 4). I/O domain 2.8 V (VOH 2.4 V min).", drives_v=2.8),
            P(3, "RXD", "RXD", "sig_in", "UART receive. VIH 2.1 V to 3.1 V (Table 8), so it is not 5 V tolerant."),
            P(4, "PPS", "1PPS", "sig_out", "One pulse per second, 100 ms wide, rising-edge synchronized; leave unconnected if unused.", drives_v=2.8),
            P(5, "STANDBY", "STANDBY", "sig_in", "Enter or exit Standby mode; internally pulled up, edge-triggered. Leave unconnected if unused."),
            P(6, "V_BCKP", "V_BCKP", "power", "Backup supply for the RTC domain, 1.5 V to 4.5 V, typical 3.3 V (Table 8).", accepts=[1.5, 4.5], tags=["1.5-4.5 V"]),
            P(7, "NC_7", "NC", "nc", "Not connected."),
            P(8, "VCC", "VCC", "power", "Main power supply, 2.8 V to 4.3 V, typical 3.3 V; load current not less than 150 mA (Tables 4 and 8).", accepts=[2.8, 4.3], tags=["2.8-4.3 V"]),
            P(9, "RESET_N", "RESET_N", "ctl", "Resets the module, active low (low level input below 0.7 V)."),
            P(10, "GND_10", "GND", "gnd", "Ground (pin 10)."),
            P(11, "RF_IN", "RF_IN", "analog", "GNSS antenna interface, 50 ohm characteristic impedance."),
            P(12, "GND_12", "GND", "gnd", "Ground (pin 12)."),
            P(13, "ANTON", "ANTON", "sig_out", "Controls the enable pin of an additional LNA and the power of an active antenna; leave unconnected if unused.", drives_v=2.8),
            P(14, "VDD_RF", "VDD_RF", "analog", "Output supply for external RF components, equal to VCC; powers an active antenna or LNA (off in standby)."),
            P(15, "NC_15", "NC", "nc", "Not connected."),
            P(16, "I2C_SDA", "RESERVED / I2C_SDA", "io", "Keep open on L76 / L76-L(L). On the L76-L module this pin is I2C_SDA (Table 4).", drives_v=2.8),
            P(17, "I2C_SCL", "RESERVED / I2C_SCL", "io", "Keep open on L76 / L76-L(L). On the L76-L module this pin is I2C_SCL (Table 4).", drives_v=2.8),
            P(18, "WAKEUP", "WAKEUP", "sig_in", "Wakes the module from Backup mode; keep open or pulled low before entering Backup mode (RTC domain).")]
    pads = []
    for k in range(9):
        y = round(4.4 - 1.1 * k, 3)
        pads.append(dict(n=str(1 + k), t="smd", x=-4.85, y=y, w=1.0, h=0.8, drill=0))
        pads.append(dict(n=str(10 + k), t="smd", x=4.85, y=round(-4.4 + 1.1 * k, 3), w=1.0, h=0.8, drill=0))
    pinpad = {p["id"]: p["_pad"] for p in pins}
    build = rf_build("Quectel L76-L.", pads, pinpad, (-4.85, -5.05, 4.85, 5.05, 0.8, 2.5), (-4.4, -4.6, 4.4, 4.6), None, "L76-L", pcb="pcb_blue")
    sk = W6.NMEA.format(name="L76-L", baud=9600)
    data, _ = module("l76-l", "Quectel L76-L (GNSS receiver module, 18 LCC pins)", "wireless",
                     "A 10.1 x 9.7 mm GNSS module (GPS and QZSS) with 18 LCC pins, UART and I2C, 2.8 V I/O and low-power modes; a small cousin of the L76.",
                     ["UART", "I2C", "GNSS"],
                     [["Supply", "VCC 2.8 V to 4.3 V, typical 3.3 V; V_BCKP 1.5 V to 4.5 V (Table 8)"],
                      ["I/O level", "Typical 2.8 V on the standard variants (L76 and L76-L), 1.8 V on L76-L(L) (Table 8)"],
                      ["Size", "10.1 mm x 9.7 mm x 2.5 mm (document overview)"],
                      ["UART default", "9600 bps, 8 bits, no parity, 1 stop bit (document UART section)"],
                      ["Constellation", "GPS and QZSS L1 C/A (features table)"]],
                     pins, {"can": ("Metal shield can", "The shield over the GNSS chip, SAW filter and LNA."),
                            "pads": ("LCC edge pads", "18 pads: 1 to 9 down the left of the top view, 10 to 18 up the right. Pin 1 (GND) is at the top left.")},
                     ["Not for an Uno: the I/O domain is 2.8 V (VIH max 3.1 V, Table 8), so an Uno's 5 V TX would damage the RXD pin. No Uno wiring is given.",
                      "Numbering here runs top-left, down the left side, then up the right side (Figure 2) which is the opposite direction to the u-blox MAX-M10S (pin 1 at the bottom right).",
                      "The I2C pins (16, 17) are only I2C on the L76-L variant; on the plain L76 they must be left open.",
                      "It needs 150 mA or more of supply current and an antenna (passive on RF_IN, or an active one powered by VDD_RF)."],
                     [S("Quectel L76 & L76-L Hardware Design V3.2 (PDF)", L76, "Figure 2 pin assignment (rendered), Table 4 pinout (18 pins), Table 8 recommended operating conditions, features table, Figure 26 dimensions")],
                     "esp32:esp32:esp32", "Print the NMEA stream", "l76_l_nmea", sk, build,
                     "Outline 9.7 x 10.1 x 2.5 mm and the 0.65 mm edge offset / 0.8 mm pad width are from Figure 26; the 1.1 mm pad pitch is assumed from the same-size u-blox LCC modules (approximate); the shield can is approximate.", size=14)
    emit("l76-l", build, data, "l76_l_nmea", sk)


if __name__ == "__main__":
    build_all()
