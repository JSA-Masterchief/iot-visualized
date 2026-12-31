"""Batch wireless_13: Ai-Thinker ESP-07 and ESP-01 (original ESP8266 modules). Same manual and tables as batch_wireless_4
(ESP-01/07/12 Series Modules User's Manual V1.3, Table 2.2: the ESP-07 column is shared with the ESP-07S, the ESP-01 column with
the ESP-01S). Pads: KiCad RF_Module ESP-07 and ESP-01 footprints (exact)."""
from batch_wireless_1 import *
import batch_wireless_4 as A

UM = A.UM
PIN, gpio, vcc = A.PIN, A.gpio, A.vcc


def build_all():
    # ------------------------------------------------------------------ ESP-07
    p = A.esp8266_common(dict(RST=1, ADC=2, EN=3))
    p += [gpio(4, "IO16", "GPIO16: connect it to RST to wake from deep sleep"), gpio(5, "IO14", "GPIO14; HSPI_CLK, IR_T, I2C_SCL"),
          gpio(6, "IO12", "GPIO12; HSPI_MISO"), gpio(7, "IO13", "GPIO13; HSPI_MOSI; UART0_CTS"), vcc(8),
          PIN(9, "GND", "GND", "gnd", "Ground."),
          gpio(10, "IO15", "GPIO15; HSPI_CS, U0_RTS, I2S_BCK", "Must be LOW at boot (manual Table 2.3).", "strap"),
          gpio(11, "IO2", "GPIO2; U1_TXD, I2C_SDA, I2S_WS", "Must be HIGH at boot (manual Table 2.3).", "strap"),
          gpio(12, "IO0", "GPIO0; HSPI_MISO, I2S_DATA", "Low at reset enters download mode (manual Table 2.3).", "strap"),
          gpio(13, "IO4", "GPIO4"), gpio(14, "IO5", "GPIO5; IR_R"),
          gpio(15, "RXD", "UART0 receive, GPIO3; I2S_DATA", "Connect it to the TX of a USB-serial adapter."),
          gpio(16, "TXD", "UART0 transmit, GPIO1", "Connect it to the RX of a USB-serial adapter.")]
    A.ait("esp-07", "ESP-07 (ESP8266 Wi-Fi module, 16 pads)", "ESP-07", p, None,
          (-8.0, -10.6, 8.0, 10.6, 0.8, 3.0), (-7.3, -10.3, 7.3, 6.0), None,
          [["Size", "21.2 x 16.0 x 3.0 mm (+/-0.2) (manual Table 2.1)"],
           ["Pad pitch", "2.0 mm (manual Table 2.1 pin spacing)"],
           ["SPI flash", "8 Mbit (manual module selection table)"],
           ["Supply", "3.0 V to 3.6 V, typical 3.3 V (manual Table 3.2)"],
           ["Temperature", "-20 to 85 C operating (manual Table 3.2)"],
           ["Package", "SMD-16 (manual module selection table)"]],
          "The ESP-07 is the 21.2 x 16 mm ESP8266 module with 16 pads at 2 mm pitch, an 8 Mbit flash and a metal shield; a longer board than the ESP-07S.",
          ["3.3 V part: no Uno wiring. Supply is 3.0 V to 3.6 V (manual Table 3.2) and the pins are not 5 V tolerant.",
           "Same 16-pin numbering as the ESP-07S and the ESP-12S (manual Table 2.2), different from the 22-pad ESP-12F: here GND is pad 9.",
           "GPIO15 low and GPIO2 high at boot; GPIO0 low at reset enters download mode (manual Table 2.3).",
           "ADC input range is 0 to 1 V only."],
          [S("Ai-Thinker ESP-01/07/12 Series Modules User's Manual V1.3 (PDF)", UM, "Table 2.2 pin definitions (07 column), Table 2.1 size, Table 2.3 boot mode, Table 3.2"),
           kicad("RF_Module.pretty/ESP-07.kicad_mod", "pad centres and sizes (16 pads) and body outline")],
          ["Wi-Fi", "UART", "SPI", "I2C"], (4, 13),
          "Pad centres and sizes and the 16 x 21.2 mm body outline from KiCad's ESP-07 footprint (exact); height from the manual; the shield can edge is approximate and the antenna (not stated clearly in the manual) is not modelled.",
          "ESP-07", 24,
          {"can": ("Metal shield can", "The tin can over the ESP8266 chip, flash and crystal."),
           "pads": ("Castellated pads", "16 pads at 2 mm pitch, 8 down each side. Pin 1 (RST) is top left, pin 9 (GND) bottom right, pin 16 (TXD) top right.")})

    # ------------------------------------------------------------------ ESP-01
    p = [PIN(1, "GND", "GND", "gnd", "Ground."),
         gpio(2, "IO2", "GPIO2; U1_TXD, I2C_SDA, I2S_WS", "Must be HIGH at boot (manual Table 2.3).", "strap"),
         gpio(3, "IO0", "GPIO0; HSPI_MISO, I2S_DATA", "Low at reset enters download mode (manual Table 2.3); leave it floating or high to run.", "strap"),
         gpio(4, "RXD", "UART0 receive, GPIO3; I2S_DATA", "Connect it to the TX of a USB-serial adapter."),
         gpio(5, "TXD", "UART0 transmit, GPIO1", "Connect it to the RX of a USB-serial adapter."),
         PIN(6, "EN", "EN", "ctl", "Chip enable (CH_PD), active high (manual Table 2.2). Pull it up to VCC for the module to run."),
         PIN(7, "RST", "RST", "ctl", "Reset pin, active low (manual Table 2.2)."),
         vcc(8)]
    A.ait("esp-01", "ESP-01 (ESP8266 Wi-Fi module, 2 x 4 header)", "ESP-01", p, None,
          (-3.5, -4.04, 10.9, 20.66, 0.8, 3.0), None, ("pcb", -3.2, 14.2, 10.6, 20.4),
          [["Size", "24.7 x 14.4 mm (manual Table 2.1 and Figure 2.1)"],
           ["Pin pitch", "2.54 mm, 2 x 4 pads of 1.5 mm (manual Table 2.1 and Figure 2.1)"],
           ["Supply", "3.0 V to 3.6 V, typical 3.3 V (manual Table 3.2)"],
           ["Temperature", "-20 to 85 C operating (manual Table 3.2)"],
           ["Flash", "8 Mbit (manual module selection table)"]],
          "The original ESP8266 module with an 8-pin 2 x 4 header, a PCB antenna and 8 Mbit flash: serial Wi-Fi for AT commands.",
          ["3.3 V part: do not power it from the Uno's 5 V pin and do not connect the Uno's 5 V TX straight to RXD. No Uno wiring is given.",
           "Only GPIO0 and GPIO2 are free plus the UART pins (RXD is GPIO3, TXD is GPIO1); CH_PD (EN) must be pulled high or the module stays off.",
           "The two header rows are 2.54 mm apart but the module overhangs: it does not plug into a breadboard without an adapter.",
           "Pin numbers count along the header: top row 1 to 4 (GND, IO2, IO0, RXD), bottom row 5 to 8 (TXD, EN, RST, VCC), seen from the component side with the antenna at the top (manual Figure 2.1)."],
          [S("Ai-Thinker ESP-01/07/12 Series Modules User's Manual V1.3 (PDF)", UM, "Table 2.2 pin definitions (01 column), Figure 2.1 ESP-01/01S pin dimensions, Tables 2.1, 2.3, 3.2"),
           kicad("RF_Module.pretty/ESP-01.kicad_mod", "pad centres and body outline of the 2 x 4 header")],
          ["Wi-Fi", "UART"], (2, 2),
          "Header pad positions from KiCad's ESP-01 footprint (exact); outline 14.4 x 24.7 mm and the 6.7 mm antenna zone from the manual's Figure 2.1; shield and trace are approximate.",
          "ESP-01", 22,
          {"can": ("Metal shield can", "The tin can over the ESP8266 chip and flash."),
           "antenna": ("PCB antenna", "The meandered trace at the top end of the board."),
           "pads": ("2 x 4 header pads", "Eight pads at 2.54 mm pitch; pin 1 (GND) is the top left pad.")},
          extra=["kit.box('can', 9.0, 11.0, 2.0, 3.7, 6.5, 0.85, P['steel'], 0.06)", "kit.part_anchor('can', 3.7, 6.5, 3.2)"])


if __name__ == "__main__":
    build_all()
