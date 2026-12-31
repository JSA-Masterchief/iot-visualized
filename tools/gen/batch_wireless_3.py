"""Batch wireless_3: HopeRF RFM95W, RFM96W (LoRa) and RFM69HCW (FSK/OOK) 16 x 16 mm SMD radio modules.

Pin numbers and names: the pin description table (Table 1 / 1.4) and the top-view pin diagram of the HopeRF datasheets
(rendered and read). Geometry: KiCad HOPERF_RFM9XW_SMD footprint (the 16 x 16 mm, 2 mm pitch, 8 pads per side layout).
"""
from batch_wireless_1 import *

SEEED_RFM95 = "https://files.seeedstudio.com/wiki/RFM95_96_97_98_DataSheet.pdf"
CHIPSMALL_RFM69 = "https://datasheet.chipsmall.com/COM-13909/650453.pdf"
DIRENC_RFM69 = "https://pdf.direnc.net/upload/rfm69hcw-433s2-433-mhz-smd-rf-alici-verici-modulu-datasheet.pdf"
FP = "HOPERF_RFM9XW_SMD"


def PIN(n, pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"] + list(kw.pop("tags", [])), _pad=str(n), **kw)


def lora_pins(vmax, chip):
    dio = lambda n, k, extra: PIN(n, f"DIO{k}", f"DIO{k}", "io",
                                    f"Digital I/O, software configured (datasheet pin description). {extra} 3.3 V logic.", drives_v=3.3)
    return [
        PIN(1, "GND_1", "GND", "gnd", "Ground (pin 1)."),
        PIN(2, "MISO", "MISO", "sig_out", "SPI data from the module to your microcontroller. The datasheet table labels it type I because it is written from the module's side of the bus; treat it as the module's output. 3.3 V logic.", drives_v=3.3),
        PIN(3, "MOSI", "MOSI", "sig_in", "SPI data from your microcontroller into the module. Not 5 V tolerant."),
        PIN(4, "SCK", "SCK", "sig_in", "SPI clock input. Not 5 V tolerant."),
        PIN(5, "NSS", "NSS", "sig_in", "SPI chip select, active low: pull it low to start a transfer."),
        PIN(6, "RESET", "RESET", "io", "Reset trigger input (datasheet type I/O). Leave it floating or drive it from a GPIO; it is also driven by the chip itself at power-up. 3.3 V logic.", drives_v=3.3),
        dio(7, 5, "Often unused."),
        PIN(8, "GND_8", "GND", "gnd", "Ground (pin 8)."),
        PIN(9, "ANT", "ANT", "analog", "RF input and output, 50 ohm. Connect a wire antenna (a quarter wave of the band) or a connector here, and keep it clear of ground planes. Never transmit without an antenna."),
        PIN(10, "GND_10", "GND", "gnd", "Ground (pin 10), next to the antenna pin. Use it as the antenna ground."),
        dio(11, 3, ""),
        dio(12, 4, ""),
        PIN(13, "VCC", "3.3V", "power", f"Supply, 1.8 V to {vmax} V (datasheet operating range, Table 50). Put a 100 nF and a 10 uF capacitor close to it.", accepts=[1.8, float(vmax)], tags=[f"1.8-{vmax} V"]),
        dio(14, 0, "The usual interrupt line: it signals RxDone / TxDone."),
        dio(15, 1, ""),
        dio(16, 2, ""),
    ]


def hope_module(cid, name, pins, summary, specs, gotchas, sources, sketch_name, sketch, interfaces, model_notes, label):
    pads, fab = fp_read(FP)
    body = (-8.0, -8.0, 8.0, 8.0, 0.8, 1.8)
    pinpad = {p["id"]: p["_pad"] for p in pins}
    extra = ["kit.box('chip', 4.2, 4.2, 0.8, -3.2, 3.0, 0.85, P['ic'], 0.08)",
             "kit.box('xtal', 3.2, 2.5, 0.7, 3.0, 4.5, 0.85, P['crystal'], 0.08)",
             "kit.box('pa', 3.0, 3.0, 0.7, 3.2, -2.5, 0.85, P['ic'], 0.08)",
             "kit.box('lc1', 1.6, 0.8, 0.5, -3.0, -3.0, 0.85, P['ceramic'], 0.05)",
             "kit.box('lc2', 1.6, 0.8, 0.5, -3.0, -4.6, 0.85, P['ceramic'], 0.05)",
             "kit.part_anchor('chip', -3.2, 3.0, 2.3)",
             f"fam.chip_text({label!r}, 1.1, -3.2, 3.0, 1.66)"]
    build = rf_build(f"{name}.", pads, pinpad, body, None, None, label, pcb="pcb_blue", extra=extra)
    parts_text = {"chip": ("Radio transceiver chip", "The Semtech-family transceiver under the module's label area: it does the modulation and holds the packet FIFO. You talk to it over SPI."),
                  "pads": ("Castellated edge pads", "The 16 half-hole pads along the two long edges, 2.0 mm apart. Pin 1 is top left; pins 1 to 8 run down the left, 9 to 16 run UP the right.")}
    data, _ = module(cid, name, "wireless", summary, interfaces, specs, pins, parts_text, gotchas, sources, "esp32:esp32:esp32",
                     "Read the radio's version register over SPI", sketch_name, sketch, build, model_notes, size=20)
    emit(cid, build, data, sketch_name, sketch)


LORA_SKETCH = '''// {name}: read the version register (0x42) over SPI. This module is 3.3 V only, so use a 3.3 V board (ESP32 here).
// Wiring (ESP32 default SPI): SCK GPIO18, MISO GPIO19, MOSI GPIO23, NSS GPIO5, 3.3V to 3V3, GND to GND, antenna on ANT.
#include <SPI.h>

const int NSS_PIN = 5;

uint8_t readReg(uint8_t addr) {{
  digitalWrite(NSS_PIN, LOW);
  SPI.transfer(addr & 0x7F);      // bit 7 = 0 means read
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(NSS_PIN, HIGH);
  return v;
}}

void setup() {{
  Serial.begin(115200);
  pinMode(NSS_PIN, OUTPUT);
  digitalWrite(NSS_PIN, HIGH);
  SPI.begin(18, 19, 23, NSS_PIN);
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
}}

void loop() {{
  Serial.print("RegVersion = 0x");
  Serial.println(readReg(0x42), HEX);
  delay(1000);
}}
'''


def build_all():
    for cid, name, band, label in (("rfm95w", "RFM95W LoRa module (868/915 MHz)", "868/915 MHz", "RFM95W"),
                                   ("rfm96w", "RFM96W LoRa module (433/470 MHz)", "433/470 MHz", "RFM96W")):
        pins = lora_pins("3.7", name)
        hope_module(
            cid, name, pins,
            f"A 16 x 16 mm LoRa transceiver module for the {band} band with an SPI interface. Sensitivity down to -148 dBm and up to +20 dBm output.",
            [["Frequency", f"{band} (datasheet Table 48: RFM95 868/915 MHz, RFM96 and RFM98 433/470 MHz)"],
             ["Supply", "1.8 V to 3.7 V (datasheet Table 50 operating range)"],
             ["Sensitivity", "down to -148 dBm (datasheet key product features)"],
             ["Output power", "+20 dBm, 100 mW, and +14 dBm high-efficiency PA (datasheet key product features)"],
             ["Temperature", "-20 to +70 C (datasheet Table 50)"],
             ["Size", "16 x 16 mm, 1.8 mm high (datasheet features and package outline)"]],
            ["3.3 V part: no Uno wiring is given. The SPI pins are not 5 V tolerant, and the supply tops out at 3.7 V (datasheet Table 50); use a 3.3 V board or level shifters.",
             "Never power the module without an antenna on ANT (pin 9): transmitting into an open pad can damage the power amplifier.",
             "The datasheet pin table lists MISO as type I and MOSI as type O; that is written from the module's point of view of the host. MISO is still the module's output.",
             "Pin 9 (ANT) and pin 16 (DIO2) are on the right column, which counts UP: pin 9 is at the bottom right, pin 16 at the top right."
             if False else "Pins 1 to 8 run down the left side and 9 to 16 run UP the right side: ANT (9) is bottom right, DIO2 (16) top right. A mirrored footprint swaps them."],
            [S("HopeRF RFM95/96/97/98 datasheet (PDF, Seeed-hosted copy)", SEEED_RFM95, "Pin Description table 1.4 (16 pins), Figure 2 pin diagram, Table 48 variants, Tables 49-50 ratings, features, package outline"),
             kicad("RF_Module.pretty/HOPERF_RFM9XW_SMD.kicad_mod", "pad centres and sizes (16 pads, 2 mm pitch)")],
            f"{cid}_version", LORA_SKETCH.format(name=name), ["SPI", "LoRa"],
            "Pad positions from KiCad's HOPERF_RFM9XW_SMD footprint (exact). The 16 x 16 mm outline and 1.8 mm height are from the datasheet package outline; the chip, crystal and passive boxes are illustrative placements, not measured.", label)

    pins = lora_pins("3.6", "RFM69HCW")
    for p in pins:
        if p["id"] == "VCC":
            p["text"] = "Supply, 1.8 V to 3.6 V (datasheet Table 3 operating range; 1.8 V to 2.4 V limits output to 17 dBm, 2.4 V to 3.6 V allows 20 dBm). Add a 100 nF and a 10 uF capacitor close to it."
            p["accepts"] = [1.8, 3.6]
            p["tags"] = ["pin 13", "1.8-3.6 V"]
    RFM69_SKETCH = LORA_SKETCH.format(name="RFM69HCW").replace("(0x42)", "(0x10)").replace("readReg(0x42)", "readReg(0x10)")
    hope_module(
        "rfm69hcw", "RFM69HCW ISM transceiver module (433/868/915 MHz)", pins,
        "A 16 x 16 mm FSK/OOK packet radio for the 315, 433, 868 and 915 MHz ISM bands with SPI control, a 66-byte FIFO and AES-128, up to +20 dBm.",
        [["Bands", "315, 433, 868 and 915 MHz ISM (datasheet general description)"],
         ["Supply", "1.8 V to 3.6 V (datasheet Table 3 operating range)"],
         ["Output power", "+20 dBm, 100 mW; programmable -18 to +20 dBm in 1 dB steps (datasheet key product features)"],
         ["Sensitivity", "down to -120 dBm at 1.2 kbps (datasheet key product features)"],
         ["Bit rate", "FSK bit rates up to 300 kb/s (datasheet key product features)"],
         ["Temperature", "-40 to +85 C (datasheet Table 3)"],
         ["Size", "16 x 16 mm (datasheet key product features)"]],
        ["3.3 V part with a 3.6 V supply maximum: no Uno wiring is given. Power it from 3V3 and level-shift every SPI line from a 5 V board.",
         "This is the RFM69 family (FSK / OOK), not LoRa: it cannot talk to an RFM95W. The pin layout is the same, which is why they are easy to swap on a board.",
         "Never run it without an antenna on ANT (pin 9).",
         "Pins 1 to 8 run down the left side and 9 to 16 run UP the right side (datasheet pinout table)."],
        [S("HopeRF RFM69HCW datasheet v1.1 (PDF, Chipsmall copy)", CHIPSMALL_RFM69, "Table 1 RFM69HCW Pinouts (16 pins), Table 3 operating range, key product features, module size"),
         S("HopeRF RFM69HCW datasheet (PDF, full register description copy)", DIRENC_RFM69, "register table: RegVersion 0x10"),
         kicad("RF_Module.pretty/HOPERF_RFM9XW_SMD.kicad_mod", "pad centres and sizes (the RFM69HCW has the same 16 x 16 mm 16-pad outline)")],
        "rfm69hcw_version", RFM69_SKETCH.replace("Read the radio's", "Read the radio's"),
        ["SPI", "FSK", "OOK"],
        "Pad positions from KiCad's HOPERF_RFM9XW_SMD footprint: the RFM69HCW datasheet gives the same 16 x 16 mm size and 16-pin 8-per-side pinout but no land pattern drawing in the copy used, so the pad geometry is borrowed from the RFM9xW footprint (approximate for this module). The chip, crystal and passive boxes are illustrative.", "RFM69HCW")


if __name__ == "__main__":
    build_all()
