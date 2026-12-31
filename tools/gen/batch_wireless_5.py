"""Batch wireless_5: Raytac MDBT42Q (nRF52832) and MDBT50Q (nRF52840) Bluetooth LE modules.

Pin numbers, names and functions: Section 2.5 Pin Assignment and the 2.1 pin indication drawing (rendered and read) of the
Raytac specifications. Pad geometry: KiCad RF_Module Raytac_MDBT42Q / Raytac_MDBT50Q footprints (checked against the drawings).
"""
from batch_wireless_1 import *

MDBT42Q_URL = "https://www.espruino.com/datasheets/MDBT42Q-E.pdf"
MDBT50Q_URL = "https://cdn.sparkfun.com/assets/4/7/4/3/8/_nRF52840__MDBT50Q-1MV2___MDBT50Q-P1MV2_Ver.K_spec.pdf"

T42 = """1|GND|gnd|Ground. The pad must be connected to a solid ground plane.
2|P0.25|io|
3|P0.26|io|
4|P0.27|io|
5|P0.28|io|AIN4 analog input (SAADC/COMP/LPCOMP)
6|P0.29|io|AIN5 analog input (SAADC/COMP/LPCOMP)
7|P0.30|io|AIN6 analog input (SAADC/COMP/LPCOMP)
8|P0.31|io|AIN7 analog input (SAADC/COMP/LPCOMP)
9|DEC4|analog|1V3 regulator supply decoupling. Input from DC/DC converter. Output from 1V3 LDO. Leave it to the module's own decoupling.
10|DCC|analog|DC/DC converter output pin.
11|VDD|power|Power-supply pin.
12|GND|gnd|Ground. The pad must be connected to a solid ground plane.
13|P0.00|io|XL1: connection to the 32.768 kHz crystal (LFXO)
14|P0.01|io|XL2: connection to the 32.768 kHz crystal (LFXO)
15|P0.02|io|AIN0 analog input
16|P0.03|io|AIN1 analog input
17|P0.04|io|AIN2 analog input
18|P0.05|io|AIN3 analog input
19|P0.06|io|
20|P0.07|io|
21|P0.08|io|
22|P0.09|io|NFC1: NFC antenna connection
23|P0.10|io|NFC2: NFC antenna connection
24|GND|gnd|Ground. The pad must be connected to a solid ground plane.
25|P0.11|io|
26|P0.12|io|
27|P0.13|io|
28|P0.14|io|TraceData(3) trace port output
29|P0.15|io|TraceData(2) trace port output
30|P0.16|io|TraceData(1) trace port output
31|P0.17|io|
32|P0.18|io|TraceData(0) trace port output
33|P0.19|io|
34|P0.20|io|TraceCLK trace port clock output
35|P0.21|io|RESET: configurable as the system reset pin
36|SWDCLK|sig_in|Serial Wire debug clock input for debug and programming.
37|SWDIO|io|Serial Wire debug I/O for debug and programming.
38|P0.22|io|
39|GND|gnd|Ground. The pad must be connected to a solid ground plane.
40|P0.24|io|
41|P0.23|io|"""

T50 = """1|GND|gnd|Ground.
2|GND|gnd|Ground.
3|P1.10|io|Standard drive, low frequency I/O only.
4|P1.11|io|Standard drive, low frequency I/O only.
5|P1.12|io|Standard drive, low frequency I/O only.
6|P1.13|io|Standard drive, low frequency I/O only.
7|P1.14|io|Standard drive, low frequency I/O only.
8|P1.15|io|Standard drive, low frequency I/O only.
9|P0.03|io|AIN1 analog input. Standard drive, low frequency I/O only.
10|P0.29|io|AIN5 analog input. Standard drive, low frequency I/O only.
11|P0.02|io|AIN0 analog input. Standard drive, low frequency I/O only.
12|P0.31|io|AIN7 analog input. Standard drive, low frequency I/O only.
13|P0.28|io|AIN4 analog input. Standard drive, low frequency I/O only.
14|P0.30|io|AIN6 analog input. Standard drive, low frequency I/O only.
15|GND|gnd|Ground.
16|P0.27|io|
17|P0.00|io|XL1: connection for the 32.768 kHz crystal.
18|P0.01|io|XL2: connection for the 32.768 kHz crystal.
19|P0.26|io|
20|P0.04|io|AIN2 analog input.
21|P0.05|io|AIN3 analog input.
22|P0.06|io|
23|P0.07|io|TRACECLK trace buffer clock.
24|P0.08|io|
25|P1.08|io|
26|P1.09|io|TRACEDATA3 trace buffer data.
27|P0.11|io|TRACEDATA2 trace buffer data.
28|VDD|power|Power supply.
29|P0.12|io|TRACEDATA1 trace buffer data.
30|VDDH|power|High voltage power supply.
31|DCCH|analog|DC/DC converter output.
32|VBUS|power|5 V input for the USB 3.3 V regulator.
33|GND|gnd|Ground.
34|D-|io|USB D-.
35|D+|io|USB D+.
36|P0.14|io|
37|P0.13|io|
38|P0.16|io|
39|P0.15|io|
40|P0.18|io|nRESET: configurable as the system reset. Recommended usage: QSPI CSN.
41|P0.17|io|
42|P0.19|io|Recommended usage: QSPI SCK.
43|P0.21|io|Recommended usage: QSPI.
44|P0.20|io|
45|P0.23|io|Recommended usage: QSPI.
46|P0.22|io|Recommended usage: QSPI.
47|P1.00|io|TRACEDATA0 trace buffer data. Recommended usage: QSPI.
48|P0.24|io|
49|P0.25|io|
50|P1.02|io|Standard drive, low frequency I/O only.
51|SWDIO|io|Serial wire debug I/O for debug and programming.
52|P0.09|io|NFC1: NFC antenna connection. Standard drive, low frequency I/O only.
53|SWDCLK|sig_in|Serial wire debug clock input for debug and programming.
54|P0.10|io|NFC2: NFC antenna connection. Standard drive, low frequency I/O only.
55|GND|gnd|Ground.
56|P1.04|io|Standard drive, low frequency I/O only.
57|P1.06|io|Standard drive, low frequency I/O only.
58|P1.07|io|Standard drive, low frequency I/O only.
59|P1.05|io|Standard drive, low frequency I/O only.
60|P1.03|io|Standard drive, low frequency I/O only.
61|P1.01|io|Standard drive, low frequency I/O only."""


def nrf_pins(block, vdd, extra):
    out = []
    for ln in block.split("\n"):
        n, nm, kind, fn = ln.split("|", 3)
        n = int(n)
        pid = nm.replace(".", "_").replace("+", "P").replace("-", "N")
        if nm == "GND":
            pid = f"GND_{n}"
        tags = [f"pad {n}"]
        if kind == "gnd":
            out.append(pin(pid, "GND", "gnd", fn, tags, _pad=str(n)))
        elif kind == "power":
            lo, hi, txt = vdd.get(nm, vdd["VDD"])
            out.append(pin(pid, nm, "power", f"{fn} {txt}", tags + [f"{lo}-{hi} V"], accepts=[lo, hi], _pad=str(n)))
        elif kind == "analog":
            out.append(pin(pid, nm, "analog", fn + " Regulator pin (datasheet Section 2.5): do not load it.", tags, _pad=str(n)))
        elif kind == "sig_in":
            out.append(pin(pid, nm, "sig_in", fn, tags, _pad=str(n)))
        else:
            txt = "General-purpose digital I/O (datasheet 2.5)." + (" " + fn if fn else "") + extra.get(nm, "") + " Logic level follows VDD."
            out.append(pin(pid, nm, "io", txt, tags, drives_v="vcc", _pad=str(n)))
    return out


SK = '''// {name}: blink LED_BUILTIN. A bare {chip} module has no LED: this compiles for the Adafruit core's {board}.
// On your own board, wire an LED with a 330 ohm resistor to the {chip} GPIO you choose and change LED_PIN.
// This is a 1.7 V to 3.6 V part (see the datasheet): never connect it to a 5 V Uno.
const int LED_PIN = LED_BUILTIN;

void setup() {{
  pinMode(LED_PIN, OUTPUT);
}}

void loop() {{
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}}
'''


def nrf_module(cid, name, fp, pins, body, ant_len, dims, specs, summary, gotchas, srcs, interfaces, fqbn, chip, board, notes, label):
    pads, fab = fp_read(fp)
    pt = pad_table(pads)
    assert {p["_pad"] for p in pins} <= set(pt)
    nums = {p["_pad"] for p in pins}
    ptop = max(p["y"] + p["h"] / 2 for p in pads if p["n"] in nums)
    x0, y0, x1, y1 = body
    can = (x0 + 0.3, y0 + 0.3, x1 - 0.3, ptop + 0.3)
    ant = ("pcb", x0 + 0.8, ptop + 0.6, x1 - 0.8, y1 - 0.3)
    pinpad = {p["id"]: p["_pad"] for p in pins}
    build = rf_build(f"{name}.", pads, pinpad, (x0, y0, x1, y1, 0.8, dims[2]), can, ant, label, pcb="pcb")
    sk = SK.format(name=name, chip=chip, board=board)
    parts_text = {"can": ("Metal shield can", f"The shield over the {chip} SoC and its 32 MHz crystal."),
                  "antenna": ("Antenna area", "The antenna end of the board. Raytac's keep-out guidance applies here: no copper, no ground, no metal near it on your board."),
                  "pads": ("Edge pads", f"The {len(pins)} numbered pads, pad 1 at the top left (GND), as drawn in the datasheet's top-view pin indication.")}
    data, _ = module(cid, name, "wireless", summary, interfaces, specs, pins, parts_text, gotchas, srcs, fqbn, "Blink the on-board LED",
                     cid.replace("-", "_") + "_blink", sk, build, notes, size=20)
    emit(cid, build, data, cid.replace("-", "_") + "_blink", sk)


def build_all():
    vdd42 = {"VDD": (1.7, 3.6, "Supply range 1.7 V to 3.6 V (datasheet features). Put 100 nF and 4.7 uF capacitors near it.")}
    nrf_module("raytac-mdbt42q", "Raytac MDBT42Q (nRF52832 Bluetooth LE module)", "Raytac_MDBT42Q", nrf_pins(T42, vdd42, {"P0.21": " Can be configured as the system reset (RESET).", "P0.09": " Shared with NFC1.", "P0.10": " Shared with NFC2."}),
               (-5.0, -8.0, 5.0, 8.0), 3.8, (10.0, 16.0, 2.2),
               [["Chip", "Nordic nRF52832 with a 32 MHz crystal inside the module (datasheet Section 3)"],
                ["Supply", "1.7 V to 3.6 V (datasheet features)"],
                ["Size", "16 x 10 x 2.2 mm (datasheet Section 2.1)"],
                ["Variants", "MDBT42Q-512K (chip/ceramic antenna) and MDBT42Q-P512K (PCB antenna), 512 K flash, 64 kb RAM (datasheet Section 4 model table)"]],
               "A 16 x 10 mm Bluetooth LE module with the Nordic nRF52832, an on-module 32 MHz crystal and shield, 41 solder pads on three edges.",
               ["Not for an Uno: VDD is 1.7 V to 3.6 V (datasheet) and every GPIO is at VDD level. No Uno wiring example is given.",
                "Pin 9 (DEC4) and pin 10 (DCC) are regulator pins, not GPIOs: leave them alone; the module supplies its own parts.",
                "Pins 22 and 23 (P0.09, P0.10) are the NFC antenna pins, and P0.21 (pin 35) can be the reset line: they only act as GPIO if the firmware (UICR) says so.",
                "Program it over SWD (pins 36 SWDCLK and 37 SWDIO) with a J-Link or similar; the module has no USB port."],
               [S("Raytac MDBT42Q / MDBT42Q-P specification (PDF, Espruino-hosted copy)", MDBT42Q_URL, "Section 2.1 PCB dimensions and top-view pin indication, Section 2.5 pin assignment (pins 1 to 41), features, Section 3 and 4"),
                kicad("RF_Module.pretty/Raytac_MDBT42Q.kicad_mod", "pad centres and sizes (41 pads)")],
               ["Bluetooth LE", "SPI", "I2C", "UART", "NFC"], "adafruit:nrf52:feather52832", "nRF52832", "Feather nRF52832",
               "Pad positions from KiCad's Raytac_MDBT42Q footprint (41 pads, checked against the datasheet top-view pin indication); outline 10 x 16 mm and height 2.2 mm from the datasheet; the shield and antenna split is approximate.", "MDBT42Q")
    vdd50 = {"VDD": (1.7, 3.6, "Supply pin for use below 3.6 V (datasheet: supply from VDDH when the highest input voltage is 3.6 V or more). Put 100 nF and 4.7 uF capacitors near it."),
             "VDDH": (3.6, 5.5, "High-voltage supply, for inputs of 3.6 V or more; overall supply range of the chip 1.7 V to 5.5 V (datasheet features)."),
             "VBUS": (5.0, 5.5, "Needs 5 V from USB for the internal 3.3 V USB regulator; overall supply range 1.7 V to 5.5 V (datasheet features).")}
    nrf_module("raytac-mdbt50q", "Raytac MDBT50Q-1MV2 (nRF52840 Bluetooth LE + USB module)", "Raytac_MDBT50Q", nrf_pins(T50, vdd50, {"P0.18": " Can be configured as the system reset (nRESET).", "P0.09": " Shared with NFC1.", "P0.10": " Shared with NFC2."}),
               (-5.25, -7.75, 5.25, 7.75), 3.6, (10.5, 15.5, 2.05),
               [["Chip", "Nordic nRF52840: ARM Cortex-M4 with FPU at 64 MHz, 1 MB flash, 256 KB RAM (datasheet features)"],
                ["Supply", "1.7 V to 5.5 V (datasheet features)"],
                ["Size", "15.5 x 10.5 x 2.05 mm (datasheet Section 2.1)"],
                ["Radio", "Bluetooth 5, IEEE 802.15.4, 2.4 GHz proprietary; +8 dBm TX power down to -20 dBm (datasheet features)"],
                ["Interfaces", "USB 2.0 full speed, QSPI, SPI, TWI, UART, I2S, PDM, NFC-A tag, 48 GPIO (datasheet features)"]],
               "A 15.5 x 10.5 mm Bluetooth 5 module with the nRF52840: native USB, 1 MB flash, 256 KB RAM, NFC tag and 61 pads, widely used under dev boards.",
               ["Not for an Uno: GPIO levels follow VDD (1.7 V to 3.6 V) and the USB regulator input VBUS is a separate 5 V pin. No Uno wiring example is given.",
                "Pins 3 to 14, 50, 52, 54 and 56 to 61 are listed as standard drive, low frequency I/O only (datasheet 2.5): do not use them for fast SPI or QSPI.",
                "Three supply pins: VDD (pin 28) for 3.3 V rails, VDDH (pin 30) for higher inputs, VBUS (pin 32) for the USB regulator. Do not wire all three to different rails without reading the datasheet's Section 8 reference schematics.",
                "P0.18 (pin 40) is the reset pin if it is configured as such; pads 52 and 54 (P0.09, P0.10) are the NFC pins.",
                "The 61-pad footprint has staggered inner pads; you need the exact land pattern from Raytac's Section 2.2 to solder it."],
               [S("Raytac MDBT50Q-1MV2 / MDBT50Q-P1MV2 specification Ver. K (PDF, SparkFun-hosted copy)", MDBT50Q_URL, "Section 2.1 PCB dimensions and pin indication, Section 2.5 pin assignment (61 pins), features"),
                kicad("RF_Module.pretty/Raytac_MDBT50Q.kicad_mod", "pad centres and sizes (61 pads)")],
               ["Bluetooth LE", "USB", "SPI", "I2C", "UART", "NFC"], "adafruit:nrf52:feather52840", "nRF52840", "Feather nRF52840 Express",
               "Pad positions from KiCad's Raytac_MDBT50Q footprint (61 pads, spot-checked against the datasheet pin indication); outline 10.5 x 15.5 mm and 2.05 mm height from the datasheet; the shield and antenna split is approximate.", "MDBT50Q")


if __name__ == "__main__":
    build_all()
