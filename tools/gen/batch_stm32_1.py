"""Batch: ST Nucleo boards (round 14, group stm32, part 1).

Seven boards: six Nucleo-64 (UM1724 Rev 17) and one Nucleo-32 (UM1956 Rev 6). Each board lists the pins of its
Arduino connectors as the manual's Arduino connector table prints them (the Nano connectors on the Nucleo-32).
The ST morpho headers (CN7/CN10) are not listed as pins and are not modelled.

Sources, all downloaded and read (see each entry's sources list):
- Pin names per Arduino connector: UM1724 Tables 12/16/17/19/23 (Nucleo-64) and UM1956 Table 16 (Nucleo-32).
- Board size: UM1724 Figure 5 (70 x 82.5 mm) and UM1956 Figure 5 (18.54 x 50.29 mm).
- Chip facts: the chip datasheets on st.com (features and device tables).
- Arduino defaults (LED_BUILTIN, USER_BTN, PIN_WIRE_SDA/SCL, Dn to STM32 pin order): the core 3.1.0 variant files
  on GitHub (stm32duino/Arduino_Core_STM32, tag 3.1.0). The downloaded copies match the installed core byte for byte.
- Capabilities per pin (ADC, timer PWM, I2C, SPI, UART, DAC): the core's PeripheralPins.c at the same tag, which
  the core generates from ST's CubeMX pin database.

Geometry: outlines and connector columns come from the manual's mechanical drawings (read to about 0.5 mm).
Chips, switches and LEDs are placed by eye.

    python batch_stm32_1.py      (from tools/gen; writes components/<id>/)
"""
import re
from pathlib import Path

from common import S, pin, part, emit, COMP

SRC = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/"
           "scratchpad/agents/stm32/src")
UM64 = "https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf"
UM32 = "https://www.st.com/resource/en/user_manual/um1956-stm32-nucleo32-boards-mb1180-stmicroelectronics.pdf"
DS = "https://www.st.com/resource/en/datasheet/"
CORE = "https://github.com/stm32duino/Arduino_Core_STM32/blob/3.1.0/variants/"
FQBN64 = "STMicroelectronics:stm32:Nucleo_64:pnum={}"
FQBN32 = "STMicroelectronics:stm32:Nucleo_32:pnum={}"

SIGNAL_CAPS = ("adc", "dac", "pwm", "i2c_sda", "i2c_scl", "spi_sck", "spi_mosi", "spi_miso", "spi_cs",
               "uart_tx", "uart_rx")

BLINK = '''\
// Blink the user LED (LED_BUILTIN, on D13) and print a line every half second.
// Serial is USART2 on this board. The ST-LINK chip carries it to the PC as a virtual COM port.
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.println("LED on");
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.println("LED off");
  delay(500);
}
'''

VARIANT_DIR = {
    "F401RE": "STM32F4xx/F401R(B-C-D-E)T/",
    "F411RE": "STM32F4xx/F411R(C-E)T/",
    "F446RE": "STM32F4xx/F446R(C-E)T/",
    "F103RB": "STM32F1xx/F103R(8-B)T/",
    "L476RG": "STM32L4xx/L475R(C-E-G)T_L476R(C-E-G)T_L486RGT/",
    "L053R8": "STM32L0xx/L052R(6-8)T_L053R(6-8)T_L063R8T/",
    "L432KC": "STM32L4xx/L432K(B-C)U_L442KCU/",
    "F410RB": "STM32F4xx/F410R(8-B)(I-T)/",
    "L452RE": "STM32L4xx/L452RC(I-T-Y)_L452RE(I-T-Y)x(P)_L462RE(I-T-Y)/",
}


def core_url(board_key, fname):
    return CORE + (VARIANT_DIR[board_key] + fname).replace("(", "%28").replace(")", "%29")


# ------------------------------------------------------------------ core files (downloaded from the 3.1.0 tag)
CAP_MAP = {"PinMap_ADC": "adc", "PinMap_DAC": "dac", "PinMap_TIM": "pwm", "PinMap_I2C_SDA": "i2c_sda",
           "PinMap_I2C_SCL": "i2c_scl", "PinMap_SPI_MOSI": "spi_mosi", "PinMap_SPI_MISO": "spi_miso",
           "PinMap_SPI_SCLK": "spi_sck", "PinMap_SPI_SSEL": "spi_cs", "PinMap_UART_TX": "uart_tx",
           "PinMap_UART_RX": "uart_rx"}


def core_caps(board_key):
    """STM32 pin (PA_3 form) -> sorted capability names, from the core's PeripheralPins.c (non-commented rows only)."""
    txt = (SRC / board_key / "PeripheralPins.c").read_text(encoding="utf-8", errors="replace")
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


def check_digital_order(board_key, expect):
    """The variant's digitalPin[] order must agree with the manual's table: expect = STM32 names for D0..Dn."""
    txt = (SRC / board_key / f"variant_NUCLEO_{board_key}.cpp").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"digitalPin\[\]\s*=\s*\{(.*?)\};", txt, re.S)
    toks = re.findall(r"\b(P[A-K]_\d+|NC)\b", m.group(1))
    for i, want in enumerate(expect):
        got = toks[i].replace("_", "")
        assert got == want, f"{board_key} D{i}: core has {got}, manual says {want}"


# ------------------------------------------------------------------ pin tables (manual's Arduino connector tables)
# pin id -> (STM32 pin, what the manual says it is, kind)
F4_TABLE = {
    "D0": ("PA3", "USART2 RX, the ST-LINK virtual COM port", "uart"),
    "D1": ("PA2", "USART2 TX, the ST-LINK virtual COM port", "uart"),
    "D2": ("PA10", "no alternate function listed", "gpio"),
    "D3": ("PB3", "TIM2 channel 2 (PWM)", "gpio"),
    "D4": ("PB5", "no alternate function listed", "gpio"),
    "D5": ("PB4", "TIM3 channel 1 (PWM)", "gpio"),
    "D6": ("PB10", "TIM2 channel 3 (PWM)", "gpio"),
    "D7": ("PA8", "no alternate function listed", "gpio"),
    "D8": ("PA9", "no alternate function listed", "gpio"),
    "D9": ("PC7", "TIM3 channel 2 (PWM)", "gpio"),
    "D10": ("PB6", "TIM4 channel 1 (PWM) or SPI1 chip select", "gpio"),
    "D11": ("PA7", "TIM1 channel 1N (PWM) or SPI1 MOSI", "gpio"),
    "D12": ("PA6", "SPI1 MISO", "gpio"),
    "D13": ("PA5", "SPI1 clock; this pin also drives the green user LED LD2", "gpio"),
    "D14": ("PB9", "I2C1 SDA", "gpio"),
    "D15": ("PB8", "I2C1 SCL", "gpio"),
    "A0": ("PA0", "ADC1 channel 0", "analog"),
    "A1": ("PA1", "ADC1 channel 1", "analog"),
    "A2": ("PA4", "ADC1 channel 4", "analog"),
    "A3": ("PB0", "ADC1 channel 8", "analog"),
    "A4": ("PC1", "ADC1 channel 11 by default; PB9 (I2C1 SDA) with solder bridges", "analog"),
    "A5": ("PC0", "ADC1 channel 10 by default; PB8 (I2C1 SCL) with solder bridges", "analog"),
}


def table_with(base, **changes):
    t = dict(base)
    t.update(changes)
    return t


F446_TABLE = table_with(
    F4_TABLE,
    D9=("PC7", "TIM8 channel 2 (PWM)", "gpio"),
    D11=("PA7", "TIM14 channel 1 (PWM) or SPI1 MOSI", "gpio"),
    A0=("PA0", "ADC123 channel 0", "analog"),
    A1=("PA1", "ADC123 channel 1", "analog"),
    A2=("PA4", "ADC12 channel 4", "analog"),
    A3=("PB0", "ADC12 channel 8", "analog"),
    A4=("PC1", "ADC123 channel 11 by default; PB9 (I2C1 SDA) with solder bridges", "analog"),
    A5=("PC0", "ADC123 channel 10 by default; PB8 (I2C1 SCL) with solder bridges", "analog"),
)
F103_TABLE = table_with(
    F4_TABLE,
    D3=("PB3", "TIM2 channel 2 (PWM)", "gpio"),
    D5=("PB4", "TIM3 channel 1 (PWM)", "gpio"),
    D6=("PB10", "TIM2 channel 3 (PWM)", "gpio"),
    D10=("PB6", "TIM4 channel 1 (PWM) or SPI1 chip select", "gpio"),
    D11=("PA7", "TIM3 channel 2 or SPI1 MOSI", "gpio"),
    A0=("PA0", "ADC channel 0", "analog"),
    A1=("PA1", "ADC channel 1", "analog"),
    A2=("PA4", "ADC channel 4", "analog"),
    A3=("PB0", "ADC channel 8", "analog"),
    A4=("PC1", "ADC channel 11 by default; PB9 (I2C1 SDA) with solder bridges", "analog"),
    A5=("PC0", "ADC channel 10 by default; PB8 (I2C1 SCL) with solder bridges", "analog"),
)
L476_TABLE = table_with(
    F4_TABLE,
    D11=("PA7", "TIM17 channel 1 (PWM) or SPI1 MOSI", "gpio"),
    A0=("PA0", "ADC12 channel 5", "analog"),
    A1=("PA1", "ADC12 channel 6", "analog"),
    A2=("PA4", "ADC12 channel 9", "analog"),
    A3=("PB0", "ADC12 channel 15", "analog"),
    A4=("PC1", "ADC123 channel 2 by default; PB9 (I2C1 SDA) with solder bridges", "analog"),
    A5=("PC0", "ADC123 channel 1 by default; PB8 (I2C1 SCL) with solder bridges", "analog"),
)
L053_TABLE = table_with(
    F4_TABLE,
    D5=("PB4", "TIM12 channel 1 (PWM)", "gpio"),
    D9=("PC7", "TIM12 channel 2 (PWM)", "gpio"),
    D10=("PB6", "SPI1 chip select", "gpio"),
    D11=("PA7", "TIM12 channel 2 (PWM) or SPI1 MOSI", "gpio"),
    A0=("PA0", "ADC channel 0", "analog"),
    A1=("PA1", "ADC channel 1", "analog"),
    A2=("PA4", "ADC channel 4", "analog"),
    A3=("PB0", "ADC channel 8", "analog"),
    A4=("PC1", "ADC channel 11 by default; PB9 (I2C1 SDA) with solder bridges", "analog"),
    A5=("PC0", "ADC channel 10 by default; PB8 (I2C1 SCL) with solder bridges", "analog"),
)
F410_NO_PWM = "UM1724 says PWM is not supported on this pin on the F410RB (its timer is not on this pin)."
F410_TABLE = table_with(
    F4_TABLE,
    D3=("PB3", "no alternate function listed; " + F410_NO_PWM, "gpio"),
    D5=("PB4", "no alternate function listed; " + F410_NO_PWM, "gpio"),
    D6=("PB10", "no alternate function listed; " + F410_NO_PWM, "gpio"),
    D9=("PC7", "no alternate function listed; " + F410_NO_PWM, "gpio"),
    D10=("PB6", "SPI1 chip select; " + F410_NO_PWM, "gpio"),
    D11=("PA7", "TIM1 channel 1N (PWM) or SPI1 MOSI", "gpio"),
)
L452_TABLE = table_with(
    F4_TABLE,
    D10=("PB6", "TIM16 channel 1N (PWM) or SPI1 chip select", "gpio"),
    D11=("PA7", "TIM1 channel 1N (PWM) or SPI1 MOSI", "gpio"),
    A0=("PA0", "ADC1 channel 5", "analog"),
    A1=("PA1", "ADC1 channel 6", "analog"),
    A2=("PA4", "ADC1 channel 9", "analog"),
    A3=("PB0", "ADC1 channel 15", "analog"),
    A4=("PC1", "ADC1 channel 2 by default; PB9 (I2C1 SDA) with solder bridges", "analog"),
    A5=("PC0", "ADC1 channel 1 by default; PB8 (I2C1 SCL) with solder bridges", "analog"),
)
L432_TABLE = {
    "D0": ("PA10", "USART1 RX", "uart"),
    "D1": ("PA9", "USART1 TX", "uart"),
    "D2": ("PA12", "no alternate function listed", "gpio"),
    "D3": ("PB0", "TIM1 channel 2N (inverted PWM)", "gpio"),
    "D4": ("PB7", "I2C1 SDA in the core's default Wire setup; SB16/SB18 limits apply", "gpio"),
    "D5": ("PB6", "TIM16 channel 1N (inverted PWM); I2C1 SCL in the core's default Wire setup", "gpio"),
    "D6": ("PB1", "TIM1 channel 3N (inverted PWM)", "gpio"),
    "D7": ("PC14", "shared with the 32 kHz oscillator input OSC32_IN", "gpio"),
    "D8": ("PC15", "shared with the 32 kHz oscillator output OSC32_OUT", "gpio"),
    "D9": ("PA8", "TIM1 channel 1 (PWM)", "gpio"),
    "D10": ("PA11", "TIM1 channel 4 (PWM); the SPI chip select is made by GPIO", "gpio"),
    "D11": ("PB5", "SPI1 MOSI; no PWM on this pin", "gpio"),
    "D12": ("PB4", "SPI1 MISO", "gpio"),
    "D13": ("PB3", "SPI1 clock; this pin also drives the green user LED LD3", "gpio"),
    "A0": ("PA0", "ADC12 channel 5", "analog"),
    "A1": ("PA1", "ADC12 channel 6", "analog"),
    "A2": ("PA3", "ADC12 channel 8", "analog"),
    "A3": ("PA4", "ADC12 channel 9", "analog"),
    "A4": ("PA5", "ADC12 channel 10 by default; I2C1 SDA as the alternative", "analog"),
    "A5": ("PA6", "ADC12 channel 11 by default; I2C1 SCL as the alternative", "analog"),
    "A6": ("PA7", "ADC12 channel 12", "analog"),
    "A7": ("PA2", "ADC12 channel 7; shared with the ST-LINK VCP transmit line (exclusive with VCP_TX)", "analog"),
}


# ------------------------------------------------------------------ text helpers
def tags_for(func):
    t = []
    for key, tag in (("PWM", "PWM"), ("I2C", "I2C"), ("SPI", "SPI"), ("USART", "UART"), ("virtual COM", "UART"),
                     ("ADC", "ADC"), ("LED", "LED")):
        if key in func and tag not in t:
            t.append(tag)
    return t


def signal_text(pid, stm, func, kind, uart_text=None):
    head = (f"Analog input {pid}" if pid.startswith("A") else f"Digital pin {pid}") + f", STM32 pin {stm}."
    what = func[0].upper() + func[1:]
    if kind == "uart":
        if uart_text:
            return f"{head} {what}. {uart_text}"
        return (f"{head} {what}. Anything wired here shares the USB serial link, so a module here can "
                "block uploads and Serial output.")
    return f"{head} {what}. 3.3 V logic."


def signal_pins(table, uart_text=None):
    return [pin(pid, pid, kind, signal_text(pid, stm, func, kind, uart_text), tags_for(func))
            for pid, (stm, func, kind) in table.items()]


def nucleo64_power_pins():
    return [
        pin("IOREF", "IOREF", "power", "IOREF: the board's logic reference, 3.3 V (UM1724 Table 16, CN6 pin 2). "
            "Shields read it to match their logic level.", [], volts=3.3),
        pin("RESET", "RESET", "ctl", "Reset (CN6 pin 3, NRST). Pulling it LOW resets the chip. The board has "
            "its own reset button, so leave this alone unless a shield needs it.", []),
        pin("3V3", "3V3", "power", "3.3 V input/output (CN6 pin 4). The manual lists it as either: the board's "
            "3.3 V rail can power a shield, and a 3.3 V supply can power the board. Never feed 5 V here.", [], volts=3.3),
        pin("5V", "5V", "power", "5 V output (CN6 pin 5), from USB or E5V. Do not feed a second supply into it.",
            [], volts=5.0),
        pin("VIN", "VIN", "power", "External power input, 7 V to 12 V (UM1724, the VIN and E5V power section). "
            "Power the board from one source at a time.", [], accepts=[7, 12]),
        pin("GND_1", "GND", "gnd", "Ground (CN6 pin 6).", []),
        pin("GND_2", "GND", "gnd", "Ground (CN6 pin 7).", []),
        pin("GND_3", "GND", "gnd", "Ground (CN5 pin 7).", []),
        pin("AREF", "AREF", "analog", "AREF is connected to AVDD on this board (UM1724 Table 16, CN5 pin 8). It is "
            "the analog reference supply, not a free input. Do not drive it.", []),
    ]


def nucleo32_power_pins():
    return [
        pin("VIN", "VIN", "power", "External power input, 7 V to 12 V (UM1956, the power section). Power the "
            "board from one source at a time.", [], accepts=[7, 12]),
        pin("GND_1", "GND", "gnd", "Ground (CN3 pin 4).", []),
        pin("GND_2", "GND", "gnd", "Ground (CN4 pin 2).", []),
        pin("RESET_1", "RESET", "ctl", "Reset (CN3 pin 3, NRST). Pulling it LOW resets the chip.", []),
        pin("RESET_2", "RESET", "ctl", "Reset (CN4 pin 3), the same net as RESET_1.", []),
        pin("5V", "5V", "power", "5 V input/output (CN4 pin 4). The manual lists it as either; from USB it is a 5 V output.",
            [], volts=5.0),
        pin("3V3", "3V3", "power", "3.3 V input/output (CN4 pin 14). Feeds shields from the board's 3.3 V rail, "
            "or takes a 3.3 V supply.", [], volts=3.3),
        pin("AREF", "AREF", "analog", "AREF is connected to AVDD on this board (UM1956, CN4 pin 13). It is the analog "
            "reference supply, not a free input. Do not drive it.", []),
    ]


# ------------------------------------------------------------------ build.py text
def build_text(doc, outline, pins_at, parts_at, chip_label_xy):
    """outline: ('rect', w, h) for the board box. pins_at: (pid, x, y, side) in model mm, Z up, origin at the centre.
    parts_at: name -> (x, y, w, d, h, palette key, label). Pins get a pad, a male pin and an anchor on the pin's outside."""
    w, h = outline
    L = [f'"""{doc}"""', "import kit, fam", "", "kit.start()", "P = kit.palette()", "BT = 1.6",
         f'kit.box("pcb", {w}, {h}, BT, 0, 0, 0, kit.mat("pcb_nucleo", (0.03, 0.2, 0.09), 0, .5), 0.0)']
    for pid, x, y, side in pins_at:
        L.append(f'kit.cyl("pad", 0.85, 0.04, {x:.2f}, {y:.2f}, BT, P["gold"], 20)')
        L.append(f'kit.male_pin("h_{pid}", {x:.2f}, {y:.2f}, BT, P["gold"], P["plastic"])')
        ax = x - 3.5 if side == "L" else x + 3.5
        L.append(f'kit.pin_anchor("{pid}", {ax:.2f}, {y:.2f}, BT + 0.8)')
    for name, (x, y, bw, bd, bh, mat, _label) in parts_at.items():
        L.append(f'kit.box("{name}", {bw}, {bd}, {bh}, {x:.2f}, {y:.2f}, BT, P["{mat}"], 0.1)')
        L.append(f'kit.part_anchor("{name}", {x:.2f}, {y:.2f}, BT + {bh} + 0.8)')
    cx, cy = chip_label_xy
    L.append(f'fam.chip_text("STM32", 1.1, {cx:.2f}, {cy:.2f}, BT + 1.45)')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


# Nucleo-64 layout, from UM1724 Figure 5 (mm, measured from the board's left and top edges).
# Left connectors (CN6 power, CN8 analog) at x = 10.87; right connectors (CN5, CN9) at x = 59.13.
N64_FIG_OUTLINE = (70.0, 82.5)
N64_PINS_FIG = (
    [("IOREF", 10.87, 44.14, "L"), ("RESET", 10.87, 46.68, "L"), ("3V3", 10.87, 49.22, "L"),
     ("5V", 10.87, 51.76, "L"), ("GND_1", 10.87, 54.30, "L"), ("GND_2", 10.87, 56.84, "L"),
     ("VIN", 10.87, 59.38, "L")]
    + [(f"A{i}", 10.87, 65.10 + 2.54 * i, "L") for i in range(6)]
    + [("D15", 59.13, 32.30, "R"), ("D14", 59.13, 34.84, "R"), ("AREF", 59.13, 37.38, "R"),
       ("GND_3", 59.13, 39.92, "R"), ("D13", 59.13, 42.46, "R"), ("D12", 59.13, 45.00, "R"),
       ("D11", 59.13, 47.54, "R"), ("D10", 59.13, 50.08, "R"), ("D9", 59.13, 52.62, "R"),
       ("D8", 59.13, 55.16, "R")]
    + [(f"D{7 - i}", 59.13, 59.70 + 2.54 * i, "R") for i in range(8)]
)
N64_PARTS_FIG = {
    "mcu": (32.5, 58.6, 10.0, 10.0, 1.4, "ic", "STM32 processor, LQFP64 (10 x 10 mm body)"),
    "stlink": (35.9, 14.4, 7.0, 7.0, 1.2, "ic", "ST-LINK/V2-1 programmer chip"),
    "usb": (53.3, 4.5, 8.0, 7.0, 3.0, "steel", "USB connector (powers the board, carries the serial link)"),
    "user_button": (21.9, 30.5, 4.0, 3.0, 1.8, "steel", "User button B1, on PC13"),
    "reset_button": (47.3, 30.5, 4.0, 3.0, 1.8, "steel", "Reset button B2"),
    "user_led": (22.9, 43.5, 1.6, 0.8, 0.6, "green", "Green user LED LD2, on D13 (PA5)"),
}


def fig_to_model(xf, yf):
    return xf - N64_FIG_OUTLINE[0] / 2, N64_FIG_OUTLINE[1] / 2 - yf


def nucleo64_geometry():
    pins = []
    for pid, xf, yf, side in N64_PINS_FIG:
        x, y = fig_to_model(xf, yf)
        pins.append((pid, x, y, side))
    parts = {}
    for name, (xf, yf, bw, bd, bh, mat, label) in N64_PARTS_FIG.items():
        x, y = fig_to_model(xf, yf)
        parts[name] = (x, y, bw, bd, bh, mat, label)
    chip = parts["mcu"]
    return pins, parts, (chip[0], chip[1])


# Nucleo-32 layout, from UM1956 Figure 5: 18.54 x 50.29 mm, two 15-pin rows 15.24 mm apart, 2.54 mm pitch.
N32_OUTLINE = (18.54, 50.29)
N32_PINS = (
    [("D1", -7.62, 17.78, "L"), ("D0", -7.62, 15.24, "L"), ("RESET_1", -7.62, 12.70, "L"),
     ("GND_1", -7.62, 10.16, "L")]
    + [(f"D{2 + i}", -7.62, 7.62 - 2.54 * i, "L") for i in range(11)]
    + [("VIN", 7.62, 17.78, "R"), ("GND_2", 7.62, 15.24, "R"), ("RESET_2", 7.62, 12.70, "R"),
       ("5V", 7.62, 10.16, "R"), ("A7", 7.62, 7.62, "R"), ("A6", 7.62, 5.08, "R"), ("A5", 7.62, 2.54, "R"),
       ("A4", 7.62, 0.0, "R"), ("A3", 7.62, -2.54, "R"), ("A2", 7.62, -5.08, "R"), ("A1", 7.62, -7.62, "R"),
       ("A0", 7.62, -10.16, "R"), ("AREF", 7.62, -12.70, "R"), ("3V3", 7.62, -15.24, "R"),
       ("D13", 7.62, -17.78, "R")]
)
N32_PARTS = {
    "mcu": (0.0, -6.4, 5.0, 5.0, 1.0, "ic", "STM32L432KC processor, UFQFPN32 (5 x 5 mm)"),
    "usb": (4.8, 23.6, 7.0, 5.0, 3.0, "steel", "ST-LINK USB Micro-AB connector"),
    "user_button": (0.0, -22.6, 4.0, 3.0, 1.8, "steel", "User button B1"),
    "user_led": (6.66, -24.2, 1.6, 0.8, 0.6, "green", "Green user LED LD3, on D13 (PB3)"),
}


# ------------------------------------------------------------------ pincaps
def pincaps(board_key, pin_map, caps, manual_url, manual_label, notes):
    srcs = [
        dict(label=manual_label, url=manual_url,
             used_for="which STM32 pin each Arduino connector label is on, and the manual's notes on those pins"),
        dict(label=f"STM32duino Arduino_Core_STM32 3.1.0 variant_NUCLEO_{board_key}.cpp",
             url=core_url(board_key, f"variant_NUCLEO_{board_key}.cpp"),
             used_for="digitalPin list (Dn to STM32 pin order), checked against the manual table"),
        dict(label="STM32duino Arduino_Core_STM32 3.1.0 PeripheralPins.c (from ST's CubeMX pin data)",
             url=core_url(board_key, "PeripheralPins.c"),
             used_for="which peripherals each STM32 pin can take: ADC, timer PWM, I2C, SPI, UART, DAC"),
    ]
    out = {}
    for pid, stm in pin_map.items():
        core_name = stm[:2] + "_" + stm[2:]          # manual writes PA3, the core writes PA_3
        c = [x for x in caps.get(core_name, []) if x in SIGNAL_CAPS]
        note = notes.get(pid, "")
        if note == F410_NO_PWM and "pwm" in c:      # the manual says this pin has no timer on this board
            c.remove("pwm")
        entry = dict(caps=c, src=[0, 1, 2])
        if not c and not note:
            note = "The core lists no peripheral for this pin, so it is a plain GPIO here."
        if note:
            entry["note"] = note
        out[pid] = entry
    return dict(sources=srcs, pins=out)


# ------------------------------------------------------------------ the boards
def make_nucleo64(cid, name, key, pnum, chip, summary, specs, table, table_no, ds_url, ds_label, ds_used,
                  gotchas, manual_label_extra="", notes=None):
    check_digital_order(key, [table[f"D{i}"][0] for i in range(16)])
    caps = core_caps(key)
    pin_map = {pid: table[pid][0] for pid in table}
    pins = nucleo64_power_pins() + signal_pins(table)
    pins_at, parts_at, chip_xy = nucleo64_geometry()
    manual_label = f"ST UM1724 Rev 17, Nucleo-64 user manual, {table_no}" + manual_label_extra
    sources = [
        S(manual_label, UM64, f"Arduino connector pin names and STM32 pins ({table_no}), VIN range (7 to 12 V), "
          "board size (Figure 5), user button PC13, user LED on D13, USART2 virtual COM port (section 7.10)"),
        S(ds_label, ds_url, ds_used),
        S(f"STM32duino Arduino_Core_STM32 3.1.0, variant_NUCLEO_{key}.cpp",
          core_url(key, f"variant_NUCLEO_{key}.cpp"),
          "Dn to STM32 pin order (digitalPin list), LED_BUILTIN (PA5), USER_BTN (PC13), Serial on the ST-LINK VCP"),
        S("STM32duino Arduino_Core_STM32 3.1.0, PeripheralPins.c (from ST's CubeMX pin data)",
          core_url(key, "PeripheralPins.c"), "ADC, PWM, I2C, SPI, UART and DAC capabilities of each pin"),
    ]
    data = dict(
        name=name, category="board", summary=summary,
        interfaces=["GPIO", "PWM", "ADC", "I2C", "SPI", "UART"],
        specs=specs + [["Board", "70 x 82.5 mm (UM1724 Figure 5)"],
                       ["Headers", "Arduino Uno V3 pinout (CN5, CN6, CN8, CN9). ST morpho CN7 and CN10 are not listed as pins."]],
        pins=pins,
        parts=[part(k, v[6], v[6]) for k, v in parts_at.items()],
        gotchas=gotchas,
        sources=sources,
        code=dict(title="Blink the user LED and print over Serial", fqbn=FQBN64.format(pnum), libraries=[]),
        model_notes=("The outline (70 x 82.5 mm) and the connector columns come from UM1724 Figure 5: its dimension "
                     "labels give 10.87 mm from the board edge to the power and analog column and 48.26 mm between "
                     "the columns (19 x 2.54 mm), read to about 0.5 mm. Pin rows are 2.54 mm apart. The MCU, ST-LINK "
                     "chip, USB connector, buttons and user LED are placed by eye and are not to scale. The ST morpho "
                     "headers, solder bridges and mounting holes are not modelled. Every pin in component.json has "
                     "one anchor, on the outside of its header."),
        max_input_v=3.3, logic_v=3.3,
    )
    build = build_text(
        f"{name}: Arduino Uno V3 headers, MCU, ST-LINK and buttons. Units: mm, Z up. "
        "Outline and connector columns from UM1724 Figure 5; chips and switches approximate.",
        N64_FIG_OUTLINE, pins_at, parts_at, chip_xy)
    return cid, build, data, BLINK, pincaps(key, pin_map, caps, UM64, manual_label, notes or {})


def make_nucleo32(cid, name, key, pnum, summary, specs, table, ds_url, ds_label, ds_used, gotchas, notes):
    check_digital_order(key, [table[f"D{i}"][0] for i in range(14)])
    caps = core_caps(key)
    pin_map = {pid: table[pid][0] for pid in table}
    pins = nucleo32_power_pins() + signal_pins(
        table, uart_text="This is USART1. The ST-LINK virtual COM port that Serial uses is USART2, on PA2 and PA3 "
        "(the core's SERIAL_UART_INSTANCE 2; UM1956 lists PA2 as exclusive with VCP_TX).")
    parts_at = {k: (x, y, w, d, h, m, lbl) for k, (x, y, w, d, h, m, lbl) in N32_PARTS.items()}
    manual_label = "ST UM1956 Rev 6, Nucleo-32 user manual, Table 16 (Arduino Nano connectors)"
    sources = [
        S(manual_label, UM32, "Nano connector pin names and STM32 pins (Table 16), VIN range, board size "
          "(Figure 5: 18.54 x 50.29 mm), user LED LD3 on D13 (PB3), VCP pins"),
        S(ds_label, ds_url, ds_used),
        S("STM32duino Arduino_Core_STM32 3.1.0, variant_NUCLEO_L432KC.cpp",
          core_url(key, "variant_NUCLEO_L432KC.cpp"),
          "Dn to STM32 pin order, LED_BUILTIN (PB3), default I2C pins (PB7 SDA, PB6 SCL), serial instance"),
        S("STM32duino Arduino_Core_STM32 3.1.0, PeripheralPins.c (from ST's CubeMX pin data)",
          core_url(key, "PeripheralPins.c"), "ADC, PWM, I2C, SPI, UART capabilities of each pin"),
    ]
    data = dict(
        name=name, category="board", summary=summary,
        interfaces=["GPIO", "PWM", "ADC", "I2C", "SPI", "UART"],
        specs=specs + [["Board", "18.54 x 50.29 mm (UM1956 Figure 5), Arduino Nano footprint"],
                       ["Headers", "Arduino Nano pinout, two rows of 15 (CN3, CN4)"]],
        pins=pins,
        parts=[part(k, v[6], v[6]) for k, v in parts_at.items()],
        gotchas=gotchas,
        sources=sources,
        code=dict(title="Blink the user LED and print over Serial", fqbn=FQBN32.format(pnum), libraries=[]),
        model_notes=("Outline (18.54 x 50.29 mm) and the two 15-pin rows (2.54 mm pitch, 15.24 mm apart) come from "
                     "UM1956 Figure 5 and its dimension labels. The MCU, USB connector, button and LED are placed by "
                     "eye. Mounting and solder bridges are not modelled. Every pin in component.json has one anchor, "
                     "on the outside of its row."),
        max_input_v=3.3, logic_v=3.3,
    )
    build = build_text(
        f"{name}: Nano-format headers, MCU, USB and LEDs. Units: mm, Z up. "
        "Outline and rows from UM1956 Figure 5; chips and switches approximate.",
        N32_OUTLINE, N32_PINS, parts_at, (0.0, -6.4))
    return cid, build, data, BLINK, pincaps(key, pin_map, caps, UM32, manual_label, notes)


BOARDS = [
    make_nucleo64(
        "nucleo-f401re", "STM32 Nucleo-64 F401RE", "F401RE", "NUCLEO_F401RE", "STM32F401RET6",
        "ST's Nucleo-64 board with an STM32F401RE: an 84 MHz Cortex-M4 with 512 KB of flash, an on-board ST-LINK "
        "programmer and virtual COM port, and the Arduino Uno pin layout.",
        [["Microcontroller", "STM32F401RET6, Arm Cortex-M4 with FPU, up to 84 MHz (datasheet features)"],
         ["Memory", "512 KB flash, 96 KB SRAM (datasheet features)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 16)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        F4_TABLE, "Table 16", DS + "stm32f401re.pdf", "ST STM32F401xD/xE datasheet (STM32F401RE)",
        "core, clock, flash and SRAM; the I/O footnote on FT (5 V tolerant) pins",
        ["Every I/O here is 3.3 V logic, and this site uses 3.3 V as the limit. The F401 datasheet's FT footnote says FT "
         "pins are 5 V tolerant except in analog mode, so the analog inputs (A0 to A5) must stay at 3.3 V. Feed 3.3 V.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. Serial output goes that "
         "way. A module wired to them can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
    ),
    make_nucleo64(
        "nucleo-f411re", "STM32 Nucleo-64 F411RE", "F411RE", "NUCLEO_F411RE", "STM32F411RET6",
        "ST's Nucleo-64 board with an STM32F411RE: a 100 MHz Cortex-M4 with 512 KB of flash and 128 KB of RAM, an "
        "on-board ST-LINK programmer, and the Arduino Uno pin layout.",
        [["Microcontroller", "STM32F411RET6, Arm Cortex-M4 with FPU, up to 100 MHz (datasheet features)"],
         ["Memory", "512 KB flash, 128 KB SRAM (datasheet features)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 16)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        F4_TABLE, "Table 16", DS + "stm32f411ce.pdf", "ST STM32F411xC/xE datasheet (STM32F411RE)",
        "core, clock, flash and SRAM",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. A module wired to them "
         "can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
    ),
    make_nucleo64(
        "nucleo-f446re", "STM32 Nucleo-64 F446RE", "F446RE", "NUCLEO_F446RE", "STM32F446RET6",
        "ST's Nucleo-64 board with an STM32F446RE: a 180 MHz Cortex-M4 with 512 KB of flash and 128 KB of RAM, an "
        "on-board ST-LINK programmer, and the Arduino Uno pin layout.",
        [["Microcontroller", "STM32F446RET6, Arm Cortex-M4 with FPU, up to 180 MHz (datasheet features)"],
         ["Memory", "512 KB flash, 128 KB SRAM (datasheet features)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 19)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        F446_TABLE, "Table 19", DS + "stm32f446re.pdf", "ST STM32F446xC/xE datasheet (STM32F446RE)",
        "core, clock, flash and SRAM",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. A module wired to them "
         "can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
    ),
    make_nucleo64(
        "nucleo-f103rb", "STM32 Nucleo-64 F103RB", "F103RB", "NUCLEO_F103RB", "STM32F103RBT6",
        "ST's Nucleo-64 board with an STM32F103RB: a 72 MHz Cortex-M3 with 128 KB of flash and 20 KB of RAM, an "
        "on-board ST-LINK programmer, and the Arduino Uno pin layout.",
        [["Microcontroller", "STM32F103RBT6, Arm Cortex-M3, up to 72 MHz (datasheet features)"],
         ["Memory", "128 KB flash (xB density), 20 KB SRAM (datasheet features and device table)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 12)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        F103_TABLE, "Table 12", DS + "stm32f103rb.pdf", "ST STM32F103x8/xB datasheet (STM32F103RB)",
        "core, clock, flash, SRAM and the xB device density",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. A module wired to them "
         "can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
    ),
    make_nucleo64(
        "nucleo-l476rg", "STM32 Nucleo-64 L476RG", "L476RG", "NUCLEO_L476RG", "STM32L476RGT6",
        "ST's Nucleo-64 board with an STM32L476RG: an 80 MHz Cortex-M4 built for low power, with up to 1 MB of flash "
        "and 128 KB of RAM, an on-board ST-LINK programmer, and the Arduino Uno pin layout.",
        [["Microcontroller", "STM32L476RGT6, Arm Cortex-M4 with FPU, up to 80 MHz (datasheet features)"],
         ["Memory", "up to 1 MB flash, 128 KB SRAM (datasheet features)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 23)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        L476_TABLE, "Table 23", DS + "stm32l476rg.pdf", "ST STM32L476xx datasheet (STM32L476RG)",
        "core, clock, flash and SRAM",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. A module wired to them "
         "can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
    ),
    make_nucleo64(
        "nucleo-l053r8", "STM32 Nucleo-64 L053R8", "L053R8", "NUCLEO_L053R8", "STM32L053R8T6",
        "ST's Nucleo-64 board with an STM32L053R8: a low-power 32 MHz Cortex-M0+ with 64 KB of flash and 8 KB of RAM, "
        "an on-board ST-LINK programmer, and the Arduino Uno pin layout.",
        [["Microcontroller", "STM32L053R8T6, Arm Cortex-M0+, up to 32 MHz (datasheet features)"],
         ["Memory", "64 KB flash, 8 KB SRAM (datasheet features and device table)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 17)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        L053_TABLE, "Table 17", DS + "stm32l053r8.pdf", "ST STM32L053x6/x8 datasheet (STM32L053R8)",
        "core, clock, flash, SRAM and device density",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. A module wired to them "
         "can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
    ),
    make_nucleo64(
        "nucleo-f410rb", "STM32 Nucleo-64 F410RB", "F410RB", "NUCLEO_F410RB", "STM32F410RBT6",
        "ST's Nucleo-64 board with an STM32F410RB: a 100 MHz Cortex-M4 with 128 KB of flash and 32 KB of RAM, an on-board "
        "ST-LINK programmer, and the Arduino Uno pin layout. Five of its Arduino pins have no PWM.",
        [["Microcontroller", "STM32F410RBT6, Arm Cortex-M4 with FPU, up to 100 MHz (datasheet features)"],
         ["Memory", "128 KB flash, 32 KB SRAM (datasheet features)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 20)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        F410_TABLE, "Table 20", DS + "stm32f410rb.pdf", "ST STM32F410x8/xB datasheet (STM32F410RB)",
        "core, clock, flash and SRAM",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "D3, D5, D6, D9 and D10 have no PWM on this board: the manual's warning under Table 20 says the timer is not on "
         "those pins. Use D11 or the other PWM pins for analogWrite.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. A module wired to them "
         "can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
        notes={"D3": F410_NO_PWM, "D5": F410_NO_PWM, "D6": F410_NO_PWM, "D9": F410_NO_PWM, "D10": F410_NO_PWM},
    ),
    make_nucleo64(
        "nucleo-l452re", "STM32 Nucleo-64 L452RE", "L452RE", "NUCLEO_L452RE", "STM32L452RET6",
        "ST's Nucleo-64 board with an STM32L452RE: an ultra-low-power 80 MHz Cortex-M4 with 512 KB of flash and 160 KB "
        "of RAM, an on-board ST-LINK programmer, and the Arduino Uno pin layout.",
        [["Microcontroller", "STM32L452RET6, Arm Cortex-M4 with FPU, up to 80 MHz (datasheet features)"],
         ["Memory", "up to 512 KB flash, 160 KB SRAM (datasheet features)"],
         ["Logic level", "3.3 V (IOREF, UM1724 Table 22)"],
         ["Power in", "USB (ST-LINK), VIN 7 to 12 V, or E5V 5 V (UM1724)"],
         ["Debugger", "On-board ST-LINK/V2-1 with a virtual COM port (UM1724)"]],
        L452_TABLE, "Table 22", DS + "stm32l452re.pdf", "ST STM32L452xx datasheet (STM32L452RE)",
        "core, clock, flash and SRAM",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "D0 and D1 are USART2, which the ST-LINK chip carries to the PC as a virtual COM port. A module wired to them "
         "can block uploads.",
         "A4 and A5 are the analog pins PC1 and PC0 by default. They become I2C (PB9, PB8) only after the solder bridges "
         "change (UM1724 footnote 1).",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB or E5V; do not feed a second supply into it."],
    ),
    make_nucleo32(
        "nucleo-l432kc", "STM32 Nucleo-32 L432KC", "L432KC", "NUCLEO_L432KC",
        "ST's Nucleo-32 board with an STM32L432KC: an 80 MHz Cortex-M4 with 256 KB of flash and 64 KB of SRAM, in a "
        "small Arduino Nano footprint with an on-board ST-LINK programmer.",
        [["Microcontroller", "STM32L432KCU6, Arm Cortex-M4 with FPU, up to 80 MHz (datasheet features)"],
         ["Memory", "up to 256 KB flash, 64 KB SRAM (datasheet features)"],
         ["Logic level", "3.3 V (UM1956 Table 16, +3V3 pin)"],
         ["Power in", "USB (ST-LINK Micro-AB), VIN 7 to 12 V, or +5 V (UM1956)"],
         ["Debugger", "On-board ST-LINK with a virtual COM port (UM1956)"]],
        L432_TABLE, DS + "stm32l432kc.pdf", "ST STM32L432KB/KC datasheet (STM32L432KC)",
        "core, clock, flash and SRAM",
        ["Every I/O here is 3.3 V logic. Feed 3.3 V signals; this site uses 3.3 V as the limit.",
         "A7 is PA2, which the ST-LINK virtual COM port uses for transmit. The manual says PA2 is exclusive with VCP_TX, "
         "so A7 and the virtual COM port cannot both use PA2 at once.",
         "D7 and D8 share the 32 kHz oscillator pins (PC14, PC15). The manual lists them as shared with OSC32.",
         "VIN takes 7 to 12 V. The 5V pin is an output from USB; do not feed a second supply into it."],
        {"D7": "The manual says this pin is shared with OSC32_IN; the core lists no peripheral for it.",
         "D8": "The manual says this pin is shared with OSC32_OUT; the core lists no peripheral for it."},
    ),
]

if __name__ == "__main__":
    for cid, build, data, sketch, caps in BOARDS:
        emit(cid, build, data, "blink_led", sketch)
        (COMP / cid / "pincaps.json").write_text(
            __import__("json").dumps(caps, indent=1, ensure_ascii=False), encoding="utf-8")
        print("wrote", cid)
