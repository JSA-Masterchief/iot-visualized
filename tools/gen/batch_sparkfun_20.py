"""Batch: SparkFun breakout boards, part 13 (sparkfun4 group, third run, round 15): A111 pulsed radar, USB type A female, USB micro-B and SIM card breakouts.

    python batch_sparkfun_20.py <folder with <product id>.brd files>

Same method as batch_sparkfun_16.py.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401
from common import UNO

EG.update({
    15577: ("SparkFun_Pulsed_Radar_Breakout_A111", "5f4d608a017d88721af725bd75d14d3e65de6438", "Hardware/A111_Pulsed_Radar_Breakout.brd"),
    12700: ("USB_Type_A_Female_Breakout", "afd8433bcd2237e66a1b518ff0a6292d453c9e44", "Hardware/USB_Type_A_Female_Breakout.brd"),
    9614: ("USB_microB_Breakout_Board", "9d1460eb6ad7acf2a49fa730fcb1bb1ad26e4256", "Hardware/Breakout Board for USB microB.brd"),
    573: ("SIM_Card_Breakout", "9a9e1751c6ae69d9c76797d829cb1a3879996651", "Hardware/Sim_Breakout.brd"),
})

RADAR_SKETCH = """
// SparkFun A111 pulsed radar breakout: switch the sensor on and watch its interrupt line, no library.
// Wiring: VCCIO -> 5V (the board level-shifts 1.8 V to 5 V, product page), GND -> GND, ENABLE -> D3, INTERRUPT -> D2, SPI on D10 (CS), D11 (MOSI), D12 (MISO), D13 (SCLK).
// VIN is the board's supply input (it comes from the Raspberry Pi header's 5 V): power it from a 5 V supply that shares ground.
// Real radar data needs Acconeer's software (guide); this sketch only enables the chip and shows the interrupt line.

const int ENABLE = 3, INTR = 2;

void setup() {
  Serial.begin(9600);
  pinMode(ENABLE, OUTPUT);
  pinMode(INTR, INPUT);
  digitalWrite(ENABLE, HIGH);
}

void loop() {
  Serial.println(digitalRead(INTR) ? "interrupt high" : "interrupt low");
  delay(500);
}
"""

CONN_SKETCH = """
// {what}: this board only breaks a connector out to a 0.1 inch header, so there is no logic to run.
// This sketch only blinks the Uno's own LED so the project still builds.

void setup() {{
  pinMode(LED_BUILTIN, OUTPUT);
}}

void loop() {{
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}}
"""


def run():
    # ------------------------------------------------------------ 1. A111 pulsed radar
    bd(15577, "sparkfun-a111-pulsed-radar", "A111 pulsed radar breakout (SparkFun)", "A111",
       "A 60 GHz pulsed coherent radar chip with a built-in antenna, for distance, motion, presence and gesture sensing up to about two metres, over SPI.",
       [["Radar", "60 GHz pulsed coherent radar, integrated antenna (product page)"], ["Range", "up to 2 m, accuracy down to the mm range (product page)"],
        ["SPI clock", "up to 50 MHz (product page)"], ["I/O voltage", "1.8 V to 5 V level translation (product page)"], ["Chip supply", "on-board 1.8 V regulator (product page)"],
        ["Board", "33.02 x 39.37 mm (Eagle file)"]],
       ["The board is designed to sit on a Raspberry Pi: it has a 26-pin 2x13 header and also breaks the SPI, interrupt, enable and power pins out to a 9-pin row (guide). Only the 9-pin row is modelled here.",
        "VIN is the board's input voltage (labelled 5V on v1.0); both are tied to 5 V of the Pi's header (guide). VCCIO sets the logic voltage and can be bypassed to VIN with a jumper on v1.1 (product page, guide).",
        "The board has a 1.8 V regulator and level translation to any voltage between 1.8 V and 5 V (product page).",
        "Talking to the A111 needs Acconeer's software and libraries; the Acconeer Exploration Tool visualises the data (product page)."],
       [("J1", ["=CS@CS", "=SCLK@SCLK", "=MISO@MISO", "=MOSI@MOSI", "=INT@INT", "=EN@EN", "=VCCIO@VCCIO", "=GND@GND", "=VIN@VIN"])],
       {"CS": ("sig_in", "SPI chip select (CS, schematic)."), "SCLK": ("sig_in", "SPI clock (SCLK)."), "MISO": ("sig_out", "SPI data out of the radar (MISO)."),
        "MOSI": ("sig_in", "SPI data in (MOSI)."), "INT": ("sig_out", "Interrupt output of the A111."), "EN": ("sig_in", "Enable input of the A111."),
        "VCCIO": ("power", "Logic supply for the interface: level translation between 1.8 V and 5 V (product page).", {"accepts": [1.8, 5.0]}),
        "VIN": ("lead", "Board input voltage, from 5 V of the Raspberry Pi header (guide); the on-board regulator makes the chip's 1.8 V.")},
       guide=LEARN + "getting-started-with-the-a111-pulsed-radar-sensor", accepts=(1.8, 5.0), interfaces=("SPI",), logic_v=5.0, drives=5.0,
       datasheet=None,
       extra_sources=[("SparkFun A111 pulsed radar schematic (PDF)", CDN + "4/a/8/a/b/SparkFun_A111_Pulsed_Radar_Sensor_Breakout_Schematic_V1_1.pdf", "header pins"),
                      ("SparkFun A111 radar Eagle schematic", gh(15577, "Hardware/A111_Pulsed_Radar_Breakout.sch"), "net names of the 9-pin row")],
       wiring=[dict(pin="VCCIO", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="EN", to=f"{UNO}:D3"), dict(pin="INT", to=f"{UNO}:D2"),
               dict(pin="CS", to=f"{UNO}:D10"), dict(pin="MOSI", to=f"{UNO}:D11"), dict(pin="MISO", to=f"{UNO}:D12"), dict(pin="SCLK", to=f"{UNO}:D13")],
       sketch=RADAR_SKETCH, sketch_name="enable_radar", code_title="Enable the radar and read its interrupt",
       chip_text="The A111 from Acconeer: a single-chip 60 GHz pulsed coherent radar sensor with an integrated antenna (product page).",
       note="The pad names come from the Eagle schematic nets; the 26-pin Raspberry Pi header is drawn but not modelled as pins.")

    # ------------------------------------------------------------ 2. USB type A female
    bd(12700, "sparkfun-usb-type-a-female-breakout", "USB Type A female breakout (SparkFun)", "USB",
       "A female USB type A socket on a 0.1 inch header: VCC, D-, D+ and GND, so you can plug a USB device into a project.",
       [["Pins", "VCC, GND, D- and D+ (product page)"], ["Dimensions", "1.02 x 0.9 in (26.06 x 22.93 mm) (product page)"]],
       ["This board only breaks out the socket. Whatever you plug in, such as a USB device, needs VCC and GND from your own supply on the header.",
        "D+ and D- are the USB data pair; nothing on the board terminates them.",
        "VCC is the 5 V of a USB port when a host drives it, so keep it away from 3.3 V parts."],
       [("JP2", ["VCC", "D-", "D+", "GND"])],
       {"VCC": ("lead", "USB VCC (VBUS) of the socket."), "D-": ("lead", "USB D- data line."), "D+": ("lead", "USB D+ data line.")},
       guide=LEARN + "usb-type-a-female-breakout-hookup-guide", accepts=(3.0, 5.5), category="module", interfaces=("USB",), logic_v=5.0, drives=0,
       extra_sources=[("SparkFun USB Type A female breakout schematic (PDF)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/USB_Type_A_Female_Breakout.pdf", "header pins")],
       wiring=[], sketch=CONN_SKETCH.format(what="SparkFun USB Type A female breakout"), sketch_name="blink_only", code_title="Nothing to run on this board",
       chip_text="The USB type A receptacle (product page).", note="The two shield pads are not modelled as pins.")

    # ------------------------------------------------------------ 3. USB micro-B
    bd(9614, "sparkfun-usb-microb-breakout", "USB micro-B breakout (SparkFun)", "USB",
       "A micro-B USB socket on a 0.1 inch header: VCC, GND, ID, D- and D+.",
       [["Pins", "VCC, GND, ID, D- and D+ (product page)"], ["Dimensions", "0.8 x 0.45 in (20.3 x 11.4 mm) (product page)"]],
       ["This board only breaks out the connector. It has no regulator or protection.",
        "VCC is the 5 V of the USB cable's VBUS line, so keep it away from 3.3 V parts.",
        "ID is the micro-B identification pin for on-the-go use; leave it unconnected for a normal device."],
       [("JP5", ["GND", "ID", "D+", "D-", "VCC"])],
       {"ID": ("lead", "Micro-B ID pin (on-the-go identification)."), "D+": ("lead", "USB D+ data line."), "D-": ("lead", "USB D- data line."),
        "VCC": ("lead", "USB VBUS of the connector.")},
       guide=None, accepts=(3.0, 5.5), category="module", interfaces=("USB",), logic_v=5.0, drives=0,
       extra_sources=[("SparkFun microB USB breakout schematic (PDF)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/Breakout%20Board%20for%20USB%20microB.pdf", "header pins")],
       wiring=[], sketch=CONN_SKETCH.format(what="SparkFun USB micro-B breakout"), sketch_name="blink_only", code_title="Nothing to run on this board",
       chip_text="The micro-B USB receptacle (product page).")

    # ------------------------------------------------------------ 4. SIM card socket
    bd(573, "sparkfun-sim-card-breakout", "SIM card socket breakout (SparkFun)", "SIM",
       "A SIM card socket with all eight contacts on a 0.1 inch header, for direct access to SIM communication.",
       [["Pins", "eight on the header; the six SIM card contacts are broken out correctly (product page)"]],
       ["The board was designed for a socket with a card-detect switch; the current socket has none, so SW1 and SW2 break out nothing and can be treated as not connected (product page).",
        "The six SIM contacts are VCC, RST, CLK, I/O, VPP and GND.",
        "This board has no logic or voltage translation: the SIM card's own voltage class and your reader decide what VCC to use."],
       [("JP1", ["VCC", "RST", "CLK", "SW1", "SW2", "I/O@IO", "VPP", "GND"])],
       {"VCC": ("lead", "SIM card supply (VCC contact)."), "RST": ("lead", "SIM reset contact."), "CLK": ("lead", "SIM clock contact."),
        "SW1": ("lead", "Card-detect switch pin; not connected on the current socket (product page)."),
        "SW2": ("lead", "Card-detect switch pin; not connected on the current socket (product page)."),
        "I/O": ("lead", "SIM data contact (I/O)."), "VPP": ("lead", "SIM programming voltage contact (VPP).")},
       guide=None, accepts=(1.8, 5.0), category="module", interfaces=("SIM",), logic_v=3.3, drives=0,
       extra_sources=[("SparkFun SIM breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/BreakoutBoards/Sim_Breakout.pdf", "header pins")],
       wiring=[], sketch=CONN_SKETCH.format(what="SparkFun SIM card socket breakout"), sketch_name="blink_only", code_title="Nothing to run on this board",
       chip_text="The SIM card socket (product page).")


if __name__ == "__main__":
    run()
