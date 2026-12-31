"""Batch: Adafruit MCP3421 ADC, VCNL4020, AD5693R DAC, HUSB238 USB-C PD, STEMMA Piezo Driver Amp, CAN Pal, TRRS jack,
QT 3V to 5V booster, MOSFET driver (adafruit5 group, third run, round 15, batch 20).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin labels from
the guides and the Eagle net names, pin texts from the adafruit.com product page and the learn.adafruit.com guide named in
each part's sources.

    python batch_adafruit_20.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, scan_sketch, sensor_code, part, SENSOR_WIRING, GND, p_3vo, UNO, SCL_QT, SDA_QT)

NOTE_NETS = "Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes."
QT = lambda a, b: [part("qt1", f"STEMMA QT connector (Eagle file {a})", f"A STEMMA QT / Qwiic JST SH 4-pin connector (Eagle file {a})."),
                   part("qt2", f"STEMMA QT connector (Eagle file {b})", f"The second STEMMA QT connector for daisy chaining (Eagle file {b}).")]

PIEZO_SKETCH = """
// Beep a piezo through the STEMMA Piezo Driver Amp: it needs a square wave on SIG, which tone() makes.
// Wiring: VIN -> 5V, GND -> GND, SIG -> D9. The piezo goes on the VO+ and VO- terminal block.
// At 5V power keep the gain at x2 or less (the x3 setting gives 15V out, above what the driver is specified for).

const int PIN_SIG = 9;

void setup() {
}

void loop() {
  tone(PIN_SIG, 2000);     // 2kHz square wave, inside the 20Hz to 300KHz input range
  delay(300);
  noTone(PIN_SIG);
  delay(700);
}
"""

CAN_SKETCH = """
// Send one CAN frame a second through the CAN Pal on an ESP32 (its TWAI peripheral). Needs a second node on the bus, or
// the frame will not be acknowledged. Wiring: Vcc -> 3V3, GND -> GND, TX -> GPIO 5, RX -> GPIO 4, CANH / CANL to the bus.

#include "driver/twai.h"

void setup() {
  Serial.begin(115200);
  twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(GPIO_NUM_5, GPIO_NUM_4, TWAI_MODE_NORMAL);
  twai_timing_config_t t = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  if (twai_driver_install(&g, &t, &f) != ESP_OK || twai_start() != ESP_OK) {
    Serial.println("CAN driver did not start");
    while (true) delay(1000);
  }
}

void loop() {
  twai_message_t m = {};
  m.identifier = 0x123;
  m.data_length_code = 2;
  m.data[0] = 0xCA;
  m.data[1] = 0xFE;
  if (twai_transmit(&m, pdMS_TO_TICKS(100)) == ESP_OK) Serial.println("frame sent");
  else Serial.println("no ack: is another node on the bus?");
  delay(1000);
}
"""

TRRS_SKETCH = """
// Detect a plug in the TRRS jack with the right switch pin. With no plug inserted, RSw is joined to the Right contact;
// with a plug in, RSw floats. Wiring: join the Right pad to GND with a wire, RSw -> D2 (internal pullup). Use a plug with nothing connected to it.

const int PIN_RSW = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RSW, INPUT_PULLUP);
}

void loop() {
  Serial.println(digitalRead(PIN_RSW) == LOW ? "no plug" : "plug inserted");
  delay(500);
}
"""

MOSFET_SKETCH = """
// Switch a load on and off through the MOSFET driver once a second.
// Wiring: V+ -> the load supply (5V here), GND -> GND, In -> D5. The load goes between the + and - terminals (or V+ and Out):
// Out is pulled to ground while In is high. The load can draw up to 1.5 A continuous.

const int PIN_IN = 5;

void setup() {
  pinMode(PIN_IN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_IN, HIGH);
  delay(1000);
  digitalWrite(PIN_IN, LOW);
  delay(1000);
}
"""

if __name__ == "__main__":
    # ============================================================= 1. MCP3421
    add_board(
        "adafruit-mcp3421", "Adafruit-MCP3421-18-Bit-ADC-PCB", "Adafruit MCP3421 ADC.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA", "V+", "V-"]}, {"V+": "VINP", "V-": "VINN"},
        "MCP3421 18-bit ADC (Adafruit, STEMMA QT)", "sensor",
        "A Microchip MCP3421 18-bit delta-sigma ADC with a differential input, 2.048V reference and programmable gain amplifier, on a STEMMA QT board with a terminal block.",
        ["I2C", "analog"],
        [["Resolution", "18-bit delta-sigma ADC, differential input (product page)"],
         ["Reference", "on-board 2.048V +-0.05%, drift 15 ppm/C (product page)"],
         ["PGA", "gains of 1, 2, 4 or 8 (product page)"],
         ["Data rate", "3.75 SPS (18 bits), 15 SPS (16 bits), 60 SPS (14 bits), 240 SPS (12 bits) (product page)"],
         ["Address", "0x68 (guide)"],
         ["Input range", "both inputs between 0 and 2.048V (guide)"],
         ["Board", "25.4mm x 17.8mm x 12.3mm (product page)"]],
        ["The ADC reads the difference between V+ and V-: both signals must be between 0 and 2.048V (guide).",
         "The inputs are on the terminal block at the top and on the two pads at the bottom of the board (guide).",
         "SCL and SDA take 3-5V logic and have 10K pullups (guide)."],
        srcs("5870", "Adafruit MCP3421 18-Bit ADC - STEMMA QT / Qwiic",
             "18-bit ADC, 2.048V reference, PGA gains, data rates, board dimensions",
             "adafruit-mcp3421-18-bit-adc", "pinouts", "Adafruit MCP3421 18-Bit ADC: pinouts",
             "VIN, GND, SCL, SDA, V+ and V- inputs, address 0x68",
             "Adafruit-MCP3421-18-Bit-ADC-PCB", "Adafruit MCP3421 ADC.brd",
             "board outline, holes, the 6-pin header (labels from the guide and Eagle nets) and the chip and connector positions"),
        {"VIN": ("power", "Power in, 3-5VDC: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND, "SCL": SCL_QT, "SDA": SDA_QT,
         "VINP": ("analog", "Positive differential input V+; also on the terminal block (guide).", {}),
         "VINN": ("analog", "Negative differential input V-; also on the terminal block (guide).", {})},
        [part("chip", "MCP3421 ADC (Eagle file U$9)", "The MCP3421 ADC in a SOT-23-6 (Eagle file U$9).")] + QT("CONN3", "CONN4"),
        {"chip": "U$9", "qt1": "CONN3", "qt2": "CONN4"},
        SENSOR_WIRING, sensor_code("Scan for the MCP3421 on the I2C bus"),
        "scan_mcp3421", scan_sketch("Adafruit MCP3421 18-Bit ADC.", "Expect 0x68."),
        note=NOTE_NETS + " The terminal block is drawn as pads.")

    # ============================================================= 2. VCNL4020
    add_board(
        "adafruit-vcnl4020", "Adafruit-VCNL4020-Proximity-and-Light-Sensor-PCB", "Adafruit VCNL4020 Proximity and Light Sensor.brd",
        {"JP1": ["VIN", "3Vo", "GND", "SCL", "SDA", "INT"], "JP2": ["CATH"]}, {},
        "VCNL4020 proximity and light sensor (Adafruit, STEMMA QT)", "sensor",
        "A Vishay VCNL4020 proximity and ambient light sensor with a 3.3V regulator and level shifting on a STEMMA QT board.",
        ["I2C", "STEMMA QT"],
        [["Address", "0x13 (guide)"],
         ["Power", "VIN: the same power as your microcontroller's logic level; 3Vo gives up to 100mA (guide)"],
         ["I2C logic", "3-5V, 10K pullups (guide)"],
         ["Board", "25.3mm x 17.8mm x 4.6mm (product page)"]],
        ["INT can be set up to pull low when proximity or lux thresholds are crossed (guide).",
         "CATH is the IR LED cathode pad: it needs no external connection, the driver connection is made inside the chip (guide).",
         "The LED jumper on the front cuts power to the green on-LED when its trace is cut (guide)."],
        srcs("5810", "Adafruit VCNL4020 Proximity and Light Sensor - STEMMA QT / Qwiic",
             "VCNL4020 proximity and ambient light sensor, board dimensions",
             "adafruit-vcnl4020-proximity-and-light-sensor", "pinouts", "Adafruit VCNL4020 Proximity and Light Sensor: pinouts",
             "VIN, 3Vo, GND, SCL, SDA, INT, CATH, default address 0x13",
             "Adafruit-VCNL4020-Proximity-and-Light-Sensor-PCB", "Adafruit VCNL4020 Proximity and Light Sensor.brd",
             "board outline, holes, the 6-pin header and the CATH pad (labels from the guide and Eagle nets) and the sensor and regulator positions"),
        {"VIN": ("power", "Power in: give it the same power as your microcontroller's logic level, 3-5V (guide).", dict(accepts=[3.0, 5.0])),
         "3Vo": p_3vo(), "GND": GND, "SCL": SCL_QT, "SDA": SDA_QT,
         "INT": ("sig_out", "Interrupt output: pulled low when proximity or lux thresholds are crossed (guide).", dict(drives_v=3.3)),
         "CATH": ("analog", "IR LED cathode pad: no external connection needed (guide).", {})},
        [part("sensor", "VCNL4020 sensor (Eagle file U1)", "The VCNL4020 proximity and ambient light sensor (Eagle file U1)."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The AP2127K-3.3 regulator (Eagle file U2).")] + QT("CONN3", "CONN4"),
        {"sensor": "U1", "regulator": "U2", "qt1": "CONN3", "qt2": "CONN4"},
        SENSOR_WIRING, sensor_code("Scan for the VCNL4020 on the I2C bus"),
        "scan_vcnl4020", scan_sketch("Adafruit VCNL4020 Proximity and Light Sensor.", "Expect 0x13."),
        note=NOTE_NETS)

    # ============================================================= 3. AD5693R
    add_board(
        "adafruit-ad5693r", "Adafruit-AD5693R-Breakout-Board-PCB", "Adafruit AD5693R Breakout Board.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA", "A0", "LDAC"], "JP2": ["+", "GND"], "JP3": ["VREF", "GND"]}, {"+": "VOUT"},
        "AD5693R 16-bit DAC with I2C (Adafruit, STEMMA QT)", "module",
        "An Analog Devices AD5693R 16-bit DAC with a 2.5V reference and a selectable 2.5V or 5V output span, on a STEMMA QT board with output and reference pads.",
        ["I2C", "analog"],
        [["Resolution", "16-bit; INL +-2 LSB maximum (product page)"],
         ["Reference", "2.5 V, drift 2 ppm/C typical; output span 2.5 V or 5 V (product page)"],
         ["Drive", "up to 20 mA (product page)"],
         ["Address", "0x4C default; 0x4E with A0 high or the 0x4E jumper closed (guide)"],
         ["Board", "25.2mm x 17.6mm x 4.8mm (product page)"]],
        ["LDAC is tied to ground, so the DAC updates as soon as a new value is written (guide).",
         "A0 selects the I2C address: leave low for 0x4C or tie high for 0x4E, or solder the 0x4E jumper on the back (guide).",
         "SCL and SDA take 3-5V logic and have 10K pullups (guide).",
         "The analog output is on the + pad and on the terminal block (guide)."],
        srcs("5811", "Adafruit AD5693R Breakout Board - 16-Bit DAC with I2C Interface - STEMMA QT / qwiic",
             "16-bit DAC, 2.5V reference, 2.5V or 5V span, drive capability, board dimensions",
             "adafruit-ad5693r-16-bit-dac-breakout-board", "pinouts", "Adafruit AD5693R Breakout Board: pinouts",
             "VIN, VREF, GND, SCL, SDA, + output, A0, LDAC, address 0x4C",
             "Adafruit-AD5693R-Breakout-Board-PCB", "Adafruit AD5693R Breakout Board.brd",
             "board outline, holes, the 6-pin header and the output and VREF pads (labels from the guide and Eagle nets) and the chip position"),
        {"VIN": ("power", "Power in, 3-5VDC: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND, "SCL": SCL_QT, "SDA": SDA_QT,
         "A0": ("sig_in", "Address pin: low for 0x4C, high for 0x4E (guide).", {}),
         "LDAC": ("sig_in", "Load DAC pin: tied to ground on the board so the DAC updates on write (guide).", {}),
         "VOUT": ("analog", "Analog voltage output of the DAC (the + pad) (guide).", {}),
         "GND_2": ("gnd", "Ground next to the output pad (Eagle file).", {}),
         "VREF": ("analog", "Voltage reference pin (guide).", {}),
         "GND_2_2": ("gnd", "Ground next to the VREF pad (Eagle file).", {})},
        [part("chip", "AD5693R DAC (Eagle file IC2)", "The AD5693R in a 10-pin MSOP (Eagle file IC2).")] + QT("CONN3", "CONN4"),
        {"chip": "IC2", "qt1": "CONN3", "qt2": "CONN4"},
        SENSOR_WIRING, sensor_code("Scan for the AD5693R on the I2C bus"),
        "scan_ad5693r", scan_sketch("Adafruit AD5693R 16-bit DAC.", "Expect 0x4C (0x4E with A0 high)."),
        note=NOTE_NETS)

    # ============================================================= 4. HUSB238
    add_board(
        "adafruit-husb238-pd", "Adafruit-USB-Type-C-Power-Delivery-Dummy-Breakout-PCB", "Adafruit HUSB238 USB-C PD Breakout.brd",
        {"JP3": ["V+", "SCL", "SDA"], "JP4": ["GND", "D-", "D+"]}, {"V+": "VPLUS", "D-": "DM", "D+": "DP"},
        "USB Type C Power Delivery dummy breakout, HUSB238 (Adafruit)", "module",
        "A HUSB238 USB PD sink board that negotiates 5V to 20V from a USB C PD adapter, picked by solder jumpers or over I2C, with a terminal block output.",
        ["I2C", "power"],
        [["Voltage options", "5V, 9V, 12V, 15V, 18V jumpers; 20V or the highest available with all open (guide)"],
         ["Current options", "1A, 2A jumpers; 3A with both open (guide)"],
         ["Default", "5V and 1A jumpers closed (guide)"],
         ["Address", "0x08 (guide)"],
         ["Board", "24.5mm x 20.2mm x 4.9mm (product page)"]],
        ["Vout can be as high as 20V and the board has no regulator and no I2C pullups: connect SCL and SDA only to a microcontroller with its own power supply and I2C pullups (guide).",
         "The jumper settings are used at startup until the I2C commands come over (guide).",
         "V+ is also on the + pin of the terminal block and GND on the - pin (guide).",
         "To pick 3A leave both the 1A and 2A jumpers open; to pick 20V leave all voltage jumpers open (guide)."],
        srcs("5807", "Adafruit USB Type C Power Delivery Dummy Breakout - I2C or Fixed - HUSB238",
             "HUSB238 USB PD sink, board dimensions",
             "adafruit-husb238-usb-type-c-power-delivery-breakout", "pinouts", "Adafruit HUSB238 USB Type C PD Breakout: pinouts",
             "V+, GND, SCL, SDA, D+, D-, voltage and amp jumpers, address 0x08",
             "Adafruit-USB-Type-C-Power-Delivery-Dummy-Breakout-PCB", "Adafruit HUSB238 USB-C PD Breakout.brd",
             "board outline, holes, both 3-pin headers (labels from the guide and Eagle nets), the terminal block and the HUSB238 and USB-C positions"),
        {"VPLUS": ("power", "Voltage output (Vout): the voltage selected from the HUSB238, 5V by default, up to 20V. Also on the + terminal (guide).", dict(volts=5.0)),
         "SCL": ("io", "I2C clock, no pullup on the board (guide).", {}),
         "SDA": ("io", "I2C data, no pullup on the board (guide).", {}),
         "GND": GND,
         "DM": ("io", "USB data minus from the Type C port (guide).", {}),
         "DP": ("io", "USB data plus from the Type C port (guide).", {})},
        [part("chip", "HUSB238 PD sink (Eagle file X3)", "The HUSB238 USB PD sink chip in a 10-pin DFN (Eagle file X3)."),
         part("usb", "USB Type C connector (Eagle file X1)", "The USB Type C receptacle for the PD adapter (Eagle file X1)."),
         part("fet", "Pass FET (Eagle file Q1)", "The AONR21307 power FET that switches the output (Eagle file Q1).")],
        {"chip": "X3", "usb": "X1", "fet": "Q1"},
        [dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="GND", to=f"{UNO}:GND_1")],
        sensor_code("Scan for the HUSB238 on the I2C bus"),
        "scan_husb238", scan_sketch("Adafruit USB Type C PD HUSB238 breakout.", "Expect 0x08. The board has no I2C pullups: the Uno's own pullups are weak but usually enough for a scan.",
                                    wiring="SCL -> SCL, SDA -> SDA, GND -> GND; the board is powered by its own PD adapter, not by the Uno"),
        note=NOTE_NETS + " The terminal block is on the back of the board and is drawn as pads.")

    # ============================================================= 5. Piezo driver amp
    add_board(
        "adafruit-stemma-piezo-driver", "Adafruit-STEMMA-Piezo-Driver-Amp-PCB", "Adafruit STEMMA Piezo Driver Amp.brd",
        {"JP2": ["GND", "VIN", "SIG", "VO+", "VO-"]}, {"VO+": "VOP", "VO-": "VON"},
        "STEMMA piezo driver amp, PAM8904 (Adafruit)", "module",
        "A PAM8904 piezo driver that turns a square wave into a louder differential output, with a gain switch, a terminal block and a STEMMA JST PH port.",
        ["PWM", "audio"],
        [["Power", "2.3 to 5V DC (guide)"],
         ["Signal input", "square wave 20Hz to 300KHz; the level does not have to match the power voltage (guide)"],
         ["Gain", "off, x1, x2 or x3 with the DIP switch (guide)"],
         ["Board", "22.5mm x 17.7mm x 10.2mm (product page)"]],
        ["At 5V power do not set x3 gain: the 15V output is higher than the driver is specified for. At 3.3V, x3 gives about 10V out (guide).",
         "The output is differential: connect the piezo between VO+ and VO- (guide).",
         "The STEMMA JST PH port carries SIGNAL (white), VIN (red) and GND (black) (guide)."],
        srcs("5791", "Adafruit STEMMA Piezo Driver Amp - PAM8904",
             "PAM8904 piezo driver, board dimensions",
             "adafruit-stemma-piezo-driver-amp", "pinouts", "Adafruit STEMMA Piezo Driver Amp: pinouts",
             "VIN 2.3 to 5V, GND, SIG 20Hz to 300KHz, VO+, VO-, gain switch",
             "Adafruit-STEMMA-Piezo-Driver-Amp-PCB", "Adafruit STEMMA Piezo Driver Amp.brd",
             "board outline, holes, the 5-pin header (labels from the guide and Eagle nets) and the driver, switch and connector positions"),
        {"GND": GND,
         "VIN": ("power", "Power in, 2.3 to 5V DC (guide).", dict(accepts=[2.3, 5.0])),
         "SIG": ("sig_in", "Signal input: a square wave from 20Hz to 300KHz; the level need not match the supply (guide).", {}),
         "VOP": ("analog", "Positive output for the piezo; also on the terminal block (guide).", {}),
         "VON": ("analog", "Negative output for the piezo; also on the terminal block (guide).", {})},
        [part("chip", "PAM8904 driver (Eagle file X1)", "The PAM8904 piezo driver in a 12-pin 2mm QFN (Eagle file X1)."),
         part("gain", "Gain DIP switch (Eagle file SW1)", "The two-way DIP switch for x1 and x2 gain (guide)."),
         part("jst", "JST PH 3-pin port (Eagle file X4)", "The STEMMA JST PH port with SIGNAL, VIN and GND (guide).")],
        {"chip": "X1", "gain": "SW1", "jst": "X4"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D9")],
        dict(title="Beep a piezo", fqbn="arduino:avr:uno", libraries=[]),
        "piezo_driver_beep", PIEZO_SKETCH,
        note=NOTE_NETS + " The terminal block is drawn as pads.")

    # ============================================================= 6. CAN Pal
    add_board(
        "adafruit-can-pal", "Adafruit-CAN-Pal-PCB", "Adafruit CAN Pal Breakout.brd",
        {"JP2": ["CANL", "CANH", "SLNT", "TX", "RX", "GND", "VCC"]}, {},
        "CAN Pal CAN bus transceiver, TJA1051T/3 (Adafruit)", "module",
        "An NXP TJA1051T/3 CAN transceiver with a 5V charge pump so it runs from 3 to 5V logic, with a 3-pin terminal block for the bus.",
        ["CAN"],
        [["Transceiver", "TJA1051T/3, ISO 11898-2:2003, up to 5 Mbit/s in the CAN FD fast phase (product page)"],
         ["Systems", "suitable for 12 V and 24 V systems (product page)"],
         ["Power", "3-5VDC on Vcc (guide)"]],
        ["RX and TX are CAN logic pins, not UART: wire them to a microcontroller with a CAN peripheral (guide).",
         "CANH and CANL are on the terminal block and the header; the middle terminal is a ground shared by the two CAN connections (guide).",
         "SLNT can be pulled high to put the transceiver into silent mode, disabling the transmitter (guide).",
         "CAN H and L are connected to a 5V charge-pump voltage generator, so the board makes the 5V the transceiver needs even from 3.3V logic (guide)."],
        srcs("5708", "Adafruit CAN Pal - CAN Bus Transceiver - TJA1051T/3",
             "TJA1051T/3 specifications, 12 V and 24 V systems, CAN FD",
             "adafruit-can-pal", "pinouts", "Adafruit CAN Pal: pinouts",
             "Vcc, GND, TX, RX, SLNT, CANH, CANL, terminal block",
             "Adafruit-CAN-Pal-PCB", "Adafruit CAN Pal Breakout.brd",
             "board outline, holes, the 7-pin header (labels from the guide and Eagle nets), the terminal block and the transceiver position"),
        {"CANL": ("analog", "CAN low bus signal; also on the terminal block (guide).", {}),
         "CANH": ("analog", "CAN high bus signal; also on the terminal block (guide).", {}),
         "SLNT": ("sig_in", "Silent mode: pull high to disable the transmitter (guide).", {}),
         "TX": ("sig_in", "CAN transmit input: connect to your microcontroller's CAN TX pin (guide).", {}),
         "RX": ("sig_out", "CAN receive output: connect to your microcontroller's CAN RX pin (guide).", dict(drives_v="vcc")),
         "GND": GND,
         "VCC": ("power", "Power in, 3-5VDC: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0]))},
        [part("chip", "TJA1051T/3 transceiver (Eagle file IC1)", "The TJA1051T/3 CAN transceiver in a SOIC-8 (Eagle file IC1)."),
         part("pump", "Charge pump (Eagle file IC3)", "The AP3602 charge pump that makes the 5V rail (Eagle file IC3).")],
        {"chip": "IC1", "pump": "IC3"}, None,
        dict(title="Send a CAN frame once a second (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]),
        "can_pal_send", CAN_SKETCH,
        note=NOTE_NETS + " No Uno wiring: the Uno has no CAN peripheral. The terminal block is drawn as pads.")

    # ============================================================= 7. TRRS jack
    add_board(
        "adafruit-trrs-jack", "Adafruit-TRRS-Jack-Breakout-PCB", "Adafruit TRRS Jack Breakout.brd",
        {"JP1": ["Sleeve", "Right", "RSw", "LSw", "Left", "Ring"]}, {},
        "TRRS jack breakout (Adafruit)", "module",
        "A 3.5mm TRRS stereo-plus-microphone jack on a 6-pin breakout, with switch pins that show when a plug is inserted.",
        ["audio"],
        [["Pins", "Sleeve (microphone), Right, RSw, LSw, Left, Ring (ground) (guide)"],
         ["Board", "19.0mm x 17.6mm x 6.5mm (product page)"]],
        ["Sleeve is the microphone contact, Ring is the ground ring (the second ring), Left is the tip and Right is the first ring (guide).",
         "RSw and LSw are the switch pins: with no plug inserted each one is connected to its audio contact, and with a plug inserted they float (guide).",
         "The contact roles depend on the plug wiring standard: the guide's names are used here (guide)."],
        srcs("5764", "Adafruit TRRS Jack Breakout Board",
             "TRRS jack, board dimensions",
             "trrs-jack-breakout", "pinouts", "Adafruit TRRS Jack Breakout Board: pinouts",
             "Sleeve, Right, RSw, LSw, Left, Ring",
             "Adafruit-TRRS-Jack-Breakout-PCB", "Adafruit TRRS Jack Breakout.brd",
             "board outline, holes, the 6-pin header (labels from the guide and Eagle nets) and the jack position"),
        {"Sleeve": ("analog", "Sleeve contact: the microphone pin (guide).", {}),
         "Right": ("analog", "Right audio contact (first ring) (guide).", {}),
         "RSw": ("analog", "Right switch pin: joined to the right contact with no plug, floating with a plug inserted (guide).", {}),
         "LSw": ("analog", "Left switch pin: joined to the left contact with no plug, floating with a plug inserted (guide).", {}),
         "Left": ("analog", "Left audio contact (tip) (guide).", {}),
         "Ring": ("analog", "Ground ring (second ring) (guide).", {})},
        [part("jack", "TRRS jack (Eagle file X1)", "The PJ-332A TRRS jack (Eagle file X1).")],
        {"jack": "X1"},
        None,
        dict(title="Detect a plug with the switch pin", fqbn="arduino:avr:uno", libraries=[]),
        "trrs_plug_detect", TRRS_SKETCH,
        note=NOTE_NETS + " The jack is a mixed through-hole and surface-mount part and is drawn as simplified pads and a box.")

    # ============================================================= 8. QT 3V to 5V booster
    add_board(
        "adafruit-qt-level-booster", "Adafruit-QT-3V-to-5V-Level-Booster-PCB", "Adafruit STEMMA QT Booster Breakout.brd",
        {"JP3": ["VIN", "5V", "G", "3CL", "3DA"], "JP2": ["VIN", "5V", "G", "5CL", "5DA"]}, {"G": "GND"},
        "QT 3V to 5V level booster breakout (Adafruit, STEMMA QT)", "module",
        "A STEMMA QT / Qwiic adapter that makes 5V power with a charge pump and shifts the I2C lines up to 5V logic, for 5V boards on a 3V I2C bus.",
        ["I2C", "STEMMA QT"],
        [["5V output", "from the charge pump: 100mA continuous, 200mA peak (guide)"],
         ["I2C logic", "3V side accepts 3-5V logic with 10K pullups; 5V side outputs 5V logic with 10K pullups (guide)"],
         ["Board", "25.6mm x 17.7mm x 4.6mm (product page)"]],
        ["The STEMMA QT connector behind the arrows on the silk is the 3V logic input; the one the arrows point to is the 5V logic output (guide).",
         "The silkscreen label 5DL is a typo for 5DA (guide).",
         "If your 5V board wants 3V logic, the Vi2C jumpers on the back set the output logic to unshifted 3V, or to VIN (guide).",
         "Both headers carry VIN, 5V and G; the 3CL/3DA pins are on one header and the 5CL/5DA pins on the other (Eagle file)."],
        srcs("5649", "Adafruit QT 3V to 5V Level Booster Breakout - STEMMA QT / Qwiic",
             "3V to 5V level booster, charge pump, board dimensions",
             "adafruit-qt-3v-to-5v-level-booster-breakout", "pinouts", "Adafruit QT 3V to 5V Level Booster: pinouts",
             "VIN, 5V, G, 3CL, 3DA, 5CL, 5DA, Vi2C jumpers",
             "Adafruit-QT-3V-to-5V-Level-Booster-PCB", "Adafruit STEMMA QT Booster Breakout.brd",
             "board outline, holes, both 5-pin headers (labels from the guide and Eagle nets) and the charge pump and shifter positions"),
        {"VIN": ("power", "Power in: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0])),
         "5V": ("power", "5V output of the charge-pump boosting regulator: 100mA continuous, 200mA peak. Do not feed power into it (guide).", dict(volts=5.0)),
         "GND": GND,
         "3CL": ("io", "I2C clock for the incoming 3V logic side; accepts 3-5V logic, 10K pullup (guide).", {}),
         "3DA": ("io", "I2C data for the incoming 3V logic side; accepts 3-5V logic, 10K pullup (guide).", {}),
         "VIN_2": ("power", "Same net as VIN on the 5V-side header (Eagle file).", dict(accepts=[3.0, 5.0])),
         "5V_2": ("power", "Same net as 5V on the 5V-side header (Eagle file).", dict(volts=5.0)),
         "GND_2": ("gnd", "Same net as GND on the 5V-side header (Eagle file).", {}),
         "5CL": ("io", "I2C clock outputting 5V logic, level shifted, 10K pullup (guide).", {}),
         "5DA": ("io", "I2C data outputting 5V logic, level shifted, 10K pullup (guide).", {})},
        [part("pump", "Charge pump (Eagle file IC1)", "The AP3602 / RT9361 charge pump that makes 5V (Eagle file IC1)."),
         part("shifter", "I2C level shifter (Eagle file Q2)", "The BSS138 dual MOSFET that shifts the I2C lines (Eagle file Q2).")] + QT("CONN3", "CONN4"),
        {"pump": "IC1", "shifter": "Q2", "qt1": "CONN3", "qt2": "CONN4"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="3CL", to=f"{UNO}:SCL"), dict(pin="3DA", to=f"{UNO}:SDA")],
        sensor_code("Scan the I2C bus through the booster"),
        "scan_qt_booster", scan_sketch("Adafruit QT 3V to 5V Level Booster.", "Whatever is plugged into the 5V-side connector shows up here.",
                                       wiring="VIN -> 5V, GND -> GND, 3CL -> SCL, 3DA -> SDA, the 5V-logic device on 5CL / 5DA"),
        note=NOTE_NETS)

    # ============================================================= 9. MOSFET driver
    add_board(
        "adafruit-mosfet-driver", "Adafruit-MOSFET-Driver-STEMMA-PCB", "Adafruit MOSFET Driver STEMMA Breakout.brd",
        {"JP3": ["GND", "V+", "In", "Out"]}, {"V+": "VPLUS"},
        "MOSFET driver for motors, solenoids and LEDs (Adafruit, STEMMA JST PH)", "module",
        "An AO3406 N-channel MOSFET switch with a flyback diode that switches a load to ground, with a STEMMA JST PH input port, output terminal blocks and signal and power LEDs.",
        ["GPIO", "power"],
        [["Supply", "V+ rated 3V to 30V (guide)"],
         ["Signal", "In between 2.5V and 20V (guide)"],
         ["Load", "up to 1.5 A continuous, 3 A peak (guide)"],
         ["JST PH connector", "rated 2 A continuous (guide)"],
         ["Board", "25.4mm x 17.7mm x 7.2mm (product page)"]],
        ["Out is switched to ground when In is high: the load goes between V+ (the + terminal) and Out (the - terminal) (guide).",
         "You can use a V+ much higher than the signal voltage: even with a 3V microcontroller, V+ can be up to 30V (guide).",
         "The JST PH connector is only rated for 2 Amps continuous (guide).",
         "The red Sig LED shows when the load is triggered and the green ON LED shows power; each has a back jumper to cut (guide).",
         "The two output terminal blocks are drawn as pads, not listed as pins: one is connected to power (+), the other to Out (-) (guide)."],
        srcs("5648", "Adafruit MOSFET Driver - For Motors, Solenoids, LEDs, etc - STEMMA JST PH 2mm",
             "AO3406 MOSFET switch, board dimensions",
             "adafruit-mosfet-driver", "pinouts", "Adafruit MOSFET Driver: pinouts",
             "V+, GND, In, Out, ratings, terminal blocks, LEDs",
             "Adafruit-MOSFET-Driver-STEMMA-PCB", "Adafruit MOSFET Driver STEMMA Breakout.brd",
             "board outline, holes, the 4-pin header (labels from the guide and Eagle nets), the terminal block and the MOSFET position"),
        {"GND": GND,
         "VPLUS": ("power", "Power for the load, rated 3V to 30V (guide).", dict(accepts=[3.0, 30.0])),
         "In": ("sig_in", "Signal input: when high (2.5V to 20V) Out is switched to ground (guide).", {}),
         "Out": ("analog", "Output switched to ground when In is high: up to 1.5 A continuous, 3 A peak (guide).", {})},
        [part("fet", "AO3406 MOSFET (Eagle file Q1)", "The AO3406 N-channel MOSFET (Eagle file Q1)."),
         part("diode", "Flyback diode (Eagle file D3)", "The 1N400x / SM4002 diode that protects against inductive kickback (Eagle file D3)."),
         part("jst", "JST PH 3-pin port (Eagle file X4)", "The STEMMA JST PH port with V+, GND and In (guide).")],
        {"fet": "Q1", "diode": "D3", "jst": "X4"},
        [dict(pin="VPLUS", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="In", to=f"{UNO}:D5")],
        dict(title="Switch a load on and off", fqbn="arduino:avr:uno", libraries=[]),
        "mosfet_driver_blink", MOSFET_SKETCH,
        note=NOTE_NETS)
