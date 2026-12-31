"""Batch: SparkFun breakout boards, part 10 (sparkfun4 group, third run, round 15): LIS3DH, H3LIS331DL, BME680 (Qwiic), VL6180 sensor,
TXB0104 level translator, 74HC595 shift register, 74HC4051 multiplexer, LMV358 op-amp, WS2812B RGB LED.

    python batch_sparkfun_17.py <folder with <product id>.brd files>

Same method as batch_sparkfun_16.py (EG pins each Eagle file to a commit; '=' marks a pad name taken from the Eagle schematic nets).
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401
from common import UNO

EG.update({
    13963: ("LIS3DH_Breakout", "a57ba3b3d98e85724a43635a34a181869db26e82", "Hardware/SparkFun_LIS3DH-Breakout.brd"),
    14480: ("Triple_Axis_Accelerometer_Breakout-H3LIS331DL", "590c1f0456ccbf6477d14c1ba242aed148eae6fb", "Hardware/SparkFun_Tri_Axis_Accel_Breakout-H3LIS331DL.brd"),
    14570: ("SparkFun_Environmental_Sensor_Breakout_BME680", "ff6f1f269c195a209b036d0325c8b94deaeae1ab", "Hardware/Qwiic Environmental BME680.brd"),
    12785: ("ToF_Range_Finder_Sensor-VL6180", "6df9637f3e0700be49c3cc0022caf16341af2d0b", "Hardware/SparkFun_VL6180_Sensor.brd"),
    11771: ("TXB0104_breakout", "c8bf609f801a894d4af649a7134cd0ecddab8fa3", "Hardware/TXB0104_breakout.brd"),
    10680: ("Shift_Register_Breakout-74HC595", "f4b8fcbc33bc4909edb6585cc242096297a6a2ce", "Hardware/SparkFun_Shift_Register_Breakout-74HC595.brd"),
    13906: ("74HC4051_8-Channel_Mux_Breakout", "937d5446a825fcf739dcea2c65fb4e66cd9fd62f", "Hardware/SparkFun-74HC4051-8-Channel-Mux-Breakout.brd"),
    9816: ("OpAmp_Breakout-LMV358", "0a805d06e228d5c3a6631d51dfaceebe121e18a8", "Hardware/SparkFun_OpAmp_Breakout-LMV358.brd"),
    11820: ("WS2812_Breakout", "80e00a06f2763d089633d80b3d5870311750e7d3", "Hardware/SparkFunws2812bBreakout.brd"),
})

TXB_SKETCH = """
// SparkFun TXB0104 level translator: send a 5 V signal out of the 3.3 V side, no library.
// Wiring: VccA -> 3V3, VccB -> 5V, GND -> GND, B1 -> D2. The signal on D2 (5 V) appears on A1 at 3.3 V.
// Direction is sensed automatically, so the same pins carry signals either way (product page).

void setup() {
  pinMode(2, OUTPUT);
}

void loop() {
  digitalWrite(2, HIGH);
  delay(500);
  digitalWrite(2, LOW);
  delay(500);
}
"""

HC595_SKETCH = """
// SparkFun 74HC595 breakout: count in binary on eight outputs, no library.
// Wiring: VCC -> 5V, GND -> GND, SER_IN -> D2, Clock -> D3, L_Clock -> D4. Tie /Reset to 5V and /OE to GND for the outputs to run.
// Each byte is shifted in with the clock, then the latch clock copies it to the outputs QA to QH (datasheet).

const int SER = 2, CLK = 3, LATCH = 4;

void setup() {
  pinMode(SER, OUTPUT);
  pinMode(CLK, OUTPUT);
  pinMode(LATCH, OUTPUT);
}

void loop() {
  for (int n = 0; n < 256; n++) {
    digitalWrite(LATCH, LOW);
    shiftOut(SER, CLK, MSBFIRST, n);
    digitalWrite(LATCH, HIGH);
    delay(100);
  }
}
"""

MUX_SKETCH = """
// SparkFun 74HC4051 multiplexer: read eight analog signals on one pin, no library.
// Wiring: S0, S1, S2 -> D4, D5, D6, Z -> A0, VCC -> 5V, GND -> GND, E -> GND (enable is active low). VEE stays jumpered to ground.
// Put your signals on Y0 to Y7. S2 is the most significant select bit (guide).

const int S[3] = {4, 5, 6};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(S[i], OUTPUT);
}

void loop() {
  for (int ch = 0; ch < 8; ch++) {
    for (int b = 0; b < 3; b++) digitalWrite(S[b], (ch >> b) & 1);
    delayMicroseconds(50);        // let the switch settle
    Serial.print(analogRead(A0));
    Serial.print(ch < 7 ? ", " : "\\n");
  }
  delay(500);
}
"""

OPAMP_SKETCH = """
// SparkFun OpAmp breakout (LMV358): read the amplified signal, no library.
// Wiring: VCC -> 5V, GND -> GND, Out -> A0. Feed a small signal into In. The board is set up as two stages with a total gain of 100 (product page),
// so keep the input small or the output clips at the rails.

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(A0));
  delay(100);
}
"""

WS_SKETCH = """
// SparkFun WS2812B breakout: cycle the one RGB LED through red, green and blue.
// Wiring: 5V -> 5V, GND -> GND, DI -> D6. Data in (DI) takes the control signal; data out (DO) passes it to the next LED in a chain.

#include <Adafruit_NeoPixel.h>

Adafruit_NeoPixel pixel(1, 6, NEO_GRB + NEO_KHZ800);

void setup() {
  pixel.begin();
  pixel.setBrightness(40);
}

void loop() {
  uint32_t colours[3] = {pixel.Color(255, 0, 0), pixel.Color(0, 255, 0), pixel.Color(0, 0, 255)};
  for (int i = 0; i < 3; i++) {
    pixel.setPixelColor(0, colours[i]);
    pixel.show();
    delay(500);
  }
}
"""


def run():
    # ------------------------------------------------------------ 1. LIS3DH
    bd(13963, "sparkfun-lis3dh-breakout", "LIS3DH accelerometer breakout (SparkFun)", "LIS3DH",
       "A low-power three-axis accelerometer from ST with three extra analog inputs, over I2C or SPI, with motion detection and a FIFO.",
       [["Supply", "1.7 V to 3.6 V (product page); chip 1.71 V to 3.6 V (datasheet)"], ["Ranges", "+/-2, +/-4, +/-8, +/-16 g, dynamically selectable (product page)"],
        ["I2C address", "0x19 default, 0x18 with the address jumper bridged (guide)"], ["Output", "12-bit resolution, 32-level FIFO (product page)"],
        ["Board", "22.86 x 12.7 mm (Eagle file)"]],
       ["It is a 3.3 V device. The guide says supplying more than about 3.6 V can permanently damage it; with I2C a 3.3 V supply is fine, but SPI on a 5 V board needs a level shifter.",
        "The I2C pull-ups are on the board and closed by default through a jumper (guide). The I2C address jumper picks 0x18 when bridged, otherwise 0x19.",
        "In I2C mode the guide leaves !CS and SDO unconnected; in SPI mode they are the chip select and MISO.",
        "A1, A2 and A3 are the chip's analog inputs; A3 is unused for temperature readings (guide). I1 is the primary interrupt (FIFO and motion) and I2 the secondary (motion)."],
       [("J1", ["GND", "VCC", "=SDA@SDA", "SCL", "SDO", "!CS@CS"]), ("J2", ["GND@GND_B", "A1@ADC1", "A2@ADC2", "A3@ADC3", "I1@INT1", "I2@INT2"])],
       {"VCC": ("power", "3.3 V supply in: 1.7 V to 3.6 V (product page).", {"accepts": [1.7, 3.6]}),
        "SDO": ("sig_out", "SPI data out (MISO). Not used in I2C mode (guide)."),
        "!CS": ("sig_in", "Chip select for SPI (guide). Not used in I2C mode."),
        "A1": ("sig_in", "Analog input 1 (ADC1, guide). Optional."),
        "A2": ("sig_in", "Analog input 2 (ADC2, guide). Optional."),
        "A3": ("sig_in", "Analog input 3 (ADC3, guide); the guide says it is unused for temperature readings. Optional."),
        "I1": ("sig_out", "Primary interrupt output: FIFO and motion events (guide)."),
        "I2": ("sig_out", "Secondary interrupt output: motion events (guide).")},
       guide=LEARN + "lis3dh-hookup-guide", accepts=(1.7, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("ST LIS3DH datasheet (SparkFun copy)", CDN + "learn_tutorials/5/9/6/LIS3DH_Datasheet_DocID_17530rev1.pdf", "supply range 1.71 V to 3.6 V"),
       extra_sources=[("SparkFun LIS3DH breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Sensors/Accelerometers/SparkFun_LIS3DH-Breakout.pdf", "header pins")],
       expect="Expect 0x19 (0x18 if the address jumper is bridged).",
       chip_text="The LIS3DH from STMicroelectronics: a 3-axis MEMS accelerometer with three auxiliary analog inputs (guide).",
       note="The SDA pad name comes from the Eagle schematic nets.")

    # ------------------------------------------------------------ 2. H3LIS331DL
    bd(14480, "sparkfun-h3lis331dl-breakout", "H3LIS331DL high-g accelerometer breakout (SparkFun)", "H3LIS331DL",
       "A high-g three-axis accelerometer from ST that reads up to 400 g and survives 10,000 g shocks, over I2C or SPI.",
       [["Supply", "2.16 V to 3.6 V (product page, datasheet)"], ["Full scales", "+/-100, +/-200 and +/-400 g, dynamically selectable (product page)"],
        ["Output", "16-bit data output, up to 1 kHz (product page)"], ["Shock survivability", "10000 g (product page)"], ["Board", "20.32 x 20.32 mm (Eagle file)"]],
       ["It is a 3.3 V part (2.16 V to 3.6 V). Without a level shifter do not use it with 5 V signals; the guide says it needs voltage translation on 5 V boards.",
        "The board has I2C pull-ups with an isolation jumper (guide). When using I2C, CS must be tied high (datasheet): the CS jumper does this and stays closed unless you want SPI.",
        "SA0 is the I2C address select: with the datasheet's SA0 grounded the address is 0x18, high it is 0x19. In SPI mode it becomes MISO (guide).",
        "It reads 100 to 400 g and is not good at detecting small changes (product page): use a normal accelerometer for tilt."],
       [("J2", ["GND", "3.3V@3V3", "SDA", "SCL"]), ("J1", ["INT1", "INT2", "SA0", "CS"])],
       {"3V3": ("power", "3.3 V supply in: 2.16 V to 3.6 V (product page, datasheet).", {"accepts": [2.16, 3.6]}),
        "INT1": ("sig_out", "Interrupt 1 output (guide)."), "INT2": ("sig_out", "Interrupt 2 output (guide)."),
        "SA0": ("io", "I2C address select (SA0, datasheet); in SPI mode it is the MISO pin (guide). Leave it alone for I2C."),
        "CS": ("sig_in", "SPI chip select; unused in I2C mode, where it must be tied high (datasheet, guide).")},
       guide=LEARN + "h3lis331dl-accelerometer-breakout-hookup-guide", accepts=(2.16, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("ST H3LIS331DL datasheet (SparkFun copy)", CDN + "c/6/5/8/d/en.DM00053090.pdf", "supply range, I2C address, CS high for I2C"),
       extra_sources=[("SparkFun H3LIS331DL breakout schematic (PDF)", CDN + "d/2/c/d/3/SparkFun_Tri_Axis_Accel_Breakout-H3LIS331DL.pdf", "header pins")],
       expect="It prints the address the board answers on.",
       chip_text="The H3LIS331DL from STMicroelectronics: a low-power high-g 3-axis accelerometer (product page).")

    # ------------------------------------------------------------ 3. BME680 Qwiic
    bd(14570, "sparkfun-bme680-qwiic", "BME680 environmental sensor (SparkFun Qwiic)", "BME680",
       "A Bosch sensor that measures air temperature, humidity, pressure and volatile organic compounds (VOCs) in one chip, over I2C or SPI.",
       [["Supply", "VDD 1.71 V to 3.6 V and VDDIO 1.2 V to 3.6 V (datasheet)"], ["Humidity", "+/-3% (product page)"], ["Pressure", "+/-60 Pa (product page)"],
        ["I2C address", "0x77 default, 0x76 alternate (guide)"], ["Current", "0.15 uA in sleep mode (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part. The Qwiic connectors and the I2C header carry I2C at 3.3 V: do not give it 5 V.",
        "Calculating real indoor air quality from the raw gas reading is complex; Bosch's BSEC software does it (product page).",
        "The BME680 board answers on 0x77; the BME688 board answers on 0x76 (guide).",
        "CSB high selects I2C, and pulling CSB low once switches the chip to SPI until power is cycled (datasheet). The board's header has an SPI group (CS, MOSI, MISO, SCK)."],
       [("J1", ["GND_P@GND", "3V3_P@3V3", "SDA_IO@SDA", "SCL_IO@SCL"]), ("J2", ["!CS_I@CS", "MOSI_I@MOSI", "MISO_O@MISO", "SCK_I@SCK", "3V3_P@3V3_B", "GND_P@GND_B"])],
       {"3V3_P": ("power", "3.3 V supply in. The chip's VDD range is 1.71 V to 3.6 V (datasheet).", {"accepts": [1.71, 3.6]}),
        "GND_P": ("gnd", "Ground, shared with your board."),
        "SDA_IO": ("io", "I2C data, also on both Qwiic connectors."),
        "SCL_IO": ("sig_in", "I2C clock, also on both Qwiic connectors."),
        "!CS_I": ("sig_in", "SPI chip select (CSB, datasheet). Leave it alone for I2C."),
        "MOSI_I": ("sig_in", "SPI data in (SDI, datasheet)."),
        "MISO_O": ("sig_out", "SPI data out (SDO); in I2C mode SDO sets the address: ground gives 0x76, VDDIO gives 0x77 (datasheet)."),
        "SCK_I": ("sig_in", "SPI clock.")},
       guide=LEARN + "1168", accepts=(1.71, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Bosch BME680 datasheet (SparkFun copy)", CDN + "6/a/6/e/9/bst-bme680-ds001.pdf", "supply range, CSB selects I2C or SPI, SDO sets the address"),
       extra_sources=[("SparkFun BME680 Qwiic schematic (PDF)", CDN + "learn_tutorials/1/1/6/8/Environmental_Sensor_Breakout_BME680.pdf", "header pins")],
       expect="Expect 0x77 (0x76 if the address was changed).",
       chip_text="The BME680 from Bosch Sensortec: gas, pressure, humidity and temperature sensing in one package (product page).")

    # ------------------------------------------------------------ 4. VL6180 sensor board
    bd(12785, "sparkfun-vl6180-tof-range-finder", "VL6180 time-of-flight range finder (SparkFun)", "VL6180",
       "A short-range laser distance sensor and ambient light sensor in one chip, on a board with its own 2.8 V regulator and I2C level shifter, so it runs from 3.3 V or 5 V.",
       [["Supply and logic", "3.3 V to 5 V (guide)"], ["Chip supply", "2.8 V, from the on-board regulator (product page)"], ["Range", "datasheet 10 cm absolute; SparkFun tested to 25 cm (product page)"],
        ["I2C address", "0x29 default, can be changed in software (application note)"], ["Board", "37 x 13 mm (Eagle file)"]],
       ["The bare VL6180 only accepts 2.8 V supply and logic; this board adds a 2.8 V regulator and a level shifter, so VCC takes 3.3 V to 5 V and the I2C lines run at VCC (guide).",
        "The I2C pull-ups can be switched with a jumper, closed by default (guide).",
        "The board's hole pattern is a drop-in replacement for the Sharp IR distance sensors (product page).",
        "GPIO0 and GPIO1 are two programmable GPIO pins of the chip (product page)."],
       [("JP1", ["GND", "VCC", "SDA", "SCL", "IO0@GPIO0", "IO1@GPIO1"])],
       {"VCC": ("power", "Supply in: 3.3 V to 5 V (guide). An on-board regulator makes the chip's 2.8 V.", {"accepts": [3.3, 5.0]}),
        "IO0": ("io", "One of the chip's two programmable GPIO pins (product page)."),
        "IO1": ("io", "One of the chip's two programmable GPIO pins (product page).")},
       guide=LEARN + "vl6180-hookup-guide", accepts=(3.3, 5.0), logic_v=5.0, drives=5.0,
       datasheet=("ST VL6180X application note (SparkFun copy)", CDN.replace("assets/", "") + "datasheets/Sensors/Proximity/VL6180_ApplicationNote.pdf", "default I2C address 0x29"),
       extra_sources=[("SparkFun VL6180 sensor schematic (PDF)", CDN.replace("assets/", "") + "datasheets/Sensors/Proximity/VL6180_Sensor_v10.pdf", "header pins")],
       expect="Expect 0x29.",
       chip_text="The VL6180 from STMicroelectronics: an IR emitter, range sensor and ambient light sensor in one module (product page).")

    # ------------------------------------------------------------ 5. TXB0104
    bd(11771, "sparkfun-txb0104-level-translator", "TXB0104 voltage-level translator (SparkFun)", "TXB0104",
       "A four-channel bidirectional level shifter with automatic direction sensing: connect a 1.2 V to 3.6 V device on side A and a 1.65 V to 5.5 V device on side B.",
       [["A port supply (VccA)", "1.2 V to 3.6 V, never above VccB (product page, datasheet)"], ["B port supply (VccB)", "1.65 V to 5.5 V (product page, datasheet)"],
        ["Channels", "four, bidirectional, automatic direction (product page)"], ["Data rate", "20 Mbps to 100 Mbps depending on the voltages (guide)"],
        ["Supply current", "5 uA max (product page)"], ["Board", "12.7 x 17.78 mm (Eagle file)"]],
       ["VccA must not exceed VccB (product page, datasheet).",
        "The output enable jumper is closed by default, so both sides drive their signals all the time. Make sure both sides never drive one signal in opposite directions (guide).",
        "If either supply is at GND, all outputs go high-impedance (datasheet).",
        "The translator uses edge accelerators rather than a plain pull-up, so it does not suit open-drain buses such as I2C with heavy pull-ups."],
       [("JP1", ["GND", "VccA@VCCA", "A4", "A3", "A2", "A1", "OE"]), ("JP2", ["GND@GND_B", "VccB@VCCB", "B4", "B3", "B2", "B1", "OE@OE_B"])],
       {"VccA": ("power", "Supply for the A port: 1.2 V to 3.6 V and not above VccB (product page).", {"accepts": [1.2, 3.6]}),
        "VccB": ("power", "Supply for the B port: 1.65 V to 5.5 V (product page).", {"accepts": [1.65, 5.5]}),
        "A4": ("io", "A port channel 4, referenced to VccA."), "A3": ("io", "A port channel 3, referenced to VccA."),
        "A2": ("io", "A port channel 2, referenced to VccA."), "A1": ("io", "A port channel 1, referenced to VccA."),
        "B4": ("io", "B port channel 4, referenced to VccB."), "B3": ("io", "B port channel 3, referenced to VccB."),
        "B2": ("io", "B port channel 2, referenced to VccB."), "B1": ("io", "B port channel 1, referenced to VccB."),
        "OE": ("sig_in", "Output enable, the same signal on both headers. The board's jumper holds it enabled by default (guide); low puts the outputs in high impedance.")},
       guide=LEARN + "txb0104-level-shifter-hookup-guide", accepts=(1.2, 5.5), category="module", interfaces=("Level shifting",), logic_v=3.3, drives=3.3,
       datasheet=("TI TXB0104 datasheet (SparkFun copy)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/txb0104.pdf", "VCCA and VCCB ranges, pin functions"),
       extra_sources=[("SparkFun TXB0104 schematic (PDF)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/TXB0104_breakout.pdf", "header pins")],
       wiring=[dict(pin="VCCA", to=f"{UNO}:3V3"), dict(pin="VCCB", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="B1", to=f"{UNO}:D2")],
       sketch=TXB_SKETCH, sketch_name="shift_signal", code_title="Shift a 5 V signal down to 3.3 V",
       chip_text="The TXB0104 from Texas Instruments: a 4-bit bidirectional voltage-level translator with automatic direction sensing (product page).")

    # ------------------------------------------------------------ 6. 74HC595
    bd(10680, "sparkfun-74hc595-breakout", "74HC595 shift register breakout (SparkFun)", "595",
       "A 74HC595 shift register on a breadboard-friendly board: clock data in with three pins and get eight outputs, with serial in and out on opposite sides so boards chain.",
       [["Outputs", "eight, QA to QH (datasheet)"], ["Operating voltage", "2 V to 6 V (datasheet)"], ["Shift frequency", "DC to 30 MHz guaranteed (datasheet)"],
        ["Board", "22.86 x 30.48 mm (Eagle file)"]],
       ["The two control headers (VCC, GND, /Reset, /OE, Clock, L_Clock and serial) carry the same signals, so you can chain boards end to end: the serial out of one goes to the serial in of the next.",
        "/Reset (the chip's SCLR) is active low and /OE (the chip's G) is active low: tie /Reset high and /OE low for the outputs to work.",
        "Data is shifted in with the clock and only appears on the outputs when the latch clock pulses (datasheet).",
        "The outputs swing to the supply, so run it from 5 V for a 5 V Arduino."],
       [("JP1", ["A@QA", "B@QB", "C@QC", "D@QD", "E@QE", "F@QF", "G@QG", "H@QH"]),
        ("JP2", ["VCC", "GND", "/Reset@RESET", "/OE@OE", "Clock@CLOCK", "L_Clock@LATCH", "SER_IN"]),
        ("JP3", ["VCC@VCC_B", "GND@GND_B", "/Reset@RESET_B", "/OE@OE_B", "Clock@CLOCK_B", "L_Clock@LATCH_B", "SER_OUT"])],
       {"A": ("sig_out", "Output bit A (QA).", {"drives_v": "vcc"}), "B": ("sig_out", "Output bit B (QB).", {"drives_v": "vcc"}),
        "C": ("sig_out", "Output bit C (QC).", {"drives_v": "vcc"}), "D": ("sig_out", "Output bit D (QD).", {"drives_v": "vcc"}),
        "E": ("sig_out", "Output bit E (QE).", {"drives_v": "vcc"}), "F": ("sig_out", "Output bit F (QF).", {"drives_v": "vcc"}),
        "G": ("sig_out", "Output bit G (QG).", {"drives_v": "vcc"}), "H": ("sig_out", "Output bit H (QH).", {"drives_v": "vcc"}),
        "VCC": ("power", "Supply in: 2 V to 6 V (datasheet).", {"accepts": [2.0, 6.0]}),
        "/Reset": ("sig_in", "Shift register clear (SCLR), active low."),
        "/OE": ("sig_in", "Output enable (G), active low."),
        "Clock": ("sig_in", "Shift register clock (SCK): data moves on its rising edge."),
        "L_Clock": ("sig_in", "Latch clock (RCK): copies the shifted data to the outputs."),
        "SER_IN": ("sig_in", "Serial data in (SER)."),
        "SER_OUT": ("sig_out", "Serial data out (Q'H): the bit shifted out of the end, for chaining boards.", {"drives_v": "vcc"})},
       guide=None, accepts=(2.0, 6.0), category="module", interfaces=("Serial shift",), logic_v=5.0, drives="vcc",
       datasheet=("Fairchild MM74HC595 datasheet (SparkFun copy)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/MM74HC595.pdf", "pin functions, 2 V to 6 V, outputs QA to QH"),
       extra_sources=[("SparkFun 74HC595 breakout schematic (PDF)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/74HC595%20Shift%20Reg%20Breakout-v11.pdf", "header pins"),
                      ("SparkFun 74HC595 breakout Eagle schematic", gh(10680, "Hardware/SparkFun_Shift_Register_Breakout-74HC595.sch"), "net names of the control header")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SER_IN", to=f"{UNO}:D2"),
               dict(pin="CLOCK", to=f"{UNO}:D3"), dict(pin="LATCH", to=f"{UNO}:D4"), dict(pin="RESET", to=f"{UNO}:5V", tie=True), dict(pin="OE", to=f"{UNO}:GND_1", tie=True)],
       sketch=HC595_SKETCH, sketch_name="binary_counter", code_title="Count in binary on the outputs",
       chip_text="The 74HC595 in a SOIC package (the product page uses the MM74HC595M): an 8-bit serial-in, parallel-out shift register with output latches.",
       note="The two control headers are separate sets of pins joined by the same nets, so each gets its own pin ids (suffix _B on the second).")

    # ------------------------------------------------------------ 7. 74HC4051
    bd(13906, "sparkfun-74hc4051-mux-breakout", "74HC4051 8-channel multiplexer breakout (SparkFun)", "4051",
       "An 8-channel analog multiplexer / demultiplexer: three select pins choose which of eight signals connects to the common pin Z.",
       [["Channels", "eight, set by three select inputs (product page)"], ["Supply", "2 V to 10 V, bipolar supply supported (product page)"],
        ["Enable", "active low (guide)"], ["Board", "12.7 x 27.94 mm (Eagle file)"]],
       ["VEE is the negative supply and comes jumpered to ground by default (guide): leave it so for a single supply.",
        "S2 is the most significant select bit and S0 the least significant (guide). E is an active-low enable.",
        "Both rows repeat GND, VCC and VEE, so the same board can be wired from either side.",
        "Signals must stay between VEE and VCC to pass through an analog switch, and the switch is not for power."],
       [("J1", ["Y7", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "Y0", "GND@GND_B", "VCC@VCC_B", "VEE@VEE_B"]), ("J2", ["!E!@E", "S2", "S1", "S0", "Z", "GND", "VCC", "VEE"])],
       {"Y7": ("io", "Independent channel 7."), "Y6": ("io", "Independent channel 6."), "Y5": ("io", "Independent channel 5."), "Y4": ("io", "Independent channel 4."),
        "Y3": ("io", "Independent channel 3."), "Y2": ("io", "Independent channel 2."), "Y1": ("io", "Independent channel 1."), "Y0": ("io", "Independent channel 0."),
        "VCC": ("power", "Positive supply: 2 V to 10 V (product page).", {"accepts": [2.0, 10.0]}),
        "VEE": ("lead", "Negative supply voltage; jumpered to ground by default (guide)."),
        "!E!": ("sig_in", "Active-low enable (guide)."),
        "S2": ("sig_in", "Select input, most significant bit (guide)."), "S1": ("sig_in", "Select input (guide)."), "S0": ("sig_in", "Select input, least significant bit (guide)."),
        "Z": ("io", "Common input/output (guide): the signal of the selected channel appears here.")},
       guide=LEARN + "multiplexer-breakout-hookup-guide", accepts=(2.0, 10.0), category="module", interfaces=("Analog mux",), logic_v=5.0, drives=5.0,
       datasheet=("Nexperia 74HC4051 datasheet (SparkFun copy)", CDN + "learn_tutorials/5/5/3/74HC_HCT4051.pdf", "pin functions, E active low"),
       extra_sources=[("SparkFun 74HC4051 breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/BreakoutBoards/SparkFun-74HC4051-8-Channel-Mux-Breakout.pdf", "header pins")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="S0", to=f"{UNO}:D4"), dict(pin="S1", to=f"{UNO}:D5"),
               dict(pin="S2", to=f"{UNO}:D6"), dict(pin="Z", to=f"{UNO}:A0"), dict(pin="E", to=f"{UNO}:GND_1", tie=True)],
       sketch=MUX_SKETCH, sketch_name="read_eight_channels", code_title="Read eight analog signals on one pin",
       chip_text="The 74HC4051 from Nexperia: an 8-channel analog multiplexer/demultiplexer (guide).",
       note="The two rows each have their own GND, VCC and VEE pins, so the second set has the suffix _B in its ids.")

    # ------------------------------------------------------------ 8. LMV358
    bd(9816, "sparkfun-opamp-lmv358", "OpAmp breakout LMV358 (SparkFun)", "LMV358",
       "A small 5 V op-amp board set up as a two-stage amplifier with a gain of 100, built on the LMV358.",
       [["Gain", "100 total, 10 per stage (product page)"], ["Bandwidth", "15.9 kHz as built, over 100 kHz with the feedback capacitors removed (product page)"],
        ["Output current", "source up to 160 mA (product page)"], ["Chip supply", "2.7 V to 5.5 V (datasheet)"], ["Board", "12.7 x 24.13 mm (Eagle file)"]],
       ["The trim pot sets the signal level between the two stages, not the feedback path (product page).",
        "With a gain of 100, a small input clips at the rails: use a millivolt-level signal.",
        "The LMV358 is a rail-to-rail output op-amp for 2.7 V to 5.5 V (datasheet); the board is described as a 5 V part."],
       [("JP1", ["VCC", "GND", "Out", "In"])],
       {"VCC": ("power", "Supply in: the product page calls it a 5 V board; the LMV358 accepts 2.7 V to 5.5 V (datasheet).", {"accepts": [2.7, 5.5]}),
        "Out": ("sig_out", "Amplifier output (gain of 100 in total)."),
        "In": ("sig_in", "Signal input to the first stage.")},
       guide=None, accepts=(2.7, 5.5), category="module", interfaces=("Analog",), logic_v=5.0, drives="vcc",
       datasheet=("TI LMV358 datasheet (ti.com)", "https://www.ti.com/lit/ds/symlink/lmv358.pdf", "2.7 V to 5.5 V supply, rail-to-rail output"),
       extra_sources=[("SparkFun OpAmp Breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/BreakoutBoards/SparkFun_OpAmp_Breakout-LMV358.pdf", "header pins")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="Out", to=f"{UNO}:A0")],
       sketch=OPAMP_SKETCH, sketch_name="read_output", code_title="Read the amplified signal",
       chip_text="The LMV358 from Texas Instruments: a dual low-voltage rail-to-rail output op-amp (product page).",
       note="The trim pot and the feedback capacitors are drawn as simple boxes.")

    # ------------------------------------------------------------ 9. WS2812B
    bd(11820, "sparkfun-ws2812b-breakout", "WS2812B RGB LED breakout (SparkFun)", "WS2812B",
       "One WS2812B addressable RGB LED on a breadboard-friendly board, with data in and data out so you can chain more.",
       [["Colours", "16,777,216 (256 levels per channel) (product page)"], ["Supply", "4.5 V to 5.5 V (datasheet electrical characteristics)"],
        ["Viewing angle", "120 degrees (product page)"], ["Control", "one-wire serial (product page)"], ["Board", "17.78 x 12.7 mm (Eagle file)"]],
       ["It is a 5 V part: the datasheet's electrical characteristics are given at 4.5 V to 5.5 V.",
        "A WS2812B wants its data input at least 0.7 x VDD for a high (datasheet), so a 3.3 V microcontroller driving a 5 V LED may need a level shifter.",
        "Data goes in on DI and the same LED passes it on to DO, so you can chain boards (product page).",
        "The board ships without headers: you solder your own (product page)."],
       [("JP1", ["GND", "DI", "5V"]), ("JP2", ["GND@GND_B", "DO", "5V@5V_B"])],
       {"DI": ("sig_in", "Control data in (DIN)."),
        "DO": ("sig_out", "Control data out (DOUT): the LED re-times and passes the signal to the next LED.", {"drives_v": "vcc"}),
        "5V": ("power", "5 V supply: 4.5 V to 5.5 V (datasheet electrical characteristics).", {"accepts": [4.5, 5.5]})},
       guide=LEARN + "ws2812-breakout-hookup-guide", accepts=(4.5, 5.5), category="module", interfaces=("One-wire LED",), logic_v=5.0, drives="vcc",
       datasheet=("Worldsemi WS2812B datasheet (SparkFun copy)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/WS2812B.pdf", "VDD 4.5 V to 5.5 V, DIN threshold 0.7 VDD"),
       extra_sources=[("SparkFun WS2812B breakout schematic (PDF)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/ws2812b_Breakout_v11.pdf", "header pins")],
       wiring=[dict(pin="5V", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="DI", to=f"{UNO}:D6")],
       sketch=WS_SKETCH, sketch_name="colour_cycle", code_title="Cycle red, green and blue", libs=("Adafruit NeoPixel",),
       chip_text="The WS2812B: an RGB LED with a built-in one-wire controller (product page).",
       note="The 5 V pin of the second header is the same supply as the first.")


if __name__ == "__main__":
    run()
