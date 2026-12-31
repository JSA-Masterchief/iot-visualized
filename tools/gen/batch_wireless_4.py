"""Batch wireless_4: Ai-Thinker ESP8266 modules ESP-12F, ESP-07S and ESP-01S.

Pin numbers and names: Ai-Thinker "ESP-01/07/12 Series Modules User's Manual V1.3" Table 2.2 (rendered and read; its
ESP-12F column numbers the six flash pads 9 to 14, giving 22 pins) and the ESP-12F datasheet V1 (pin diagram is a
bottom view, mirrored to the top view here). Pads: KiCad RF_Module ESP-12E, ESP-07 (pad size) and ESP-01 footprints,
pitch and spans checked against the manual's pin dimension figures.
"""
from batch_wireless_1 import *

UM = "https://home-assistant-guide.com/wp-content/uploads/2021/04/ESP-01_ESP-07_ESP-12_Series_User_Manual_V1.3.pdf"
DS12F = "https://github.com/Edragon/ai-thinker/raw/main/ESP8266/ESP-12F-02.pdf"
MODE = "Boot mode (manual Table 2.3): download mode needs EN high, RST high, GPIO15 low, GPIO0 low, GPIO2 high; running mode GPIO0 high."


def PIN(n, pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [f"pad {n}"] + list(kw.pop("tags", [])), _pad=str(n), **kw)


def vcc(n):
    return PIN(n, "VCC", "VCC", "power", "Module power supply, 3.0 V to 3.6 V, typically 3.3 V (manual Table 3.2). It needs a supply that can give more than 500 mA peaks (ESP-12F datasheet): a weak 3.3 V pin on a USB-serial adapter often resets the module.",
               accepts=[3.0, 3.6], tags=["3.0-3.6 V"])


def esp8266_common(n):
    """n: dict of function -> pad number."""
    out = [
        PIN(n["RST"], "RST", "RST", "ctl", "Reset pin, active low (manual Table 2.2). Pull it up to VCC; pulling it to GND resets the module."),
        PIN(n["ADC"], "ADC", "ADC", "analog", "10-bit analog input. The input range is 0 to 1 V (manual Table 2.2): feeding it 3.3 V directly is too much, use a divider."),
        PIN(n["EN"], "EN", "EN", "ctl", "Chip enable, active high (manual Table 2.2). Pull it up to VCC (the datasheet names it CH_PD)."),
    ]
    return out


def gpio(n, pid, fn, extra="", kind="io"):
    d = dict(drives_v=3.3)
    if kind == "strap":
        d["warn"] = True
    return PIN(n, pid, pid, kind, f"{fn} (manual Table 2.2). 3.3 V logic. {extra}".strip(), **d)


def pins_12(map22, with_flash=True):
    m = map22
    p = esp8266_common(dict(RST=1, ADC=2, EN=3))
    p += [gpio(4, "IO16", "GPIO16: connect it to RST to wake from deep sleep", "Used for the deep-sleep wake-up link."),
          gpio(5, "IO14", "GPIO14; HSPI_CLK, IR_T, I2C_SCL"),
          gpio(6, "IO12", "GPIO12; HSPI_MISO"),
          gpio(7, "IO13", "GPIO13; HSPI_MOSI; UART0_CTS"),
          vcc(8)]
    if with_flash:
        for n, pid, nm, txt in ((9, "CS0", "CS0", "Flash chip select signal"), (10, "MISO", "MISO", "Slave output, master input"),
                                (11, "IO9", "GPIO9", "GPIO9"), (12, "IO10", "GPIO10", "GPIO10"),
                                (13, "MOSI", "MOSI", "Master output, slave input"), (14, "SCLK", "SCLK", "Clock")):
            p.append(PIN(n, f"FL_{pid}", nm, "flash", f"{txt} (manual Table 2.2, greyed out). One of the six unnumbered-in-the-datasheet pads along the short edge that go to the on-module SPI flash. Do not connect anything; the manual says only the ESP-01M can use GPIO9 and GPIO10."))
    p += [PIN(15, "GND", "GND", "gnd", "Ground."),
          gpio(16, "IO15", "GPIO15; HSPI_CS, U0_RTS, I2S_BCK", "Must be LOW at boot in both download and running mode (manual Table 2.3): the board needs a pull-down to GND.", "strap"),
          gpio(17, "IO2", "GPIO2; U1_TXD, I2C_SDA, I2S_WS", "Must be HIGH at boot (manual Table 2.3); it is also the usual blue LED pin on cheap boards.", "strap"),
          gpio(18, "IO0", "GPIO0; HSPI_MISO, I2S_DATA", "Low at reset enters download (flash) mode; high runs the program (manual Table 2.3).", "strap"),
          gpio(19, "IO4", "GPIO4", "The datasheet notes that only GPIO4 and GPIO5 are low at boot time; the other GPIOs are high."),
          gpio(20, "IO5", "GPIO5; IR_R"),
          gpio(21, "RXD", "UART0 receive, GPIO3; I2S_DATA", "Connect it to the TX of a USB-serial adapter."),
          gpio(22, "TXD", "UART0 transmit, GPIO1", "Connect it to the RX of a USB-serial adapter. The module prints a boot message here at 74880 baud.")]
    return p


def sketch8266(name, pin, padn):
    return f'''// {name}: blink an LED on GPIO{pin} (module pad {padn}) and print chip info. 3.3 V part: power it from 3.3 V,
// not from the Uno's 5 V. LED with a 330 ohm resistor from GPIO{pin} to GND. Board: Generic ESP8266 Module.
const int LED_PIN = {pin};

void setup() {{
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.printf("\\nChip ID %06X, flash %u bytes\\n", ESP.getChipId(), ESP.getFlashChipRealSize());
}}

void loop() {{
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}}
'''


def ait(cid, name, fp, pins, pads_override, body, can, ant, specs, summary, gotchas, srcs, interfaces, led, notes, label, size, parts_text, extra=(), pcb="pcb_blue"):
    pads, fab = fp_read(fp)
    if pads_override is not None:
        pads = pads_override
    pt = pad_table(pads)
    nums = {p["_pad"] for p in pins}
    assert nums <= set(pt), (cid, nums - set(pt))
    pinpad = {p["id"]: p["_pad"] for p in pins}
    build = rf_build(f"{name}.", pads, pinpad, body, can, ant, label, pcb=pcb, extra=list(extra))
    sk = sketch8266(name, led[0], led[1])
    data, _ = module(cid, name, "wireless", summary, interfaces, specs, pins, parts_text, gotchas, srcs, "esp8266:esp8266:generic",
                     "Blink an LED and print the chip ID", cid.replace("-", "_") + "_blink", sk, build, notes, size=size)
    emit(cid, build, data, cid.replace("-", "_") + "_blink", sk)


def build_all():
    # ------------------------------------------------------------------ ESP-12F
    pins = pins_12(None)
    ait("esp-12f", "ESP-12F (ESP8266 Wi-Fi module)", "ESP-12E", pins, None,
        (-8.0, -12.0, 8.0, 12.0, 0.8, 3.0), (-7.6, -11.6, 7.6, 5.2), ("pcb", -7.4, 5.5, 7.4, 11.6),
        [["Module", "ESP-12F, SMD22 package, 24*16*3 (+/-0.2) mm (datasheet table 1.1)"],
         ["Supply", "3.0 V to 3.6 V, typical 3.3 V, current above 500 mA (datasheet table 1.1)"],
         ["Wi-Fi", "IEEE 802.11 b/g/n, 2412 to 2484 MHz (datasheet table 1.1)"],
         ["SPI flash", "32 Mbit by default (datasheet table 1.1)"],
         ["IO", "9 IO ports; UART, GPIO, ADC, PWM (datasheet table 1.1)"],
         ["Temperature", "-20 to 85 C operating (datasheet table 1.1)"]],
        "The classic ESP8266 module on a 16 x 24 mm board: PCB antenna, 32 Mbit flash, 16 numbered pads plus 6 flash pads along the short edge.",
        ["3.3 V part: no Uno wiring. VCC range is 3.0 V to 3.6 V (manual Table 3.2) and the pins are not 5 V tolerant; use a 3.3 V adapter with level shifting.",
         "The ESP-12F pin table names 22 pads: 1-8 left, 9-14 are the six flash pads along the bottom edge, 15-22 right. The ESP-12F datasheet only numbers the 16 usable pins 1 to 16 (GND is 9 there); this part uses the manual's 22-pad numbering, so the module's pad 15 is GND.",
         "GPIO15 must be low and GPIO2 high at every boot; GPIO0 low at reset starts the serial bootloader. " + MODE,
         "The ADC input accepts 0 to 1 V only."],
        [S("Ai-Thinker ESP-01/07/12 Series Modules User's Manual V1.3 (PDF)", UM, "Table 2.2 pin definitions (12F column, 22 pads), Table 2.3 boot mode, Tables 3.2 supply and temperature, size table 2.1, pin dimension figures"),
         S("Ai-Thinker ESP-12F datasheet V1 (PDF, Edragon GitHub copy)", DS12F, "pin diagram (bottom view, mirrored to top), product specification table 1.1"),
         kicad("RF_Module.pretty/ESP-12E.kicad_mod", "pad centres and sizes (ESP-12E/F share the 2 mm pitch land pattern)")],
        ["Wi-Fi", "UART", "SPI", "I2C"], (4, 19),
        "Pad centres and sizes: KiCad ESP-12E footprint (ESP-12F has the same 2 mm pitch, 2.5 x 1 mm pads and 6 flash pads, as drawn in the Ai-Thinker figure 2.6). The 16 x 24 x 3 mm outline is from the datasheet, the antenna zone height (6.2 mm) from the pin dimension figure; the shield can edges and antenna trace are approximate.",
        "ESP-12F", 24,
        {"can": ("Metal shield can", "The tin can over the ESP8266 chip, the SPI flash and the crystal."),
         "antenna": ("PCB antenna", "The printed antenna on the 6.2 mm strip beyond the can. Keep metal and ground away from it."),
         "pads": ("Castellated pads", "22 pads: 8 down the left, the 6 flash pads along the bottom edge, 8 up the right. Pin 1 (RST) is top left.")})

    # ------------------------------------------------------------------ ESP-07S
    p = esp8266_common(dict(RST=1, ADC=2, EN=3))
    p += [gpio(4, "IO16", "GPIO16: connect it to RST to wake from deep sleep"), gpio(5, "IO14", "GPIO14; HSPI_CLK, IR_T, I2C_SCL"),
          gpio(6, "IO12", "GPIO12; HSPI_MISO"), gpio(7, "IO13", "GPIO13; HSPI_MOSI; UART0_CTS"), vcc(8),
          PIN(9, "GND", "GND", "gnd", "Ground."),
          gpio(10, "IO15", "GPIO15; HSPI_CS, U0_RTS, I2S_BCK", "Must be LOW at boot (manual Table 2.3).", "strap"),
          gpio(11, "IO2", "GPIO2; U1_TXD, I2C_SDA, I2S_WS", "Must be HIGH at boot (manual Table 2.3).", "strap"),
          gpio(12, "IO0", "GPIO0; HSPI_MISO, I2S_DATA", "Low at reset enters download mode (manual Table 2.3).", "strap"),
          gpio(13, "IO4", "GPIO4"), gpio(14, "IO5", "GPIO5; IR_R"),
          gpio(15, "RXD", "UART0 receive, GPIO3; I2S_DATA", "Connect it to the TX of a USB-serial adapter."),
          gpio(16, "TXD", "UART0 transmit, GPIO1", "Connect it to the RX of a USB-serial adapter.")]
    pads = []
    for k in range(8):
        y = 7.0 - 2.0 * k
        pads.append(dict(n=str(k + 1), t="smd", x=-7.6, y=y, w=2.5, h=1.0, drill=0))
        pads.append(dict(n=str(16 - k), t="smd", x=7.6, y=y, w=2.5, h=1.0, drill=0))
    ait("esp-07s", "ESP-07S (ESP8266 Wi-Fi module, 16 pads)", "ESP-07", p, pads,
        (-8.0, -8.5, 8.0, 8.5, 0.8, 3.0), (-7.3, -8.2, 7.3, 8.2), None,
        [["Size", "17.0 x 16.0 x 3.0 mm (+/-0.3) (manual Table 2.1)"],
         ["Pad pitch", "2.0 mm (manual Table 2.1 pin spacing, Figure 2.5)"],
         ["SPI flash", "32 Mbit (manual module selection table)"],
         ["Supply", "3.0 V to 3.6 V, typical 3.3 V (manual Table 3.2)"],
         ["Temperature", "-20 to 85 C operating (manual Table 3.2)"],
         ["Package", "SMD-16 (manual module selection table)"]],
        "A 16 x 17 mm ESP8266 module with 16 pads at 2 mm pitch and no flash pads: the same pin functions as the ESP-12F on a smaller board.",
        ["3.3 V part: no Uno wiring; the supply is 3.0 V to 3.6 V (manual Table 3.2) and the pins are not 5 V tolerant.",
         "Pad numbers 1 to 16 here are not the ESP-12F numbers: ESP-07S GND is pad 9, the ESP-12F's GND is pad 15 (manual Table 2.2). Use the right footprint.",
         "GPIO15 low and GPIO2 high at boot; GPIO0 low at reset enters download mode (manual Table 2.3).",
         "ADC input range is 0 to 1 V only."],
        [S("Ai-Thinker ESP-01/07/12 Series Modules User's Manual V1.3 (PDF)", UM, "Table 2.2 pin definitions (07S column), Figure 2.5 ESP-07S pin dimensions (16 x 17 mm, 2 mm pitch), Tables 2.1, 2.3, 3.2"),
         kicad("RF_Module.pretty/ESP-07.kicad_mod", "pad size 2.5 x 1.0 mm and column x position (the ESP-07S pad span 14 mm and pitch 2 mm are from the manual figure)")],
        ["Wi-Fi", "UART", "SPI", "I2C"], (4, 13),
        "Pad pitch (2 mm), span (14 mm) and the 16 x 17 mm outline come from the manual's Figure 2.5; pad size and column x position from KiCad's ESP-07 footprint (the ESP-07S pad column positions are assumed to be the same, approximate). The antenna (ceramic or U.FL connector, per the variant) is not modelled; the shield can is approximate.",
        "ESP-07S", 20,
        {"can": ("Metal shield can", "The tin can over the ESP8266 chip, the flash and the crystal."),
         "pads": ("Castellated pads", "16 pads at 2 mm pitch, 8 down each side. Pin 1 (RST) is top left, pin 9 (GND) is bottom right, pin 16 (TXD) top right.")})

    # ------------------------------------------------------------------ ESP-01S
    p = [PIN(1, "GND", "GND", "gnd", "Ground."),
         gpio(2, "IO2", "GPIO2; U1_TXD, I2C_SDA, I2S_WS", "Must be HIGH at boot; the blue LED on the ESP-01S is on this pin.", "strap"),
         gpio(3, "IO0", "GPIO0; HSPI_MISO, I2S_DATA", "Low at reset enters download mode (manual Table 2.3); leave it floating or high to run.", "strap"),
         gpio(4, "RXD", "UART0 receive, GPIO3; I2S_DATA", "Connect it to the TX of a USB-serial adapter."),
         gpio(5, "TXD", "UART0 transmit, GPIO1", "Connect it to the RX of a USB-serial adapter."),
         PIN(6, "EN", "EN", "ctl", "Chip enable (CH_PD), active high (manual Table 2.2). It must be pulled up to VCC for the module to run."),
         PIN(7, "RST", "RST", "ctl", "Reset pin, active low (manual Table 2.2). Leave it high; tap it to GND to reset."),
         vcc(8)]
    ait("esp-01s", "ESP-01S (ESP8266 Wi-Fi module, 2 x 4 header)", "ESP-01", p, None,
        (-3.5, -4.04, 10.9, 20.66, 0.8, 3.0), None, ("pcb", -3.2, 14.2, 10.6, 20.4),
        [["Size", "24.7 x 14.4 mm (manual Table 2.1 and Figure 2.1)"],
         ["Pin pitch", "2.54 mm, 2 x 4 pads of 1.5 mm, 0.8 mm hole (manual Table 2.1 and Figure 2.1)"],
         ["Supply", "3.0 V to 3.6 V, typical 3.3 V (manual Table 3.2)"],
         ["Temperature", "-20 to 85 C operating (manual Table 3.2)"],
         ["Flash", "8 Mbit (manual module selection table)"]],
        "The small ESP8266 module with an 8-pin 2 x 4 header, 8 Mbit flash and a PCB antenna: the usual AT-command Wi-Fi add-on.",
        ["3.3 V part: do not power it from the Uno's 5 V pin, and its RXD pin is not 5 V tolerant: the Uno's TX needs a divider or level shifter. No Uno wiring is given.",
         "The ESP-01S has only GPIO0 and GPIO2 free plus the UART pins (RXD is GPIO3, TXD is GPIO1); CH_PD (EN) must be pulled high or the module stays off.",
         "The 2 x 4 header is NOT breadboard-friendly: the two rows are 2.54 mm apart and the module overhangs; most people use a small adapter board.",
         "Pin numbers count along the header: top row 1 to 4 (GND, IO2, IO0, RXD), bottom row 5 to 8 (TXD, EN, RST, VCC), seen from the component side with the antenna at the top (manual Figure 2.1)."],
        [S("Ai-Thinker ESP-01/07/12 Series Modules User's Manual V1.3 (PDF)", UM, "Table 2.2 pin definitions (01S column), Figure 2.1 ESP-01/ESP-01S pin dimensions, Tables 2.1, 2.3, 3.2"),
         kicad("RF_Module.pretty/ESP-01.kicad_mod", "pad centres and body outline of the 2 x 4 header")],
        ["Wi-Fi", "UART"], (2, 2),
        "Header pad positions from KiCad's ESP-01 footprint (exact); outline 14.4 x 24.7 mm from the manual's Figure 2.1; the 6.7 mm antenna zone from the same figure, the shield and the trace are approximate. The header pins are drawn as simple square posts.",
        "ESP-01S", 22,
        {"can": ("Metal shield can", "The tin can over the ESP8266 chip, flash and crystal."),
         "antenna": ("PCB antenna", "The meandered trace at the top end of the board."),
         "pads": ("2 x 4 header pads", "Eight 1.5 mm pads at 2.54 mm pitch with 0.8 mm holes; pin 1 (GND) is the top left pad.")},
        extra=["kit.box('can', 9.0, 11.0, 2.0, 3.7, 6.5, 0.85, P['steel'], 0.06)",
               "kit.part_anchor('can', 3.7, 6.5, 3.2)"])


if __name__ == "__main__":
    build_all()
