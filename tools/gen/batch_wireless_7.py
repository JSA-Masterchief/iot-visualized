"""Batch wireless_7: Semtech SX126x LoRa modules: Ebyte E22-900M30S (22 stamp-hole pads, 1 W) and Seeed Wio-SX1262 (12 SMT pads).

Pin numbers and names: the Ebyte E22 series user manual v1.10 (pin table, dimension figure rendered and read) and the Seeed
Wio-SX1262 module datasheet (pinout table, PCB footprint figure rendered and read). Pad positions are built from the
dimensions printed in those figures (no KiCad footprint exists for either module).
"""
from batch_wireless_1 import *

E22_URL = "https://cdn.hackaday.io/files/1614916909230944/E22_Usermanual_EN_v1.10.pdf"
WIO_URL = "https://files.seeedstudio.com/products/SenseCAP/Wio_SX1262/Wio-SX1262_Module_Datasheet.pdf"


def P(n, pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [f"pad {n}"] + list(kw.pop("tags", [])), _pad=str(n), **kw)


SK = '''// {name}: reset the SX1262 and watch its BUSY pin. 3.3 V logic: use a 3.3 V board (ESP32 here), not a 5 V Uno.
// Wiring (ESP32): NRST to GPIO4, BUSY to GPIO5, VCC and GND to the supply (see the pin notes), antenna on ANT.
// After a reset the radio holds BUSY high while it starts, then BUSY goes low and it can take SPI commands.
const int NRST_PIN = 4;
const int BUSY_PIN = 5;

void setup() {{
  Serial.begin(115200);
  pinMode(NRST_PIN, OUTPUT);
  pinMode(BUSY_PIN, INPUT);
  digitalWrite(NRST_PIN, LOW);
  delay(10);
  digitalWrite(NRST_PIN, HIGH);
  unsigned long t0 = millis();
  while (digitalRead(BUSY_PIN) == HIGH && millis() - t0 < 1000) {{
    delay(1);
  }}
  Serial.print("BUSY went low after ");
  Serial.print(millis() - t0);
  Serial.println(" ms");
}}

void loop() {{
  Serial.print("BUSY = ");
  Serial.println(digitalRead(BUSY_PIN));
  delay(1000);
}}
'''


def build_all():
    # ------------------------------------------------------------------ E22-900M30S
    ys = {}
    for k in range(8):
        ys[12 + k] = 2.61 + 2.54 * k
        ys[11 - k] = 2.61 + 2.54 * k
    for j, (l, r) in enumerate(((20, 3), (21, 2), (22, 1))):
        ys[l] = 27.99 + 2.54 * j
        ys[r] = 27.99 + 2.54 * j
    pads = []
    for n in range(1, 23):
        x = -11.5 if n >= 12 else 11.5
        if n in (20, 21, 22):
            x = -11.5
        pads.append(dict(n=str(n), t="smd", x=x, y=round(19.25 - ys[n], 3), w=1.9, h=1.5, drill=0))
    gnd = lambda n: P(n, f"GND_{n}", "GND", "gnd", f"Ground (pad {n}).")
    vcc = lambda n: P(n, f"VCC_{n}", "VCC", "power", "Power supply, 2.5 V to 5.5 V; Ebyte recommends an external ceramic filter capacitor. The 1 W transmit draws 600 to 700 mA, so the supply must be able to give that (user manual table 1.3).", accepts=[2.5, 5.5], tags=["2.5-5.5 V"])
    pins = [gnd(1), gnd(2), gnd(3), gnd(4), gnd(5),
            P(6, "RXEN", "RXEN", "sig_in", "RF switch RX control: connect an MCU IO; valid (receive path on) at a high level. 1.8 V to 3.7 V logic."),
            P(7, "TXEN", "TXEN", "sig_in", "RF switch TX control: connect an MCU IO or the module's DIO2; valid (transmit path on) at a high level."),
            P(8, "DIO2", "DIO2", "io", "Configurable IO port of the SX126x (can drive TXEN). 3.3 V logic.", drives_v=3.3),
            vcc(9), vcc(10), gnd(11), gnd(12),
            P(13, "DIO1", "DIO1", "io", "Configurable IO port of the SX126x, normally used as the interrupt line. 3.3 V logic.", drives_v=3.3),
            P(14, "BUSY", "BUSY", "sig_out", "State indicator output of the SX126x: high while the radio is busy; wait for low before every SPI command.", drives_v=3.3),
            P(15, "NRST", "NRST", "ctl", "Chip reset, active low."),
            P(16, "MISO", "MISO", "sig_out", "SPI data out of the module (master in, slave out). 3.3 V logic.", drives_v=3.3),
            P(17, "MOSI", "MOSI", "sig_in", "SPI data into the module. Not 5 V tolerant: the communication level is 1.8 V to 3.7 V."),
            P(18, "SCK", "SCK", "sig_in", "SPI clock input."),
            P(19, "NSS", "NSS", "sig_in", "SPI chip select, active low: pull low to start a transaction."),
            gnd(20),
            P(21, "ANT", "ANT", "analog", "RF stamp hole, 50 ohm impedance. The default antenna is the IPEX connector on the board; use this pad only for a soldered antenna."),
            gnd(22)]
    pinpad = {p["id"]: p["_pad"] for p in pins}
    extra = ["kit.box('ipx', 5.0, 4.0, 1.4, -7.0, -15.5, 0.85, P['steel'], 0.1)",
             "kit.cyl('ipx_ring', 1.0, 0.6, -7.0, -15.5, 2.25, P['gold'], 24)",
             "kit.part_anchor('ipex', -7.0, -15.5, 3.4)"]
    build = rf_build("Ebyte E22-900M30S.", pads, pinpad, (-12.0, -19.25, 12.0, 19.25, 0.8, 3.6), (-10.5, -11.5, 10.5, 18.0), None, "E22-900M30S", pcb="pcb_blue", extra=extra)
    sk = SK.format(name="E22-900M30S")
    data, _ = module("e22-900m30s", "Ebyte E22-900M30S (SX1262 LoRa, 30 dBm)", "wireless",
                     "A 24 x 38.5 mm 868/915 MHz LoRa module with the Semtech SX1262, 30 dBm (1 W) output, an RF switch and an IPEX antenna connector; 22 stamp-hole pads.",
                     ["SPI", "LoRa"],
                     [["Core IC", "SX1262 (user manual technical parameter table)"],
                      ["Frequency", "850 to 930 MHz (user manual model list)"],
                      ["Supply", "2.5 V to 5.5 V, typical 5 V (user manual table 1.3)"],
                      ["Communication level", "1.8 V to 3.7 V, typical 3.3 V (user manual table 1.3)"],
                      ["Output power", "30.0 dBm typical, 29.5 to 31 dBm (user manual table 1.3)"],
                      ["Sensitivity", "-150 dBm typical (user manual table 1.3)"],
                      ["Tx current", "650 mA typical, 700 mA maximum (user manual table 1.3)"],
                      ["Size", "38.5 x 24 x 3.6 mm (user manual technical parameter table)"],
                      ["Temperature", "-40 to 85 C operating (user manual technical parameter table)"]],
                     pins,
                     {"can": ("Metal shield", "The tin shield over the SX1262, the power amplifier and the RF switch."),
                      "ipex": ("IPEX antenna connector", "The U.FL-style connector at the bottom left corner. The datasheet says the default antenna is this connector; the ANT stamp hole is for an alternative soldered antenna."),
                      "pads": ("Stamp-hole pads", "22 half-hole pads: 12 to 19 down the left, 11 to 4 down the right, and 20 to 22 (left) and 3 to 1 (right) at the bottom, 7.6 mm below the other group.")},
                     ["The supply is 2.5 V to 5.5 V but the signal pins are 1.8 V to 3.7 V (user manual table 1.3), so an Uno's 5 V SPI cannot be wired straight to it: no Uno wiring is given. Use a 3.3 V board or level shifters.",
                      "At 30 dBm transmit the module pulls 600 to 700 mA (user manual): a USB-serial adapter's 3.3 V pin or a thin jumper supply browns out and resets the module.",
                      "Two RF switch control pins must be driven: RXEN (pad 6) high to receive, TXEN (pad 7) high to transmit; TXEN can be tied to DIO2 (pad 8). Driving both wrongly gives no signal.",
                      "Never transmit without an antenna on the IPEX connector: 1 W into an open port can damage the amplifier.",
                      "The manual's parameter table says 3.6 mm high but the dimension figure says 3.87 mm: allow the larger value in a tight enclosure."],
                     [S("Ebyte E22 series user manual v1.10 (PDF, Hackaday-hosted copy)", E22_URL, "Section 2.2.2 pin definition table (22 pins), Section 2.2.1 dimension figure (rendered), technical parameter table and table 1.3 for the 30S")],
                     "esp32:esp32:esp32", "Reset the radio and read BUSY", "e22_900m30s_busy", sk, build,
                     "Pad centres are built from the dimension figure of the E22-400M30S / E22-900M30S: 24.0 x 38.5 mm outline, 2.54 mm pad pitch, 2.61 mm top edge to the first pad, 7.6 mm gap, 5.46 mm bottom margin (all read from the figure); pad depth and the shield edges are approximate; the IPEX connector position is estimated from the figure.", size=34)
    emit("e22-900m30s", build, data, "e22_900m30s_busy", sk)

    # ------------------------------------------------------------------ Wio-SX1262
    pads = []
    for k in range(8):
        pads.append(dict(n=str(1 + k), t="smd", x=round(-5.8 + 1.33 + 1.27 * k, 3), y=-5.5 - 0.3, w=0.6, h=2.2, drill=0))
    for k, n in enumerate((12, 11, 10, 9)):
        pads.append(dict(n=str(n), t="smd", x=round(-5.8 + 2.6 + 1.27 * k, 3), y=5.5 + 0.3, w=0.6, h=2.2, drill=0))
    pins = [P(1, "RF_SW", "RF_SW", "sig_in", "External IO control of the internal RF switch (datasheet note 1: the transmit / receive switch follows the SX1262's DIO2 pin, high = transmit)."),
            P(2, "MISO", "MISO", "sig_out", "SPI MISO: data out of the module.", drives_v=3.3),
            P(3, "MOSI", "MOSI", "sig_in", "SPI MOSI: data into the module."),
            P(4, "SCK", "SCK", "sig_in", "SPI clock."),
            P(5, "NRST", "NRST", "ctl", "Reset signal, active low."),
            P(6, "NSS", "NSS", "sig_in", "SPI chip select."),
            P(7, "GND_7", "GND", "gnd", "Ground (pad 7)."),
            P(8, "VCC", "VCC", "power", "Supply voltage for the module: 1.8 V to 3.6 V, typical 3.3 V (datasheet operating range).", accepts=[1.8, 3.6], tags=["1.8-3.6 V"]),
            P(9, "ANT", "ANT", "analog", "RF input/output. The module's antenna is the IPEX connector (default); this pad is for a special SMT-pin version only."),
            P(10, "GND_10", "GND", "gnd", "Ground (pad 10)."),
            P(11, "BUSY", "BUSY", "sig_out", "Busy indicator of the SX1262.", drives_v=3.3),
            P(12, "DIO1", "DIO1", "io", "Multi-purpose digital IO, DIO1 of the SX1262 (typically the interrupt line).", drives_v=3.3)]
    pinpad = {p["id"]: p["_pad"] for p in pins}
    extra = ["kit.box('ufl', 2.6, 2.6, 1.0, 3.2, 3.4, 0.85, P['steel'], 0.1)",
             "kit.cyl('ufl_ring', 0.8, 0.4, 3.2, 3.4, 1.85, P['gold'], 24)",
             "kit.part_anchor('ufl', 3.2, 3.4, 2.7)"]
    build = rf_build("Seeed Wio-SX1262.", pads, pinpad, (-5.8, -5.5, 5.8, 5.5, 0.8, 2.95), (-5.4, -5.1, 1.0, 5.1), None, "Wio-SX1262", pcb="pcb_teal", extra=extra, can_label_size=0.9)
    sk = SK.format(name="Wio-SX1262")
    data, _ = module("wio-sx1262", "Seeed Wio-SX1262 (LoRa module, 862-930 MHz)", "wireless",
                     "An 11.6 x 11 mm LoRa module with the Semtech SX1262, 22 dBm output and an IPEX antenna connector, 12 SMT pads, SPI.",
                     ["SPI", "LoRa"],
                     [["Frequency", "862 to 930 MHz (module specifications table)"],
                      ["Supply", "1.8 V to 3.6 V, typical 3.3 V (operating range, module specifications)"],
                      ["Output power", "22 dBm maximum, 862-930 MHz (module specifications)"],
                      ["Size", "11.6 x 11 x 2.95 mm, 12-pin SMT package (module specifications)"],
                      ["Current", "125 mA transmit at 22 dBm, 7.6 mA receive, 1.62 uA sleep (module specifications)"],
                      ["Temperature", "-40 to 85 C operating (operating range)"]],
                     pins,
                     {"can": ("Metal shield", "The shield over the SX1262 radio, TCXO and RF switch."),
                      "ufl": ("IPEX antenna connector", "The small coaxial connector in the top right corner of the top view: the antenna goes here, not on the ANT pad."),
                      "pads": ("SMT pads", "12 pads at 1.27 mm pitch: 1 to 8 along the bottom edge, 9 to 12 along the top edge counting back right to left.")},
                     ["3.3 V part (1.8 V to 3.6 V, datasheet operating range; absolute maximum 3.9 V): no Uno wiring is given. Use a 3.3 V board.",
                      "The antenna connector is IPEX by default and the ANT pad is not connected on the standard module (datasheet note 2): do not solder a wire to it.",
                      "Datasheet note 1 says the transmit / receive switch is determined solely by the SX1262's DIO2 pin (DIO2 high = transmit, low = receive), while pad 1 RF_SW is listed as an external IO control of the switch gate: read the module schematic before driving RF_SW from a microcontroller.",
                      "TCXO power comes from the SX1262's DIO3 and must stay 200 mV below VCC (datasheet): do not use DIO3 as a user IO in firmware."],
                     [S("Seeed Wio-SX1262 module datasheet (PDF)", WIO_URL, "Section 2.1 pinout table (12 pins), operating range and module specifications table, Figure 9 PCB footprint (rendered), Figure 8 module appearance")],
                     "esp32:esp32:esp32", "Reset the radio and read BUSY", "wio_sx1262_busy", sk, build,
                     "Pad centres come from the datasheet's Figure 9 PCB footprint dimensions (1.33 mm and 2.60 mm offsets, 1.27 mm pitch, 11.6 x 11.0 mm outline; pad width 0.6 mm; pad length and the shield edge are approximate). The IPEX connector position is estimated from the module photo.", size=14)
    emit("wio-sx1262", build, data, "wio_sx1262_busy", sk)


if __name__ == "__main__":
    build_all()
