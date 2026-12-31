"""Batch: Adafruit 3-pin STEMMA boards, stepper drivers and an I2S microphone (adafruit5 group, second run, round 15, batch 13).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin
labels from the Eagle net names where the silkscreen is drawn as shapes, pin texts from the adafruit.com product
page and the learn.adafruit.com guide named in each part's sources.

    python batch_adafruit_13.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, scan_sketch, sensor_code, part, SENSOR_WIRING, GND, p_3vo, UNO)

NOTE_NETS = "Header pads are named from the Eagle net names because the silkscreen is drawn as shapes."
W3 = [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D2")]
NEO_SKETCH = """
// Send a few colors down a NeoPixel-style data line with the Adafruit NeoPixel library.
// Wiring: SIG / DAT input of the board -> D6, board GND -> GND (and the LEDs' own power supply as described in the guide).
// Change NEO_GRB if your LEDs show the wrong colors.

#include <Adafruit_NeoPixel.h>

const int PIN_DATA = 6;
Adafruit_NeoPixel px(1, PIN_DATA, NEO_GRB + NEO_KHZ800);

void setup() {
  px.begin();
  px.setBrightness(60);
}

void loop() {
  uint32_t colors[] = {px.Color(255, 0, 0), px.Color(0, 255, 0), px.Color(0, 0, 255), px.Color(0, 0, 0)};
  for (int i = 0; i < 4; i++) {
    px.setPixelColor(0, colors[i]);
    px.show();
    delay(800);
  }
}
"""


def stepper_sketch(name, en_high_enables):
    en = "HIGH" if en_high_enables else "LOW"
    return f"""
// Spin a stepper with the {name}: STEP and DIR only, library-free.
// Wiring: VDD -> 5V, GND -> GND, STEP -> D2, DIR -> D3, EN -> D4. Motor power goes to the terminal block, not the Arduino.
// Set the current potentiometer before connecting a motor (guide).

const int PIN_STEP = 2;
const int PIN_DIR = 3;
const int PIN_EN = 4;

void setup() {{
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_EN, OUTPUT);
  digitalWrite(PIN_EN, {en});     // {'high enables' if en_high_enables else 'low enables'} the outputs
}}

void loop() {{
  digitalWrite(PIN_DIR, HIGH);
  for (int i = 0; i < 800; i++) {{    // 800 microsteps one way
    digitalWrite(PIN_STEP, HIGH);
    delayMicroseconds(800);
    digitalWrite(PIN_STEP, LOW);
    delayMicroseconds(800);
  }}
  delay(500);
  digitalWrite(PIN_DIR, LOW);
  for (int i = 0; i < 800; i++) {{    // and back
    digitalWrite(PIN_STEP, HIGH);
    delayMicroseconds(800);
    digitalWrite(PIN_STEP, LOW);
    delayMicroseconds(800);
  }}
  delay(500);
}}
"""


MIC_SKETCH = """
// Read audio samples from the ICS-43434 I2S microphone on an ESP32 with the core's ESP_I2S library and print the peak level.
// Wiring: 3V -> 3V3, GND -> GND, BCLK -> GPIO 26, LRCLK -> GPIO 25, DOUT -> GPIO 22. SEL stays unconnected (left channel).

#include <ESP_I2S.h>

I2SClass i2s;
const int PIN_BCLK = 26;
const int PIN_LRC = 25;
const int PIN_DOUT = 22;

void setup() {
  Serial.begin(115200);
  i2s.setPins(PIN_BCLK, PIN_LRC, -1, PIN_DOUT);
  if (!i2s.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_MONO)) {
    Serial.println("I2S did not start");
    while (true) delay(1000);
  }
}

void loop() {
  int32_t buf[256];
  size_t got = i2s.readBytes((char *)buf, sizeof(buf));
  long peak = 0;
  for (size_t i = 0; i < got / 4; i++) {
    long v = buf[i] >> 14;                // keep the top 18 bits
    if (v < 0) v = -v;
    if (v > peak) peak = v;
  }
  Serial.println(peak);
}
"""

PWM_SKETCH = """
// Measure the frequency of the 555 PWM Output board on D2 (50% duty square wave).
// Wiring: VIN -> 5V, GND -> GND, SIG -> D2. Turn the Freq. Adjust trimmer and watch the number change.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  unsigned long hi = pulseIn(PIN_SIG, HIGH, 200000UL);
  unsigned long lo = pulseIn(PIN_SIG, LOW, 200000UL);
  if (hi && lo) {
    Serial.print("frequency about ");
    Serial.print(1000000.0 / (hi + lo));
    Serial.println(" Hz");
  } else {
    Serial.println("no signal (below about 5 Hz, or no power)");
  }
  delay(500);
}
"""

SPDT_SKETCH = """
// Flip the MAX4544 analog switch once a second: SIG high connects COM to NO, SIG low connects COM to NC.
// Wiring: V+ -> 5V, GND -> GND, SIG -> D2. Signals on NO / NC / COM must stay between ground and V+.

const int PIN_SIG = 2;

void setup() {
  pinMode(PIN_SIG, OUTPUT);
}

void loop() {
  digitalWrite(PIN_SIG, HIGH);
  delay(1000);
  digitalWrite(PIN_SIG, LOW);
  delay(1000);
}
"""

if __name__ == "__main__":
    # ============================================================= 1. I2S MEMS mic
    add_board(
        "adafruit-i2s-mems-mic-ics43434", "Adafruit-I2S-MEMS-Microphone-Breakout-PCB", "Adafruit I2S MEMS Microphone Breakout - ICS-43434.brd",
        {"JP2": ["3V", "GND", "BCLK", "DOUT", "LRCLK", "SEL"]}, {},
        "I2S MEMS microphone breakout, ICS-43434 (Adafruit)", "sensor",
        "A digital I2S MEMS microphone (ICS-43434, with the SPH0645LM4H as a drop-in replacement) on a small breakout; 3.3V logic only.",
        ["I2S"],
        [["Sensitivity", "-26 dB FS +-1dB (product page)"],
         ["SNR", "65 dBA high performance mode, 64 dBA low power mode (product page)"],
         ["Current", "490 µA high performance, 230 µA low power (product page)"],
         ["Acoustic overload point", "120 dB SPL (product page)"],
         ["Sample rate", "23 ~ 51.6 kHz high performance, 6.25 ~ 18.75 kHz low power (product page)"],
         ["Power", "1.6V to 3.6V on the 3V pin (guide)"],
         ["Bit clock", "2-4 MHz (guide)"]],
        ["The ICS43434 has been discontinued; the SPH0645LM4H is a drop-in replacement (product page).",
         "The sensing element is on the bottom of the PCB: solder the board upside down so the sound port is on top (guide).",
         "SEL is low by default: the mic transmits on the left channel (mono). Tie it high and it transmits on the right channel (guide).",
         "When LRCLK is low the left channel transmits; when high, the right (guide).",
         "This is a 1.6-3.6V part with no level shifting: never connect it to 5V. It has no Uno wiring here because the Uno has no I2S."],
        srcs("6049", "Adafruit I2S MEMS Microphone Breakout - ICS-43434",
             "digital I2S microphone, sensitivity, SNR, current, overload point and sample rates, ICS43434 discontinued",
             "adafruit-i2s-mems-microphone-breakout", "pinouts", "Adafruit I2S MEMS Microphone Breakout: pinouts",
             "3V (1.6V to 3.6V), GND, BCLK (2-4 MHz), DOUT, LRCLK, SEL channel select",
             "Adafruit-I2S-MEMS-Microphone-Breakout-PCB", "Adafruit I2S MEMS Microphone Breakout - ICS-43434.brd",
             "board outline, holes, the 6-pin header (labels from Eagle net names) and the microphone position"),
        {"3V": ("power", "Power in, 1.6V to 3.6V: make sure your logic level matches (guide).", dict(accepts=[1.6, 3.6])),
         "GND": GND,
         "BCLK": ("sig_in", "Bit clock from the I2S main; should run at 2-4 MHz (guide).", {}),
         "DOUT": ("sig_out", "Data output from the microphone (guide).", dict(drives_v="vcc")),
         "LRCLK": ("sig_in", "Left/right (word select) clock: low transmits the left channel, high the right (guide).", {}),
         "SEL": ("sig_in", "Channel select: low by default (left, mono); tie to high logic for the right channel (guide).", {})},
        [part("chip", "ICS-43434 microphone (Eagle file IC1)", "The I2S MEMS microphone (Eagle file IC1), mounted on the bottom with its port through the board.")],
        {"chip": "IC1"}, None,
        dict(title="Print the microphone peak level (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]),
        "read_i2s_mic", MIC_SKETCH, note=NOTE_NETS + " The sketch uses the ESP32 core's ESP_I2S library.")

    # ============================================================= 2. 555 PWM
    add_board(
        "adafruit-555-pwm-output", "Adafruit-555-PWM-Output-STEMMA-PCB", "Adafruit 555 PWM Output STEMMA.brd",
        {"JP2": ["SIG", "VIN", "GND"]}, {},
        "555 PWM output STEMMA board (Adafruit)", "output",
        "A TLC555 timer board with an adjustable-frequency 50% duty square-wave output, a buffered output and a 3-pin STEMMA JST PH port.",
        ["GPIO"],
        [["Frequency ranges", "approximately 1.5K~25 KHz or 15~250 Hz, picked with a slide switch (product page, guide)"],
         ["Supply", "3V to 12VDC on VIN (guide)"],
         ["Output drive", "74HC1G04 buffer, sinks or sources up to 12.5mA (guide)"],
         ["Duty cycle", "50%, fixed (guide)"]],
        ["The onboard regulator pins the input to the 555 and the buffer to 5V max, so between 3V and 5V power the signal peak equals the supply and above 5V it is pegged to 5V (guide).",
         "The 50% duty cycle cannot be changed (guide).",
         "The trimmer pot at the end labeled Freq. Adjust tunes the frequency within the range picked by the slide switch (guide).",
         "The red LED lights when a signal is output; the green ON LED shows power. Both have cut jumpers on the back (guide).",
         "The JST PH port carries GND (black), VIN (red) and SIG (white) (guide). The breadboard header and the JST port are the same three nets."],
        srcs("5963", "Adafruit 555 PWM Output STEMMA - 1.5K~25 KHz or 1.5~250 Hz - STEMMA JST PH 2mm",
             "fully-assembled 555 timer board, adjustable frequency 50% duty square wave, ranges 1.5K~25 KHz and 15~250 Hz",
             "adafruit-555-pwm-output-stemma", "pinouts", "Adafruit 555 PWM Output STEMMA: pinouts",
             "VIN 3V to 12VDC, GND, SIG output (74HC1G04 buffer, 12.5mA), range switch, Freq. Adjust trimmer, LEDs and jumpers",
             "Adafruit-555-PWM-Output-STEMMA-PCB", "Adafruit 555 PWM Output STEMMA.brd",
             "board outline, holes, the 3-pin header (labels from Eagle net names), the 555, buffer, regulator and switch positions"),
        {"SIG": ("sig_out", "Output of the 555 timer: a DC square wave driven by a 74HC1G04 buffer, up to 12.5mA sink or source (guide). Peaks at the supply voltage up to 5V.", dict(drives_v=5.0)),
         "VIN": ("power", "Power in, 3V to 12VDC (guide).", dict(accepts=[3.0, 12.0])),
         "GND": GND},
        [part("timer", "TLC555 timer (Eagle file IC1, SOIC-8)", "The TLC555 timer (Eagle file IC1, 8-pin SOIC)."),
         part("buffer", "74HC1G04 buffer (Eagle file U1)", "The inverting buffer that drives the output (Eagle file U1, SC70-5)."),
         part("regulator", "5V regulator (Eagle file U2)", "The MIC5225-5.0 regulator that limits the 555 supply to 5V (Eagle file U2)."),
         part("switch", "Range switch (Eagle file SW1)", "The slide switch picking the frequency range (guide).")],
        {"timer": "IC1", "buffer": "U1", "regulator": "U2", "switch": "SW1"}, W3,
        dict(title="Measure the 555 output frequency", fqbn="arduino:avr:uno", libraries=[]),
        "measure_555", PWM_SKETCH, note=NOTE_NETS + " The breadboard header (JP2) is modelled; the other through-hole pad row is drawn but not listed.")

    # ============================================================= 3. NeoRGB
    add_board(
        "adafruit-neorgb-stemma", "Adafruit-NeoRGB-Stemma-PCB", "Adafruit NeoRGB Stemma Rev B.brd",
        {"JP1": ["SIG", "VIN", "GND"], "JP4": ["GND", "VIN", "RED", "GRN", "BLU"]}, {},
        "NeoRGB STEMMA, NeoPixel to RGB PWM LEDs (Adafruit)", "output",
        "A board that converts a NeoPixel data signal, with a WS2811F chip, to three N-channel FETs driving a common-anode RGB LED strip, with a 3-pin STEMMA JST PH port and a 5-pin terminal block.",
        ["GPIO"],
        [["LED supply", "3-16VDC on VIN (guide)"],
         ["Per channel", "3 Amps with 50milliOhm Ron (product page); up to 16V (product page)"],
         ["Signal", "NeoPixel-compatible, 3 or 5V logic, 800KHz (guide, product page)"],
         ["JST PH rating", "2A input (guide)"],
         ["Board", "24.5mm x 17.9mm x 10.3mm (product page)"]],
        ["For common-anode RGB LED strips or LEDs only: the FETs sink current on the RED, GRN and BLU outputs (product page).",
         "Use a VIN that matches the LED strip, such as 12V for a 12V strip (guide).",
         "If you use more than 2A in total across the three channels, wire the supply to the terminal block, because the JST PH connector is only rated for 2A (guide).",
         "A design update of February 13, 2025 added a level shifter so 3V and 5V NeoPixel signals both work (product page).",
         "Neo In and Neo Out edge pads let you chain several boards (guide); they are not modelled."],
        srcs("5888", "Adafruit NeoRGB Stemma - NeoPixel to RGB PWM LEDs and Strips - STEMMA JST PH 2mm",
             "WS2811F to AO3406 FETs, 3 Amps per channel, up to 16V, level shifter update, board dimensions",
             "adafruit-neorgb-stemma", "pinouts", "Adafruit NeoRGB Stemma: pinouts",
             "JST PH GND, VIN (3-16VDC, 2A), SIG / Neo In, terminal block GND, VIN, RED, GRN, BLU, Neo In and Neo Out pins",
             "Adafruit-NeoRGB-Stemma-PCB", "Adafruit NeoRGB Stemma Rev B.brd",
             "board outline, holes, the 3-pin header and the 5-pin terminal block (labels from Eagle net names), the WS2811F, FET and regulator positions"),
        {"SIG": ("sig_in", "NeoPixel-compatible data input, 3 or 5V logic (guide).", {}),
         "VIN": ("power", "Power for the RGB LED(s), 3-16VDC: match your LEDs (guide).", dict(accepts=[3.0, 16.0])),
         "GND": GND,
         "GND_2": ("gnd", "Terminal block ground, same net as GND (guide).", {}),
         "VIN_2": ("power", "Terminal block power input for the LEDs, same net as VIN, 3-16VDC; use it above 2A (guide).", dict(accepts=[3.0, 16.0])),
         "RED": ("sig_out", "Red channel output from the WS2811 stage (FET sinking to ground): connect to the red input of the strip (guide).", {}),
         "GRN": ("sig_out", "Green channel output: connect to the green input of the strip (guide).", {}),
         "BLU": ("sig_out", "Blue channel output: connect to the blue input of the strip (guide).", {})},
        [part("chip", "WS2811F driver (Eagle file IC1, FSOP-8)", "The WS2811F LED driver that decodes the NeoPixel signal (Eagle file IC1)."),
         part("fet_1", "Output FET (Eagle file Q1)", "AO3406 N-channel FET on one of the three outputs (Eagle file Q1)."),
         part("fet_2", "Output FET (Eagle file Q2)", "AO3406 N-channel FET on one of the three outputs (Eagle file Q2)."),
         part("fet_3", "Output FET (Eagle file Q3)", "AO3406 N-channel FET on one of the three outputs (Eagle file Q3).")],
        {"chip": "IC1", "fet_1": "Q1", "fet_2": "Q2", "fet_3": "Q3"},
        [dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D6")],
        dict(title="Send NeoPixel colors to the NeoRGB board", fqbn="arduino:avr:uno", libraries=["Adafruit NeoPixel"]),
        "neorgb_colors", NEO_SKETCH,
        note=NOTE_NETS + " The Eagle file is revision B. The FET order Q1-Q3 and which channel each drives is not stated in the sources; the three are drawn without per-channel meaning.")

    # ============================================================= 4. Pixel Shifter
    add_board(
        "adafruit-pixel-shifter", "Adafruit-Pixel-Shifter-PCB", "Adafruit Pixel Shifter.brd",
        {"JP4": ["G", "V", "DAT", "CLK"], "JP1": ["C5", "!D5", "D5", "G"]}, {},
        "Pixel Shifter level shifter for addressable LEDs (Adafruit)", "output",
        "An in-line level shifter that lifts 3V data and clock to 5V for NeoPixels, DotStars and similar, with an inverted data output for TM1814-type LEDs.",
        ["GPIO"],
        [["Power", "3V to 5V on V (guide)"],
         ["Outputs", "D5, inverted !D5 and C5, all 5V level shifted (guide)"],
         ["Board", "25.5mm x 15.0mm x 10.2mm (product page)"]],
        ["!D5 is the inverted data output for LED variants like the TM1814 that want inverted signal levels (guide).",
         "C5 is the clock output for clocked LEDs such as DotStars (SK9822) (guide).",
         "An onboard NeoPixel on the data line lets you verify the signal; the Neo jumper on the back cuts its power (guide).",
         "Give V the same power as your microcontroller's logic level (guide)."],
        srcs("6066", "Adafruit Pixel Shifter - For Addressable LEDs",
             "level shifts addressable LED data to 5V, inverted output for TM1814, board dimensions",
             "adafruit-pixel-shifter", "pinouts", "Adafruit Pixel Shifter: pinouts",
             "V (3V to 5V), G, DAT and CLK inputs, D5, !D5 and C5 level shifted outputs, onboard NeoPixel and Neo jumper",
             "Adafruit-Pixel-Shifter-PCB", "Adafruit Pixel Shifter.brd",
             "board outline, holes, both 4-pin terminal blocks (labels from the guide), the shifter chips and onboard LED positions"),
        {"V": ("power", "Power in, 3V to 5V: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0])),
         "G": GND, "G_2": ("gnd", "Ground of the output terminal block, same net as G (Eagle file).", {}),
         "DAT": ("sig_in", "Data line input from your microcontroller (guide).", {}),
         "CLK": ("sig_in", "Clock line input from your microcontroller, for clocked LEDs (guide).", {}),
         "D5": ("sig_out", "5V level shifted data output to the LEDs (guide).", dict(drives_v=5.0)),
         "D5_N": ("sig_out", "Inverted 5V level shifted data output, for LEDs like the TM1814 that want inverted levels (guide).", dict(drives_v=5.0)),
         "C5": ("sig_out", "5V level shifted clock output to the LEDs (guide).", dict(drives_v=5.0))},
        [part("shifter", "Level shifter chip (Eagle file IC2)", "The 74HCT2G34 buffer that does the shifting (Eagle file IC2)."),
         part("led", "NeoPixel LED (Eagle file LED1)", "The onboard NeoPixel on the data line (guide).")],
        {"shifter": "IC2", "led": "LED1"},
        [dict(pin="V", to=f"{UNO}:5V"), dict(pin="G", to=f"{UNO}:GND_1"), dict(pin="DAT", to=f"{UNO}:D6")],
        dict(title="Send NeoPixel colors through the Pixel Shifter", fqbn="arduino:avr:uno", libraries=["Adafruit NeoPixel"]),
        "pixel_shifter_colors", NEO_SKETCH,
        note="Terminal-block pads are named from the guide's labels (G, V, DAT, CLK, C5, !D5, D5); the Eagle nets name them GND, VIN, DAT_3V, CLK_3V, CLK_5V, !DAT_5V, DAT_5V.")

    # ============================================================= 5. Analog SPDT
    add_board(
        "adafruit-analog-spdt-max4544", "Adafruit-STEMMA-Analog-SPDT-Switch-PCB", "Adafruit STEMMA Analog SPDT Switch.brd",
        {"JP4": ["GND", "V+", "SIG", "NO", "COM", "NC"]}, {"V+": "VPLUS"},
        "STEMMA analog SPDT switch, MAX4544 (Adafruit)", "output",
        "A MAX4544 analog single-pole double-throw switch for signals up to 12V, with a 3-pin STEMMA JST PH port and NO / COM / NC pads.",
        ["GPIO", "analog"],
        [["Supply", "3-12VDC on V+ (guide)"],
         ["Switchable signals", "up to 12V (product page)"],
         ["Select input", "digital, minimum logic level 2.5VDC (guide)"],
         ["Board", "25.3mm x 17.8mm x 10.1mm (product page)"]],
        ["SIG low connects COM to NC and disconnects NO; SIG high connects COM to NO and disconnects NC (product page, guide).",
         "V+ must be higher than the highest analog voltage you switch: you cannot power it from 3.3V and switch 6V (guide).",
         "These are analog signal paths, not power paths: they cannot source or sink current, and no negative voltage may be applied (guide).",
         "NO, NC and COM are on the side edge and also on a 3-pin terminal block (guide).",
         "SIG needs a minimum logic level of 2.5VDC (guide)."],
        srcs("5892", "Adafruit STEMMA Analog SPDT Switch - MAX4544 12V - JST PH 2mm",
             "MAX4544 SPDT analog switch for signals up to 12V, NO / NC / COM behaviour, board dimensions",
             "adafruit-stemma-analog-spdt-switch", "pinouts", "Adafruit STEMMA Analog SPDT Switch: pinouts",
             "V+ (3-12VDC), GND, SIG (min 2.5VDC), NO, NC, COM, signal and power LEDs, JST PH wire colors",
             "Adafruit-STEMMA-Analog-SPDT-Switch-PCB", "Adafruit STEMMA Analog SPDT Switch.brd",
             "board outline, holes, the 6-pin header (labels from Eagle net names) and the MAX4544 position"),
        {"GND": GND,
         "VPLUS": ("power", "Power for the MAX4544, 3-12VDC; must be higher than the highest analog voltage you switch (guide).", dict(accepts=[3.0, 12.0])),
         "SIG": ("sig_in", "Selection input, minimum logic level 2.5VDC: low connects COM to NC, high connects COM to NO (guide).", {}),
         "NO": ("analog", "Normally open: connected to COM when SIG is high. Analog signals only (guide).", {}),
         "COM": ("analog", "Common output of the switch (guide).", {}),
         "NC": ("analog", "Normally closed: connected to COM when SIG is low. Analog signals only (guide).", {})},
        [part("chip", "MAX4544 switch (Eagle file X1, SOT-23-6)", "The MAX4544 analog SPDT switch (Eagle file X1).")],
        {"chip": "X1"},
        [dict(pin="VPLUS", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D2")],
        dict(title="Flip the analog switch once a second", fqbn="arduino:avr:uno", libraries=[]),
        "flip_max4544", SPDT_SKETCH, note=NOTE_NETS + " The 3-pin terminal block repeats NC, COM and NO and is drawn but not listed.")

    # ============================================================= 6. TMC2209
    add_board(
        "adafruit-tmc2209", "Adafruit-TMC2209-Breakout-PCB", "Adafruit TMC2209 Stepper Motor Driver.brd",
        {"JP4": ["VDD", "GND", "DIR", "STEP", "MS1", "MS2", "DIAG", "INDEX", "UART", "EN"], "JP1": ["1B", "1A", "2A", "2B", "GND", "+"]},
        {"+": "VMOT"},
        "TMC2209 stepper motor driver breakout (Adafruit)", "module",
        "A Trinamic TMC2209 silent stepper driver with step/dir control, 1/8 microstepping by default, optional UART and a terminal block for the motor.",
        ["GPIO", "UART"],
        [["Motor supply", "5V to 29VDC on the terminal block + (guide)"],
         ["Logic supply", "3.3V to 5V on VDD (guide)"],
         ["Current", "up to 2A max with the potentiometer all the way right (guide)"],
         ["Default microstepping", "1/8, with MS1 and MS2 open or low (guide)"],
         ["Board", "26.6mm x 24.1mm x 10.3mm (product page)"]],
        ["Set the current potentiometer on the right before you connect a motor: high currents heat the driver and the stepper, and you may need a heatsink (guide).",
         "DIR high turns the motor clockwise, DIR low counterclockwise. Toggle STEP to take one microstep (guide).",
         "EN is active low: pull it high to disable the output to the motor (guide).",
         "DIAG goes high when a problem stops the driver working. INDEX goes high at the zero position of the microstep counter, every 4 full steps (guide).",
         "UART is a single-pin serial port with auto-baud detection, not needed for basic control (guide).",
         "The SPRD jumper on the front, open by default, selects StealthChop (quietest); soldered closed ties SPREAD to VDD for SpreadCycle (guide)."],
        srcs("6121", "Adafruit TMC2209 Stepper Motor Driver Breakout Board",
             "TMC2209 stepper driver, STEP and DIR control, board dimensions",
             "adafruit-tmc2209-stepper-motor-driver-breakout-board", "pinouts", "Adafruit TMC2209 Stepper Motor Driver Breakout Board: pinouts",
             "VDD (3.3V to 5V), motor + (5V to 29VDC), GND, DIR, STEP, MS1, MS2, DIAG, INDEX, UART, EN, 1A 1B 2A 2B, current pot (2A), SPRD jumper",
             "Adafruit-TMC2209-Breakout-PCB", "Adafruit TMC2209 Stepper Motor Driver.brd",
             "board outline, holes, the 10-pin header and the 6-pin terminal block (labels from the guide and Eagle nets), the TMC2209 and LED positions"),
        {"VDD": ("power", "Logic supply, 3.3V to 5V: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.3, 5.0])),
         "GND": GND, "GND_2": ("gnd", "Motor-side ground on the terminal block, common with logic ground (guide).", {}),
         "DIR": ("sig_in", "Direction: high turns the motor clockwise, low counterclockwise (guide).", {}),
         "STEP": ("sig_in", "Toggle to take one step or microstep at a time (guide).", {}),
         "MS1": ("sig_in", "Microstep select 1: with MS2 picks the microstep mode; both open or low is 1/8 (guide).", {}),
         "MS2": ("sig_in", "Microstep select 2 (guide).", {}),
         "DIAG": ("sig_out", "Diagnostic output: driven high if a problem stops the driver working (guide).", {}),
         "INDEX": ("sig_out", "Index output: high at the zero position of the microstep counter, every 4 full steps (guide).", {}),
         "UART": ("io", "Single-pin serial port with auto-baud detection for configuration and diagnostics (guide).", {}),
         "EN": ("sig_in", "Enable, active low: pull high to disable the output to the motors (guide).", {}),
         "VMOT": ("power", "Motor voltage input (+ on the terminal block), 5V to 29VDC (guide).", dict(accepts=[5.0, 29.0])),
         "1A": ("sig_out", "Motor winding output 1A (DMOS bridge 1) (guide).", {}),
         "1B": ("sig_out", "Motor winding output 1B (DMOS bridge 1) (guide).", {}),
         "2A": ("sig_out", "Motor winding output 2A (DMOS bridge 2) (guide).", {}),
         "2B": ("sig_out", "Motor winding output 2B (DMOS bridge 2) (guide).", {})},
        [part("chip", "TMC2209 driver (Eagle file X1, QFN-28)", "The TMC2209 stepper driver (Eagle file X1, 28-pin QFN).")],
        {"chip": "X1"},
        [dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="STEP", to=f"{UNO}:D2"),
         dict(pin="DIR", to=f"{UNO}:D3"), dict(pin="EN", to=f"{UNO}:D4")],
        dict(title="Spin a stepper back and forth", fqbn="arduino:avr:uno", libraries=[]),
        "step_tmc2209", stepper_sketch("TMC2209", False),
        note=NOTE_NETS + " Terminal-block pads: the guide names the coil outputs 1A, 1B, 2A, 2B and the supply + and -; the Eagle nets are OUT1B, OUT1A, OUT2A, OUT2B, GND, VMOTOR in pad order.")

    # ============================================================= 7. STSPIN220
    add_board(
        "adafruit-stspin220", "Adafruit-STSPIN220-Stepper-Motor-Driver-Breakout-Board-PCB", "Adafruit STSPIN220 Stepper Motor Driver.brd",
        {"JP2": ["VDD", "GND", "DIR", "STEP", "MS1", "MS2", "EN", "RST"], "JP1": ["1A", "2A", "2B", "1B", "GND", "+"]},
        {"+": "VMOT"},
        "STSPIN220 stepper motor driver breakout (Adafruit)", "module",
        "An ST STSPIN220 low-voltage stepper driver with a step/dir interface, 1/16 microstepping by default and a terminal block for the motor.",
        ["GPIO"],
        [["Motor supply", "1.8-10VDC on the terminal block + (guide)"],
         ["Logic supply", "3.3V to 5V on VDD (guide)"],
         ["Current", "up to about 1.3A max with the potentiometer all the way right (guide)"],
         ["Default microstepping", "1/16, with all four mode pins open or high (guide)"],
         ["Board", "27.0mm x 24.0mm x 10.0mm (product page)"]],
        ["The coils are matched as 1A/2A and 1B/2B (guide).",
         "Set the current potentiometer before you connect a motor (guide).",
         "DIR high turns the motor clockwise, low counterclockwise. Toggle STEP to take one microstep (guide).",
         "EN is active high: pull it low to disable the output to the motors (guide).",
         "RST: pull it low to reset the chip. The microstep mode is latched at power-up, so reset the board with RST to enable a new mode (guide).",
         "MS1 and MS2 are pulled high or low in combination with DIR and STEP to pick the mode; the guide has the table (guide)."],
        srcs("6353", "Adafruit STSPIN220 Stepper Motor Driver Breakout Board",
             "STSPIN220 stepper driver, step and dir control, board dimensions",
             "adafruit-stspin220-stepper-motor-driver-breakout-board", "pinouts", "Adafruit STSPIN220 Stepper Motor Driver Breakout Board: pinouts",
             "VDD (3.3V to 5V), motor + (1.8-10VDC), GND, DIR, STEP, MS1, MS2, EN, RST, 1A 2A 1B 2B, current pot (about 1.3A)",
             "Adafruit-STSPIN220-Stepper-Motor-Driver-Breakout-Board-PCB", "Adafruit STSPIN220 Stepper Motor Driver.brd",
             "board outline, holes, the 8-pin header and the 6-pin terminal block (labels from the guide and Eagle nets), the STSPIN220 and LED positions"),
        {"VDD": ("power", "Logic supply, 3.3V to 5V: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.3, 5.0])),
         "GND": GND, "GND_2": ("gnd", "Motor-side ground on the terminal block, common with logic ground (guide).", {}),
         "DIR": ("sig_in", "Direction: high turns the motor clockwise, low counterclockwise (guide).", {}),
         "STEP": ("sig_in", "Toggle to take one step or microstep at a time (guide).", {}),
         "MS1": ("sig_in", "Microstep select 1: used with MS2, DIR and STEP to pick the microstep mode (guide).", {}),
         "MS2": ("sig_in", "Microstep select 2 (guide).", {}),
         "EN": ("sig_in", "Enable, active high: pull low to disable the output to the motors (guide).", {}),
         "RST": ("sig_in", "Reset: pull low to reset the STSPIN220; also used when setting the microstep mode (guide).", {}),
         "VMOT": ("power", "Motor voltage input (+ on the terminal block), 1.8-10VDC (guide).", dict(accepts=[1.8, 10.0])),
         "1A": ("sig_out", "Motor winding output 1A (DMOS bridge 1) (guide).", {}),
         "2A": ("sig_out", "Motor winding output 2A (DMOS bridge 1) (guide).", {}),
         "2B": ("sig_out", "Motor winding output 2B (DMOS bridge 2) (guide).", {}),
         "1B": ("sig_out", "Motor winding output 1B (DMOS bridge 2) (guide).", {})},
        [part("chip", "STSPIN220 driver (Eagle file X1, PVQFN-16)", "The STSPIN220 stepper driver (Eagle file X1, 16-pin PVQFN).")],
        {"chip": "X1"},
        [dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="STEP", to=f"{UNO}:D2"),
         dict(pin="DIR", to=f"{UNO}:D3"), dict(pin="EN", to=f"{UNO}:D4")],
        dict(title="Spin a stepper back and forth", fqbn="arduino:avr:uno", libraries=[]),
        "step_stspin220", stepper_sketch("STSPIN220", True),
        note=NOTE_NETS + " Terminal-block pads in pad order: OUTA1, OUTA2, OUTB2, OUTB1, GND, VMOTOR in the Eagle nets, here named by the guide's 1A, 2A, 2B, 1B and +.")
