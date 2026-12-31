"""Batch wireless_8: sub-GHz / 2.4 GHz radio CHIPS in QFN-20 4 x 4 mm: TI CC1101 and Nordic nRF24L01+.

Pin numbers and names: TI CC1101 data sheet SWRS061I Table 19 and Nordic nRF24L01+ Product Specification v1.0 Table 1 and the
top-view pin figure (rendered and read). Pad geometry: KiCad Package_DFN_QFN QFN-20-1EP_4x4mm_P0.5mm_EP2.5x2.5mm.
"""
import re
from batch_wireless_1 import *

FP = "QFN-20-1EP_4x4mm_P0.5mm_EP2.5x2.5mm"


def P(n, pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"] + list(kw.pop("tags", [])), _pad=str(n), **kw)


def qfn_build(name, pins, label):
    pads, _ = fp_read(FP)
    plist = [(p["n"], round(p["x"], 3), round(p["y"], 3), p["w"], p["h"]) for p in pads]
    pinpad = {p["id"]: p["_pad"] for p in pins}
    return f'''"""{name}, QFN-20 4 x 4 mm. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint {FP} (exact); body box is the nominal 4 x 4 x 0.9 mm outline; marking illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PADS = {plist!r}
PINPAD = {pinpad!r}
for n, x, y, w, h in PADS:
    kit.box("lead", w, h, 0.1, x, y, 0.0, P["tin"])
kit.box("body", 4.0, 4.0, 0.8, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.06)
kit.cyl("pin1_dot", 0.2, 0.03, -1.4, 1.4, 0.9, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text({label!r}, 0.7, 0, -0.3, 0.91)
PADXY = {{}}
for n, x, y, w, h in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.3)
kit.part_anchor("die", 0, 0, 1.9)
kit.part_anchor("notch", -1.4, 1.4, 1.1)
kit.export()
'''


SK = '''// {name}: read the chip's status over SPI. 3.3 V part: use a 3.3 V board (ESP32 here). A bare chip also needs its crystal
// and matching network, so this sketch is for a module or breakout that uses it.
// Wiring (ESP32 default SPI): SCK GPIO18, MISO GPIO19, MOSI GPIO23, {cs} GPIO5.
#include <SPI.h>

const int CS_PIN = 5;

void setup() {{
  Serial.begin(115200);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin(18, 19, 23, CS_PIN);
}}

uint8_t xfer(uint8_t cmd) {{
  digitalWrite(CS_PIN, {act});
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  uint8_t status = SPI.transfer(cmd);
  SPI.endTransaction();
  digitalWrite(CS_PIN, {idle});
  return status;
}}

void loop() {{
  Serial.print("{what}: 0x");
  Serial.println(xfer({cmd}), HEX);
  delay(1000);
}}
'''


def build_all():
    # ------------------------------------------------------------------ CC1101
    vt = "1.8 - 3.6 V (data sheet Table 19)"
    pins = [P(1, "SCLK", "SCLK", "sig_in", "Serial configuration interface clock input (Table 19)."),
            P(2, "SO", "SO (GDO1)", "sig_out", "Serial configuration data output; optional general output pin when CSn is high (Table 19). Tri-state by default.", drives_v="vcc"),
            P(3, "GDO2", "GDO2", "sig_out", "Digital output for general use: test signals, FIFO status, clear channel indicator, divided crystal clock, serial RX data.", drives_v="vcc"),
            P(4, "DVDD", "DVDD", "power", "1.8 V to 3.6 V digital power supply for the digital I/O and the digital core regulator.", accepts=[1.8, 3.6], tags=["1.8-3.6 V"]),
            P(5, "DCOUPL", "DCOUPL", "analog", "1.6 V to 2.0 V digital supply output for decoupling only. Data sheet: it cannot be used to supply other devices."),
            P(6, "GDO0", "GDO0 (ATEST)", "io", "Digital output for general use; serial input for TX data; also an analog temperature-sensor and test pin.", drives_v="vcc"),
            P(7, "CSN", "CSn", "sig_in", "Serial configuration interface chip select, active low."),
            P(8, "XOSC_Q1", "XOSC_Q1", "analog", "Crystal oscillator pin 1, or external clock input."),
            P(9, "AVDD_9", "AVDD", "power", "1.8 V to 3.6 V analog power supply connection.", accepts=[1.8, 3.6], tags=["1.8-3.6 V"]),
            P(10, "XOSC_Q2", "XOSC_Q2", "analog", "Crystal oscillator pin 2."),
            P(11, "AVDD_11", "AVDD", "power", "1.8 V to 3.6 V analog power supply connection.", accepts=[1.8, 3.6], tags=["1.8-3.6 V"]),
            P(12, "RF_P", "RF_P", "analog", "Positive RF input to the LNA in receive mode and positive RF output of the PA in transmit mode (differential RF port)."),
            P(13, "RF_N", "RF_N", "analog", "Negative RF input / output of the differential RF port."),
            P(14, "AVDD_14", "AVDD", "power", "1.8 V to 3.6 V analog power supply connection.", accepts=[1.8, 3.6], tags=["1.8-3.6 V"]),
            P(15, "AVDD_15", "AVDD", "power", "1.8 V to 3.6 V analog power supply connection.", accepts=[1.8, 3.6], tags=["1.8-3.6 V"]),
            P(16, "GND_16", "GND", "gnd", "Analog ground connection."),
            P(17, "RBIAS", "RBIAS", "analog", "External bias resistor for the reference current."),
            P(18, "DGUARD", "DGUARD", "power", "Power supply connection for digital noise isolation. Connect it to the digital supply as the reference design shows.", accepts=[1.8, 3.6], tags=["1.8-3.6 V"]),
            P(19, "GND_19", "GND", "gnd", "Ground connection for digital noise isolation."),
            P(20, "SI", "SI", "sig_in", "Serial configuration interface data input.")]
    build = qfn_build("TI CC1101", pins, "CC1101")
    sk = SK.format(name="CC1101", cs="CSn", act="LOW", idle="HIGH", what="CC1101 SNOP strobe status byte", cmd="0x3D")
    data, _ = module("cc1101", "TI CC1101 sub-1 GHz transceiver (QFN-20)", "wireless",
                     "A low-power sub-1 GHz transceiver chip for the 315, 433, 868 and 915 MHz bands with an SPI interface, 64-byte FIFOs and packet handling, up to +12 dBm.",
                     ["SPI", "FSK", "OOK"],
                     [["Bands", "300-348 MHz, 387-464 MHz and 779-928 MHz (data sheet key features)"],
                      ["Supply", "1.8 V to 3.6 V (data sheet pin table, Table 19)"],
                      ["Data rate", "0.6 to 600 kbps, programmable (data sheet key features)"],
                      ["Output power", "up to +12 dBm (data sheet key features)"],
                      ["Sensitivity", "-116 dBm at 0.6 kBaud, 433 MHz, 1% packet error rate (data sheet key features)"],
                      ["Temperature", "-40 to 85 C (data sheet ordering table)"],
                      ["Package", "QFN-20, 4 x 4 mm (RGP) (data sheet packaging)"]],
                     pins,
                     {"die": ("Silicon die", "The CC1101 transceiver: radio, modem, packet handler and SPI interface in one QFN-20."),
                      "notch": ("Pin 1 marker", "The dot at the top left marks pin 1; pins count down the left side, along the bottom, up the right and back along the top.")},
                     ["Supply is 1.8 V to 3.6 V only: no Uno wiring is given for this bare chip. A bare QFN also needs a crystal, a balun and matching components (data sheet reference design).",
                      "GDO1 shares its pin with SO (pin 2): when CSn is low it is the SPI data output; when CSn is high it can be a status output. The default setting is a tri-state output.",
                      "DCOUPL (pin 5) is only a decoupling output, not a supply for other devices (data sheet).",
                      "Pins 9, 11, 14, 15 are four separate AVDD pins and pin 4 is DVDD: all must be powered and decoupled."],
                     [S("TI CC1101 low-power sub-1 GHz RF transceiver data sheet SWRS061I (PDF)", "https://www.ti.com/lit/ds/symlink/cc1101.pdf", "Table 19 pinout overview (20 pins), key features, packaging table (QFN RGP 20)"),
                      kicad(f"Package_DFN_QFN.pretty/{FP}.kicad_mod", "pad centres and sizes")],
                     "esp32:esp32:esp32", "Read the status byte over SPI", "cc1101_status", sk, build,
                     "Pad centres and sizes from KiCad's QFN-20-1EP_4x4mm_P0.5mm footprint (exact); the body is the nominal 4 x 4 mm QFN outline, the marking is illustrative. The exposed ground pad under the chip is drawn but is not a numbered pin in the data sheet pin table.", size=10)
    emit("cc1101", build, data, "cc1101_status", sk)

    # ------------------------------------------------------------------ nRF24L01+
    pins = [P(1, "CE", "CE", "sig_in", "Chip Enable: activates RX or TX mode (Table 1)."),
            P(2, "CSN", "CSN", "sig_in", "SPI chip select, active low."),
            P(3, "SCK", "SCK", "sig_in", "SPI clock."),
            P(4, "MOSI", "MOSI", "sig_in", "SPI slave data input."),
            P(5, "MISO", "MISO", "sig_out", "SPI slave data output, with a tri-state option.", drives_v="vcc"),
            P(6, "IRQ", "IRQ", "sig_out", "Maskable interrupt pin, active low.", drives_v="vcc"),
            P(7, "VDD_7", "VDD", "power", "Power supply, 1.9 V to 3.6 V DC (Table 1); 2.7 V to 3.3 V if input signals exceed 3.6 V (Table 3).", accepts=[1.9, 3.6], tags=["1.9-3.6 V"]),
            P(8, "VSS_8", "VSS", "gnd", "Ground (0 V)."),
            P(9, "XC2", "XC2", "analog", "Crystal pin 2 (analog output)."),
            P(10, "XC1", "XC1", "analog", "Crystal pin 1 (analog input)."),
            P(11, "VDD_PA", "VDD_PA", "analog", "Power supply OUTPUT (+1.8 V) for the internal power amplifier. Must be connected to ANT1 and ANT2 through the matching network (Table 1)."),
            P(12, "ANT1", "ANT1", "analog", "Antenna interface 1."),
            P(13, "ANT2", "ANT2", "analog", "Antenna interface 2."),
            P(14, "VSS_14", "VSS", "gnd", "Ground (0 V)."),
            P(15, "VDD_15", "VDD", "power", "Power supply, 1.9 V to 3.6 V DC.", accepts=[1.9, 3.6], tags=["1.9-3.6 V"]),
            P(16, "IREF", "IREF", "analog", "Reference current input: connect a 22 kohm resistor to ground (Table 1)."),
            P(17, "VSS_17", "VSS", "gnd", "Ground (0 V)."),
            P(18, "VDD_18", "VDD", "power", "Power supply, 1.9 V to 3.6 V DC.", accepts=[1.9, 3.6], tags=["1.9-3.6 V"]),
            P(19, "DVDD", "DVDD", "analog", "Internal digital supply OUTPUT, for decoupling only."),
            P(20, "VSS_20", "VSS", "gnd", "Ground (0 V).")]
    build = qfn_build("Nordic nRF24L01+", pins, "nRF24L01+")
    sk = SK.format(name="nRF24L01+", cs="CSN", act="LOW", idle="HIGH", what="nRF24L01+ STATUS register byte", cmd="0xFF")
    data, _ = module("nrf24l01p-chip", "Nordic nRF24L01+ 2.4 GHz transceiver (QFN-20)", "wireless",
                     "The chip on the cheap nRF24L01 modules: a 2.4 GHz transceiver with 250 kbps, 1 Mbps or 2 Mbps air rates and an SPI interface, in a 4 x 4 mm QFN-20.",
                     ["SPI"],
                     [["Supply", "1.9 V to 3.6 V (data sheet Table 3); 2.7 V to 3.3 V when input signals are above 3.6 V"],
                      ["Input voltage", "up to 5.25 V absolute maximum on inputs (data sheet Table 2)"],
                      ["Temperature", "-40 to +85 C operating (data sheet Table 3)"],
                      ["Air data rate", "250 kbps, 1 Mbps and 2 Mbps (data sheet)"],
                      ["Package", "QFN20 4x4 (data sheet pin assignment figure)"]],
                     pins,
                     {"die": ("Silicon die", "The nRF24L01+ transceiver: a 2.4 GHz GFSK radio with an SPI interface and the Enhanced ShockBurst packet engine."),
                      "notch": ("Pin 1 marker", "The dot at the top left marks pin 1 (CE); pins count down the left side, along the bottom, up the right and back along the top.")},
                     ["This is the bare chip: it needs a 16 MHz crystal, a 22 kohm IREF resistor and an antenna matching network to work. For a breadboard use the nRF24L01 module on a carrier. No Uno wiring example is given for the bare QFN.",
                      "The inputs are tolerant of up to 5.25 V (Table 2), but only when VDD is between 2.7 V and 3.3 V (Table 3): power it from the Uno's 3V3 pin or a regulator, never from 5 V.",
                      "Pins 11 (VDD_PA) and 19 (DVDD) are supply OUTPUTS for decoupling: do not feed them.",
                      "Pins 7, 15 and 18 are all VDD, and pins 8, 14, 17, 20 are all VSS: connect all of them."],
                     [S("Nordic nRF24L01+ Product Specification v1.0 (PDF, SparkFun-hosted copy)", "https://www.sparkfun.com/datasheets/Components/SMD/nRF24L01Pluss_Preliminary_Product_Specification_v1_0.pdf", "Table 1 pin function (20 pins), Section 2.1 pin assignment figure, Tables 2 and 3 supply and temperature"),
                      kicad(f"Package_DFN_QFN.pretty/{FP}.kicad_mod", "pad centres and sizes")],
                     "esp32:esp32:esp32", "Read the STATUS register over SPI", "nrf24l01p_status", sk, build,
                     "Pad centres and sizes from KiCad's QFN-20-1EP_4x4mm_P0.5mm footprint (exact); the body is the nominal 4 x 4 mm QFN outline, the marking is illustrative. The exposed pad under the chip is drawn but is not in the pin table.", size=10)
    emit("nrf24l01p-chip", build, data, "nrf24l01p_status", sk)


if __name__ == "__main__":
    build_all()
