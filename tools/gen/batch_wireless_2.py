"""Batch wireless_2: Espressif Wi-Fi / Bluetooth LE / 802.15.4 modules (ESP32-WROOM-32E, ESP32-WROVER-E,
ESP32-S3-WROOM-1, ESP32-S3-MINI-1, ESP32-C3-MINI-1, ESP32-C3-WROOM-02, ESP32-C6-WROOM-1, ESP32-C6-MINI-1,
ESP32-H2-MINI-1).

Facts: each module's Espressif datasheet (pin definitions table, series comparison, features, boot configuration),
pin layout and land pattern drawings rendered and read. Pad geometry: KiCad RF_Module footprints (WROOM-32E, S3-WROOM-1,
C3-WROOM-02, S2-MINI-1 for the S3-MINI-1, C6-MINI-1 for the C3-MINI-1 / C6-MINI-1 / H2-MINI-1) and, for the WROVER-E and the
C6-WROOM-1, the datasheet land pattern drawing.
"""
from batch_wireless_1 import *

ESP32_FQBN = "esp32:esp32:esp32"


def esp_module(cid, name, table, fp, ds_url, ds_label, ds_used, fqbn, led, led_pad, summary, interfaces, specs,
               gotchas, strap, strap_text, strap_defaults, body_override=None, dims=None, manual_pads=None,
               extra_notes=None, parts_text=None, ant_kind="pcb", sketch_title=None, pad_note="", logic_note="",
               model_note_extra="", can_margin=0.4, size=None, kicad_name=None):
    rows = parse_rows(ESP_T[table])
    pins = esp_pins(rows, strap, extra_notes=extra_notes, strap_text="")
    # strapping text per pin
    for p in pins:
        if p["id"] in strap:
            p["text"] = p["text"] + " Strapping pin: " + strap_defaults.get(p["id"], "") + " " + strap_text
    W, L, H = dims
    if manual_pads is not None:
        pads = manual_pads
        body = body_override
    else:
        pads, fab = fp_read(fp)
        body = body_override or fab
        assert body is not None and abs((body[2] - body[0]) - W) < 0.3 and abs((body[3] - body[1]) - L) < 0.6, (cid, body, W, L)
    pt = pad_table(pads)
    nums = {str(r[0]) for r in rows}
    assert nums <= set(pt), (cid, sorted(nums - set(pt)))
    # shield can: from the bottom edge to just above the top pad row; antenna zone above it
    sig = [p for p in pads if p["n"] in nums]
    ptop = max(p["y"] + p["h"] / 2 for p in sig if abs(p["x"]) > 0.001 or True)
    x0, y0, x1, y1 = body
    can = (x0 + 0.3, y0 + 0.3, x1 - 0.3, ptop + can_margin)
    ant = ("pcb", x0 + 0.6, ptop + can_margin + 0.3, x1 - 0.6, y1 - 0.4) if ant_kind == "pcb" else None
    if ant_kind == "ufl":
        can = (x0 + 0.3, y0 + 0.3, x1 - 0.3, ptop - 1.0)
        ant = ("ufl", 0.0, round((ptop - 1.0 + y1) / 2, 2))
    pinpad0 = {q["id"]: q["_pad"] for q in pins}
    build = rf_build(f"{name}.", pads, pinpad0, (x0, y0, x1, y1, 0.8, H), can, ant, name.split(" ")[0])
    srcs = [S(ds_label, ds_url, ds_used)]
    if fp and manual_pads is None:
        srcs.append(kicad(f"RF_Module.pretty/{fp}.kicad_mod", "pad centres and sizes (" + (pad_note or "footprint of this module") + ")"))
    npin = len(rows)
    ptxt = parts_text or {
        "can": ("Metal shield can", "The tin shield over the Espressif chip, the SPI flash and the 40 MHz crystal (or 32 MHz on the H2). It is where the heat goes and it is grounded."),
        "antenna": ("PCB antenna area", "The printed antenna at the end of the board. Keep copper, ground fill, batteries and metal away from this zone on your own board."),
        "pads": ("Castellated edge pads", f"The {npin} numbered pads along the module edges (plus the ground pad underneath). You solder the module to these, pad 1 at the top left corner."),
    }
    data, pinpad = module(cid, name, "wireless", summary, interfaces, specs, pins, ptxt, gotchas, srcs, fqbn,
                          sketch_title or "Blink an LED and print the chip info", cid.replace("-", "_") + "_blink",
                          blink_sketch(name, fqbn, led, led_pad), build, "", size=size or max(W, L))
    data["model_notes"] = (f"Pad centres and sizes: {('KiCad RF_Module footprint ' + fp) if manual_pads is None else 'the datasheet Recommended PCB Land Pattern drawing (pitch, pad size and distances read from it)'} "
                           f"{pad_note}. The module outline ({W} x {L} mm) and height ({H} mm) are from the datasheet; the shield can and the antenna zone are drawn from the pad rows (approximate), "
                           "the PCB thickness (0.8 mm) and the antenna trace pattern are illustrative. " + model_note_extra).strip()
    emit(cid, build, data, cid.replace("-", "_") + "_blink", blink_sketch(name, fqbn, led, led_pad))
    return cid


COMMON_GOT = ("Not for an Uno: every GPIO is 3.3 V logic and the supply range is 3.0 V to 3.6 V (datasheet), so there is no Uno wiring "
              "example here. Use a 3.3 V board, or a level shifter on each signal.")


def build_all():
    # ---------------------------------------------------------------- ESP32-WROOM-32E
    esp_module(
        "esp32-wroom-32e", "ESP32-WROOM-32E (Wi-Fi + Bluetooth module)", "wroom32e", "ESP32-WROOM-32E",
        ESPD + "esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf", "Espressif ESP32-WROOM-32E / WROOM-32UE datasheet v2.1 (PDF)",
        "Table 3 Pin Definitions (38 pins), Figure 3 pin layout, features, series comparison (size), Section 4 boot configuration, land pattern figure 13",
        "esp32:esp32:esp32", 4, 26,
        "The classic dual-core ESP32 module on a 18 x 25.5 mm board: Wi-Fi, Bluetooth and Bluetooth LE, 4 to 16 MB flash, a PCB antenna, 38 solder pads.",
        ["Wi-Fi", "Bluetooth", "UART", "SPI", "I2C", "I2S", "ADC", "DAC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-D0WD-V3 or ESP32-D0WDR2-V3, dual-core Xtensa LX6, up to 240 MHz (datasheet features)"],
         ["Wireless", "Wi-Fi 802.11b/g/n up to 150 Mbps; Bluetooth V4.2 BR/EDR and Bluetooth LE (datasheet features)"],
         ["Flash / PSRAM", "4, 8 or 16 MB SPI flash; the N4R2 / N8R2 / N16R2 variants add 2 MB PSRAM (datasheet series comparison)"],
         ["GPIO", "Up to 26 GPIOs, 5 of them strapping pins (datasheet features)"],
         ["Size", "18.0 x 25.5 x 3.1 mm (datasheet series comparison)"],
         ["Ambient temperature", "-40 to 85 C (105 C for the H4 / H8 variants) (datasheet series comparison)"]],
        [COMMON_GOT,
         "Pads 17 to 22 are no-connect: GPIO6 to GPIO11 run to the SPI flash inside the module and are not available (datasheet Table 3 note 2). Do not look for them on the edge.",
         "GPIO34, GPIO35, GPIO36 (SENSOR_VP) and GPIO39 (SENSOR_VN) are input only (type I in the pin table).",
         "On the -R2 variants GPIO16 is used by the PSRAM and cannot be used for anything else (datasheet Table 3 note 3).",
         "There is no USB port on the module. You program it over UART0 (TXD0 pad 35, RXD0 pad 34) with a USB-serial adapter, and put GPIO0 low at reset to enter download mode."],
        {"IO0", "IO2", "IO12", "IO15", "IO5"},
        "(datasheet Section 4 Boot Configurations; MTDI/GPIO12 high at reset selects the internal 1.8 V VDD_SDIO supply).",
        {"IO0": "GPIO0 sets the chip boot mode with GPIO2; default weak pull-up (1).", "IO2": "GPIO2 sets the chip boot mode with GPIO0; default pull-down (0).",
         "IO12": "MTDI = GPIO12 selects the VDD_SDIO voltage; default pull-down (0).", "IO15": "MTDO = GPIO15 controls U0TXD boot printing (and SDIO slave timing with GPIO5); default pull-up (1).",
         "IO5": "GPIO5 sets SDIO slave timing together with MTDO; default pull-up (1)."},
        dims=(18.0, 25.5, 3.1), pad_note="(exact; includes the 3 x 3 ground pad grid)",
        extra_notes={"IO34": "Input only: no output driver.", "IO35": "Input only: no output driver.", "SENSOR_VP": "Input only: no output driver.", "SENSOR_VN": "Input only: no output driver."})

    # ---------------------------------------------------------------- ESP32-WROVER-E (land pattern figure: 2 x 19 pads)
    pads = []
    for k in range(19):
        yv = 31.4 / 2 - 7.44 - 1.27 * k
        pads.append(dict(n=str(k + 1), t="smd", x=-8.75, y=round(yv, 3), w=1.5, h=0.9, drill=0))
        pads.append(dict(n=str(38 - k), t="smd", x=8.75, y=round(yv, 3), w=1.5, h=0.9, drill=0))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            pads.append(dict(n="39", t="smd", x=i * 1.4, y=round(-31.4 / 2 + 16.16 + j * 1.4, 3), w=0.9, h=0.9, drill=0))
    esp_module(
        "esp32-wrover-e", "ESP32-WROVER-E (Wi-Fi + Bluetooth module with PSRAM)", "wrover", None,
        ESPD + "esp32-wrover-e_esp32-wrover-ie_datasheet_en.pdf", "Espressif ESP32-WROVER-E / WROVER-IE datasheet v2.4 (PDF)",
        "Table 3 Pin Definitions (38 pins), Figure 5 pin layout, features, series comparison, Figure 15 land pattern",
        "esp32:esp32:esp32wrover", 4, 26,
        "The ESP32 module that always carries PSRAM (8 MB on the -R8 variants), 4 to 16 MB flash and a PCB antenna on a 18 x 31.4 mm board with 38 pads in two columns.",
        ["Wi-Fi", "Bluetooth", "UART", "SPI", "I2C", "I2S", "ADC", "DAC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-D0WD-V3 or ESP32-D0WDR2-V3, dual-core Xtensa LX6, up to 240 MHz (datasheet features)"],
         ["Wireless", "Wi-Fi 802.11b/g/n up to 150 Mbps; Bluetooth V4.2 BR/EDR and Bluetooth LE (datasheet features)"],
         ["Flash / PSRAM", "4, 8 or 16 MB SPI flash; PSRAM on every variant (datasheet series comparison: N4R8, N8R8, N16R8, and the EOL R2 versions)"],
         ["GPIO", "Up to 24 GPIOs, 5 of them strapping pins (datasheet features)"],
         ["Size", "18.0 x 31.4 x 3.3 mm (datasheet series comparison, land pattern figure)"]],
        [COMMON_GOT,
         "Pads 17 to 22, 27, 28 and 32 are no-connect. GPIO16 and GPIO17 (WROOM-32E pads 27 and 28) are not led out on this module because the PSRAM uses them (datasheet Table 3).",
         "Pins are numbered in two columns here (1 to 19 down the left, 20 to 38 up the right), unlike the WROOM-32E which also has pads along the bottom. Do not reuse a WROOM-32E footprint (datasheet Figure 15).",
         "GPIO34, GPIO35, GPIO36 (SENSOR_VP) and GPIO39 (SENSOR_VN) are input only (type I in the pin table).",
         "No USB port on the module: program it over UART0 (TXD0 pad 35, RXD0 pad 34) with GPIO0 held low at reset."],
        {"IO0", "IO2", "IO12", "IO15", "IO5"},
        "(datasheet Boot Configurations section; the five strapping GPIOs of the ESP32).",
        {"IO0": "GPIO0 sets the chip boot mode.", "IO2": "GPIO2 sets the chip boot mode.", "IO12": "MTDI = GPIO12 selects the VDD_SDIO voltage; high at reset selects the 1.8 V LDO.",
         "IO15": "MTDO = GPIO15 controls boot message printing.", "IO5": "GPIO5 sets SDIO slave timing."},
        dims=(18.0, 31.4, 3.3), manual_pads=pads, body_override=(-9.0, -15.7, 9.0, 15.7),
        extra_notes={"IO34": "Input only: no output driver.", "IO35": "Input only: no output driver.", "SENSOR_VP": "Input only: no output driver.", "SENSOR_VN": "Input only: no output driver."},
        model_note_extra="The thermal pad grid position (centre of the 3 x 3 grid, pad 39) is read from the land pattern drawing and is approximate; pad 39 is not a numbered pin in the pin table.")

    # ---------------------------------------------------------------- ESP32-S3-WROOM-1
    esp_module(
        "esp32-s3-wroom-1", "ESP32-S3-WROOM-1 (Wi-Fi + Bluetooth LE module)", "s3wroom1", "ESP32-S3-WROOM-1",
        ESPD + "esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf", "Espressif ESP32-S3-WROOM-1 / WROOM-1U datasheet v1.8 (PDF)",
        "Table 3-1 Pin Definitions (41 pins), Figure 3-1 pin layout, features, series comparison, strapping pins Table 4-1, land pattern figure 11-1",
        "esp32:esp32:esp32s3", 4, 4,
        "The ESP32-S3 module with native USB, 4 to 16 MB flash, optional Quad or Octal PSRAM and a PCB antenna, 18 x 25.5 mm with 41 pads.",
        ["Wi-Fi", "Bluetooth LE", "USB", "UART", "SPI", "I2C", "I2S", "ADC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-S3 series, dual-core 32-bit LX7, up to 240 MHz (datasheet features)"],
         ["Wireless", "Wi-Fi 802.11b/g/n up to 150 Mbps; Bluetooth 5 LE with Bluetooth mesh (datasheet features)"],
         ["Flash / PSRAM", "Up to 16 MB Quad SPI flash and up to 16 MB PSRAM (datasheet features)"],
         ["GPIO", "36 GPIOs, 4 of them strapping pins (datasheet features)"],
         ["Size", "18.0 x 25.5 x 3.1 mm (datasheet series comparison)"]],
        [COMMON_GOT,
         "On the R8 and R16V variants (Octal PSRAM) IO35, IO36 and IO37 are connected to the PSRAM and are not available for anything else (datasheet Table 3-1 note b).",
         "On the R16V variant the GPIO47 and GPIO48 pads work at 1.8 V, not 3.3 V (datasheet Table 3-1 note c).",
         "The USB D- and D+ lines come out on IO19 and IO20 (pads 13 and 14): do not hang other loads on them if you use native USB.",
         "R8 and R16V modules are rated for an ambient temperature of -40 to 65 C only; the other variants -40 to 85 C (H4: 105 C) (datasheet features)."],
        {"IO0", "IO3", "IO45", "IO46"},
        "(datasheet Section 4 Boot Configurations).",
        {"IO0": "GPIO0 selects SPI boot (high, the default weak pull-up) or Joint Download Boot (low, with GPIO46 low).", "IO3": "GPIO3 selects the JTAG signal source; floating by default.",
         "IO45": "GPIO45 selects the VDD_SPI voltage; default weak pull-down (0).", "IO46": "GPIO46 works with GPIO0 for the boot mode; default weak pull-down (0)."},
        dims=(18.0, 25.5, 3.1), pad_note="(exact; includes the ground pad grid as pad 41)",
        extra_notes={"IO19": "Also USB D- (native USB).", "IO20": "Also USB D+ (native USB)."})

    # ---------------------------------------------------------------- ESP32-S3-MINI-1
    esp_module(
        "esp32-s3-mini-1", "ESP32-S3-MINI-1 (small Wi-Fi + Bluetooth LE module)", "s3mini1", "ESP32-S2-MINI-1",
        ESPD + "esp32-s3-mini-1_mini-1u_datasheet_en.pdf", "Espressif ESP32-S3-MINI-1 / MINI-1U datasheet v1.7 (PDF)",
        "Table 3-1 Pin Definitions (65 pads), Figure 3-1 pin layout, features, series comparison, land pattern figure 11-1",
        "esp32:esp32:esp32s3", 4, 8,
        "A compact ESP32-S3 module (15.4 x 20.5 mm) with 4 or 8 MB flash, optional 2 MB PSRAM and a PCB antenna; pads on all four edges.",
        ["Wi-Fi", "Bluetooth LE", "USB", "UART", "SPI", "I2C", "I2S", "ADC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-S3 series, dual-core 32-bit LX7, up to 240 MHz (datasheet features)"],
         ["Wireless", "Wi-Fi 802.11b/g/n up to 150 Mbps; Bluetooth 5 LE with Bluetooth mesh (datasheet features)"],
         ["Flash / PSRAM", "Up to 8 MB Quad SPI flash, 2 MB PSRAM on the N4R2 (datasheet features)"],
         ["GPIO", "39 GPIOs, 4 of them strapping pins (datasheet features)"],
         ["Size", "15.4 x 20.5 x 2.4 mm (datasheet series comparison)"]],
        [COMMON_GOT,
         "Pads 1, 2, 42, 43 and 46 to 65 are all ground: 24 of the 65 pad numbers. Solder all of the edge ground pads and the 3 x 3 centre pad (61); a missing ground connection hurts RF performance and heat.",
         "Pin 3 is 3V3 and pin 45 is EN; they are on opposite sides of the module (datasheet pin layout).",
         "USB D- and D+ come out on IO19 and IO20 (pads 23 and 24).",
         "IO26 is used by the in-package flash/PSRAM interface on the N4R2 and is not usable in that variant (datasheet Table 3-1 note b); check the footnote for your variant."],
        {"IO0", "IO3", "IO45", "IO46"},
        "(datasheet Section 4 Boot Configurations).",
        {"IO0": "GPIO0 selects SPI boot (high, weak pull-up) or download boot.", "IO3": "GPIO3 selects the JTAG signal source; floating by default.",
         "IO45": "GPIO45 selects the VDD_SPI voltage; default weak pull-down (0).", "IO46": "GPIO46 works with GPIO0 for the boot mode; default weak pull-down (0)."},
        dims=(15.4, 20.5, 2.4), body_override=(-7.7, -10.25, 7.7, 10.25),
        pad_note="(the S2-MINI-1 footprint has the same 15.4 x 20.5 mm land pattern: 14 x 14 mm pad ring, 0.85 mm pitch; checked against datasheet Figure 11-1)",
        extra_notes={"IO19": "Also USB D- (native USB).", "IO20": "Also USB D+ (native USB)."}, can_margin=0.3)

    # ---------------------------------------------------------------- ESP32-C3-MINI-1
    esp_module(
        "esp32-c3-mini-1", "ESP32-C3-MINI-1 (small Wi-Fi + Bluetooth LE module)", "c3mini1", "ESP32-C6-MINI-1",
        ESPD + "esp32-c3-mini-1_datasheet_en.pdf", "Espressif ESP32-C3-MINI-1 / MINI-1U datasheet v2.3 (PDF)",
        "Table 3-1 Pin Definitions (53 pads), Figure 3-1 pin layout, features, series comparison, land pattern figure 11-1",
        "esp32:esp32:esp32c3", 3, 6,
        "A 13.2 x 16.6 mm RISC-V ESP32-C3 module with Wi-Fi, Bluetooth LE, in-package flash and a PCB antenna; 53 pads on four edges.",
        ["Wi-Fi", "Bluetooth LE", "USB", "UART", "SPI", "I2C", "ADC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-C3, 32-bit RISC-V single-core, up to 160 MHz (datasheet features)"],
         ["Wireless", "IEEE 802.11 b/g/n, 1T1R up to 150 Mbps; Bluetooth 5 LE with Bluetooth mesh (datasheet features)"],
         ["Flash", "Up to 8 MB flash in the chip package (datasheet features)"],
         ["GPIO", "Up to 15 GPIOs, 3 of them strapping pins (datasheet features)"],
         ["Size", "13.2 x 16.6 x 2.4 mm (datasheet series comparison)"]],
        [COMMON_GOT,
         "Only 15 signal pads exist: pads 4, 7, 9, 10, 15, 17, 24, 25, 28, 29 and 32 to 35 are no-connect, and 22 pad numbers are ground (datasheet Table 3-1). Count carefully when you wire it by hand.",
         "IO18 and IO19 are the USB D- and D+ pads (26 and 27); the UART0 console is on TXD0 (31) and RXD0 (30).",
         "GPIO9 has a weak pull-up and is a strapping pin: a button or load that pulls it low at reset enters download mode."],
        {"IO2", "IO8", "IO9"},
        "(datasheet Section 4 Boot Configurations, Table 4-1).",
        {"IO2": "GPIO2 is a boot-mode strapping pin; floating by default.", "IO8": "GPIO8 is a boot-mode strapping pin; floating by default.",
         "IO9": "GPIO9 is the download-boot strapping pin; default weak pull-up (1)."},
        dims=(13.2, 16.6, 2.4),
        pad_note="(the ESP32-C6-MINI-1 footprint has the same land pattern as this module: 48 pads 0.4 x 0.8 mm and four 0.7 x 0.7 mm corner pads, checked against datasheet Figure 11-1 of both modules)",
        extra_notes={"IO18": "Also USB D-.", "IO19": "Also USB D+.", "RXD0": "UART0 receive (GPIO20).", "TXD0": "UART0 transmit (GPIO21)."}, can_margin=0.3)

    # ---------------------------------------------------------------- ESP32-C3-WROOM-02
    esp_module(
        "esp32-c3-wroom-02", "ESP32-C3-WROOM-02 (Wi-Fi + Bluetooth LE module)", "c3wroom02", "ESP32-C3-WROOM-02",
        ESPD + "esp32-c3-wroom-02_datasheet_en.pdf", "Espressif ESP32-C3-WROOM-02 / WROOM-02U datasheet v1.7 (PDF)",
        "Table 3-1 Pin Definitions (19 pins), features, series comparison, land pattern figure 11-1",
        "esp32:esp32:esp32c3", 3, 15,
        "An 18 x 20 mm ESP32-C3 module with 4 or 8 MB flash and a PCB antenna on the same pad layout as the ESP-WROOM-02: 19 pads.",
        ["Wi-Fi", "Bluetooth LE", "USB", "UART", "SPI", "I2C", "ADC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-C3, 32-bit RISC-V single-core, up to 160 MHz (datasheet features)"],
         ["Wireless", "IEEE 802.11b/g/n, 1T1R up to 150 Mbps; Bluetooth 5 LE with Bluetooth mesh (datasheet features)"],
         ["GPIO", "Up to 15 GPIOs, 3 of them strapping pins (datasheet features)"],
         ["Size", "18.0 x 20.0 x 3.2 mm (datasheet series comparison)"]],
        [COMMON_GOT,
         "The UART0 pads are named RXD (pad 11) and TXD (pad 12) here, not RXD0 / TXD0 as on the MINI-1 modules; they carry GPIO20 and GPIO21.",
         "Pad 9 and pad 19 are both ground (pad 19 is the ground pad under the module); connect both.",
         "GPIO9 has a weak pull-up and is a strapping pin: hold it low at reset to enter download mode (datasheet Section 4)."],
        {"IO2", "IO8", "IO9"},
        "(datasheet Section 4 Boot Configurations, Table 4-1).",
        {"IO2": "GPIO2 is a boot-mode strapping pin; floating by default.", "IO8": "GPIO8 is a boot-mode strapping pin; floating by default.",
         "IO9": "GPIO9 is the download-boot strapping pin; default weak pull-up (1)."},
        dims=(18.0, 20.0, 3.2), pad_note="(exact)",
        extra_notes={"IO18": "Also USB D-.", "IO19": "Also USB D+.", "RXD": "UART0 receive (GPIO20).", "TXD": "UART0 transmit (GPIO21)."})

    # ---------------------------------------------------------------- ESP32-C6-WROOM-1 (land pattern figure: 2 x 14 pads)
    pads = []
    for k in range(14):
        yv = 25.5 / 2 - 7.49 - 1.27 * k
        pads.append(dict(n=str(k + 1), t="smd", x=-8.75, y=round(yv, 3), w=1.5, h=0.9, drill=0))
        pads.append(dict(n=str(28 - k), t="smd", x=8.75, y=round(yv, 3), w=1.5, h=0.9, drill=0))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            pads.append(dict(n="29", t="smd", x=round(i * 1.25, 3), y=round(-25.5 / 2 + 12.29 + j * 1.25, 3), w=0.8, h=0.8, drill=0))
    esp_module(
        "esp32-c6-wroom-1", "ESP32-C6-WROOM-1 (Wi-Fi 6 + Bluetooth LE + 802.15.4 module)", "c6wroom1", None,
        ESPD + "esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf", "Espressif ESP32-C6-WROOM-1 / WROOM-1U datasheet v1.4 (PDF)",
        "Table 3-1 Pin Definitions (29 pins), Figure 3-1 pin layout, features, series comparison, land pattern figure 11-1",
        "esp32:esp32:esp32c6", 2, 27,
        "An 18 x 25.5 mm ESP32-C6 module: Wi-Fi 6 (802.11ax), Bluetooth 5 LE, Zigbee and Thread (802.15.4), 4 to 16 MB flash, PCB antenna, 29 pads in two columns.",
        ["Wi-Fi", "Bluetooth LE", "Zigbee", "Thread", "USB", "UART", "SPI", "I2C", "ADC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-C6, 32-bit RISC-V single-core, up to 160 MHz (datasheet features)"],
         ["Wireless", "Wi-Fi 6 (IEEE 802.11ax, 20 MHz only non-AP), 802.11b/g/n up to 150 Mbps; Bluetooth 5 LE; IEEE 802.15.4-2015 with Zigbee 3.0 and Thread (datasheet features)"],
         ["Flash", "4, 8 or 16 MB Quad SPI flash (datasheet series comparison)"],
         ["GPIO", "23 GPIOs (datasheet features)"],
         ["Size", "18.0 x 25.5 x 3.1 mm (datasheet series comparison)"],
         ["Ambient temperature", "-40 to 85 C (datasheet features)"]],
        [COMMON_GOT,
         "Pad 28 is GND and pad 29 is the ground pad under the module. The pins count 1 to 14 down the left and 15 to 28 UP the right side (datasheet Figure 3-1): pad 15 is bottom right, pad 28 top right.",
         "GPIO4, 5 (MTMS, MTDI), 8, 9 and 15 are strapping pins (datasheet Table 4-1). IO9 has a weak pull-up; holding it low at reset enters download mode.",
         "The UART0 console pads are TXD0 (pad 25) and RXD0 (pad 24); USB D- and D+ are IO12 and IO13 (pads 13 and 14)."],
        {"IO4", "IO5", "IO8", "IO9", "IO15"},
        "(datasheet Section 4 Boot Configurations, Table 4-1).",
        {"IO4": "GPIO4 (MTMS) is a JTAG-source strapping pin; floating by default.", "IO5": "GPIO5 (MTDI) is a JTAG-source strapping pin; floating by default.",
         "IO8": "GPIO8 is a boot-mode strapping pin; floating by default.", "IO9": "GPIO9 is the download-boot strapping pin; default weak pull-up (1).",
         "IO15": "GPIO15 is a strapping pin (JTAG source); floating by default."},
        dims=(18.0, 25.5, 3.1), manual_pads=pads, body_override=(-9.0, -12.75, 9.0, 12.75),
        extra_notes={"IO12": "Also USB D-.", "IO13": "Also USB D+.", "RXD0": "UART0 receive (GPIO17).", "TXD0": "UART0 transmit (GPIO16)."},
        model_note_extra="The ground pad grid (pad 29) position is read from the land pattern drawing and is approximate.")

    # ---------------------------------------------------------------- ESP32-C6-MINI-1
    esp_module(
        "esp32-c6-mini-1", "ESP32-C6-MINI-1 (small Wi-Fi 6 + BLE + 802.15.4 module)", "c6mini1", "ESP32-C6-MINI-1",
        ESPD + "esp32-c6-mini-1_mini-1u_datasheet_en.pdf", "Espressif ESP32-C6-MINI-1 / MINI-1U datasheet v1.5 (PDF)",
        "Table 3-1 Pin Definitions (53 pads), Figure 3-1 pin layout, features, series comparison, land pattern figure 11-1",
        "esp32:esp32:esp32c6", 3, 6,
        "A 13.2 x 16.6 mm ESP32-C6 module (Wi-Fi 6, Bluetooth 5 LE, Zigbee, Thread) with 4 or 8 MB in-package flash and a PCB antenna; 53 pads on four edges.",
        ["Wi-Fi", "Bluetooth LE", "Zigbee", "Thread", "USB", "UART", "SPI", "I2C", "ADC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-C6FH4 or ESP32-C6FH8, 32-bit RISC-V single-core, up to 160 MHz (datasheet features)"],
         ["Wireless", "Wi-Fi 6 (IEEE 802.11ax, 20 MHz only non-AP), 802.11b/g/n up to 150 Mbps; Bluetooth 5 LE; IEEE 802.15.4-2015 (datasheet features)"],
         ["Flash", "Up to 8 MB flash in the chip package (datasheet features)"],
         ["Size", "13.2 x 16.6 x 2.4 mm (datasheet series comparison)"]],
        [COMMON_GOT,
         "Pad numbers 1, 2, 11, 14 and 36 to 53 are all ground; pads 4 and 7 are no-connect (datasheet Table 3-1).",
         "GPIO4 (MTMS), GPIO5 (MTDI), GPIO8, GPIO9 and GPIO15 are strapping pins (datasheet Table 4-1); IO9 has a weak pull-up and low at reset enters download boot.",
         "The UART0 console pads are TXD0 and RXD0; USB D- and D+ are IO12 and IO13 (pads 17 and 18)."],
        {"IO4", "IO5", "IO8", "IO9", "IO15"},
        "(datasheet Section 4 Boot Configurations, Table 4-1).",
        {"IO4": "GPIO4 (MTMS) is a JTAG-source strapping pin; floating by default.", "IO5": "GPIO5 (MTDI) is a JTAG-source strapping pin; floating by default.",
         "IO8": "GPIO8 is a boot-mode strapping pin; floating by default.", "IO9": "GPIO9 is the download-boot strapping pin; default weak pull-up (1).",
         "IO15": "GPIO15 is a strapping pin (JTAG source); floating by default."},
        dims=(13.2, 16.6, 2.4), pad_note="(exact)",
        extra_notes={"IO12": "Also USB D-.", "IO13": "Also USB D+."}, can_margin=0.3)

    # ---------------------------------------------------------------- ESP32-H2-MINI-1
    esp_module(
        "esp32-h2-mini-1", "ESP32-H2-MINI-1 (Bluetooth LE + Zigbee + Thread module)", "h2mini1", "ESP32-C6-MINI-1",
        ESPD + "esp32-h2-mini-1_mini-1u_datasheet_en.pdf", "Espressif ESP32-H2-MINI-1 / MINI-1U datasheet v1.6 (PDF)",
        "Table 3 Pin Definitions (53 pads), Figure 3 pin layout, features, series comparison, land pattern figure 11",
        "esp32:esp32:esp32h2", 3, 6,
        "A 13.2 x 16.6 mm module with the ESP32-H2: Bluetooth 5.3 LE and IEEE 802.15.4 (Zigbee 3.0, Thread), no Wi-Fi, with 2 or 4 MB in-package flash and a PCB antenna.",
        ["Bluetooth LE", "Zigbee", "Thread", "USB", "UART", "SPI", "I2C", "ADC"],
        [["Supply", "3.0 V to 3.6 V (datasheet features, Operating Conditions)"],
         ["Chip", "ESP32-H2, RISC-V single-core 32-bit, up to 96 MHz (datasheet features)"],
         ["Wireless", "Bluetooth LE (Bluetooth 5.3 certified), 2 Mbps; IEEE 802.15.4-2015 at 250 Kbps with Thread 1.4 and Zigbee 3.0 (datasheet features)"],
         ["Flash", "2 MB or 4 MB in-package flash (datasheet features)"],
         ["GPIO", "Up to 19 GPIOs (datasheet features)"],
         ["Size", "13.2 x 16.6 x 2.4 mm (datasheet series comparison)"],
         ["Ambient temperature", "-40 to 105 C (datasheet features)"]],
        [COMMON_GOT,
         "There is NO Wi-Fi on the H2: it is a Bluetooth LE and 802.15.4 (Zigbee / Thread) part only. Use the C3 or C6 if you want a Wi-Fi connection.",
         "VBAT (pad 15) is connected to the internal 3V3 supply by default, or can take an external battery supply of 3.0 V to 3.6 V (datasheet Table 3). Do not feed it a different voltage than 3V3 unless you have read that note.",
         "GPIO8, GPIO9 and GPIO25 are strapping pins (datasheet Table 4); IO9 has a weak pull-up, and low at reset enters download boot."],
        {"IO8", "IO9", "IO25"},
        "(datasheet Section 4 Boot Configurations, Table 4).",
        {"IO8": "GPIO8 is a boot-mode strapping pin; floating by default.", "IO9": "GPIO9 is the download-boot strapping pin; default weak pull-up (1).",
         "IO25": "GPIO25 is a strapping pin; floating by default."},
        dims=(13.2, 16.6, 2.4), pad_note="(the ESP32-C6-MINI-1 footprint has the same land pattern: 48 pads 0.4 x 0.8 mm and four 0.7 x 0.7 mm corner pads, checked against datasheet Figure 11 of the H2)",
        extra_notes={"IO26": "Also USB D-.", "IO27": "Also USB D+.", "RXD0": "UART0 receive (GPIO23).", "TXD0": "UART0 transmit (GPIO24)."}, can_margin=0.3)


if __name__ == "__main__":
    build_all()
