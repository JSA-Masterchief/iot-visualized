"""Batch: STM32 boards, part 2 (round 15, group boards15): WeAct Black Pill F411CE (v3.1) and ST Nucleo-G431RB.

Sources read for every pin (downloaded to scratchpad/agents/boards15/):
  * WeAct Black Pill F411CE: WeAct Studio's GitHub repository WeActStudio/WeActStudio.MiniSTM32F4x1: the "STM32F4x1 v2.0+ Pin Layout" PDF (Richard Balint's
    pinout diagram), the KiCad footprint WeAct-BlackPill_DIP-40_W15.24mm-SWD.kicad_mod (pad positions, 2 x 20 + 4 SWD pads), the V3.1 board-shape PDF
    (52.81 x 20.78 mm), the README and release notes; the STM32F411xC/xE datasheet DS10314 (I/O structure FT / TC of every pin)
  * STM32duino Arduino_Core_STM32 3.1.0: variant_BLACKPILL_F411CE.h / .cpp and PeripheralPins_BLACKPILL_F411CE.c (default pins and per-pin peripherals)
  * Nucleo-G431RB: see the second part of this file

    python tools/gen/batch_stm32_2.py      (from the repo root; writes components/<id>/, pincaps.json, boards.json entries and data/chips/*.json)
"""
import json
import re
from pathlib import Path

from common import S, pin, part, emit
from boards15_lib import board_build, box, write_caps, add_board_entry, ROOT

CORE_DIR = Path("C:/Users/Admin/AppData/Local/Arduino15/packages/STMicroelectronics/hardware/stm32/3.1.0/variants")
CORE = "https://github.com/stm32duino/Arduino_Core_STM32/blob/3.1.0/variants/"
CHIPS = ROOT / "data" / "chips"
SIGNAL_CAPS = ("adc", "dac", "pwm", "i2c_sda", "i2c_scl", "spi_sck", "spi_mosi", "spi_miso", "spi_cs", "uart_tx", "uart_rx")
CAP_MAP = {"PinMap_ADC": "adc", "PinMap_DAC": "dac", "PinMap_TIM": "pwm", "PinMap_I2C_SDA": "i2c_sda", "PinMap_I2C_SCL": "i2c_scl",
           "PinMap_SPI_MOSI": "spi_mosi", "PinMap_SPI_MISO": "spi_miso", "PinMap_SPI_SCLK": "spi_sck", "PinMap_SPI_SSEL": "spi_cs",
           "PinMap_UART_TX": "uart_tx", "PinMap_UART_RX": "uart_rx"}


def core_caps(path):
    """STM32 pin (PA_3 form) -> sorted capability names, from the core's PeripheralPins file (non-commented, non-ALT rows only)."""
    txt = Path(path).read_text(encoding="utf-8", errors="replace")
    caps = {}
    for arr, cap in CAP_MAP.items():
        m = re.search(r"const PinMap " + arr + r"\[\]\s*=\s*\{(.*?)\};", txt, re.S)
        if not m:
            continue
        for line in m.group(1).splitlines():
            if line.lstrip().startswith("//") or "{NC" in line:
                continue
            mm = re.match(r"\s*\{(P[A-Z]_\d+)(_ALT\d)?,", line)
            if mm and not mm.group(2):
                caps.setdefault(mm.group(1), set()).add(cap)
    return {k: sorted(v) for k, v in caps.items()}


def fix_anchor(build, pid, x, y):
    return re.sub(r"kit\.pin_anchor\(" + re.escape(repr(pid)) + r", [^)]*\)", f"kit.pin_anchor({pid!r}, {x}, {y}, BT + 0.8)", build)


def write_chip(chip):
    (CHIPS / f"{chip['id']}.json").write_text(json.dumps(chip, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


BLINK = """
// Blink the on-board LED (LED_BUILTIN) and print a line every half second.
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.println("LED high");
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("LED low");
  delay(500);
}
"""

# ============================================================================ WeAct Black Pill F411CE (v3.1)
WE = "https://github.com/WeActStudio/WeActStudio.MiniSTM32F4x1/blob/master/"
WE_PIN = WE + "General%20document/STM32F4x1%20v2.0%2B%20Pin%20Layout.pdf"
WE_FP = WE + "Hardware/KiCAD/WeAct.pretty/WeAct-BlackPill_DIP-40_W15.24mm-SWD.kicad_mod"
WE_SHAPE = WE + "Hardware/MiniF4x1Cx_V31%20Board%20Shape%20%E5%A4%96%E5%BD%A2.pdf"
WE_README = WE + "README.md"
WE_REL = WE + "Hardware/README.md"
F411_DS = "https://www.st.com/resource/en/datasheet/stm32f411ce.pdf"
BP_DIR = "STM32F4xx/F411C%28C-E%29%28U-Y%29/"
BP_LOCAL = CORE_DIR / "STM32F4xx" / "F411C(C-E)(U-Y)"

B_BOT = ["PB12", "PB13", "PB14", "PB15", "PA8", "PA9", "PA10", "PA11", "PA12", "PA15", "PB3", "PB4", "PB5", "PB6", "PB7", "PB8", "PB9", "5V_1", "GND_1", "3V3_1"]   # pads 1-20
B_TOP = ["5V_2", "GND_2", "3V3_2", "PB10", "PB2", "PB1", "PB0", "PA7", "PA6", "PA5", "PA4", "PA3", "PA2", "PA1", "PA0", "NRST", "PC15", "PC14", "PC13", "VBAT"]       # pads 40-21
B_SWD = ["3V3_3", "SWDIO", "SWCLK", "GND_3"]                                                                                                                             # pads 41-44
B_FT = {"PA0": "TC", "PB5": "TC"}
B_STM = {"SWDIO": "PA13", "SWCLK": "PA14"}
PINNAMES = {"PA0": "A0", "PA1": "A1", "PA2": "A2", "PA3": "A3", "PA4": "A4", "PA5": "A5", "PA6": "A6", "PA7": "A7", "PB0": "A8", "PB1": "A9"}

# I/O structure of each pin on the 48-pin package: DS10314 Rev 8, Table 8 (read from the datasheet text): every pin is FT except these
b_caps_core = core_caps(BP_LOCAL / "PeripheralPins_BLACKPILL_F411CE.c")
ROLE = {"PA4": ("spi_cs", "Arduino's default SPI chip select (SS)."), "PA5": ("spi_sck", "Arduino's default SPI clock (SCK)."),
        "PA6": ("spi_miso", "Arduino's default SPI MISO."), "PA7": ("spi_mosi", "Arduino's default SPI MOSI."),
        "PB6": ("i2c_scl", "Arduino's default I2C clock (Wire SCL)."), "PB7": ("i2c_sda", "Arduino's default I2C data (Wire SDA)."),
        "PA9": ("uart_tx", "Arduino's default Serial transmit (USART1 TX)."), "PA10": ("uart_rx", "Arduino's default Serial receive (USART1 RX).")}
EXTRA = {"PA0": ("button wake", "The user KEY button is on this pin (wired through a 330 ohm resistor, release notes V3.0); it also has the WKUP1 wake-up function (datasheet Table 8). Not 5 V tolerant on the F411."),
         "PB5": ("", "Not 5 V tolerant on the F411 (datasheet Table 8: standard 3.3 V I/O)."),
         "PC13": ("led", "Drives the board's blue user LED (pinout diagram: LED BLUE on PC13)."),
         "PA11": ("usb_dm", "USB full-speed D- (USB FS DM, pinout diagram)."), "PA12": ("usb_dp", "USB full-speed D+ (USB FS DP, pinout diagram)."),
         "PA13": ("swd", "SWDIO (JTMS): also on the SWD pad of the same name. Using it as GPIO removes debugging."),
         "PA14": ("swd", "SWCLK (JTCK): also on the SWD pad of the same name. Using it as GPIO removes debugging."),
         "PB2": ("strap", "BOOT1: the datasheet lists BOOT1 as this pin's additional function and the pinout diagram marks it BOOT1; do not load it at reset."),
         "PC14": ("", "Shared with the 32.768 kHz crystal input (OSC32_IN, datasheet Table 8): the board has the crystal fitted (README)."),
         "PC15": ("", "Shared with the 32.768 kHz crystal output (OSC32_OUT, datasheet Table 8): the board has the crystal fitted (README).")}
b_pins, b_caps, b_xy, b_map = [], {}, [], {}
rows = [(B_BOT, [(-24.13 + 2.54 * k) for k in range(20)], -7.62), (B_TOP, [(-24.13 + 2.54 * k) for k in range(20)], 7.62)]
for ids, xs, y in rows:
    for pid, x in zip(ids, xs):
        t = [f"pin {pid}"]
        b_xy.append((pid, round(x, 3), y))
        if pid.startswith("P") and pid[1] in "ABC":
            b_map[pid] = pid
            c = [x_ for x_ in b_caps_core.get(pid[:2] + "_" + pid[2:], []) if x_ in SIGNAL_CAPS]
            extra_caps, extra_note = EXTRA.get(pid, ("", ""))
            ecaps = extra_caps.split()
            if pid in ROLE:
                note = ROLE[pid][1]
            else:
                note = ""
            note = (note + " " + extra_note).strip()
            allc = sorted(set(c + ecaps))
            ft = B_FT.get(pid, "FT")
            txt = f"Pad {pid} (STM32F411 pin {pid}" + (f", Arduino analog {PINNAMES[pid]}" if pid in PINNAMES and PINNAMES[pid].startswith('A') else "") + ")."
            bits = []
            if "adc" in c:
                bits.append("ADC input")
            if "pwm" in c:
                bits.append("timer PWM output")
            for cap, lab in (("i2c_sda", "I2C SDA"), ("i2c_scl", "I2C SCL"), ("spi_sck", "SPI SCK"), ("spi_mosi", "SPI MOSI"), ("spi_miso", "SPI MISO"), ("spi_cs", "SPI chip select"),
                             ("uart_tx", "UART TX"), ("uart_rx", "UART RX")):
                if cap in c:
                    bits.append(lab)
            if bits:
                txt += " Can be: " + ", ".join(bits) + " (core PeripheralPins)."
            if note:
                txt += " " + note
            txt += " 3.3 V logic" + (", 5 V tolerant (FT) as an input." if ft == "FT" else ", not 5 V tolerant (TC).")
            b_pins.append(pin(pid, pid, "analog" if "adc" in c and pid in PINNAMES else "gpio", txt, t))
            b_caps[pid] = (" ".join(allc), note, [0, 1, 2])
        elif pid.startswith("5V"):
            b_pins.append(pin(pid, "5V", "power", "5 V: the USB-C connector's 5 V (the V3.1 release notes say USB-C supports 5 V output), which feeds the 3.3 V regulator.", t, volts=5.0))
        elif pid.startswith("3V3"):
            b_pins.append(pin(pid, "3V3", "power", "3.3 V from the on-board regulator (ME6231A33M3G on V3.1, hardware release notes). Feed external 3.3 V parts from it; do not apply 5 V.", t, volts=3.3))
        elif pid.startswith("GND"):
            b_pins.append(pin(pid, "GND", "gnd", "Ground.", t))
        elif pid == "NRST":
            b_pins.append(pin(pid, "R (NRST)", "ctl", "Reset pad (marked R). Pull it low to reset the chip; the board has a reset button.", t))
        elif pid == "VBAT":
            b_pins.append(pin(pid, "VBAT", "power", "The chip's backup supply (VBAT): it powers the real-time clock, the 32 kHz oscillator and the backup registers when the main supply is off, from 1.65 V to 3.6 V (datasheet). A coin cell can go here.", t, accepts=[1.65, 3.6]))
for k, pid in enumerate(B_SWD):
    x, y = 20.37, round(-3.846 + 2.54 * k, 3)
    t = [f"pin {pid}"]
    b_xy.append((pid, x, y))
    if pid in B_STM:
        port = B_STM[pid]
        b_map[pid] = port
        txt = f"SWD pad {pid} ({'serial wire data' if pid == 'SWDIO' else 'serial wire clock'}), the same pin as {port}. Used with an ST-LINK to flash and debug. 3.3 V logic."
        b_pins.append(pin(pid, pid, "gpio", txt, t))
        b_caps[pid] = ("swd", EXTRA[port][1], [0, 1, 2])
    elif pid.startswith("3V3"):
        b_pins.append(pin(pid, "3V3", "power", "3.3 V, on the SWD pad row (pinout diagram: 3V3, SWDIO, SWCLK, GND).", t, volts=3.3))
    else:
        b_pins.append(pin(pid, "GND", "gnd", "Ground, on the SWD pad row.", t))
b_build = board_build("WeAct Black Pill STM32F411CE (V3.1).", 52.81, 20.78, [], b_xy,
                      box("usb_c", 9.0, 7.6, 3.2, -24.0, 0, "steel", 0.3, "usb") + box("stm32f411", 7.0, 7.0, 0.9, -0.1, 0.0, "ic", 0.05, "mcu")
                      + box("nrst_btn", 4.0, 3.0, 1.6, -11.7, 2.9, "steel", 0.2, "reset") + box("boot0_btn", 4.0, 3.0, 1.6, -11.7, -2.9, "steel", 0.2, "boot0")
                      + box("key_btn", 4.0, 3.0, 1.6, 14.6, -2.4, "steel", 0.2, "key") + box("led_c13", 2.0, 1.2, 0.7, 15.8, 4.9, "ic", 0.05, "led"),
                      "BLACK PILL F411", (3.0, 0.0), "x", "pcb_blue", 2.2)
for k, pid in enumerate(B_SWD):
    b_build = fix_anchor(b_build, pid, 23.6, round(-3.846 + 2.54 * k, 3))
b_data = dict(
    name="WeAct Black Pill F411CE (V3.1)", category="board",
    summary="A small breadboard-friendly board with an STM32F411CEU6 (100 MHz Cortex-M4F, 512 KB flash, 128 KB RAM), USB-C, three buttons, a user LED and SWD pads, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "PWM", "SWD"], logic_v=3.3, max_input_v=3.3, camera=[0, 20, 60],
    specs=[["Microcontroller", "STM32F411CEU6, 100 MHz, 512 KB flash, 128 KB RAM (WeAct README)"],
           ["Clocks", "25 MHz crystal and a 32.768 kHz crystal (WeAct README)"],
           ["USB", "USB-C; V3.1 supports 5 V output and USB host (release notes)"],
           ["Buttons", "Reset, BOOT0 and a user KEY on PA0 (README, release notes)"],
           ["LED", "Blue user LED on PC13 (pinout diagram)"],
           ["Voltage regulator", "ME6231A33M3G, 3.3 V (hardware release notes V3.1)"],
           ["Board", "52.81 x 20.78 mm, two rows of 20 pads 15.24 mm apart at 2.54 mm pitch, plus a 4-pad SWD row (board shape drawing and KiCad footprint)"]],
    parts=[part("mcu", "STM32F411CEU6 microcontroller", "The main processor: an Arm Cortex-M4 with FPU at up to 100 MHz, in a 48-pin package."),
           part("usb", "USB-C connector", "Power, programming and USB device or host (V3.1 supports USB host, release notes)."),
           part("reset", "NRST button", "Resets the chip."),
           part("boot0", "BOOT0 button", "Press it together with the reset button to enter ISP (bootloader) mode (README, How to enter ISP mode)."),
           part("key", "User KEY button", "A user button on PA0 with a 330 ohm resistor in series (release notes V3.0)."),
           part("led", "User LED (PC13)", "A blue LED on PC13.")],
    gotchas=["Every I/O is 3.3 V logic. On this F411 chip all pins except PA0 and PB5 tolerate 5 V as inputs (datasheet), but the outputs are 3.3 V: do not drive 5 V into PA0 or PB5.",
             "The pad rows are labelled with short names: A0 to A15 mean PA0 to PA15, B0 to B15 mean PB0 to PB15 and so on, and R is NRST. The 5V, G and 3V3 pads appear on both rows.",
             "PA11 and PA12 are the USB data lines (D- and D+), PA13 and PA14 are the SWD debug pins (also on the 4-pad SWD row), PB2 is BOOT1 and PC13 drives the user LED.",
             "PC14 and PC15 carry the 32.768 kHz crystal and PH0 and PH1 the 25 MHz crystal on this board, so use PC14 and PC15 as GPIO only knowing the crystal is on them.",
             "WeAct sells several versions (V1.3 to V3.1) and clones exist; this model is the V3.1 board (size and pin definition have not changed since V2.0 according to the release notes)."],
    model_notes=("Exact: the board outline 52.81 x 20.78 mm and the pad rows (2 x 20 pads, 2.54 mm pitch, 15.24 mm apart) come from WeAct's V3.1 board-shape drawing and KiCad footprint; "
                 "the 4 SWD pads are at the footprint's position. Pin names come from the pinout diagram and the KiCad symbol. Approximate: the USB-C port, the chip, the three buttons and the LED are "
                 "simple boxes placed by eye from the board-shape drawing."),
    sources=[S("WeAct Black Pill STM32F4x1 v2.0+ pin layout (PDF)", WE_PIN, "pad names of both rows in order, SWD pads, function of each pin, 5 V tolerance note"),
             S("WeAct Black Pill KiCad footprint (DIP-40 W15.24 mm with SWD)", WE_FP, "pad positions: 2 x 20 pads 15.24 mm apart plus 4 SWD pads"),
             S("WeAct Black Pill V3.1 board shape (PDF)", WE_SHAPE, "board size 52.81 x 20.78 mm, pad row labels, SWD pad labels"),
             S("WeAct Black Pill README (MiniSTM32F4x1)", WE_README, "chip options, clocks, buttons"),
             S("WeAct Black Pill hardware release notes", WE_REL, "V3.0 / V3.1 changes: KEY 330 ohm, regulator, 5 V output"),
             S("STM32F411xC/xE datasheet DS10314 Rev 8 (ST)", F411_DS, "I/O structure FT or TC of every pin (Table 8), alternate functions")],
    code=dict(title="Blink the user LED and print over Serial", fqbn="STMicroelectronics:stm32:GenF4:pnum=BLACKPILL_F411CE", libraries=[]))
emit("weact-black-pill-f411", b_build, b_data | dict(pins=b_pins), "blink_led", BLINK)
write_caps("weact-black-pill-f411", [
    S("STM32duino Arduino_Core_STM32 3.1.0, PeripheralPins_BLACKPILL_F411CE.c (from ST's CubeMX pin data)", CORE + BP_DIR + "PeripheralPins_BLACKPILL_F411CE.c", "ADC, PWM, I2C, SPI, UART capabilities of each pin"),
    S("STM32duino Arduino_Core_STM32 3.1.0, variant_BLACKPILL_F411CE.h", CORE + BP_DIR + "variant_BLACKPILL_F411CE.h", "LED_BUILTIN (PC13), USER_BTN (PA0), default SPI, I2C and Serial pins"),
    S("WeAct Black Pill STM32F4x1 v2.0+ pin layout (PDF)", WE_PIN, "which pin each pad is, USB D+/D- on PA12/PA11, SWD, BOOT1, LED and 3.3 V-only pins")], b_caps)
write_chip(dict(
    id="stm32f411ce", name="STM32F411CE", vdd=3.3, valid={"re": "P[A-H]\\d{1,2}"},
    sources=[dict(label="STM32F411xC/xE datasheet DS10314 Rev 8 (ST)", url=F411_DS,
                  used_for="pin I/O structure (FT = 5 V tolerant, TC = standard 3.3 V), absolute maximum ratings, output current limits"),
             dict(label="WeAct Black Pill STM32F4x1 v2.0+ pin layout (PDF)", url=WE_PIN, used_for="USB, SWD, BOOT1 and user LED / KEY pins of the Black Pill board")],
    facts=[
        dict(id="v", kind="voltage", sev="warn", gpios="*", title="Only FT pins take 5 V; the rest stop at 4.0 V",
             text="The board runs its I/O at 3.3 V. A pin the datasheet does not mark as 5 V tolerant (FT) must stay at or below 4.0 V absolute maximum; an FT pin may go to VDD + 4.0 V as an input. When in doubt, level-shift to 3.3 V.",
             ref="Table 11 Voltage characteristics (VIN, FT and TC pins)", src=[0]),
        dict(id="i", kind="current", sev="info", gpios="*", title="Current per pin",
             text="Absolute maximum 25 mA sunk or sourced per pin and 120 mA in total over all I/O pins. VOL of 0.4 V is only guaranteed at 8 mA, so treat 8 mA as the practical limit.",
             ref="Table 12 Current characteristics (IIO, sum IIO); Table 54 Output voltage characteristics", src=[0]),
        dict(id="ft", kind="voltage", sev="info",
             gpios=[p for p in b_map if p not in ("PA0", "PB5", "SWDIO", "SWCLK")], title="5 V tolerant (FT) pin",
             text="The pin table marks this pin FT (5 V tolerant): absolute maximum VDD + 4.0 V. To sustain more than VDD + 0.3 V the internal pull-up and pull-down must be disabled. This limit is for the pin used as a digital input; do not put 5 V on it while it is an output.",
             ref="Table 8 STM32F411xC/xE pin definitions (I/O structure column); Table 11 Voltage characteristics (VIN, FT and TC pins); Table 53 I/O static characteristics, note 5", src=[0]),
        dict(id="nft0", kind="voltage", sev="warn", gpios=["PA0", "PB5"], title="Not 5 V tolerant",
             text="Standard 3.3 V I/O (TC) in the pin table: the datasheet limits this pin to 4.0 V absolute maximum, so a 5 V signal can damage it. Use a divider or level shifter.",
             ref="Table 8 STM32F411xC/xE pin definitions (I/O structure column); Table 11 Voltage characteristics (VIN, FT and TC pins)", src=[0]),
        dict(id="usb", kind="usb", sev="info", gpios=["PA11", "PA12"], title="USB data pins",
             text="PA11 is USB D- and PA12 is USB D+ (the pinout diagram marks USB FS DM and DP), wired to the USB-C connector. Using them as GPIO breaks USB.",
             ref="WeAct pin layout diagram (USB FS DM(-), DP(+) on PA11, PA12); datasheet Table 8", src=[0, 1]),
        dict(id="swd", kind="jtag", sev="info", gpios=["PA13", "PA14"], title="Debug (SWD) pins",
             text="PA13 is SWDIO and PA14 is SWCLK after reset, also on the SWD pad row. Using them as GPIO takes away the debugger.",
             ref="Table 8 (PA13 JTMS-SWDIO, PA14 JTCK-SWCLK); WeAct pin layout diagram (SWD pads)", src=[0, 1]),
        dict(id="boot1", kind="strap", sev="info", gpios=["PB2"], title="BOOT1 pin",
             text="The datasheet lists BOOT1 as this pin's additional function and the pinout diagram marks it BOOT1. Keep a heavy load off it at reset.",
             ref="Table 8 (PB2: BOOT1); WeAct pin layout diagram", src=[0, 1]),
        dict(id="led", kind="board", sev="info", gpios=["PC13"], title="Drives the blue user LED",
             text="The pinout diagram marks PC13 as LED BLUE: a load on this pin shares it with the LED.",
             ref="WeAct pin layout diagram (LED BLUE on PC13)", src=[1]),
        dict(id="key", kind="board", sev="info", gpios=["PA0"], title="User KEY button on PA0",
             text="The user KEY button is on PA0, wired through a 330 ohm resistor so that a pin set as an output does not short when the button is pressed.",
             ref="WeAct hardware release notes V3.0 (KEY with 330 ohm series resistor); pinout diagram (WKUP1 on PA0)", src=[1]),
    ]))
add_board_entry("weact-black-pill-f411", {"chip": "stm32f411ce", "map": b_map})


# ============================================================================ ST Nucleo-G431RB (MB1367, UM2505)
from batch_stm32_1 import N64_FIG_OUTLINE, nucleo64_geometry, build_text   # same Nucleo-64 outline and Arduino connector columns (UM2505 Figure 6 = UM1724 Figure 5)

UM2505 = "https://www.st.com/resource/en/user_manual/um2505-stm32g4-nucleo64-boards-mb1367-stmicroelectronics.pdf"
G431_DS = "https://www.st.com/resource/en/datasheet/stm32g431rb.pdf"
G4_DIR = "STM32G4xx/G431R%286-8%29%28I-T%29_G431RB%28I-T%29x%28Z%29_G441RB%28I-T%29/"
G4_LOCAL = CORE_DIR / "STM32G4xx" / "G431R(6-8)(I-T)_G431RB(I-T)x(Z)_G441RB(I-T)"
# header pin -> (STM32 pin, what UM2505 Table 15 says, kind, I/O structure from datasheet Table 12)
G4 = {
    "D0": ("PC5", "USART1 RX by default (LPUART1 RX on PA3 as the alternative)", "uart", "TT_a"),
    "D1": ("PC4", "USART1 TX by default (LPUART1 TX on PA2 as the alternative)", "uart", "FT_fa"),
    "D2": ("PA10", "no alternate function listed", "gpio", "FT_d"),
    "D3": ("PB3", "TIM2 channel 2 (PWM)", "gpio", "FT"),
    "D4": ("PB5", "no alternate function listed", "gpio", "FT_f"),
    "D5": ("PB4", "TIM3 channel 1 (PWM)", "gpio", "FT_c"),
    "D6": ("PB10", "TIM2 channel 3 (PWM)", "gpio", "TT_a"),
    "D7": ("PA8", "no alternate function listed", "gpio", "FT_f"),
    "D8": ("PA9", "no alternate function listed", "gpio", "FT_fd"),
    "D9": ("PC7", "TIM3 channel 2 or TIM8 channel 2 (PWM)", "gpio", "FT"),
    "D10": ("PB6", "TIM4 channel 1 (PWM) or SPI chip select", "gpio", "FT_c"),
    "D11": ("PA7", "TIM3 channel 2 (PWM) or SPI1 MOSI", "gpio", "TT_a"),
    "D12": ("PA6", "SPI1 MISO", "gpio", "TT_a"),
    "D13": ("PA5", "SPI1 clock; this pin also drives the green user LED LD2", "gpio", "TT_a"),
    "D14": ("PB9", "I2C1 SDA", "gpio", "FT_f"),
    "D15": ("PB8", "I2C1 SCL", "gpio", "FT_f"),
    "A0": ("PA0", "ADC12 input 1", "analog", "TT_a"),
    "A1": ("PA1", "ADC12 input 2", "analog", "TT_a"),
    "A2": ("PA4", "ADC2 input 17", "analog", "TT_a"),
    "A3": ("PB0", "ADC3 input 12 or ADC1 input 15", "analog", "TT_a"),
    "A4": ("PC1", "ADC12 input 7 by default; PB9 (I2C1 SDA) when SB34 is closed and SB35 open", "analog", "TT_a"),
    "A5": ("PC0", "ADC12 input 6 by default; PA15 (I2C1 SCL) when SB37 is closed and SB36 open", "analog", "FT_a"),
}
# the core's digitalPin[] order must agree with the manual's table
_g4_txt = (G4_LOCAL / "variant_NUCLEO_G431RB.cpp").read_text(encoding="utf-8", errors="replace")
_g4_order = re.findall(r"\b(P[A-G]_\d+)\b", re.search(r"digitalPin\[\]\s*=\s*\{(.*?)\};", _g4_txt, re.S).group(1))
for _i in range(16):
    assert _g4_order[_i].replace("_", "") == G4[f"D{_i}"][0], (_i, _g4_order[_i], G4[f"D{_i}"][0])
g_caps_core = core_caps(G4_LOCAL / "PeripheralPins.c")
g_pins, g_caps, g_map = [], {}, {}
g_pins += [
    pin("IOREF", "IOREF", "power", "IOREF: the board's logic reference, 3.3 V (UM2505 Table 15, CN6 pin 2; solder bridge SB39 ties it to 3V3 by default). Shields read it to match their logic level.", ["pin IOREF"], volts=3.3),
    pin("RESET", "RESET", "ctl", "Reset (CN6 pin 3, NRST). Pulling it LOW resets the chip. The board has its own reset button B2.", ["pin RESET"]),
    pin("3V3", "3V3", "power", "3.3 V input / output (CN6 pin 4). The board's 3.3 V rail can power a shield, and a 3.3 V supply can power the board. Never feed 5 V here.", ["pin 3V3"], volts=3.3),
    pin("5V", "5V", "power", "5 V output (CN6 pin 5), from the USB connection or another selected 5 V source. Do not feed a second supply into it.", ["pin 5V"], volts=5.0),
    pin("VIN", "VIN", "power", "External power input, 7 V to 12 V (UM2505 Table 15, CN6 pin 8). Power the board from one source at a time.", ["pin VIN"], accepts=[7, 12]),
    pin("GND_1", "GND", "gnd", "Ground (CN6 pin 6).", ["pin GND_1"]),
    pin("GND_2", "GND", "gnd", "Ground (CN6 pin 7).", ["pin GND_2"]),
    pin("GND_3", "GND", "gnd", "Ground (CN5 pin 7).", ["pin GND_3"]),
    pin("VREFP", "VREF+", "analog", "VREFP: the chip's analog reference voltage pin VREF+ (UM2505 Table 15, CN5 pin 8). It is the analog reference supply, not a free input: do not drive it.", ["pin VREFP"]),
]
for pid, (stm, func, kind, ft) in G4.items():
    c = [x for x in g_caps_core.get(stm[:2] + "_" + stm[2:], []) if x in SIGNAL_CAPS]
    head = (f"Analog input {pid}" if pid[0] == "A" else f"Digital pin {pid}") + f", STM32 pin {stm}."
    tol = ("not 5 V tolerant (TT: 3.6 V tolerant)" if ft.startswith("TT") else "5 V tolerant as an input (FT)")
    txt = f"{head} {func[0].upper() + func[1:]}. 3.3 V logic, {tol}."
    if pid in ("D0", "D1"):
        txt += " The ST-LINK virtual COM port is on LPUART1 (PA2 and PA3) by default, so a module wired here does not block uploads (UM2505, section 7.6.5)."
    g_pins.append(pin(pid, pid, kind, txt, [f"pin {pid}"]))
    g_map[pid] = stm
    note = ""
    extra = []
    if pid == "D0":
        note = "USART1 RX on the Arduino connector by default (UM2505 note under Table 15)."
    elif pid == "D1":
        note = "USART1 TX on the Arduino connector by default (UM2505 note under Table 15)."
    elif pid == "D13":
        note = "SPI1 clock, and the green user LED LD2 (SB6 closed by default)."
        extra = ["led"]
    elif pid == "D14":
        note = "I2C1 SDA, the core's default Wire SDA (variant file)."
    elif pid == "D15":
        note = "I2C1 SCL, the core's default Wire SCL (variant file)."
    elif pid in ("A4", "A5"):
        note = func
    elif ft.startswith("TT"):
        note = "Not 5 V tolerant (TT_a in the datasheet pin table)."
    allc = sorted(set(c + extra))
    g_caps[pid] = (" ".join(allc), note, [0, 1, 2])
g_pins_at, g_parts_at, g_chip_xy = nucleo64_geometry()
g_pins_at = [("VREFP" if pid == "AREF" else pid, x, y, side) for pid, x, y, side in g_pins_at]
g_parts_at = {k: v for k, v in g_parts_at.items()}
g_parts_at["mcu"] = g_parts_at["mcu"][:6] + ("STM32G431RB processor, LQFP64 (10 x 10 mm body)",)
g_parts_at["stlink"] = g_parts_at["stlink"][:6] + ("STLINK-V3E programmer chip",)
g_parts_at["usb"] = g_parts_at["usb"][:6] + ("USB Micro-B connector CN1 (powers the board, carries the programmer and the serial link)",)
g_parts_at["user_button"] = g_parts_at["user_button"][:6] + ("User button B1, on PC13 by default",)
g_parts_at["reset_button"] = g_parts_at["reset_button"][:6] + ("Reset button B2",)
g_parts_at["user_led"] = g_parts_at["user_led"][:6] + ("Green user LED LD2, on D13 (PA5)",)
g_build = build_text("ST Nucleo-G431RB: Arduino Uno V3 headers, MCU, STLINK-V3E and buttons. Units: mm, Z up. Outline and connector columns from UM2505 Figure 6; chips and switches approximate.",
                     N64_FIG_OUTLINE, g_pins_at, g_parts_at, g_chip_xy)
g_data = dict(
    name="STM32 Nucleo-64 G431RB", category="board",
    summary="ST's Nucleo-64 board with an STM32G431RB: a 170 MHz Cortex-M4 with 128 KB of flash and 32 KB of RAM, an on-board STLINK-V3E programmer and virtual COM port, and the Arduino Uno pin layout.",
    interfaces=["GPIO", "PWM", "ADC", "I2C", "SPI", "UART"], logic_v=3.3, max_input_v=3.3,
    specs=[["Microcontroller", "STM32G431RBT6, Arm Cortex-M4 with FPU, up to 170 MHz (UM2505 features and datasheet)"],
           ["Memory", "128 KB flash and 32 KB SRAM (UM2505 features)"],
           ["Logic level", "3.3 V (IOREF, UM2505 Table 15)"],
           ["Power in", "USB (ST-LINK), VIN 7 V to 12 V, E5V 5 V, a 5 V USB charger, or 3V3 (UM2505, section 7.4)"],
           ["Debugger", "On-board STLINK-V3E with a virtual COM port (UM2505)"],
           ["Board", "70 x 82.5 mm (UM2505 Figure 6)"],
           ["Headers", "Arduino Uno V3 pinout (CN5, CN6, CN8, CN9). ST morpho CN7 and CN10 are not listed as pins."]],
    pins=g_pins,
    parts=[part(k, v[6], v[6]) for k, v in g_parts_at.items()],
    gotchas=["Every I/O here is 3.3 V logic. Ten of the Arduino pins (A0 to A4, D6, D0, D11, D12, D13) are TT_a pins that tolerate only 3.6 V (datasheet): a 5 V signal on them can damage the chip. Feed 3.3 V.",
             "D0 and D1 are USART1 (PC5 and PC4) by default. The ST-LINK virtual COM port, which Serial uses, is LPUART1 on PA2 and PA3, so a module on D0 and D1 does not block uploads (UM2505, section 7.6.5).",
             "A4 and A5 are the analog pins PC1 and PC0 by default (SB35 and SB36 closed). They become the I2C1 pins PB9 and PA15 only after the solder bridges change (UM2505, solder bridge table); the I2C pins also come out on D14 and D15.",
             "D13 also drives the green user LED LD2, so using the SPI clock on D13 flickers the LED.",
             "VIN takes 7 V to 12 V. The 5V pin is an output; do not feed a second supply into it."],
    sources=[S("ST UM2505 Rev 7, STM32G4 Nucleo-64 boards (MB1367) user manual", UM2505,
               "Arduino connector pin names and STM32 pins (Table 15), VIN range (7 V to 12 V), board size (Figure 6), user button PC13, user LED on D13, USART1 and LPUART1 virtual COM port (section 7.6.5), solder bridges SB34 to SB37"),
             S("ST STM32G431x6/x8/xB datasheet DS12589 Rev 6", G431_DS, "I/O structure FT / TT of every pin (Table 12), absolute maximum ratings (Tables 14 and 15), features"),
             S("STM32duino Arduino_Core_STM32 3.1.0, variant_NUCLEO_G431RB.cpp", CORE + G4_DIR + "variant_NUCLEO_G431RB.cpp", "Dn to STM32 pin order (digitalPin list), LED_BUILTIN (PA5)"),
             S("STM32duino Arduino_Core_STM32 3.1.0, PeripheralPins.c (from ST's CubeMX pin data)", CORE + G4_DIR + "PeripheralPins.c", "ADC, PWM, I2C, SPI, UART and DAC capabilities of each pin")],
    model_notes=("The outline (70 x 82.5 mm) and the connector columns come from UM2505 Figure 6 (the same dimensions as the other Nucleo-64 boards: 10.87 mm from the board edge to the power and analog column "
                 "and 48.26 mm between the columns), read to about 0.5 mm. Pin rows are 2.54 mm apart. The MCU, ST-LINK chip, USB connector, buttons and user LED are placed by eye and are not to scale. "
                 "The ST morpho headers, solder bridges and mounting holes are not modelled. Every pin in component.json has one anchor, on the outside of its header."),
    code=dict(title="Blink the user LED and print over Serial", fqbn="STMicroelectronics:stm32:Nucleo_64:pnum=NUCLEO_G431RB", libraries=[]))
emit("nucleo-g431rb", g_build, g_data, "blink_led", BLINK.replace("// Blink the on-board LED (LED_BUILTIN) and print a line every half second.",
     "// Blink the user LED (LED_BUILTIN, on D13) and print a line every half second.\n// Serial is the ST-LINK virtual COM port (LPUART1 on PA2 and PA3)."))
write_caps("nucleo-g431rb", [
    S("ST UM2505 Rev 7, STM32G4 Nucleo-64 boards (MB1367) user manual", UM2505, "which STM32 pin each Arduino connector label is on (Table 15), and the manual's notes on those pins"),
    S("STM32duino Arduino_Core_STM32 3.1.0, variant_NUCLEO_G431RB.cpp / .h", CORE + G4_DIR + "variant_NUCLEO_G431RB.cpp", "digitalPin list (Dn to STM32 pin order), checked against the manual table; LED_BUILTIN"),
    S("STM32duino Arduino_Core_STM32 3.1.0, PeripheralPins.c (from ST's CubeMX pin data)", CORE + G4_DIR + "PeripheralPins.c", "which peripherals each STM32 pin can take: ADC, timer PWM, I2C, SPI, UART, DAC")], g_caps)
_ft = [v[0] for v in G4.values() if not v[3].startswith("TT")]
_tt = [v[0] for v in G4.values() if v[3].startswith("TT")]
write_chip(dict(
    id="stm32g431rb", name="STM32G431RB", vdd=3.3, valid={"re": "P[A-H]\\d{1,2}"},
    sources=[dict(label="STM32G431x6/x8/xB datasheet DS12589 Rev 6 (ST)", url=G431_DS, used_for="pin I/O structure (FT = 5 V tolerant, TT = 3.6 V tolerant), absolute maximum ratings, output current limits"),
             dict(label="UM2505 STM32G4 Nucleo-64 boards (MB1367), Rev 7 (ST)", url=UM2505, used_for="Arduino connector wiring, ST-LINK virtual COM port, LED and solder bridges of the Nucleo-64 board")],
    facts=[
        dict(id="v", kind="voltage", sev="warn", gpios="*", title="Only FT pins take 5 V; TT pins stop at 4.0 V",
             text="The Nucleo runs its I/O at 3.3 V (IOREF is the 3.3 V reference), but Arduino shields assume 5 V. A pin marked TT in the datasheet must stay at or below 4.0 V absolute maximum; an FT pin may go to VDD + 4.0 V (FT_c pins up to 5.5 V) as an input. When in doubt, level-shift to 3.3 V.",
             ref="Table 14 Voltage characteristics (VIN on FT_xxx, FT_c and TT_xx pins); UM2505 Table 15 (IOREF)", src=[0, 1]),
        dict(id="i", kind="current", sev="info", gpios="*", title="Current per pin",
             text="Absolute maximum 20 mA sunk or sourced by any I/O pin. Treat it as a ceiling, not a design value: keep real loads well below it.",
             ref="Table 15 Current characteristics (IIO(PIN))", src=[0]),
        dict(id="ft", kind="voltage", sev="info", gpios=_ft, title="5 V tolerant (FT) pin",
             text="The pin table marks this pin FT (5 V tolerant): absolute maximum VDD + 4.0 V as an input (FT_c pins: 5.5 V). This limit is for the pin used as a digital input; do not put 5 V on it while it is an output or in analog mode.",
             ref="Table 12 STM32G431x6/x8/xB pin definition (I/O structure column; legend Table 11); Table 14 Voltage characteristics", src=[0]),
        dict(id="tt", kind="voltage", sev="warn", gpios=_tt, title="Not 5 V tolerant",
             text="The pin table marks this pin TT_a (3.6 V tolerant): the datasheet limits it to 4.0 V absolute maximum, so a 5 V signal can damage it. Use a divider or level shifter.",
             ref="Table 12 STM32G431x6/x8/xB pin definition (I/O structure column; legend Table 11); Table 14 Voltage characteristics (TT_xx pins)", src=[0]),
        dict(id="vcp", kind="uart", sev="info", gpios=["PC4", "PC5"], title="D1/D0 are USART1 here; the ST-LINK serial port is LPUART1",
             text="By default the Arduino D0 and D1 pins are USART1 on PC5 and PC4, and the ST-LINK virtual COM port is on LPUART1 (PA2, PA3). Solder bridges can swap them, so check SB12, SB13, SB17 to SB20, SB22 and SB23 on your board.",
             ref="UM2505 section 7.6.5, Tables 10 and 11", src=[1]),
        dict(id="led", kind="board", sev="info", gpios=["PA5"], title="D13 also drives the green LED LD2",
             text="The green user LED LD2 is on Arduino D13 (SB6 ON by default), so SPI clock on D13 makes it flicker and the LED loads the pin a little.",
             ref="UM2505 solder bridge table (SB6 LD2); section 7.6.2", src=[1]),
        dict(id="ab", kind="board", sev="info", gpios=["PC0", "PC1"], title="A4/A5 become I2C pins after a solder-bridge change",
             text="A4 and A5 are PC1 and PC0 (ADC) with SB35 and SB36 closed, the default. Closing SB34 and SB37 instead (and opening SB35, SB36) puts PB9 and PA15 (I2C1) on A4 and A5.",
             ref="UM2505 solder bridge table (SB34 to SB37, defaults in bold)", src=[1]),
    ]))
add_board_entry("nucleo-g431rb", {"chip": "stm32g431rb", "map": g_map})
print("batch_stm32_2: weact-black-pill-f411, nucleo-g431rb written")
