"""Batch: DFRobot boards and modules (round 3, group dfrobot-waveshare).

Facts come from the DFRobot wiki pages (pinout tables, specs, module sizes), the DFRobot manual and dimension
drawings downloaded as PDFs or PNGs (pin names and pad positions read from the drawings), and the DFRobot
DFPlayer library on GitHub (exact Library Manager name from library.properties). Pad positions are read from
the drawings to within about 0.3 mm. Module housings and chips are simplified boxes placed by eye.

    python tools/gen/batch_dfrobot_1.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.dfrobot.com/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BLACK = "(0.02, 0.02, 0.025)"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def U(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def pad_code(pads, bt="BT"):
    """pads: (pin id, x, y, anchor x, anchor y). A gold pad and the pin anchor for each."""
    out = []
    for pid, x, y, ax, ay in pads:
        out.append(f'kit.cyl("pad", 0.6, 0.04, {x}, {y}, {bt}, P["gold"], 20)')
        out.append(f'kit.pin_anchor("{pid}", {ax}, {ay}, {bt} + 0.8)')
    return "\n".join(out)


# ================================================================ 1. FireBeetle ESP32 (DFR0478)
FB_LEFT = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "CLK", "SD0", "SD1", "CMD", "GND", "AREF", "3V3", "VCC"]
FB_RIGHT = ["A0", "A1", "A2", "A3", "A4", "NC", "IO0", "SCK", "MOSI", "MISO", "SDA", "SCL", "BCLK", "MCLK", "DO", "DI", "LRCK", "EN"]
FB_Y0, FB_PITCH = 21.59, 2.54
fb_pads = []
for i, pid in enumerate(FB_LEFT):
    y = FB_Y0 - i * FB_PITCH
    fb_pads.append((pid, -12.7, round(y, 2), -16.2, round(y, 2)))
for i, pid in enumerate(FB_RIGHT):
    y = FB_Y0 - i * FB_PITCH
    fb_pads.append((pid, 12.7, round(y, 2), 16.2, round(y, 2)))

FB_BUILD = f'''
"""DFRobot FireBeetle ESP32 (DFR0478). Units: mm. Z up, board bottom at z=0, module side facing up.
Board 29 x 58 mm and 1.6 mm thick, mounting holes 24 x 53 mm apart, and two rows of 18 pads 25.4 mm apart at
2.54 mm pitch: all from the manual's dimension drawing. Pad order is read from the manual's top-view pinout picture
(USB at the bottom). The ESP32-WROOM-32 can, the USB connector, the battery connector and the RST button are
simplified boxes placed by eye from the same picture."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(29.0, 58.0, BT, {BLACK}, holes=[(12.0, 26.5), (-12.0, 26.5), (12.0, -26.5), (-12.0, -26.5)], hole_r=1.55)
kit.box("module_can", 18.0, 25.5, 3.1, 0.5, 15.8, BT, kit.mat("esp_can", (0.72, 0.73, 0.75), 1, .35), 0.1)
fam.chip_text("ESP32-WROOM-32", 1.1, 0.5, 15.8, BT + 3.12, 1.5708)
kit.box("usb", 7.5, 6.0, 3.2, 4.2, -25.0, BT, P["steel"], 0.6)
kit.box("battery_jst", 7.5, 5.5, 5.0, -5.2, -25.5, BT, P["white"], 0.3)
kit.box("rst_btn", 4.0, 4.0, 2.5, 0.4, -9.3, BT, P["steel"], 0.2)
{pad_code(fb_pads)}
kit.part_anchor("module", 0.5, 15.8, BT + 5.0)
kit.part_anchor("usb", 4.2, -25.0, BT + 4.5)
kit.part_anchor("battery", -5.2, -25.5, BT + 6.0)
kit.part_anchor("reset", 0.4, -9.3, BT + 3.5)
kit.export()
'''

FB_PINS = [
    P_("D0", "D0 (RX)", "uart", "Arduino D0 and the RX of Serial (manual: IO3/RXD, the ESP32's UART0 receive)."),
    P_("D1", "D1 (TX)", "uart", "Arduino D1 and the TX of Serial (manual: IO1/TXD, the ESP32's UART0 transmit)."),
    P_("D2", "D2", "gpio", "Arduino D2, GPIO25 (manual: IO25/D2). Digital I/O and PWM."),
    P_("D3", "D3", "gpio", "Arduino D3, GPIO26 (manual: IO26/D3). Digital I/O and PWM."),
    P_("D4", "D4", "gpio", "Arduino D4, GPIO27 (manual: IO27/D4). Digital I/O and PWM."),
    P_("D5", "D5", "gpio", "Arduino D5, GPIO9. The pinout picture labels this pad SD2, a flash data line. Avoid it in new designs."),
    P_("D6", "D6", "gpio", "Arduino D6, GPIO10. The pinout picture labels this pad SD3, a flash data line. The manual's text says IO9 for D6, which is a typo: the picture says IO10."),
    P_("D7", "D7", "gpio", "Arduino D7, GPIO13 (manual: IO13/D7). Digital I/O and PWM."),
    P_("D8", "D8", "strap", "Arduino D8, GPIO5 (manual: IO5/D8). Digital I/O and PWM. Strapping pin (ESP32 datasheet): keep external loads off it during power-up."),
    P_("D9", "D9", "strap", "Arduino D9, GPIO2 (manual: IO2/D9). The manual gives LED_BUILTIN as D9. Strapping pin (ESP32 datasheet): keep external loads off it during power-up."),
    P_("CLK", "CLK", "flash", "Flash clock, GPIO6 (manual: CLK). Used by the module's flash; do not wire to it."),
    P_("SD0", "SD0", "flash", "Flash data line 0, GPIO7 (manual: SD0). Used by the module's flash; do not wire to it."),
    P_("SD1", "SD1", "flash", "Flash data line 1, GPIO8 (manual: SD1). Used by the module's flash; do not wire to it."),
    P_("CMD", "CMD", "flash", "Flash command line, GPIO11 (manual: CMD). Used by the module's flash; do not wire to it."),
    P_("GND", "GND", "gnd", "Ground (manual: GND)."),
    P_("AREF", "AREF", "nc", "The manual says to leave AREF unconnected (manual: 'here connect to NC')."),
    P_("3V3", "3V3", "power", "3.3 V output, up to 600 mA (manual). Do not feed 5 V into this pad.", volts=3.3),
    P_("VCC", "VCC", "power", "Battery and USB rail (manual): 5 V from USB, 3.7 V from the lithium battery.", volts=5.0),
    P_("A0", "A0", "analog", "Arduino A0, ADC on GPIO36 (manual: IO36/A0). The pinout picture also labels it SENSOR_VP."),
    P_("A1", "A1", "analog", "Arduino A1, ADC on GPIO39 (manual: IO39/A1). The pinout picture also labels it SENSOR_VN."),
    P_("A2", "A2", "analog", "Arduino A2, ADC on GPIO34 (manual: IO34/A2)."),
    P_("A3", "A3", "analog", "Arduino A3, ADC on GPIO35 (manual: IO35/A3)."),
    P_("A4", "A4", "analog", "Arduino A4, ADC on GPIO15 (manual: IO15/A4). Strapping pin (ESP32 datasheet, MTDO)."),
    P_("NC", "NC", "nc", "Not connected (manual: NC)."),
    P_("IO0", "IO0", "strap", "GPIO0, a digital pin (manual: IO0, digital interface). Strapping pin: holding it low at reset enters download mode (ESP32 datasheet)."),
    P_("SCK", "SCK", "gpio", "SPI clock, GPIO18 (manual: SCK)."),
    P_("MOSI", "MOSI", "gpio", "SPI data out, GPIO23 (manual: MOSI)."),
    P_("MISO", "MISO", "gpio", "SPI data in, GPIO19 (manual: MISO)."),
    P_("SDA", "SDA", "gpio", "I2C data, GPIO21 (manual: SDA)."),
    P_("SCL", "SCL", "gpio", "I2C clock, GPIO22 (manual: SCL)."),
    P_("BCLK", "BCLK", "gpio", "I2S bit clock, GPIO14 (manual: BCLK)."),
    P_("MCLK", "MCLK", "strap", "I2S master clock, GPIO12 (manual: MCLK). Strapping pin (ESP32 datasheet, MTDI): keep it low at reset."),
    P_("DO", "DO", "gpio", "I2S data out, GPIO4 (manual: DO)."),
    P_("DI", "DI", "gpio", "I2S data in, GPIO16 (manual: DI)."),
    P_("LRCK", "LRCK", "gpio", "I2S word select, GPIO17 (manual: LRCK)."),
    P_("EN", "EN (RST)", "ctl", "Reset input. The pinout picture labels this pad RST and EN. Pulling it low resets the chip."),
]

FB_DATA = dict(
    name="DFRobot FireBeetle ESP32 (DFR0478)", category="board",
    summary="A Wi-Fi and Bluetooth ESP32 board in the FireBeetle form: 36 pads on two rows, a battery charger and an Arduino-style D0 to D9 pin map.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "I2S", "PWM"], camera=CAM,
    specs=[["Module", "ESP32-WROOM-32 (manual pinout picture)"],
           ["Logic level", "3.3 V"],
           ["Power in", "USB, or a 3.7 V lithium battery on the battery connector (manual)"],
           ["3V3 output", "up to 600 mA (manual)"],
           ["Charging", "onboard lithium battery charging (manual)"],
           ["Board", "29 x 58 mm, 1.6 mm thick, 25.4 mm between the two pad rows (manual)"],
           ["Temperature", "-40 to +85 C (manual)"]],
    pins=FB_PINS,
    parts=[part("module", "ESP32-WROOM-32 module", "The ESP32 processor with Wi-Fi and Bluetooth, and its flash, in one shielded can. The flash uses the pads labelled CLK, SD0, SD1 and CMD."),
           part("usb", "USB connector", "Powers the board and carries the program upload and the serial link."),
           part("battery", "Battery connector", "Lithium battery input. The onboard charger uses it (manual: charging from the battery connector)."),
           part("reset", "RST button", "Resets the board when pressed.")],
    gotchas=["D5 and D6 are GPIO9 and GPIO10. The pinout picture labels them SD2 and SD3, the flash data lines, so avoid them.",
             "The manual's text says D6 is IO9, but its pinout picture says IO10. Trust the picture and the GPIO numbers next to it.",
             "CLK, SD0, SD1 and CMD are the flash interface, not free pins. Leave them alone.",
             "3V3 can give 600 mA at most (manual). VCC is 5 V on USB and 3.7 V on the battery (manual), so a module wired to VCC sees a voltage that changes with the power source."],
    model_notes="Board size, hole spacing, hole diameter, pad pitch and the 25.4 mm distance between pad rows are from the manual's dimension drawing. The pad order is read from the manual's top-view pinout picture (USB at the bottom). The module can, USB connector, battery connector and RST button are simplified boxes placed by eye from the same picture. The manual's text gives D6 as IO9 but its picture gives IO10; the picture is used.",
    sources=[S("DFRobot FireBeetle ESP32 (DFR0478) wiki", WIKI + "dfr0478/", "product page: pinout summary, 29 x 58 mm size"),
             S("FireBeetle Board-ESP32 user manual (PDF)", "https://dfimg.dfrobot.com/wiki/19339/DFR0478_firebeetle-esp32-board_datasheet_v1.0.pdf", "pin names, GPIO mapping, pinout picture (top view), 3V3 600 mA, VCC rule, board dimensions"),
             S("FireBeetle Board-ESP32 dimension drawing (PNG)", "https://dfimg.dfrobot.com/wiki/19339/DFR0478_firebeetle-esp32-board_dimension_v1.0.png", "pad rows, 25.4 mm between rows, mounting holes, 24 x 53 mm spacing")],
    code=dict(title="Blink the LED on D9", fqbn="esp32:esp32:firebeetle32", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
FB_SKETCH = """
// Blink the onboard LED once a second. The FireBeetle manual gives LED_BUILTIN as D9 (GPIO2).
#define LED_PIN D9

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
"""
emit("dfrobot-firebeetle-esp32", FB_BUILD, FB_DATA, "blink_d9", FB_SKETCH)


# ================================================================ 2. Beetle ESP32-C3 (DFR0868)
BC_LEFT = ["GND_1", "3V3", "IO0", "IO1", "IO4", "IO6", "IO5", "IO7"]
BC_RIGHT = ["BAT", "GND_2", "VIN", "IO20", "IO21", "IO8", "IO9", "IO2"]
bc_pads = []
for i, pid in enumerate(BC_LEFT):
    y = round(9.85 - i * 2.54, 2)
    bc_pads.append((pid, -8.85, y, -11.5, y))
for i, pid in enumerate(BC_RIGHT):
    y = round(9.85 - i * 2.54, 2)
    bc_pads.append((pid, 8.85, y, 11.5, y))

BC_BUILD = f'''
"""DFRobot Beetle ESP32-C3 (DFR0868). Units: mm. Z up, board bottom at z=0, module side facing up, USB at the top (+Y).
Board 20.5 x 25 mm and 1.0 mm thick (dimension drawing). Pad positions are from the same drawing (8 pads a side,
2.54 mm pitch). The ESP32-C3 module outline (13.2 x 16.6 mm), the USB-C port and the two buttons are simplified
boxes placed by eye from the drawing. The drawing does not say which button is BOOT and which is RST."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.0
kit.box("pcb", 20.5, 25.0, BT, 0, 0, 0, kit.mat("pcb_beetle_c3", {BLACK}, 0, .5), 0.0)
kit.box("esp32c3_module", 13.2, 16.6, 2.5, 0, -4.15, BT, kit.mat("esp_can_c3", (0.72, 0.73, 0.75), 1, .35), 0.1)
fam.chip_text("ESP32-C3", 1.0, 0, -4.15, BT + 2.51, 1.5708)
kit.box("usb_c", 8.6, 4.5, 3.2, 0, 11.75, BT, P["steel"], 0.8)
kit.cyl("button_a", 1.0, 1.5, 6.2, 10.8, BT, P["steel"], 16)
kit.cyl("button_b", 1.0, 1.5, 6.2, 8.3, BT, P["steel"], 16)
{pad_code(bc_pads)}
kit.part_anchor("module", 0, -4.15, BT + 4.0)
kit.part_anchor("usb", 0, 11.75, BT + 3.5)
kit.part_anchor("button_a", 6.2, 10.8, BT + 2.5)
kit.part_anchor("button_b", 6.2, 8.3, BT + 2.5)
kit.export()
'''

BC_PINS = [
    P_("GND_1", "GND", "gnd", "Ground (drawing: GND, top left)."),
    P_("3V3", "3V3", "power", "3.3 V output (wiki: operating voltage 3.3 V, 3V3 is the stable output).", volts=3.3),
    P_("IO0", "GPIO0", "analog", "Pad labelled 0, GPIO0 (ADC1 channel 0, datasheet GPIO table)."),
    P_("IO1", "GPIO1", "analog", "Pad labelled 1, GPIO1 (ADC1 channel 1, datasheet GPIO table)."),
    P_("IO4", "GPIO4", "analog", "Pad labelled 4, GPIO4 (ADC1 channel 4, also a JTAG pin, datasheet GPIO table)."),
    P_("IO6", "GPIO6", "gpio", "Pad labelled 6, GPIO6 (FSPICLK, datasheet GPIO table)."),
    P_("IO5", "GPIO5", "analog", "Pad labelled 5, GPIO5 (ADC2 channel 0, datasheet GPIO table)."),
    P_("IO7", "GPIO7", "gpio", "Pad labelled 7, GPIO7 (FSPID, datasheet GPIO table)."),
    P_("BAT", "BAT", "power", "Battery pad (wiki: battery access port). The onboard TP4057 charger charges one lithium cell at up to 400 mA (wiki). The wiki gives no battery range; 3.0 to 4.2 V is the usual single-cell range, so check your cell.", accepts=[3.0, 4.2]),
    P_("GND_2", "GND", "gnd", "Ground (drawing: GND, right side)."),
    P_("VIN", "VIN", "power", "5 V power input (wiki pin table: VIN, 5 V power input).", volts=5.0),
    P_("IO20", "GPIO20", "uart", "Pad labelled 20, GPIO20. The datasheet GPIO table lists it as U0RXD (UART0 receive)."),
    P_("IO21", "GPIO21", "uart", "Pad labelled 21, GPIO21. The datasheet GPIO table lists it as U0TXD (UART0 transmit)."),
    P_("IO8", "GPIO8", "strap", "Pad labelled 8, GPIO8. A strapping pin: it sets the boot mode at reset (datasheet strapping section)."),
    P_("IO9", "GPIO9", "strap", "Pad labelled 9, GPIO9. The BOOT button is on this pin. A strapping pin with an internal pull-up (datasheet)."),
    P_("IO2", "GPIO2", "strap", "Pad labelled 2, GPIO2 (ADC1 channel 2). A strapping pin: it sets the boot mode at reset (datasheet strapping section)."),
]

BC_DATA = dict(
    name="DFRobot Beetle ESP32-C3 (DFR0868)", category="board",
    summary="A small ESP32-C3 Wi-Fi and Bluetooth board with a USB-C port, a single-cell lithium charger and 16 pads on two rows.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC"], camera=CAM,
    specs=[["Processor", "ESP32-C3, 32-bit RISC-V single core, up to 160 MHz (wiki)"],
           ["Memory", "400 KB SRAM, 4 MB flash (wiki)"],
           ["Wireless", "Wi-Fi 802.11 b/g/n and Bluetooth 5 (wiki)"],
           ["Logic level", "3.3 V (wiki)"],
           ["Power in", "USB-C 5 V (wiki), VIN 5 V (wiki pin table), or a lithium cell on BAT"],
           ["Charger", "TP4057, up to 400 mA (wiki)"],
           ["Board", "20.5 x 25 mm, 1.0 mm thick (dimension drawing)"],
           ["Temperature", "-10 to +60 C (wiki)"]],
    pins=BC_PINS,
    parts=[part("module", "ESP32-C3 module", "The processor, Wi-Fi and Bluetooth radio, and flash in one module. The drawing shows it at about 13.2 x 16.6 mm."),
           part("usb", "USB-C port", "Type-C connector for 5 V power, program upload and serial (wiki: Type-C USB CDC)."),
           part("button_a", "Push button (BOOT or RST)", "One of the two tactile buttons on the board. The drawing does not say which is BOOT (GPIO9) and which is RST."),
           part("button_b", "Push button (BOOT or RST)", "The other tactile button. The wiki names one BOOT and one RST.")],
    gotchas=["GPIO2, GPIO8 and GPIO9 are strapping pins (datasheet). They set the boot mode when the chip resets, so a sensor that pulls one of them at power-up can stop the board from booting.",
             "GPIO9 is the BOOT button and has an internal pull-up (datasheet). Holding it low at reset puts the chip in download mode.",
             "The onboard LED is on GPIO10 (wiki: LED/10). It is not one of the pads, so the blink sketch uses the number directly.",
             "The charger only handles one lithium cell at up to 400 mA (wiki). A battery that is not connected makes the charge LED blink (wiki)."],
    model_notes="Board size (20.5 x 25 mm), thickness (1.0 mm) and the 2.54 mm pad positions in two columns of eight are from the DFRobot dimension drawing. Pad labels are the drawing's (GPIO numbers). The ESP32-C3 module outline is measured from the drawing (about 13.2 x 16.6 mm). The USB-C port and the two buttons are simplified boxes placed by eye. The drawing does not say which button is BOOT and which is RST, so the parts are not named by function. The battery voltage limits in the BAT pin are the usual single-cell range, not a wiki number.",
    sources=[S("DFRobot Beetle ESP32-C3 (DFR0868) wiki", WIKI + "dfr0868/", "specs (20.5 x 25 mm, 3.3 V logic, 400 mA charger), LED on GPIO10, BOOT on GPIO9, VIN and BAT descriptions"),
             S("Beetle ESP32-C3 dimension drawing (PDF)", "https://dfimg.dfrobot.com/wiki/22768/DFR0868_beetle-esp32-c3_dimension_V1.0.pdf", "board size, pad rows and labels, thickness 1.0 mm, module outline"),
             S("Beetle ESP32-C3 datasheet (PDF)", "https://dfimg.dfrobot.com/wiki/22768/DFR0868_beetle-esp32-c3_datasheet_V1.0.pdf", "GPIO function table (ADC, UART0, JTAG), strapping pins GPIO2, GPIO8, GPIO9")],
    code=dict(title="Blink the onboard LED (GPIO10)", fqbn="esp32:esp32:dfrobot_beetle_esp32c3", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
BC_SKETCH = """
// Blink the onboard LED once a second. The Beetle ESP32-C3 wiki gives the LED pin as GPIO10 (LED/10).
const int LED_PIN = 10;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
"""
emit("dfrobot-beetle-esp32-c3", BC_BUILD, BC_DATA, "blink_led10", BC_SKETCH)


# ================================================================ 3. DFPlayer Mini (DFR0299)
DP_LEFT = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
DP_RIGHT = ["P16", "P15", "P14", "P13", "P12", "P11", "P10", "P9"]
dp_pads = []
for i, pid in enumerate(DP_LEFT):
    y = round(9.06 - i * 2.54, 2)
    dp_pads.append((pid, -9.1, y, -12.1, y))
for i, pid in enumerate(DP_RIGHT):
    y = round(9.06 - i * 2.54, 2)
    dp_pads.append((pid, 9.0, y, 12.0, y))

DP_BUILD = f'''
"""DFRobot DFPlayer Mini MP3 module (DFR0299). Units: mm. Z up, board bottom at z=0, component side facing up.
Board 20.32 x 20.32 mm (dimension drawing and wiki). Pads: 8 on the left (pins 1 to 8, top to bottom) and 8 on the
right (pins 16 to 9, top to bottom), 2.54 mm pitch. Pin names are read from the DFRobot PCB dimension drawing.
The main chip is a placeholder box: the drawing shows its outline but does not name it."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 20.32, 20.32, BT, 0, 0, 0, kit.mat("pcb_dfplayer", {BLACK}, 0, .5), 0.0)
kit.box("main_chip", 8.0, 8.0, 1.2, 0, -1.5, BT, P["ic"], 0.05)
fam.chip_text("DFPlayer Mini", 1.2, 0, 6.0, BT + 0.01)
{pad_code(dp_pads)}
kit.part_anchor("chip", 0, -1.5, BT + 2.5)
kit.part_anchor("speaker_pads", -9.1, -6.2, BT + 1.0)
kit.export()
'''

DP_PINS = [
    P_("P1", "VCC", "power", "Power, 3.2 to 5 V (wiki: working voltage DC 3.2 to 5 V).", accepts=[3.2, 5.0]),
    P_("P2", "RX", "sig_in", "Serial input from the MCU's TX (9600 bps, wiki). The wiki FAQ says to put a 1 kOhm resistor between the MCU TX and this pin.", drives_v=0),
    P_("P3", "TX", "sig_out", "Serial output to the MCU's RX (9600 bps). The module runs at about 3.3 V logic (wiki FAQ).", drives_v=3.3),
    P_("P4", "DAC_R", "sig_out", "Right audio output (line level, drawing: DAC_R). Not a logic pin: wire it to an amplifier, not to a GPIO.", drives_v=0),
    P_("P5", "DAC_L", "sig_out", "Left audio output (line level, drawing: DAC_L). Not a logic pin: wire it to an amplifier, not to a GPIO.", drives_v=0),
    P_("P6", "SPK2", "lead", "Speaker output, one side (drawing: SPK2). The speaker goes across SPK1 and SPK2."),
    P_("P7", "GND", "gnd", "Ground (drawing: GND)."),
    P_("P8", "SPK1", "lead", "Speaker output, the other side (drawing: SPK1)."),
    P_("P16", "GPIO1", "io", "General I/O 1 (drawing: GPIO1). The wiki's I/O mode uses the IO pins for buttons."),
    P_("P15", "USB-", "io", "USB data minus (drawing: USB-). The wiki does not describe this port; this entry does not use it."),
    P_("P14", "USB+", "io", "USB data plus (drawing: USB+). The wiki does not describe this port; this entry does not use it."),
    P_("P13", "ADKEY2", "analog", "Analog input for the AD key mode (drawing: ADKEY2; wiki: 2 AD ports for keys)."),
    P_("P12", "IO3", "io", "General I/O 3 (drawing: IO3). The wiki's I/O mode uses it for a button."),
    P_("P11", "IO2", "io", "General I/O 2 (drawing: IO2). The wiki's I/O mode uses it for a button."),
    P_("P10", "GND", "gnd", "Ground (drawing: GND, second ground pad)."),
    P_("P9", "IO1", "io", "General I/O 1 (drawing: IO1). The wiki's I/O mode uses it for a button."),
]

DP_DATA = dict(
    name="DFRobot DFPlayer Mini MP3 module (DFR0299)", category="module",
    summary="A small MP3 player module that plays files from a microSD card over a serial link, with a speaker output for a small speaker.",
    interfaces=["UART", "Analog"], camera=CAM,
    specs=[["Supply", "3.2 to 5 V (wiki)"],
           ["Storage", "microSD (TF) card, FAT16 or FAT32, up to 32 GB (wiki)"],
           ["Volume", "30 levels (wiki)"],
           ["Serial", "9600 bps, 8 data bits, no parity, no flow control (wiki)"],
           ["DAC output", "24-bit, 90 dB dynamic range (wiki)"],
           ["Board", "20 x 20 mm, 20 g (wiki)"]],
    pins=DP_PINS,
    parts=[part("chip", "Main chip", "The module's audio decoder and controller. The drawing shows its outline but does not name it; the model shows it as a box."),
           part("speaker_pads", "Speaker pads", "The two SPK pads on the edge, which the speaker is soldered or clipped to.")],
    gotchas=["Put a 1 kOhm resistor between the MCU's TX and the module's RX (wiki FAQ). The module runs at about 3.3 V logic, and the resistor helps with level and noise (wiki FAQ).",
             "The serial link runs at 9600 bps (wiki). Use SoftwareSerial on an Uno, or a hardware UART on a 3.3 V board.",
             "Only FAT16 and FAT32 cards up to 32 GB work (wiki). Each folder holds up to 255 songs (wiki).",
             "DAC_L and DAC_R are line-level audio outputs. Do not connect them to a GPIO pin or to a speaker directly without an amplifier."],
    model_notes="Board size (20.32 x 20.32 mm) and pad positions (2.54 mm pitch, two columns of eight) are from DFRobot's PCB dimension drawing, which also gives the pin names. The wiki's module size (20 x 20 mm) matches. The main chip is a simplified box placed by eye: the drawing shows its outline but does not name it. The microSD slot is not drawn because its position is not given in the sources used.",
    sources=[S("DFRobot DFPlayer Mini (DFR0299) wiki", WIKI + "dfr0299/", "specs (3.2 to 5 V, 20 x 20 mm, 9600 bps serial, FAT16/32, 32 GB, 255 songs per folder), 1 kOhm RX resistor FAQ, 3.3 V logic note"),
             S("DFPlayer Mini dimension drawing (JPG)", "https://dfimg.dfrobot.com/wiki/20532/DFR0299_mp3-player-module_dimension_v1.1.jpg", "pad order and names on both columns, 20.32 mm board size, 2.54 mm pad pitch"),
             S("DFPlayer Mini datasheet (PDF)", "https://dfimg.dfrobot.com/wiki/20532/DFR0299_mp3-player-module_datasheet_V1.0.pdf", "module datasheet (mostly images; cross-check only)"),
             S("DFRobotDFPlayerMini library: library.properties", "https://raw.githubusercontent.com/DFRobot/DFRobotDFPlayerMini/master/library.properties", "Library Manager name (name=DFRobotDFPlayerMini) and the begin/play/volume calls used in the sketch")],
    code=dict(title="Play track 1 from the SD card", fqbn="arduino:avr:uno", libraries=["DFRobotDFPlayerMini"]),
    wiring=[U("P1", "5V"), U("P7", "GND_1"), U("P2", "D11", via="1 kOhm"), U("P3", "D10")],
)
DP_SKETCH = """
// Play track 1 from the microSD card, at volume 15 of 30. The DFRobotDFPlayerMini library provides the calls.
// Wiring (Uno): DFPlayer RX (pin 2) <- D11 through 1 kOhm, DFPlayer TX (pin 3) -> D10,
// DFPlayer VCC (pin 1) -> 5V, DFPlayer GND (pin 7) -> GND. Speaker across SPK1 (pin 8) and SPK2 (pin 6).
#include <SoftwareSerial.h>
#include <DFRobotDFPlayerMini.h>

SoftwareSerial mySerial(10, 11);  // RX (from the module's TX), TX (to the module's RX)
DFRobotDFPlayerMini player;

void setup() {
  Serial.begin(9600);
  mySerial.begin(9600);
  if (!player.begin(mySerial)) {
    Serial.println("DFPlayer not found: check the wiring and the microSD card");
    while (true) {
    }
  }
  player.volume(15);
  player.play(1);
}

void loop() {
}
"""
emit("dfrobot-dfplayer-mini", DP_BUILD, DP_DATA, "play_track1", DP_SKETCH)


# ================================================================ 4. Gravity analog TDS meter (SEN0244)
TDS_BUILD = f'''
"""DFRobot Gravity analog TDS meter (SEN0244). Units: mm. Z up, board bottom at z=0, component side facing up.
Board 42 x 32 mm (wiki and the layout drawing), mounting holes 35 x 25 mm apart, about 3.2 mm diameter. The three
Gravity pads (GND, VCC, A) and the two probe pins are read from DFRobot's layout drawing, which labels the connector
'- + A'. The probe connector housing, the two chips and the connector housing are simplified boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, {BLACK}, holes=[(17.5, 12.5), (-17.5, 12.5), (17.5, -12.5), (-17.5, -12.5)], hole_r=1.6)
kit.box("ph_housing", 7.5, 7.0, 5.0, 17.0, 0.0, BT, P["white"], 0.2)
kit.box("probe_housing", 7.0, 10.0, 6.0, -16.9, 0.2, BT, P["white"], 0.3)
kit.box("chip_a", 3.2, 8.6, 2.0, -4.2, -1.3, BT, P["ic"], 0.05)
kit.box("chip_b", 3.2, 8.6, 2.0, 4.4, -1.7, BT, P["ic"], 0.05)
fam.chip_text("TDS", 1.2, 0, 10.5, BT + 0.01)
kit.cyl("pad", 0.6, 0.04, 14.3, 2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 14.3, 0.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 14.3, -2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -12.5, 1.3, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -12.5, -1.3, BT, P["gold"], 20)
kit.pin_anchor("GND", 22.5, 2.0, BT + 0.8)
kit.pin_anchor("VCC", 22.5, 0.0, BT + 0.8)
kit.pin_anchor("A", 22.5, -2.0, BT + 0.8)
kit.pin_anchor("PROBE1", -21.5, 1.3, BT + 0.8)
kit.pin_anchor("PROBE2", -21.5, -1.3, BT + 0.8)
kit.part_anchor("gravity_connector", 17.0, 0.0, BT + 3.5)
kit.part_anchor("probe_connector", -16.9, 0.2, BT + 4.0)
kit.part_anchor("chips", 0.0, -1.5, BT + 2.5)
kit.export()
'''

TDS_PINS = [
    P_("GND", "-", "gnd", "Ground (wiki: 1 '-' power GND, 0 V). The first pad of the three-pin connector."),
    P_("VCC", "+", "power", "Power, 3.3 to 5.5 V (wiki: input voltage 3.3 to 5.5 V).", accepts=[3.3, 5.5]),
    P_("A", "A", "sig_out", "Analog output, 0 to 2.3 V (wiki: output voltage 0 to 2.3 V). It is the TDS reading as a voltage.", drives_v=2.3),
    P_("PROBE1", "TDS 1", "lead", "One pin of the two-pin probe connector (XH2.54-2P, wiki). Connect one needle of the probe here."),
    P_("PROBE2", "TDS 2", "lead", "The other pin of the two-pin probe connector (XH2.54-2P, wiki). Connect the other needle here."),
]

TDS_DATA = dict(
    name="DFRobot Gravity analog TDS meter (SEN0244)", category="sensor",
    summary="A signal board for a two-needle TDS probe. It turns the probe reading into an analog voltage from 0 to 2.3 V.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply", "3.3 to 5.5 V (wiki)"],
           ["Output", "0 to 2.3 V analog (wiki)"],
           ["Measuring range", "0 to 1000 ppm TDS (wiki)"],
           ["Accuracy", "plus or minus 10 % of full scale at 25 C (wiki)"],
           ["Connector", "Gravity PH2.0-3P, probe XH2.54-2P (wiki)"],
           ["Probe", "waterproof, 2 needles, 83 cm cable (wiki)"],
           ["Board", "42 x 32 mm (wiki and layout drawing)"]],
    pins=TDS_PINS,
    parts=[part("gravity_connector", "Gravity 3-pin connector", "The three-pin connector: - (GND), + (VCC) and A (analog output), read from the layout drawing."),
           part("probe_connector", "Probe connector (XH2.54-2P)", "The two-pin connector for the TDS probe. The probe's two needles go in here."),
           part("chips", "Signal conditioning chips", "Two integrated circuits that amplify and condition the probe signal. The layout drawing does not name them.")],
    gotchas=["The output is 0 to 2.3 V, so a 3.3 V or 5 V board reads it directly. The sketch prints volts, not ppm.",
             "The wiki has step-by-step calibration procedures. Calibrate against a solution of known value before you trust the numbers.",
             "The probe connector takes two needles, and the probe is waterproof with an 83 cm cable (wiki). Keep the board itself dry."],
    model_notes="Board size (42 x 32 mm), hole spacing (35 x 25 mm) and the three-pin connector pad positions (2.0 mm pitch, labelled - + A) come from DFRobot's layout drawing. The probe connector pads are read from the same drawing. The two chips and both connector housings are simplified boxes placed by eye. The drawing does not name the chips.",
    sources=[S("DFRobot Gravity analog TDS meter (SEN0244) wiki", WIKI + "sen0244/", "specs (3.3 to 5.5 V, 0 to 2.3 V output, 0 to 1000 ppm, 42 x 32 mm, PH2.0-3P, XH2.54-2P), pinout table (GND, VCC, A, probe, LED)"),
             S("DFRobot SEN0244 layout drawing (PDF)", "https://dfimg.dfrobot.com/wiki/20205/SEN0244_analog-tds-sensor_layout_V1.0.pdf", "board outline 42 x 32 mm, hole spacing 35 x 25 mm, connector pin labels - + A")],
    code=dict(title="Read the TDS voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("A", "A0")],
)
TDS_SKETCH = """
// Read the TDS meter's analog output on A0 once a second and print it in volts.
// The sketch does not convert the voltage to ppm; the wiki's ppm conversion is not included here.
const float VREF = 5.0;  // Uno ADC reference (the board's 5 V supply)

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * VREF / 1023.0;
  Serial.print("A0 volts: ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
emit("dfrobot-gravity-analog-tds", TDS_BUILD, TDS_DATA, "read_volts", TDS_SKETCH)


# ================================================================ 5. Gravity analog pH sensor (SEN0161)
PH_BUILD = f'''
"""DFRobot Gravity lab-grade analog pH sensor kit (SEN0161), signal board only. Units: mm. Z up, board bottom at z=0.
Board 42 x 32 mm from DFRobot's layout drawing (the wiki says 43 x 32 mm; the drawing is used). Gravity pads
(-, +, A) at 2.0 mm pitch on the right edge, read from the layout drawing. The BNC probe connector, the gain
potentiometer and the power LED are placed by eye from the same drawing. The BNC probe itself is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, {BLACK}, holes=[(17.4, 12.4), (17.4, -12.4)], hole_r=1.6)
kit.box("bnc", 14.2, 14.9, 9.0, -15.2, 0.85, BT, kit.mat("bnc_steel", (0.6, 0.6, 0.62), 1, .35), 0.6)
kit.box("gain_pot", 10.2, 5.1, 3.5, -13.2, 11.3, BT, P["ic"], 0.2)
kit.box("power_led", 1.6, 0.8, 0.6, 5.3, 13.3, BT, P["green"], 0.05)
kit.box("gravity_housing", 4.5, 7.0, 5.0, 13.9, 0.0, BT, P["white"], 0.2)
fam.chip_text("pH meter", 1.2, 0, -10.0, BT + 0.01)
kit.cyl("pad", 0.6, 0.04, 13.9, 2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 13.9, 0.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 13.9, -2.0, BT, P["gold"], 20)
kit.pin_anchor("GND", 22.5, 2.0, BT + 0.8)
kit.pin_anchor("VCC", 22.5, 0.0, BT + 0.8)
kit.pin_anchor("A", 22.5, -2.0, BT + 0.8)
kit.part_anchor("bnc", -15.2, 0.85, BT + 6.0)
kit.part_anchor("gain_pot", -13.2, 11.3, BT + 3.0)
kit.part_anchor("power_led", 5.3, 13.3, BT + 1.5)
kit.part_anchor("gravity_connector", 13.9, 0.0, BT + 3.5)
kit.export()
'''

PH_PINS = [
    P_("GND", "-", "gnd", "Ground (wiki: 1 '-' power GND). The first pad of the three-pin connector."),
    P_("VCC", "+", "power", "Power, 5 V (wiki: module power 5.00 V). Do not feed it 3.3 V.", accepts=[5.0, 5.0]),
    P_("A", "A", "sig_out", "Analog signal output (wiki: analog signal output, no range given). The output cannot exceed the 5 V supply, so the limit used here is 5 V.", drives_v=5.0),
]

PH_DATA = dict(
    name="DFRobot Gravity analog pH sensor (SEN0161)", category="sensor",
    summary="The signal board of a lab-grade analog pH sensor: a BNC probe goes in one end and a three-pin analog output comes out the other.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply", "5.00 V module power (wiki)"],
           ["Measuring range", "0 to 14 pH (wiki)"],
           ["Accuracy", "plus or minus 0.1 pH at 25 C (wiki)"],
           ["Temperature", "0 to 60 C (wiki)"],
           ["Response time", "1 minute or less (wiki)"],
           ["Probe", "BNC connector, 660 mm cable (wiki)"],
           ["Connector", "Gravity PH2.0-3P (wiki)"],
           ["Board", "42 x 32 mm (layout drawing; the wiki says 43 x 32 mm)"]],
    pins=PH_PINS,
    parts=[part("bnc", "BNC probe connector", "Where the glass pH probe plugs in. The probe has a 660 mm cable (wiki)."),
           part("gain_pot", "Gain potentiometer (ADJ)", "Sets the gain of the signal (wiki spec: gain potentiometer)."),
           part("power_led", "Power LED", "Lights when the board has power (wiki: power LED, drawing: PWR)."),
           part("gravity_connector", "Gravity 3-pin connector", "Three pins: - (GND), + (VCC) and A (analog output), read from the layout drawing.")],
    gotchas=["The probe plugs into the BNC connector. The probe cable is 660 mm (wiki), so plan where the board goes.",
             "Calibrate before you trust the numbers. The wiki has calibration procedures (its summary lists them). The gain potentiometer changes the reading.",
             "The sensor reads 0 to 14 pH with plus or minus 0.1 pH at 25 C (wiki). It is slow: the wiki gives a response time of up to one minute."],
    model_notes="Board size (42 x 32 mm) and the three-pin connector pad positions (2.0 mm pitch, labelled - + A) are from DFRobot's layout drawing. The wiki gives 43 x 32 mm; the drawing is used because it is the layout itself, and the 1 mm difference is noted. The BNC connector, gain potentiometer and power LED are simplified boxes placed by eye from the same drawing. The glass probe is not modelled.",
    sources=[S("DFRobot Gravity lab-grade analog pH sensor (SEN0161) wiki", WIKI + "sen0161/", "specs (5.00 V, 0 to 14 pH, plus or minus 0.1 pH, BNC probe, 660 mm cable, PH2.0-3P, gain pot, power LED), pinout table (GND, VCC, A)"),
             S("DFRobot SEN0161 layout drawing (PDF)", "https://dfimg.dfrobot.com/wiki/19340/SEN0161_analog-ph-sensor_layout_V1.0.pdf", "board outline 42 x 32 mm, connector labels - + A, BNC position, ADJ and PWR marks")],
    code=dict(title="Read the pH voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("A", "A0")],
)
PH_SKETCH = """
// Read the pH sensor's analog output on A0 once a second and print it in volts.
// The sketch does not convert the voltage to pH. Calibrate against buffer solutions first.
const float VREF = 5.0;  // Uno ADC reference (the board's 5 V supply)

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * VREF / 1023.0;
  Serial.print("A0 volts: ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
emit("dfrobot-gravity-analog-ph", PH_BUILD, PH_DATA, "read_volts", PH_SKETCH)


# ================================================================ 6. Gravity digital 5 A relay (DFR0017)
RL_BUILD = f'''
"""DFRobot Gravity digital 5 A relay module (DFR0017). Units: mm. Z up, board bottom at z=0, component side facing up.
Board 37.9 x 32.8 mm and corner holes about 3.2 mm across, 30 x 25 mm apart, from DFRobot's dimension drawing.
The four screw terminals (NC, NO, N/A, COM) are read from the drawing's labels. The three-pin Gravity connector
(-, +, D) is read from the same drawing. The relay body (about 15 x 18.5 mm) is the drawing's outline, and its
height is an assumption. The driver parts are not drawn."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(37.9, 32.8, BT, {BLACK}, holes=[(15.0, 12.5), (-15.0, 12.5), (15.0, -12.5), (-15.0, -12.5)], hole_r=1.6)
kit.box("relay", 15.0, 18.5, 15.0, -1.7, -0.65, BT, P["plastic"], 0.4)
fam.chip_text("RELAY", 1.2, -1.7, -0.65, BT + 15.01)
kit.box("terminal_block", 6.9, 15.4, 10.0, -13.6, 0.2, BT, kit.mat("term_green", (0.05, 0.35, 0.12), 0, .5), 0.3)
kit.box("gravity_housing", 4.5, 7.0, 5.0, 12.2, 0.0, BT, P["white"], 0.2)
kit.cyl("pad", 0.6, 0.04, 12.2, 2.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 12.2, 0.0, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 12.2, -2.0, BT, P["gold"], 20)
for y in (6.0, 2.1, -1.8, -5.7):
    kit.cyl("screw", 1.4, 0.8, -13.6, y, BT + 10.0, P["steel"], 16)
kit.pin_anchor("GND", 16.5, 2.0, BT + 0.8)
kit.pin_anchor("VCC", 16.5, 0.0, BT + 0.8)
kit.pin_anchor("D", 16.5, -2.0, BT + 0.8)
kit.pin_anchor("NC", -19.5, 6.0, BT + 10.5)
kit.pin_anchor("NO", -19.5, 2.1, BT + 10.5)
kit.pin_anchor("NA", -19.5, -1.8, BT + 10.5)
kit.pin_anchor("COM", -19.5, -5.7, BT + 10.5)
kit.part_anchor("relay", -1.7, -0.65, BT + 17.0)
kit.part_anchor("terminal", -13.6, 0.2, BT + 12.0)
kit.part_anchor("gravity_connector", 12.2, 0.0, BT + 3.5)
kit.export()
'''

RL_PINS = [
    P_("GND", "-", "gnd", "Ground (wiki: 1 GND). The first pad of the three-pin connector."),
    P_("VCC", "+", "power", "Power for the relay coil and board (wiki: 2 VCC). Use 5 V. The wiki gives no separate supply range.", accepts=[5.0, 5.0]),
    P_("D", "D", "sig_in", "Control signal (wiki: 3 D, TTL level). The wiki does not give the active level, so check the module before you rely on it."),
    P_("NC", "NC", "lead", "Normally closed contact (wiki: 4 NC). Connected to COM while the relay is off. Rated 5 A (wiki).", warn=True),
    P_("NO", "NO", "lead", "Normally open contact (wiki: 5 NO). Connected to COM while the relay is on. Rated 10 A (wiki).", warn=True),
    P_("NA", "N/A", "nc", "Empty terminal (wiki: 6 N/A). Nothing is connected here."),
    P_("COM", "COM", "lead", "Common contact (wiki: 7 COM), the switched line. Connect the load between COM and NO, or COM and NC.", warn=True),
]

RL_DATA = dict(
    name="DFRobot Gravity digital 5 A relay (DFR0017)", category="output",
    summary="A relay module with an Omron G5LA relay, a screw terminal and a three-pin control connector, for switching a higher-power load from a 5 V board.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Relay", "Omron G5LA (wiki)"],
           ["Contact rating", "10 A on NO, 5 A on NC (wiki)"],
           ["Rated load", "8 A at 150 VAC (NO), 10 A at 24 VDC (NO) (wiki)"],
           ["Maximum switching voltage", "150 VAC, 24 VDC (wiki)"],
           ["Control", "digital, TTL level (wiki)"],
           ["Board", "37.9 x 32.8 mm (dimension drawing)"]],
    pins=RL_PINS,
    parts=[part("relay", "Relay (Omron G5LA)", "The relay itself: a coil that pulls a switch between NC and NO. The clicking is the armature moving."),
           part("terminal", "Screw terminal (4-way)", "Four screw terminals for the switched load: NC, NO, N/A and COM. Labels from the drawing."),
           part("gravity_connector", "Gravity 3-pin connector", "The control connector: - (GND), + (VCC) and D (control signal), from the drawing.")],
    gotchas=["Mains voltage: the wiki rates NO at 8 A at 150 VAC. Mains wiring should be done by someone competent, with the power off, and in an enclosure.",
             "NC is rated 5 A and NO is rated 10 A (wiki). Use the NO contact for the higher current loads.",
             "The wiki does not give the control's active level, so test the module with a meter or a load you can afford to switch wrong before a real project.",
             "N/A is an empty terminal (wiki). Do not wire anything to it."],
    model_notes="Board size (37.9 x 32.8 mm), hole diameter (3.2 mm) and hole spacing come from DFRobot's dimension drawing, as do the terminal labels and the three-pin connector pad positions (2.0 mm pitch). The relay body outline (about 15 x 18.5 mm) is read from the drawing; its 15 mm height is an assumption. The terminal pads are drawn as screw heads; the positions are from the drawing. The transistor, diode and LED are not drawn.",
    sources=[S("DFRobot Gravity digital 5 A relay (DFR0017) wiki", WIKI + "dfr0017/", "pinout table (GND, VCC, D, NC, NO, N/A, COM), Omron G5LA, contact and load ratings, TTL control"),
             S("DFRobot DFR0017 dimension drawing (PDF)", "https://dfimg.dfrobot.com/wiki/21102/DFR0017_digital-relay-module_dimension_V1.0.pdf", "board 37.9 x 32.8 mm, holes 3.2 mm, terminal and connector labels and positions")],
    code=dict(title="Switch the relay on and off every two seconds", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "D7")],
)
RL_SKETCH = """
// Switch the relay on for 2 seconds, then off for 2 seconds. The wiki's example does the same.
// Wiring: relay VCC -> 5V, GND -> GND, D -> D7. The contact pair is COM and NO (or NC).
const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  delay(2000);
}
"""
emit("dfrobot-gravity-digital-relay", RL_BUILD, RL_DATA, "on_off_2s", RL_SKETCH)
