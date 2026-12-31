"""Batch wireless_9: Espressif ESP-WROOM-02 (ESP8266 module). Pin table: Espressif ESP-WROOM-02 datasheet (Table 2-1, Figure 2-1
rendered). Pads: KiCad RF_Module ESP-WROOM-02 footprint."""
from batch_wireless_1 import *
from batch_wireless_4 import PIN, gpio, sketch8266

URL = "https://www.espressif.com/sites/default/files/documentation/0c-esp-wroom-02_datasheet_en.pdf"


def build_all():
    g = lambda n, pid, fn, extra="", kind="io": gpio(n, pid, fn, extra, kind)
    pins = [PIN(1, "VDD", "3V3", "power", "3.3 V power supply (VDD), 2.7 V to 3.6 V (datasheet specifications table). The supply should deliver 500 mA or more (datasheet note).", accepts=[2.7, 3.6], tags=["2.7-3.6 V"]),
            PIN(2, "EN", "EN", "ctl", "Chip enable pin, active high (Table 2-1). Pull it up to 3V3."),
            g(3, "IO14", "GPIO14; HSPI_CLK"), g(4, "IO12", "GPIO12; HSPI_MISO"), g(5, "IO13", "GPIO13; HSPI_MOSI; UART0_CTS"),
            g(6, "IO15", "GPIO15; MTDO; HSPICS; UART0_RTS", "Pull down (Table 2-1): it must be low at boot.", "strap"),
            g(7, "IO2", "GPIO2; UART1_TXD", "Floating (internal pull-up) or pull up at boot (Table 2-1).", "strap"),
            g(8, "IO0", "GPIO0", "UART download: pull down. Flash boot: floating or pull up (Table 2-1).", "strap"),
            PIN(9, "GND_9", "GND", "gnd", "Ground (pad 9)."),
            g(10, "IO4", "GPIO4"),
            g(11, "RXD", "UART0_RXD, receive end in UART download; GPIO3", "Connect it to the TX of a USB-serial adapter."),
            g(12, "TXD", "UART0_TXD, transmit end in UART download, floating or pull up; GPIO1", "Connect it to the RX of a USB-serial adapter."),
            PIN(13, "GND_13", "GND", "gnd", "Ground (pad 13)."),
            g(14, "IO5", "GPIO5"),
            PIN(15, "RST", "RST", "ctl", "Reset (Table 2-1), active low."),
            PIN(16, "TOUT", "TOUT", "analog", "ADC input. It can be used to test the supply voltage of VDD3P3 or the input voltage of TOUT, but not both at once (Table 2-1). The ADC input range is not 3.3 V: check the ESP8266 datasheet."),
            g(17, "IO16", "GPIO16; used for deep-sleep wake-up when connected to the RST pin"),
            PIN(18, "GND_18", "GND", "gnd", "Ground (pad 18)."),
            PIN(19, "GND_19", "GND", "gnd", "Ground pad under the module (the datasheet pin layout marks it 19:GND).")]
    pads, fab = fp_read("ESP-WROOM-02")
    pinpad = {p["id"]: p["_pad"] for p in pins}
    ptop = max(p["y"] + p["h"] / 2 for p in pads)
    build = rf_build("Espressif ESP-WROOM-02.", pads, pinpad, (-9.0, -6.9, 9.0, 13.1, 0.8, 2.8), (-8.4, -6.5, 8.4, ptop + 0.4), ("pcb", -8.4, ptop + 0.7, 8.4, 12.7), "ESP-WROOM-02", pcb="pcb")
    sk = sketch8266("ESP-WROOM-02", 4, 10)
    data, _ = module("esp-wroom-02", "ESP-WROOM-02 (ESP8266 Wi-Fi module)", "wireless",
                     "Espressif's own ESP8266 module: 18 x 20 mm, 2 MB flash, PCB antenna, 18 pads plus a ground pad. (Status in the datasheet: not recommended for new designs.)",
                     ["Wi-Fi", "UART", "SPI", "I2C"],
                     [["Operating voltage", "2.7 V to 3.6 V (datasheet specifications table)"],
                      ["Wi-Fi", "802.11 b/g/n, 2400 MHz to 2483.5 MHz (datasheet)"],
                      ["Flash", "2 MB SPI flash (datasheet Section 3.2.2)"],
                      ["Size", "18.00 x 20.00 x 2.80 mm (datasheet package size)"],
                      ["Temperature", "-40 to 85 C operating (datasheet)"]],
                     pins,
                     {"can": ("Metal shield can", "The shield over the ESP8266EX chip, the 2 MB flash and the 26 MHz crystal."),
                      "antenna": ("PCB antenna", "The printed antenna at the top of the module."),
                      "pads": ("Castellated pads", "18 edge pads: 1 to 9 down the left, 10 to 18 up the right, plus the ground pad 19 under the shield.")},
                     ["3.3 V part: no Uno wiring. VDD is 2.7 V to 3.6 V and needs 500 mA peaks (datasheet); not 5 V tolerant.",
                      "GPIO15 must be pulled down and GPIO2 pulled up (or left floating) at boot; GPIO0 low enters UART download mode (datasheet Table 2-1).",
                      "The pin numbering differs from the ESP-12F: here 3V3 is pad 1 and GND pad 9, while the ESP-12F has RST on pad 1.",
                      "Datasheet marks the module NRND (not recommended for new designs)."],
                     [S("Espressif ESP-WROOM-02 datasheet (PDF)", URL, "Table 2-1 pin definitions (18 pins + pad 19), Figure 2-1 pin layout (rendered), specifications table (voltage, size, temperature), Section 3.2.2 flash"),
                      kicad("RF_Module.pretty/ESP-WROOM-02.kicad_mod", "pad centres and sizes (19 pads)")],
                     "esp8266:esp8266:generic", "Blink an LED and print the chip ID", "esp_wroom_02_blink", sk, build,
                     "Pad centres and sizes from KiCad's ESP-WROOM-02 footprint (exact); the 18 x 20 x 2.8 mm outline is from the datasheet; the shield can and antenna zone are approximate.", size=24)
    emit("esp-wroom-02", build, data, "esp_wroom_02_blink", sk)


if __name__ == "__main__":
    build_all()
