"""Batch: SAMD21 boards, part 3 (round 15, group boards15): Arduino Zero, Adafruit Feather M0 Express / Basic Proto,
ItsyBitsy M0 Express, QT Py SAMD21, Trinket M0.

Sources read for every pin (downloaded to scratchpad/agents/boards15/):
  * Adafruit Eagle files (github.com/adafruit/Adafruit-<board>-PCB): outline, holes, every header pad (x, y) AND the net name on each pad
    (read with tools/eagle.py and a net dump), so the pin order is the maker's own; checked against Adafruit's pinout PDF in the same repo
  * Adafruit learn.adafruit.com "Pinouts" pages and adafruit.com product pages: power pin roles, 500 mA regulator, sizes, flash, battery
  * Adafruit ArduinoCore-samd 1.7.17 variants/<board>/variant.cpp + variant.h (parsed with boards15_lib): per-pin ADC channel, PWM, external
    interrupt, default Wire / SPI / Serial1 pins, LED_BUILTIN, DAC0
  * Arduino Zero: Arduino full pinout PDF ABX00003, ArduinoCore-samd 1.8.14 variants/arduino_zero, docs.arduino.cc/hardware/zero tech specs
    (Wayback capture 2022); header geometry is the standard Uno R3 shield layout (no Eagle file could be downloaded)
  * the SAM D21 datasheet (already the source of data/chips/samd21.json)

    python tools/gen/batch_samd_3.py      (from the repo root; writes components/<id>/, pincaps.json and boards.json entries)
"""
import re
from pathlib import Path

from common import S, pin, part, emit
from boards15_lib import board_build, box, write_caps, add_board_entry, parse_samd, parse_defs

ADA_VAR = Path("C:/Users/Admin/AppData/Local/Arduino15/packages/adafruit/hardware/samd/1.7.17/variants")
ARD_VAR = Path("C:/Users/Admin/AppData/Local/Arduino15/packages/arduino/hardware/samd/1.8.14/variants")
ADA_CORE = "https://github.com/adafruit/ArduinoCore-samd/blob/1.7.17/variants/"
ARD_CORE = "https://github.com/arduino/ArduinoCore-samd/blob/1.8.14/variants/"
DS = ("https://ww1.microchip.com/downloads/aemDocuments/documents/MCU32/ProductDocuments/DataSheets/"
      "SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf")
LOGIC = "3.3 V logic, not 5 V tolerant."


def spec_pwr(name, text, **kw):
    return ("pwr", name, text, kw)


GND = ("gnd",)


def spec_ctl(text):
    return ("ctl", text)


def spec_aref(text):
    return ("aref", text)


def samd_pins(base, var, header, extra):
    """header: [(pid, spec, x, y)]; spec = ("g"|"a", arduino pin index) or a power/gnd/ctl/aref spec above.
    Roles (Wire, SPI, Serial1, LED, DAC) are matched by SAMD21 port pin, because several Arduino numbers can name the same pad."""
    V = parse_samd(base / var / "variant.cpp")
    D = parse_defs(base / var / "variant.h")

    def port(name):
        i = D.get(name)
        return V[i]["port"] if i is not None and i < len(V) else None
    roles = {}
    for nm, cap, label in [("PIN_WIRE_SDA", "i2c_sda", "the default I2C data line (Wire SDA)"),
                           ("PIN_WIRE_SCL", "i2c_scl", "the default I2C clock line (Wire SCL)"),
                           ("PIN_SPI_MOSI", "spi_mosi", "the default SPI data out (MOSI, COPI)"),
                           ("PIN_SPI_MISO", "spi_miso", "the default SPI data in (MISO, CIPO)"),
                           ("PIN_SPI_SCK", "spi_sck", "the default SPI clock (SCK)"),
                           ("PIN_SERIAL1_RX", "uart_rx", "the receive pin of Serial1 (RX)"),
                           ("PIN_SERIAL1_TX", "uart_tx", "the transmit pin of Serial1 (TX)")]:
        p = port(nm)
        if p:
            roles.setdefault(p, []).append((cap, label))
    led, dac = port("LED_BUILTIN"), port("PIN_DAC0")
    pins, caps, gmap, xy = [], {}, {}, []
    for pid, spec, x, y in header:
        xy.append((pid, x, y))
        t = [f"pin {pid}"]
        if spec[0] in ("g", "a"):
            idx = spec[1]
            info = V[idx]
            pt = info["port"]
            gmap[pid] = pt
            cs, notes = [], []
            if spec[0] == "a":
                head = f"Analog input {pid} (Arduino pin {idx}), SAMD21 {pt}."
            elif pid[0] == "D" and pid[1:].isdigit():
                head = f"Digital pin {pid[1:]} (Arduino pin {idx}), SAMD21 {pt}."
            else:
                head = f"{pid} (Arduino pin {idx}), SAMD21 {pt}."
            bits = [head]
            if info["adc"] is not None:
                cs.append("adc")
                bits.append(f"ADC input AIN[{info['adc']}] (variant.cpp).")
            if dac and pt == dac:
                cs.append("dac")
                bits.append("It is also the DAC output (DAC0), the chip's only true analog output.")
                notes.append("Also the DAC output DAC0 (the only DAC on the SAMD21).")
            if info["pwm"]:
                cs.append("pwm")
                bits.append(f"PWM output (PWM{info['pwm'][0]}_CH{info['pwm'][1]} in variant.cpp).")
            if info["ext"] is not None:
                cs.append("interrupt")
                bits.append(f"External interrupt line {info['ext']} (variant.cpp).")
            for cap, label in roles.get(pt, []):
                cs.append(cap)
                bits.append(f"It is {label} (variant.h).")
                notes.append(f"Default role: {label}.")
            if led and pt == led:
                cs.append("led")
                bits.append("It also drives the on-board red LED (LED_BUILTIN).")
                notes.append("Drives the on-board LED (LED_BUILTIN).")
            if extra.get(pid):
                bits.append(extra[pid])
                notes.append(extra[pid])
            if not cs and not notes:
                notes.append(f"Plain digital pin on SAMD21 {pt}; no default special role.")
            pins.append(pin(pid, pid, "analog" if spec[0] == "a" else "gpio", " ".join(bits) + " " + LOGIC, t))
            caps[pid] = (" ".join(cs), " ".join(notes), [0, 1, 2])
        elif spec[0] == "pwr":
            pins.append(pin(pid, spec[1], "power", spec[2], t, **spec[3]))
        elif spec[0] == "gnd":
            pins.append(pin(pid, "GND", "gnd", "Ground.", t))
        elif spec[0] == "ctl":
            pins.append(pin(pid, pid.split("_")[0], "ctl", spec[1], t))
        elif spec[0] == "aref":
            pins.append(pin(pid, "AREF", "analog", spec[1], t))
            gmap[pid] = "PA03"
            caps[pid] = ("", "Analog reference input (PA03). Keep it at or below 3.3 V.", [2])
        elif spec[0] == "nc":
            pins.append(pin(pid, "NC", "nc", "Not connected.", t))
    return pins, caps, gmap, xy


BLINK_SCAN = """
// Blink the built-in LED and scan the I2C bus on the default Wire pins, printing each address that answers.
// LED_BUILTIN is defined by the board's variant.h.
#include <Wire.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);

  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("I2C device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No I2C devices found");
  }
}
"""

SCAN_ONLY = """
// Scan the I2C bus on the default Wire pins (SDA and SCL pads, the same bus as the STEMMA QT connector)
// and print each address that answers once a second. The QT Py has no plain LED: only a NeoPixel.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("I2C device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No I2C devices found");
  }
  delay(1000);
}
"""


def finish(cid, name, base, core, var, pins, caps, gmap, build, data, sketch, extra_sources, doc_label, doc_url, doc_used):
    data = dict(data)
    data["pins"] = pins
    emit(cid, build, data, "samd_blink_scan" if sketch is BLINK_SCAN else "samd_i2c_scan", sketch)
    csrc = [S(f"ArduinoCore-samd variants/{var}/variant.cpp", core + f"{var}/variant.cpp",
              "per-pin ADC channel, PWM channel and external interrupt line for every Arduino pin number"),
            S(f"ArduinoCore-samd variants/{var}/variant.h", core + f"{var}/variant.h",
              "default Wire SDA/SCL, SPI, Serial1 and LED_BUILTIN pin numbers, and DAC0"),
            S(doc_label, doc_url, doc_used),
            S("SAM D21 / DA1 family data sheet (DS40001882)", DS, "PORT function multiplexing: ADC, DAC, PWM (TCC / TC) and external interrupt of each PAxx / PBxx pin")]
    write_caps(cid, csrc + list(extra_sources), caps)
    add_board_entry(cid, {"chip": "samd21", "map": gmap})


def fix_anchor(build, pid, x, y):
    """Replace one pin anchor (board_build puts anchors in line with the row; the end pads need their own direction)."""
    return re.sub(r"kit\.pin_anchor\(" + re.escape(repr(pid)) + r", [^)]*\)", f"kit.pin_anchor({pid!r}, {x}, {y}, BT + 0.8)", build)


SAMD_PINCUR = ("Pin current", "Default drive about 2 mA out / 2.5 mA in, up to 7 mA out / 10 mA in with the high-drive setting (SAM D21 data sheet, Table 37-15)")
GOT_3V3 = "It is a 3.3 V board. A 5 V signal on any I/O pin can damage the chip: use a level shifter for 5 V devices."
GOT_I2C = "SDA and SCL have no pull-up resistors on the board (Adafruit learn guide): add 2.2 K to 10 K pull-ups to 3.3 V if your sensor breakout does not have them."
LEARN = "https://learn.adafruit.com/"
REPO = "https://github.com/adafruit/"

# ============================================================================ Adafruit Feather M0 (Express and Basic Proto share the PCB layout)
F_JP1 = ["GND_1", "D1", "D0", "MISO", "MOSI", "SCK", "A5", "A4", "A3", "A2", "A1", "A0", "GND_2", "AREF", "3V3", "RESET"]   # pads 1-16 (Eagle nets)
F_JP3 = ["VBAT", "EN", "VBUS", "D13", "D12", "D11", "D10", "D9", "D6", "D5", "SCL", "SDA"]                                    # pads 1-12
F_X1 = [round(19.05 - 2.54 * i, 3) for i in range(16)]
F_X3 = [round(-8.89 + 2.54 * i, 3) for i in range(12)]


def feather_header(idx_map):
    h = []
    for pid, x in zip(F_JP1, F_X1):
        y = -10.16
        if pid.startswith("GND"):
            h.append((pid, GND, x, y))
        elif pid == "3V3":
            h.append((pid, spec_pwr("3V3", "3.3 V output of the board's regulator, up to 500 mA peak (Adafruit learn guide). Do not feed power into this pin.", volts=3.3), x, y))
        elif pid == "RESET":
            h.append((pid, spec_ctl("Active-low reset: tie it to ground to reset the chip by hand and to start the bootloader (Adafruit learn guide)."), x, y))
        elif pid == "AREF":
            h.append((pid, spec_aref("Analog reference pin PA03. Normally the reference is the 3.3 V chip voltage; an external reference can never be higher than 3.3 V (Adafruit learn guide)."), x, y))
        else:
            h.append((pid, ("a", idx_map[pid]) if pid[0] == "A" else ("g", idx_map[pid]), x, y))
    for pid, x in zip(F_JP3, F_X3):
        y = 10.16
        if pid == "VBAT":
            h.append((pid, spec_pwr("BAT", "Positive voltage to or from the JST jack for the optional LiPo battery (Adafruit learn guide, pin BAT). It is the battery voltage (3.7 V nominal), not a regulated 3.3 V.", volts=3.7), x, y))
        elif pid == "EN":
            h.append((pid, spec_ctl("Enable input of the 3.3 V regulator. It is pulled up: connect it to ground to switch the regulator off (Adafruit learn guide)."), x, y))
        elif pid == "VBUS":
            h.append((pid, spec_pwr("USB", "The positive voltage to or from the micro-USB jack, about 5 V when USB is connected (Adafruit learn guide, pin USB).", volts=5.0), x, y))
        else:
            h.append((pid, ("g", idx_map[pid]), x, y))
    return h


F_EXTRAS = (box("usb_micro", 5.6, 7.5, 2.6, -22.0, 0, "steel", 0.2, "usb")
            + box("samd21", 7.0, 7.0, 0.9, -1.27, -1.78, "ic", 0.05, "mcu")
            + box("jst_battery", 6.2, 4.4, 5.0, -14.6, 7.9, "white", 0.2, "battery")
            + box("reset_btn", 3.0, 3.0, 1.4, -16.0, -4.95, "steel", 0.15, "reset")
            + box("led_red", 2.0, 1.2, 0.7, -22.75, 5.93, "red", 0.05, "led"))
F_PARTS = lambda: [  # noqa: E731
    part("mcu", "ATSAMD21G18 microcontroller", "The main processor, an Arm Cortex-M0+ at 48 MHz. Every header pin goes to it."),
    part("usb", "Micro-USB", "Power, programming and the serial port; the chip has USB built in, so there is no USB-serial chip."),
    part("battery", "LiPo battery connector", "A JST-PH 2-pin jack for a single-cell 3.7 V lithium polymer battery, charged by the board when USB is plugged in."),
    part("reset", "Reset button", "Restarts the chip. Double-tap it to start the bootloader."),
    part("led", "Red LED on pin 13", "The red LED next to the USB jack, driven by D13 (LED_BUILTIN).")]


def feather(cid, name, var, fqbn, brdname, pinout_pdf, learn_url, learn_label, prod_url, prod_label, express):
    D = parse_defs(ADA_VAR / var / "variant.h")
    idx = {f"D{i}": i for i in range(14)}
    idx.update({"A0": D["PIN_A0"], "A1": D["PIN_A1"], "A2": D["PIN_A2"], "A3": D["PIN_A3"], "A4": D["PIN_A4"], "A5": D["PIN_A5"],
                "MISO": D["PIN_SPI_MISO"], "MOSI": D["PIN_SPI_MOSI"], "SCK": D["PIN_SPI_SCK"], "SDA": D["PIN_WIRE_SDA"], "SCL": D["PIN_WIRE_SCL"]})
    hdr = feather_header(idx)
    # A0-A5 kind "a" for the analog names, plain GPIO for the rest
    extra = {"D9": "Also analog input A7: it is wired to a voltage divider on the LiPo battery, so it sits near 2 V by itself (Adafruit learn guide).",
             "D0": "Serial1 RX on this board (the pad is labelled RX).", "D1": "Serial1 TX on this board (the pad is labelled TX)."}
    pins, caps, gmap, xy = samd_pins(ADA_VAR, var, hdr, extra)
    build = board_build(name + ".", 50.8, 22.86, [(sx * 22.86, sy * 8.89) for sx in (-1, 1) for sy in (-1, 1)], xy, F_EXTRAS, name.upper(),
                        (6.0, 0.0), "x", "pcb", 2.5)
    fl = ("a 2 MB SPI flash chip and an RGB NeoPixel (pin 8) that are not on the header pads (Adafruit learn guide)" if express else "no extra flash chip")
    data = dict(
        name=name, category="board",
        summary=("A Feather-format board with a SAMD21 microcontroller, built-in USB, a LiPo battery charger" + (", 2 MB of SPI flash and a NeoPixel, " if express else " ") +
                 "and 3.3 V logic."),
        interfaces=["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, 20, 60],
        specs=[["Processor", "ATSAMD21G18 Arm Cortex-M0+ at 48 MHz, 3.3 V logic (product page)"],
               ["Memory", "256 KB flash and 32 KB RAM (product page)"],
               ["Power", "micro-USB or a 3.7 V LiPo on the JST jack; the 3.3 V regulator supplies up to 500 mA peak (Adafruit learn guide)"],
               SAMD_PINCUR,
               ["Extras", ("2 MB SPI flash and one NeoPixel on internal pins (Adafruit learn guide)" if express else "None beyond the red LED on pin 13 and the charge LED (Adafruit learn guide)")],
               ["Board", "51 x 23 x 8 mm without headers (product page); two rows of 16 and 12 header pads (Eagle file)"]],
        parts=F_PARTS(),
        gotchas=[GOT_3V3, GOT_I2C,
                 "The pad labelled D9 is also A7 and is wired to a voltage divider on the battery, so reading it gives about half the battery voltage; do not use it for another signal if you want to monitor the battery (Adafruit learn guide).",
                 "RX is D0 and TX is D1 (Serial1) on this board; the USB serial port (Serial) is separate and does not use these pads.",
                 "Only A0 is a true analog output (the 10-bit DAC); the other pins can do PWM or analog input only.",
                 f"The Feather M0 {'Express' if express else 'Basic Proto'} has {fl}."],
        model_notes=(f"Exact: the board outline 50.8 x 22.86 mm, the four 2.5 mm holes, and every header pad (rows of 16 and 12 pads, 2.54 mm pitch, 20.32 mm apart) and the positions of the "
                     f"chip, JST jack, reset button and red LED: all from Adafruit's Eagle file ({brdname}). Pin names come from the net names in the Eagle file, checked against Adafruit's pinout diagram. "
                     "Approximate: the heights of every box; the micro-USB jack is a simple block."),
        sources=[S(prod_label, prod_url, "ATSAMD21G18 at 48 MHz, 3.3 V logic, 256 KB flash, 32 KB RAM, board size 51 x 23 x 8 mm"),
                 S(learn_label, learn_url, "power pins (BAT, USB, EN, 3V 500 mA), A0 DAC, A7 battery divider, no I2C pull-ups, 2 MB SPI flash and NeoPixel on Express"),
                 S(f"Adafruit {brdname} (Eagle PCB file)", REPO + brdname.split("/")[0] + "/blob/master/" + brdname.split("/")[1].replace(" ", "%20"),
                   "outline, holes, header pad positions and net names")],
        code=dict(title="Blink the built-in LED and scan I2C", fqbn=fqbn, libraries=[]))
    finish(cid, name, ADA_VAR, ADA_CORE, var, pins, caps, gmap, build, data, BLINK_SCAN,
           [S(f"Adafruit {name} pinout (PDF)", REPO + pinout_pdf[0] + "/blob/master/" + pinout_pdf[1].replace(" ", "%20"), "pad names and the SAMD21 pin, ADC, DAC and timer of every pin")],
           learn_label, learn_url, "power pin roles, DAC on A0, I2C pull-up note, A7 battery divider")


feather("adafruit-feather-m0-express", "Adafruit Feather M0 Express", "feather_m0_express", "adafruit:samd:adafruit_feather_m0_express",
        "Adafruit-Feather-M0-Express-PCB/Adafruit Feather M0 Express.brd",
        ("Adafruit-Feather-M0-Express-PCB", "Adafruit Feather M0 Express pinout.pdf"),
        LEARN + "adafruit-feather-m0-express-designed-for-circuit-python-circuitpython/adafruit2-pinouts", "Adafruit learn guide: Feather M0 Express pinouts",
        "https://www.adafruit.com/product/3403", "Adafruit product 3403: Feather M0 Express", True)
feather("adafruit-feather-m0-basic", "Adafruit Feather M0 Basic Proto", "feather_m0", "adafruit:samd:adafruit_feather_m0",
        "Adafruit-Feather-M0-Basic-Proto-PCB/Adafruit Feather M0 Basic rev C.brd",
        ("Adafruit-Feather-M0-Basic-Proto-PCB", "Adafruit Feather M0 Basic Proto Pinout.pdf"),
        LEARN + "adafruit-feather-m0-basic-proto/pinouts", "Adafruit learn guide: Feather M0 Basic Proto pinouts",
        "https://www.adafruit.com/product/2772", "Adafruit product 2772: Feather M0 Basic Proto", False)


def ada_sources(prod_label, prod_url, prod_used, learn_label, learn_url, learn_used, brd, pdf):
    return [S(prod_label, prod_url, prod_used), S(learn_label, learn_url, learn_used),
            S(f"Adafruit {brd[1]} (Eagle PCB file)", REPO + brd[0] + "/blob/master/" + brd[1].replace(" ", "%20"), "outline, holes, header pad positions and net names"),
            ] , [S(f"Adafruit {pdf[1]} (PDF in the PCB repository)", REPO + pdf[0] + "/blob/master/" + pdf[1].replace(" ", "%20"),
                   "pad names and the SAMD21 pin, ADC, DAC and timer of every pin")]


# ============================================================================ ItsyBitsy M0 Express
I_JP2 = ["VBAT", "GND", "VBUS", "D13", "D12", "D11", "D10", "D9", "D7", "D5", "SCL", "SDA", "D1", "D0"]            # y = +7.62, x = -16.51 + 2.54 (n-1)
I_JP4 = ["D2", "MISO", "MOSI", "SCK", "A5", "A4", "A3", "A2", "A1", "A0", "VHI", "AREF", "3V3", "RESET"]          # y = -7.62, x = 16.51 - 2.54 (n-1)
I_JP1 = ["EN", "SWDIO", "SWCLK", "D3", "D4"]                                                                       # x = 16.51, y = -5.08 + 2.54 (n-1)
VAR = "itsybitsy_m0"
DI = parse_defs(ADA_VAR / VAR / "variant.h")
I_IDX = {f"D{i}": i for i in range(14)}
I_IDX.update({f"A{i}": DI[f"PIN_A{i}"] for i in range(6)})
I_IDX.update(MISO=DI["PIN_SPI_MISO"], MOSI=DI["PIN_SPI_MOSI"], SCK=DI["PIN_SPI_SCK"], SDA=DI["PIN_WIRE_SDA"], SCL=DI["PIN_WIRE_SCL"])
i_hdr = []
for n, pid in enumerate(I_JP2):
    x, y = round(-16.51 + 2.54 * n, 3), 7.62
    if pid == "VBAT":
        i_hdr.append((pid, spec_pwr("BAT", "Battery input for an alternative power source to USB: 3.5 V to 6 V (Adafruit learn guide). The board switches between BAT and USB by itself.", accepts=[3.5, 6.0]), x, y))
    elif pid == "GND":
        i_hdr.append((pid, GND, x, y))
    elif pid == "VBUS":
        i_hdr.append((pid, spec_pwr("USB", "The same pin as the micro-USB connector's 5 V: use it as an output to get 5 V from USB for NeoPixels or servos (Adafruit learn guide).", volts=5.0), x, y))
    else:
        i_hdr.append((pid, ("g", I_IDX[pid]), x, y))
for n, pid in enumerate(I_JP4):
    x, y = round(16.51 - 2.54 * n, 3), -7.62
    if pid == "VHI":
        i_hdr.append((pid, spec_pwr("VHI", "A dual-Schottky-diode output from BAT and USB: always the higher of the two, about 5 V on USB and 3.5 V to 6 V on battery, unregulated but high-current, good for servos and NeoPixels (Adafruit learn guide).", volts=5.0), x, y))
    elif pid == "AREF":
        i_hdr.append((pid, spec_aref("Analog reference pin PA03. An external reference can never be higher than 3.3 V (SAMD21 data sheet and Adafruit learn guide)."), x, y))
    elif pid == "3V3":
        i_hdr.append((pid, spec_pwr("3V", "Regulated 3.3 V output of the onboard regulator: you can draw 500 mA on USB or battery (Adafruit learn guide).", volts=3.3), x, y))
    elif pid == "RESET":
        i_hdr.append((pid, spec_ctl("Active-low reset: tie it to ground to reset the chip, or double-tap the button for the bootloader."), x, y))
    else:
        i_hdr.append((pid, ("a" if pid[0] == "A" else "g", I_IDX[pid]), x, y))
for n, pid in enumerate(I_JP1):
    x, y = 16.51, round(-5.08 + 2.54 * n, 3)
    if pid == "EN":
        i_hdr.append((pid, spec_ctl("Connected to the regulator enable: ground it to shut the power off when running on battery only; it does not change anything on USB power (Adafruit learn guide)."), x, y))
    elif pid in ("SWDIO", "SWCLK"):
        i_hdr.append((pid, spec_ctl(f"{pid}: the Serial Wire Debug pin of the SAMD21 ({'PA31' if pid == 'SWDIO' else 'PA30'}), on a pad at the end of the board for a debugger (Adafruit learn guide and pinout)."), x, y))
    else:
        i_hdr.append((pid, ("g", I_IDX[pid]), x, y))
i_extra = {"D5": "Labelled 5! on the board: an OUTPUT-only pin that is level-shifted up to the VHI voltage, for driving 5 V NeoPixel data (Adafruit learn guide).",
           "D0": "Serial1 RX; also analog input A6 (Arduino pin 20) in the learn guide.", "D1": "Serial1 TX; also analog input A7 (Arduino pin 21) in the learn guide.",
           "D3": "A pad on the end of the board, not on the two header rows.", "D4": "A pad on the end of the board; the only pin without an external interrupt (learn guide).",
           }
i_pins, i_caps, i_map, i_xy = samd_pins(ADA_VAR, VAR, i_hdr, i_extra)
i_caps["D5"] = (i_caps["D5"][0] + " output_only", i_caps["D5"][1], [0, 1, 2, 3])
i_build = board_build("Adafruit ItsyBitsy M0 Express.", 35.56, 17.78, [], i_xy,
                      box("usb_micro", 5.6, 7.5, 2.6, -15.5, 0, "steel", 0.2, "usb") + box("samd21", 7.0, 7.0, 0.9, 2.03, -0.51, "ic", 0.05, "mcu")
                      + box("spi_flash", 5.0, 4.0, 0.8, -4.57, 2.92, "ic", 0.05, "flash")
                      + box("dotstar", 2.0, 2.0, 0.8, -6.35, -3.11, "white", 0.05, "dotstar")
                      + box("reset_btn", 3.0, 3.0, 1.4, 12.38, -0.32, "steel", 0.15, "reset")
                      + box("led_red", 2.0, 1.2, 0.7, 12.6, 3.47, "red", 0.05, "led"), "ITSYBITSY M0", (4.0, 0.0), "x", "pcb", 2.5)
for k, pid in enumerate(I_JP1):
    i_build = fix_anchor(i_build, pid, 21.0 + 3.0 * (k % 2), round(-5.08 + 2.54 * k, 3))
i_pins_data = dict(
    name="Adafruit ItsyBitsy M0 Express", category="board",
    summary="A very small board with a SAMD21 microcontroller, built-in USB, 2 MB of SPI flash, a DotStar LED and a 5 V level-shifted output pin, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, 20, 45],
    specs=[["Processor", "ATSAMD21 Arm Cortex-M0+ at 48 MHz, 3.3 V logic (product page)"],
           ["Memory", "256 KB flash, 32 KB RAM and a 2 MB SPI flash chip (product page)"],
           ["Power", "micro-USB, or BAT at 3.5 V to 6 V; the 3.3 V regulator gives 500 mA (Adafruit learn guide)"],
           SAMD_PINCUR,
           ["Pins", "6 power pins and 23 digital GPIO, 11 of them analog inputs, 1 analog output and 13 PWM outputs (product page)"],
           ["Board", "36.0 x 17.8 x 4.3 mm (product page)"]],
    parts=[part("mcu", "ATSAMD21G18 microcontroller", "The main processor, an Arm Cortex-M0+ at 48 MHz."),
           part("usb", "Micro-USB", "Power, programming and the serial port; the chip has USB built in."),
           part("flash", "2 MB SPI flash", "A flash chip on its own internal SPI pins (not on the headers) used by CircuitPython as the disk drive."),
           part("dotstar", "DotStar RGB LED", "An APA102 LED on Arduino pins 40 (clock) and 41 (data) that are not on the headers."),
           part("reset", "Reset button", "Restarts the chip; double-tap for the bootloader."),
           part("led", "Red LED on pin 13", "The red LED driven by D13 (LED_BUILTIN).")],
    gotchas=[GOT_3V3, GOT_I2C,
             "Pin 5 is output-only and level-shifted up to the VHI voltage (about 5 V on USB): you can drive 5 V NeoPixels from it but you cannot read an input on it (Adafruit learn guide).",
             "Pins D3, D4, EN, SWDIO and SWCLK are on solder pads at the end of the board, not on the two header rows.",
             "The only true analog output is A0 (the DAC). Pin 4 is the only pin that cannot raise an interrupt."],
    model_notes=("Exact: the board outline 35.56 x 17.78 mm, both 14-pad header rows (2.54 mm pitch, 15.24 mm apart), the five pads at the end, and the positions of the chip, flash, DotStar, "
                 "button and LED: from Adafruit's Eagle file. Pin names come from the net names in the file, checked against Adafruit's pinout diagram. Approximate: heights; the micro-USB jack is a block."),
    sources=[], code=dict(title="Blink the built-in LED and scan I2C", fqbn="adafruit:samd:adafruit_itsybitsy_m0", libraries=[]))
s1, s2 = ada_sources("Adafruit product 3727: ItsyBitsy M0 Express", "https://www.adafruit.com/product/3727",
                     "ATSAMD21 at 48 MHz, 3.3 V logic, 256 KB flash, 32 KB RAM, 2 MB SPI flash, 23 GPIO, size 36.0 x 17.8 x 4.3 mm",
                     "Adafruit learn guide: ItsyBitsy M0 pinouts", LEARN + "introducing-itsy-bitsy-m0/pinouts",
                     "power pins (BAT 3.5-6 V, 3V 500 mA, VHI, EN), the 5! level-shifted pin, pin 4 without interrupt, no I2C pull-ups",
                     ("Adafruit-ItsyBitsy-M0-PCB", "Adafruit ItsyBitsy M0.brd"), ("Adafruit-ItsyBitsy-M0-PCB", "Adafruit ItsyBitsy M0 pinout.pdf"))
i_pins_data["sources"] = s1
finish("adafruit-itsybitsy-m0-express", "Adafruit ItsyBitsy M0 Express", ADA_VAR, ADA_CORE, VAR, i_pins, i_caps, i_map, i_build, i_pins_data, BLINK_SCAN, s2,
       "Adafruit learn guide: ItsyBitsy M0 pinouts", LEARN + "introducing-itsy-bitsy-m0/pinouts", "power pins, 5! level-shifted output, pin 4 without interrupt")

# ============================================================================ QT Py SAMD21
Q_JP1 = ["A0", "A1", "A2", "A3", "SDA", "SCL", "TX"]       # x = -7.62, y = 7.62 - 2.54 (n-1)
Q_JP3 = ["RX", "SCK", "MISO", "MOSI", "3V3", "GND", "5V"]  # x = +7.62, y = -7.62 + 2.54 (n-1)
VAR = "qtpy_m0"
DQ = parse_defs(ADA_VAR / VAR / "variant.h")
Q_IDX = dict(A0=0, A1=1, A2=2, A3=3, SDA=DQ["PIN_WIRE_SDA"], SCL=DQ["PIN_WIRE_SCL"], TX=DQ["PIN_SERIAL1_TX"], RX=DQ["PIN_SERIAL1_RX"],
             SCK=DQ["PIN_SPI_SCK"], MISO=DQ["PIN_SPI_MISO"], MOSI=DQ["PIN_SPI_MOSI"])
q_hdr = []
for n, pid in enumerate(Q_JP1):
    q_hdr.append((pid, ("a" if pid[0] == "A" else "g", Q_IDX[pid]), -7.62, round(7.62 - 2.54 * n, 3)))
for n, pid in enumerate(Q_JP3):
    x, y = 7.62, round(-7.62 + 2.54 * n, 3)
    if pid == "3V3":
        q_hdr.append((pid, spec_pwr("3V", "Regulated 3.3 V output: you can draw 500 mA (Adafruit learn guide).", volts=3.3), x, y))
    elif pid == "GND":
        q_hdr.append((pid, GND, x, y))
    elif pid == "5V":
        q_hdr.append((pid, spec_pwr("5V", "5 V out from the USB port. It can also be used as an input if you put a diode between your supply and this pin; supplying it does not power the USB port, because a protection diode blocks that (Adafruit learn guide).", volts=5.0), x, y))
    else:
        q_hdr.append((pid, ("g", Q_IDX[pid]), x, y))
q_extra = {"TX": "Also analog input A6 (the pad is labelled TX).", "RX": "Also analog input A7 (the pad is labelled RX).",
           "SCK": "Also analog input A8.", "MISO": "Also analog input A9.", "MOSI": "Also analog input A10.",
           "SDA": "Also the data line of the STEMMA QT connector: the same bus as the connector (no analog on this pin, learn guide).",
           "SCL": "Also the clock line of the STEMMA QT connector (no analog on this pin, learn guide).",
           "A0": "Capacitive touch capable (learn guide)."}
q_pins, q_caps, q_map, q_xy = samd_pins(ADA_VAR, VAR, q_hdr, q_extra)
q_build = board_build("Adafruit QT Py SAMD21.", 17.78, 20.701, [], q_xy,
                      box("usb_c", 9.0, 7.4, 3.3, 0, 7.0, "steel", 0.3, "usb") + box("samd21", 5.0, 5.0, 0.9, -2.37, -1.2, "ic", 0.05, "mcu")
                      + box("stemma_qt", 6.0, 4.3, 3.0, -1.88, -7.96, "white", 0.2, "qt")
                      + box("reset_btn", 4.6, 2.8, 1.4, 3.68, -7.56, "steel", 0.15, "reset"), "QT PY", (0.0, -2.0), "y", "pcb", 1.0, male=False)
q_data = dict(
    name="Adafruit QT Py SAMD21", category="board",
    summary="A tiny castellated board with a SAMD21 microcontroller, USB-C, a NeoPixel and a STEMMA QT / Qwiic I2C connector, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, 10, 30],
    specs=[["Processor", "ATSAMD21E 32-bit Arm Cortex-M0+ at 48 MHz (product page and learn guide)"],
           ["Memory", "256 KB flash (learn guide); room for an optional 2 MB SPI flash chip on the back"],
           ["Power", "USB-C; the 3.3 V regulator supplies 500 mA (Adafruit learn guide)"],
           SAMD_PINCUR,
           ["Connector", "STEMMA QT / Qwiic 4-pin JST-SH on the same I2C bus as the SDA and SCL pads (learn guide)"],
           ["Board", "17.78 x 20.7 mm, two rows of 7 pads at 2.54 mm pitch (Eagle file)"]],
    parts=[part("mcu", "ATSAMD21E microcontroller", "The main processor, an Arm Cortex-M0+ at 48 MHz."),
           part("usb", "USB-C", "Power, programming and the serial port."),
           part("qt", "STEMMA QT connector", "A 4-pin JST-SH I2C connector wired to the SDA and SCL pads, for Qwiic and STEMMA QT sensors."),
           part("reset", "Reset button", "Restarts the chip; double-tap for the bootloader.")],
    gotchas=[GOT_3V3, GOT_I2C,
             "The same I2C bus comes out on the SDA and SCL pads and on the STEMMA QT connector; the sensor breakouts carry the pull-ups (learn guide).",
             "There is no plain LED: LED_BUILTIN exists in the core but the board has only a NeoPixel (on Arduino pin 11, powered through pin 12).",
             "Only A0 is a true analog output (the DAC)."],
    model_notes=("Exact: the board outline 17.78 x 20.7 mm, both 7-pad rows (2.54 mm pitch, 15.24 mm apart) and the positions of the chip, STEMMA QT connector and button: from Adafruit's Eagle file. "
                 "Pin names come from the net names in the file, checked against Adafruit's pinout diagram. The half-hole castellations on the edge are the same signals as the through-hole pads and are not drawn. Approximate: heights."),
    sources=[], code=dict(title="Scan I2C on the default Wire pins", fqbn="adafruit:samd:adafruit_qtpy_m0", libraries=[]))
s1, s2 = ada_sources("Adafruit product 4600: QT Py SAMD21", "https://www.adafruit.com/product/4600",
                     "SAMD21 chip, STEMMA QT connector, reset button, USB-C, optional 2 MB flash",
                     "Adafruit learn guide: QT Py SAMD21 pinouts", LEARN + "adafruit-qt-py/pinouts",
                     "3V 500 mA, 5V pin, A0 DAC, I2C pins, no I2C pull-ups, 256 KB flash, GD25Q16 pads",
                     ("Adafruit-QT-Py-PCB", "Adafruit QT Py.brd"), ("Adafruit-QT-Py-PCB", "Adafruit QT Py SAMD21 pinout.pdf"))
q_data["sources"] = s1
finish("adafruit-qt-py-samd21", "Adafruit QT Py SAMD21", ADA_VAR, ADA_CORE, VAR, q_pins, q_caps, q_map, q_build, q_data, SCAN_ONLY, s2,
       "Adafruit learn guide: QT Py SAMD21 pinouts", LEARN + "adafruit-qt-py/pinouts", "pad roles, A0 DAC, STEMMA QT bus")

# ============================================================================ Trinket M0
T_JP3 = ["VBAT", "GND", "D4", "D3", "RESET"]      # x = -6.325, y = 4.445 - 2.54 (n-1)
T_JP4 = ["3V3", "D2", "D1", "D0", "VBUS"]         # x = +6.35,  y = -5.715 + 2.54 (n-1)
VAR = "trinket_m0"
t_hdr = []
for n, pid in enumerate(T_JP3):
    x, y = -6.325, round(4.445 - 2.54 * n, 3)
    if pid == "VBAT":
        t_hdr.append((pid, spec_pwr("BAT", "Voltage INPUT for a battery or other external power: 3 V to 6 V, regulated down by the 3.3 V regulator; a Schottky diode keeps it separate from USB (Adafruit learn guide).", accepts=[3.0, 6.0]), x, y))
    elif pid == "GND":
        t_hdr.append((pid, GND, x, y))
    elif pid == "RESET":
        t_hdr.append((pid, spec_ctl("Active-low reset: tie it to ground to reset the chip, or double-tap the button for the bootloader."), x, y))
    else:
        t_hdr.append((pid, ("g", int(pid[1:])), x, y))
for n, pid in enumerate(T_JP4):
    x, y = 6.35, round(-5.715 + 2.54 * n, 3)
    if pid == "3V3":
        t_hdr.append((pid, spec_pwr("3V", "3.3 V OUTPUT of the voltage regulator, up to 500 mA (Adafruit learn guide).", volts=3.3), x, y))
    elif pid == "VBUS":
        t_hdr.append((pid, spec_pwr("USB", "Connected straight to the micro-USB +5 V: about 5 V out when powered over USB; you could also feed 5 V in to back-power the USB port (Adafruit learn guide).", volts=5.0), x, y))
    else:
        t_hdr.append((pid, ("g", int(pid[1:])), x, y))
t_extra = {"D0": "Also analog input A2; the I2C data line (SDA). Digital #0 in the learn guide.",
           "D1": "Also analog input A0, capacitive touch and the DAC output; cannot do PWM (learn guide).",
           "D2": "Also analog input A1; the I2C clock (SCL) and SPI MISO (learn guide).",
           "D3": "Also analog input A3, capacitive touch; Serial1 RX and SPI SCK (learn guide).",
           "D4": "Also analog input A4; Serial1 TX and SPI MOSI (learn guide)."}
t_pins, t_caps, t_map, t_xy = samd_pins(ADA_VAR, VAR, t_hdr, t_extra)
t_build = board_build("Adafruit Trinket M0.", 15.24, 26.67, [(sx * 6.0, 6.858 if sy > 0 else -9.525) for sx in (-1, 1) for sy in (1, -1)], t_xy,
                      box("usb_micro", 7.5, 5.6, 2.6, 0, 11.2, "steel", 0.2, "usb") + box("samd21", 5.0, 5.0, 0.9, 1.07, 3.67, "ic", 0.05, "mcu")
                      + box("dotstar", 2.0, 2.0, 0.8, -1.5, -0.97, "white", 0.05, "dotstar")
                      + box("reset_btn", 4.6, 2.8, 1.4, -0.89, -10.17, "steel", 0.15, "reset")
                      + box("led_red", 1.6, 0.8, 0.6, 5.52, 10.92, "red", 0.05, "led"), "TRINKET M0", (0.0, -3.0), "y", "pcb", 2.2)
t_data = dict(
    name="Adafruit Trinket M0", category="board",
    summary="A very small board with a SAMD21E microcontroller, built-in USB, a DotStar LED and five free GPIO pads, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, -10, 40],
    specs=[["Processor", "ATSAMD21E18 at 48 MHz (product page), 3.3 V GPIO (learn guide)"],
           ["Memory", "256 KB flash and 32 KB RAM (product page)"],
           ["Power", "USB, or BAT at 3 V to 6 V; the regulator gives up to 500 mA at 3.3 V (Adafruit learn guide)"],
           ["Pin current", "About 7 mA per pad (Adafruit learn guide)"],
           ["GPIO", "5 free pads: D0 to D4 (learn guide)"],
           ["Board", "27 x 15.3 x 2.75 mm, 3.5 mm high with the micro-USB (product page)"]],
    parts=[part("mcu", "ATSAMD21E18 microcontroller", "The main processor, an Arm Cortex-M0+ at 48 MHz."),
           part("usb", "Micro-USB", "Power, programming and the serial port."),
           part("dotstar", "DotStar RGB LED", "An APA102 LED on Arduino pins 7 (data) and 8 (clock) that are not on the pads."),
           part("reset", "Reset button", "Restarts the chip; double-tap for the bootloader."),
           part("led", "Red LED on pin 13", "The red LED next to the USB port, driven by pin 13 (LED_BUILTIN) which is not on a pad.")],
    gotchas=[GOT_3V3,
             "Only about 7 mA per pad: drive a motor or any bigger load through a transistor (Adafruit learn guide).",
             "The pads D0, D1, D2 are also the I2C and SPI pins and D3, D4 the UART pins, all at once on different pads, so a sensor, an SPI device and a serial device cannot all fit without sharing.",
             "The red LED on pin 13 and the DotStar are not on a pad, so the five pads are completely free.",
             "BAT is only an input with a protection diode: the Trinket M0 does not charge a battery."],
    model_notes=("Exact: the board outline 15.24 x 26.67 mm, the four 2.2 mm holes, the two 5-pad rows (2.54 mm pitch, 12.7 mm apart) and the positions of the chip, DotStar, button and LEDs: "
                 "from Adafruit's Eagle file (Trinket M0 rev D). Pin names are the net names in the file. Approximate: heights."),
    sources=[], code=dict(title="Blink the built-in LED and scan I2C", fqbn="adafruit:samd:adafruit_trinket_m0", libraries=[]))
s1, s2 = ada_sources("Adafruit product 3500: Trinket M0", "https://www.adafruit.com/product/3500",
                     "ATSAMD21E18, 256 KB flash, 32 KB RAM, 48 MHz, dimensions 27 x 15.3 x 2.75 mm",
                     "Adafruit learn guide: Trinket M0 pinouts", LEARN + "adafruit-trinket-m0-circuitpython-arduino/pinouts",
                     "power pins (BAT 3-6 V, USB, 3V 500 mA), 7 mA per pad, 3.3 V GPIO, pad roles (A0 DAC, I2C, SPI, UART)",
                     ("Adafruit-Trinket-M0-PCB", "Trinket M0 rev D.brd"), ("Adafruit-Trinket-M0-PCB", "Adafruit Trinket M0 pinout.pdf"))
t_data["sources"] = s1
finish("adafruit-trinket-m0", "Adafruit Trinket M0", ADA_VAR, ADA_CORE, VAR, t_pins, t_caps, t_map, t_build, t_data, BLINK_SCAN, s2,
       "Adafruit learn guide: Trinket M0 pinouts", LEARN + "adafruit-trinket-m0-circuitpython-arduino/pinouts", "pad roles and power pins")


# ============================================================================ Arduino Zero
Z_TOP = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12", "D13", "GND_3", "AREF", "SDA", "SCL"]
Z_BOT = ["ATN", "IOREF", "RESET", "3V3", "5V", "GND_1", "GND_2", "VIN", "A0", "A1", "A2", "A3", "A4", "A5"]
Z_X_TOP = [round(29.217 - 2.54 * k, 3) for k in range(8)] + [round(7.373 - 2.54 * k, 3) for k in range(10)]
Z_X_BOT = [round(-6.35 + 2.54 * k, 3) for k in range(8)] + [round(16.51 + 2.54 * k, 3) for k in range(6)]
VAR = "arduino_zero"
z_hdr = []
for pid, x in zip(Z_TOP, Z_X_TOP):
    y = 24.13
    if pid == "GND_3":
        z_hdr.append((pid, GND, x, y))
    elif pid == "AREF":
        z_hdr.append((pid, spec_aref("Analog reference pin PA03 (AREF in the pinout PDF). Never give it more than 3.3 V."), x, y))
    elif pid == "SDA":
        z_hdr.append((pid, ("g", 20), x, y))
    elif pid == "SCL":
        z_hdr.append((pid, ("g", 21), x, y))
    else:
        z_hdr.append((pid, ("g", int(pid[1:])), x, y))
for pid, x in zip(Z_BOT, Z_X_BOT):
    y = -24.13
    if pid == "ATN":
        z_hdr.append((pid, ("g", 38), x, y))
    elif pid == "IOREF":
        z_hdr.append((pid, spec_pwr("IOREF", "Tells shields the board's logic voltage: 3.3 V on this board (tech specs: I/O voltage 3.3 V).", volts=3.3), x, y))
    elif pid == "RESET":
        z_hdr.append((pid, spec_ctl("Active-low reset. Pull it to ground to reset the board."), x, y))
    elif pid == "3V3":
        z_hdr.append((pid, spec_pwr("3V3", "3.3 V output of the board's regulator, for 3.3 V shields and sensors. Do not feed power into it.", volts=3.3), x, y))
    elif pid == "5V":
        z_hdr.append((pid, spec_pwr("5V", "The board's 5 V rail (+5V in the pinout PDF): it carries the USB or regulated 5 V and is only a supply, not a 5 V logic level: the I/O pins stay 3.3 V.", volts=5.0), x, y))
    elif pid.startswith("GND"):
        z_hdr.append((pid, GND, x, y))
    elif pid == "VIN":
        z_hdr.append((pid, spec_pwr("VIN", "Input voltage to the board when it runs from an external supply, the same node as the barrel jack. Nominal input 5 V to 18 V (tech specs on docs.arduino.cc).", accepts=[5.0, 18.0]), x, y))
    else:
        z_hdr.append((pid, ("a", 14 + int(pid[1])), x, y))
z_extra = {"ATN": "The pinout PDF labels this pin ATN only; it sits where the Uno has an unconnected pin, and variant.h calls it PIN_ATN (Arduino pin 38). Leave it unused unless a shield needs it.",
           "D0": "Serial1 RX (pinout PDF: D0/RX).", "D1": "Serial1 TX (pinout PDF: D1/TX).",
           "D10": "The pinout PDF labels it SS and D11 / D12 / D13 as COPI / CIPO / SCK (SERCOM functions), but Arduino's default SPI object does not use them: it uses the ICSP header pins 22 to 24 (variant.h).",
           "D11": "Labelled COPI in the pinout PDF; see D10 for the SPI note.", "D12": "Labelled CIPO in the pinout PDF; see D10 for the SPI note.",
           "D13": "Labelled SCK in the pinout PDF; see D10 for the SPI note."}
z_pins, z_caps, z_map, z_xy = samd_pins(ARD_VAR, VAR, z_hdr, z_extra)
z_holes = [(31.75, 8.89), (31.75, -19.05), (-19.05, 24.13), (-20.32, -24.13)]
z_build = board_build("Arduino Zero.", 68.58, 53.34, z_holes, z_xy,
                      box("usb_native", 8.0, 7.5, 2.8, -31.0, -1.8, "steel", 0.2, "usb_native") + box("usb_debug", 8.0, 7.5, 2.8, -31.0, 13.9, "steel", 0.2, "usb_debug")
                      + box("dc_jack", 13.3, 8.9, 11.0, -29.5, -19.05, "plastic", 0.4, "jack") + box("samd21", 9.0, 9.0, 1.2, 14.5, 4.6, "ic", 0.05, "mcu")
                      + box("edbg", 9.0, 9.0, 1.2, -5.3, 4.6, "ic", 0.05, "edbg") + box("reset_btn", 6.0, 6.0, 3.5, -28.0, 21.6, "steel", 0.2, "reset"),
                      "ARDUINO ZERO", (8.0, -10.0), "x", "pcb_teal", 3.0, male=False)
z_data = dict(
    name="Arduino Zero", category="board",
    summary="An Uno-format board with a SAMD21 microcontroller, a built-in debugger chip and two micro-USB ports, at 3.3 V logic and with the Uno's shield headers.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, -10, 120],
    specs=[["Microcontroller", "SAMD21G18A Arm Cortex-M0+ at 48 MHz, 256 KB flash, 32 KB SRAM (tech specs, docs.arduino.cc)"],
           ["I/O voltage", "3.3 V (tech specs)"],
           ["Input voltage", "5 V to 18 V nominal, through the barrel jack or VIN (tech specs)"],
           ["Pin current", "7 mA per I/O pin; 46 mA source and 65 mA sink per pin group (full pinout PDF)"],
           ["Pins", "20 digital I/O, 6 analog inputs, 1 analog output (10-bit DAC), 13 PWM pins (tech specs)"],
           ["USB", "Two micro-USB ports: Native USB and the Programming port with the EDBG debugger (tech specs)"],
           ["Board", "68 x 53 mm (tech specs)"]],
    parts=[part("mcu", "SAMD21G18A microcontroller", "The main processor, an Arm Cortex-M0+ at 48 MHz."),
           part("edbg", "EDBG debugger chip", "Atmel's Embedded Debugger (the AT32UC3A4256 in the pinout PDF): it gives programming, debugging and a virtual serial port over the Programming USB port."),
           part("usb_native", "Native USB port", "The SAMD21's own USB port, for USB device and host projects (SerialUSB)."),
           part("usb_debug", "Programming USB port", "The micro-USB port connected to the EDBG chip, for uploading and Serial."),
           part("jack", "DC power jack", "Barrel jack for the external supply (5 V to 18 V nominal)."),
           part("reset", "Reset button", "Resets the board.")],
    gotchas=["It is a 3.3 V board even though the headers look like an Uno's. A 5 V signal on any I/O pin can damage it, and 5 V-only shields are not safe on it.",
             "Pin current is only 7 mA per pin (pinout PDF), much lower than an Uno's 20 mA: drive an LED through a transistor or a large resistor.",
             "D11, D12 and D13 are not the default SPI pins: the SPI library uses the 6-pin ICSP header (Arduino pins 22 to 24, variant.h), so shields that rely on SPI on D11 to D13 need an SPI library setting for that SERCOM.",
             "Serial is the Programming USB port and SerialUSB is the Native USB port; Serial1 is on D0 and D1.",
             "A0 is the only true analog output (the DAC). The extra ATN pin on the power header is not on an Uno."],
    model_notes=("Exact: the board bounding box 68.58 x 53.34 mm and the Uno R3 shield layout: four 3.0 mm holes and the digital rows (10 and 8 pins) and power and analog rows (8 and 6 pins) at the "
                 "standard 2.54 mm positions, the same as the Arduino UNO WiFi Rev2 whose Eagle file gives them. Pin names and order from the full pinout PDF. Approximate: all chip, connector and button boxes, "
                 "placed by eye from the pinout drawing; the outline is a plain rectangle."),
    sources=[S("Arduino Zero full pinout (PDF)", "https://docs.arduino.cc/resources/pinouts/ABX00003-full-pinout.pdf",
               "header pin names and order, SAMD21 port pin of every pin, EDBG chip name, 7 mA per pin, 46 mA / 65 mA per pin group"),
             S("Arduino Zero tech specs (docs.arduino.cc, Wayback Machine capture of 2022)", "https://web.archive.org/web/2022/https://docs.arduino.cc/hardware/zero",
               "I/O voltage 3.3 V, input voltage 5-18 V, 7 mA per I/O pin, 20 digital pins, 6 analog inputs, 1 analog output, 13 PWM pins, two USB ports, 256 KB flash, 32 KB SRAM, 48 MHz, 68 x 53 mm"),
             S("ArduinoCore-samd 1.8.14 variants/arduino_zero/variant.cpp", ARD_CORE + "arduino_zero/variant.cpp", "ADC channel, PWM channel and external interrupt of every Arduino pin number")],
    code=dict(title="Blink the built-in LED and scan I2C", fqbn="arduino:samd:arduino_zero_edbg", libraries=[]))
finish("arduino-zero", "Arduino Zero", ARD_VAR, ARD_CORE, VAR, z_pins, z_caps, z_map, z_build, z_data, BLINK_SCAN,
       [S("Arduino Zero full pinout (PDF)", "https://docs.arduino.cc/resources/pinouts/ABX00003-full-pinout.pdf", "SAMD21 port pin and role of every header pin; 7 mA per pin"),
        S("Arduino Zero tech specs (docs.arduino.cc, Wayback Machine capture of 2022)", "https://web.archive.org/web/2022/https://docs.arduino.cc/hardware/zero", "13 PWM pins, interrupts on all pins except pin 4, 7 mA per pin")],
       "Arduino Zero full pinout (PDF)", "https://docs.arduino.cc/resources/pinouts/ABX00003-full-pinout.pdf", "SAMD21 port pin and default role of every header pin")
print("batch_samd_3: arduino-zero, adafruit-feather-m0-express/basic, itsybitsy-m0-express, qt-py-samd21, trinket-m0 written")
