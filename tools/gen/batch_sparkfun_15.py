"""Batch: SparkFun breakout boards, part 8 (sparkfun4 group, second run, round 15): mono audio amp, nano power timer, two PIR breakouts, 16-channel mux,
INA169 current monitor, AT42QT1010 touch, VM2020 microphone, TMC6300 three-phase driver, PCA9306 level translator, MPR121.

    python batch_sparkfun_15.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py. Pad names come from SparkFun's own Eagle .brd silkscreen where it is clear, and from the net names
in the Eagle schematic (.sch, same commit) where it is not; those are written with '='.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401
from common import UNO

EG.update({
    11044: ("Mono_Audio_Amp_Breakout-TPA2005D1", "6940d8885472e2e106bd6d25cc586e51ed969df5", "Hardware/SparkFun_Mono_Audio_Amp-TPA2005D1.brd"),
    15353: ("SparkFun_TPL5110_Nano_Power_Timer", "2d8d2cce78c7de05692d414d517ff05b5ec02b5c", "Hardware/SparkFun_TPL5110_Nano_Power_Switch.brd"),
    17372: ("SparkFun_PIR_Breakout", "e1c86b1847447b501164085ba2aaa37a6c01d97a", "Hardware/SparkFun_PIR_Breakout.brd"),
    17373: ("SparkFun_PIR_Breakout", "e1c86b1847447b501164085ba2aaa37a6c01d97a", "Hardware/SparkFun_PIR_Breakout.brd"),
    9540: ("Full_Bridge_Motor_Driver_Breakout-L298N", "8b81b873540e59a232a5abee3694d54799e0bcac", "Hardware/SparkFun_Full_Bridge_Motor_Driver_Breakout-L298N.brd"),
    12040: ("INA169_Breakout", "42a78dbe618fe314bf3a39a4d541c42765d4087b", "Hardware/INA169_Breakout.brd"),
    12041: ("AT42QT1010_Capacitive_Touch_Breakout", "333b46787981af4b0e9b28c46165f292fdfa80b6", "Hardware/AT42QT1010_Capacitive_Touch_Breakout.brd"),
    21537: ("SparkFun_Analog_MEMS_Microphone_Breakout_VM2020", "6e1a3c4411be6ae6e8a66e95802ea737a7c0f78f", "Hardware/SparkFun_Analog_MEMS_Microphone_Breakout_VM2020.brd"),
    21867: ("SparkFun_Three_Phase_Motor_Driver-TMC6300", "f433cc1b029a5708e7543077d739bb578b183f4b", "Hardware/SparkFun_TMC6300_Breakout.brd"),
    15439: ("PCA9306_Level_Translator_Breakout", "900d87cd963127ef8dbb335c340fc24a5815aa8b", "Hardware/SparkFun_Level_Translator_PCA9306.brd"),
    9056: ("Analog_Digital_MUX_Breakout", "f7f2eeb117617e67ab8442edc7ba767d19f0fd75", "Hardware/Analog-Digital-Mux-Breakout.brd"),
    14475: ("Noisy_Cricket-1.5W_Stereo_Amplifier_Breakout", "c05b1adf3482b8451d1671fbe98b7dc2108ef066", "Hardware/SparkFun_Noisy_Cricket.brd"),
    9695: ("MPR121_Capacitive_Touch_Breakout", "5d6699bb80b02e3dfca946e936331843a11e209c", "Hardware/MPR121-Breakout-v13.brd"),
})

TPA_SKETCH = """
// SparkFun Mono Audio Amp (TPA2005D1): play a tone through it, no library.
// Wiring: VCC -> 5V, GND -> GND, IN+ -> D9, IN- -> GND, speaker (8 ohm) across OUT+ and OUT- (not to ground).
// Leave SDN alone: it has a pull-up, so the amplifier is on. A raw 5 V square wave is loud; add a volume pot on the volume header or a resistor in series.

void setup() {
  tone(9, 440);                   // 440 Hz on pin 9
}

void loop() {
}
"""

TPL_SKETCH = """
// SparkFun Nano Power Timer (TPL5110): tell the timer you are finished, no library.
// Wiring: DONE -> D4, GND -> GND. The Uno is powered from the board's VDD OUT pin and GND (not from USB at the same time).
// The timer switches the power on after the delay set by the DIP switch. When the work is done, a LOW to HIGH pulse on DONE
// switches the power off again until the next interval (guide).

int led = 13;
int donePin = 4;

void setup() {
  pinMode(led, OUTPUT);
  pinMode(donePin, OUTPUT);
  digitalWrite(donePin, LOW);
}

void loop() {
  digitalWrite(led, HIGH);        // do some work
  delay(1000);
  digitalWrite(led, LOW);
  delay(1000);
  digitalWrite(donePin, HIGH);    // work finished: ask the timer to cut the power
  delay(100);
  digitalWrite(donePin, LOW);
}
"""

PIR_SKETCH = """
// SparkFun PIR breakout: print when motion is seen, no library.
// Wiring: 3V3 -> {supply}, GND -> GND, OUT -> D2.
// OUT goes high while the PIR sees motion. Wait for the settling time after power-up before trusting it.

const int PIR = 2;

void setup() {{
  Serial.begin(9600);
  pinMode(PIR, INPUT);
}}

void loop() {{
  Serial.println(digitalRead(PIR) ? "motion" : "quiet");
  delay(250);
}}
"""

MUX_SKETCH = """
// SparkFun CD74HC4067 mux: read 16 analog sensors on one pin, no library.
// Wiring: S0..S3 -> D4..D7, SIG -> A0, VCC -> 5V, GND -> GND, EN -> GND. Sensors go on C0 to C15.

const int S[4] = {4, 5, 6, 7};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(S[i], OUTPUT);
}

void loop() {
  for (int ch = 0; ch < 16; ch++) {
    for (int b = 0; b < 4; b++) digitalWrite(S[b], (ch >> b) & 1);   // S0 is the least significant bit
    delayMicroseconds(50);        // let the switch settle
    Serial.print(analogRead(A0));
    Serial.print(ch < 15 ? ", " : "\\n");
  }
  delay(500);
}
"""

INA_SKETCH = """
// SparkFun INA169 current monitor: turn VOUT into amps, no library.
// Wiring: VCC -> 5V, GND -> GND, VOUT -> A0. Put the load's positive supply wire through VIN+ then VIN-, so the current flows through
// the 10 ohm shunt (the supply side goes to VIN+). The INA169 measures DC only.
// Is = Vout * 1000 / (Rs * Rl) with the board's Rs = 10 ohm and Rl = 10 kOhm (guide): amps = Vout / 100.

const int SENSE = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float vout = analogRead(SENSE) * 5.0 / 1023.0;
  float amps = vout * 1000.0 / (10.0 * 10000.0);
  Serial.print(vout, 3);
  Serial.print(" V   ");
  Serial.print(amps * 1000.0, 2);
  Serial.println(" mA");
  delay(300);
}
"""

QT_SKETCH = """
// SparkFun AT42QT1010 capacitive touch: read the touch pad, no library.
// Wiring: VDD -> 5V, GND -> GND, OUT -> D2.
// OUT is high while the pad is touched and low otherwise.

const int TOUCH = 2;

void setup() {
  Serial.begin(9600);
  pinMode(TOUCH, INPUT);
}

void loop() {
  Serial.println(digitalRead(TOUCH) ? "touched" : "not touched");
  delay(200);
}
"""

VM_SKETCH = """
// SparkFun VM2020 analog MEMS microphone: measure the sound level from the differential output, no library.
// Wiring: VCC -> 3V3, GND -> GND, OUT+ -> A0, OUT- -> A1.
// Both outputs sit at about 0.8 V DC and move in opposite directions with sound (datasheet), so the signal is (OUT+ minus OUT-).
// This sketch takes the peak-to-peak value of that difference over 50 ms.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023, hi = -1023;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int d = analogRead(A0) - analogRead(A1);
    if (d < lo) lo = d;
    if (d > hi) hi = d;
  }
  Serial.println(hi - lo);
}
"""

TMC_SKETCH = """
// SparkFun TMC6300 three-phase driver: run a small brushed DC motor between phases U and V, no library.
// Wiring: VIO -> 5V (this pin also enables the chip), GND -> GND, UH -> D9, UL -> D8, VH -> D10, VL -> D7, WH -> GND, WL -> GND.
// Power VIN (2 V to 11 V) from the motor supply, with its ground joined to the Uno's. Motor across U and V.
// Never switch the high and low side of one phase on together. Here one phase is high while the other is low.

const int UH = 9, UL = 8, VH = 10, VL = 7;

void allOff() {
  digitalWrite(UH, LOW); digitalWrite(UL, LOW);
  digitalWrite(VH, LOW); digitalWrite(VL, LOW);
}

void setup() {
  pinMode(UH, OUTPUT); pinMode(UL, OUTPUT);
  pinMode(VH, OUTPUT); pinMode(VL, OUTPUT);
  allOff();
}

void loop() {
  allOff();
  digitalWrite(VL, HIGH);         // V side pulled to ground
  analogWrite(UH, 150);           // U side pulsed to the supply
  delay(2000);
  analogWrite(UH, 0);
  allOff();
  delay(500);
  digitalWrite(UL, HIGH);         // reverse
  analogWrite(VH, 150);
  delay(2000);
  analogWrite(VH, 0);
  allOff();
  delay(500);
}
"""

MPR_SKETCH = """
// SparkFun MPR121 capacitive touch: read which electrodes are touched, no library.
// Wiring: 3.3V -> 3V3, GND -> GND, SDA -> A4, SCL -> A5, IRQ -> D2 (optional).
// The chip needs its thresholds and run mode set before it reports touches (datasheet registers 0x41 to 0x5A and 0x5E).

#include <Wire.h>

const byte ADDR = 0x5A;

void writeReg(byte reg, byte val) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  writeReg(0x80, 0x63);           // soft reset
  delay(10);
  writeReg(0x5E, 0x00);           // stop mode while configuring
  for (byte i = 0; i < 12; i++) {
    writeReg(0x41 + 2 * i, 12);   // touch threshold
    writeReg(0x42 + 2 * i, 6);    // release threshold
  }
  writeReg(0x5E, 0x8F);           // run mode, all 12 electrodes
}

void loop() {
  Wire.beginTransmission(ADDR);
  Wire.write(0x00);               // touch status registers
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, (byte)2);
  unsigned int touched = Wire.read();
  touched |= (unsigned int)Wire.read() << 8;
  Serial.println(touched & 0x0FFF, BIN);
  delay(200);
}
"""


def run():
    # ------------------------------------------------------------ 1. TPA2005D1 mono amp
    bd(11044, "sparkfun-mono-amp-tpa2005d1", "Mono audio amp breakout TPA2005D1 (SparkFun)", "TPA2005",
       "A tiny class-D audio amplifier board: it takes a small audio signal and drives an 8 ohm speaker with up to 1.4 W, with low heat, using the TI TPA2005D1.",
       [["Output power", "1.4 W into 8 ohm (product page)"], ["Supply", "2.5 V to 5.5 V (product page)"], ["Inputs", "fully differential; can also take a ground-referenced signal (product page)"],
        ["Output", "250 kHz PWM-like class-D signal (product page)"]],
       ["Connect the speaker across OUT+ and OUT- only. Neither output is ground: both are driven, so do not tie one to ground (class-D bridge output).",
        "The amplifier switches at 250 kHz, so keep it as close to the speaker as you can to limit interference (product page).",
        "The SDN pin has a pull-up, so the amplifier is on when you leave it alone; pull it low to shut it down (product page).",
        "A 4 ohm speaker only works up to 4.2 V supply (TPA2005D1 datasheet); with 5 V use 8 ohm or more."],
       [("JP2", ["=IN+@IN_P", "=IN-@IN_N"]), ("JP3", ["=OUT+@OUT_P", "=OUT-@OUT_N"]), ("JP1", ["=SDN@SDN", "=VCC@VCC", "=GND@GND"]),
        ("JP4", ["=POT IN+@POT_P", "=POT WIPER@POT_W", "=POT IN-@POT_N"])],
       {"IN+": ("sig_in", "Audio input, non-inverting (schematic net IN+)."),
        "IN-": ("sig_in", "Audio input, inverting (schematic net IN-). Tie it to ground for a single-ended signal (product page: it can take a ground-referenced signal)."),
        "OUT+": ("lead", "Speaker output + (schematic net OUT+). Put the speaker across OUT+ and OUT-."),
        "OUT-": ("lead", "Speaker output - (schematic net OUT-). Do not connect it to ground."),
        "SDN": ("sig_in", "Shutdown, active low (schematic net SDN*), with a pull-up on the board: low shuts the amplifier down (product page)."),
        "VCC": ("power", "Supply in: 2.5 V to 5.5 V (product page).", {"accepts": [2.5, 5.5]}),
        "POT IN+": ("lead", "Volume header pin 1, connected to the IN+ input (schematic); a 10 kOhm pot goes across the header (product page)."),
        "POT WIPER": ("lead", "Volume header middle pin (the pot's wiper, schematic net N$1)."),
        "POT IN-": ("lead", "Volume header pin 3, connected to the IN- input (schematic).")},
       guide=None, accepts=(2.5, 5.5), category="module", interfaces=("Analog audio",), logic_v=5.0, drives=0,
       datasheet=("TI TPA2005D1 datasheet (SparkFun copy)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/tpa2005d1.pdf", "supply range, 4 ohm and 8 ohm limits, shutdown"),
       extra_sources=[("SparkFun Mono Audio Amp Eagle schematic", gh(11044, "Hardware/SparkFun_Mono_Audio_Amp-TPA2005D1.sch"), "net names of the headers (IN+, IN-, OUT+, OUT-, SDN*, VCC, GND)")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="IN_P", to=f"{UNO}:D9"), dict(pin="IN_N", to=f"{UNO}:GND_1", tie=True)],
       sketch=TPA_SKETCH, sketch_name="play_tone", code_title="Play a tone through the amplifier",
       chip_text="The TPA2005D1 from Texas Instruments: a 1.4 W mono filter-free class-D audio power amplifier (product page).",
       note="The gain-resistor pads and the volume jumper are not modelled as pins.")

    # ------------------------------------------------------------ 2. TPL5110 nano power timer
    bd(15353, "sparkfun-nano-power-timer-tpl5110", "Nano Power Timer TPL5110 (SparkFun)", "TPL5110",
       "A timer board that switches your project's power on every set interval and lets your microcontroller switch it off again, so a battery project can sleep with almost no current.",
       [["Supply", "1.8 V to 5.5 V, up to 1.1 A (product page)"], ["Own current", "35 nA typical, 50 nA max at 2.5 V (product page)"], ["Intervals", "100 ms to 7200 s (2 hours) (product page)"],
        ["Accuracy", "1 percent timer (product page)"]],
       ["Do not power the microcontroller from USB and from this board at once: conflicting supplies can damage the TPL5110, so use a Schottky diode or unplug one (guide).",
        "The delay is read at power-up from the DIP switch resistors, so cycle the power after you change it (guide). The delay has a margin of error from resistor tolerance, so it is not for precise timing.",
        "A LOW to HIGH pulse on DONE tells the timer to switch your project off (guide). Some microcontrollers, such as SAMD21 and SAMD51 boards, need a pull-down resistor on DONE (guide).",
        "The DRV pin is active high and starts the timer, like the push button (guide). The timer turns the board on every interval whatever your code does."],
       [("J2", ["=GND OUT@GND_OUT", "=VDD OUT@VDD_OUT", "=DONE@DONE", "=GND IN@GND_IN", "=DRV@DRV", "=VDD IN@VDD_IN"])],
       {"GND OUT": ("gnd", "Ground on the output side (schematic net GND). Connect to your project's ground."),
        "VDD OUT": ("power", "Switched power out to your project (schematic net VDD_OUT): the same voltage you feed in, 1.8 V to 5.5 V, present only while the timer has the power on. The model shows 3.3 V as an example.", {"volts": 3.3}),
        "DONE": ("sig_in", "Done: your microcontroller sends a LOW to HIGH signal here to tell the timer to switch your project off (guide)."),
        "GND IN": ("gnd", "Ground on the input side (schematic net GND)."),
        "DRV": ("sig_in", "Active high: a HIGH starts the timer, the same as the push button (guide). The schematic names this net DELAY/M_DRIVE."),
        "VDD IN": ("power", "Power input: 1.8 V to 5.5 V (product page). Use either this pin or the LiPo connector, not both.", {"accepts": [1.8, 5.5]})},
       guide=LEARN + "tpl5110-nano-power-timer-hookup-guide", accepts=(1.8, 5.5), category="power", interfaces=("DC power",), logic_v=3.3, drives=0,
       datasheet=("TI TPL5110 datasheet (SparkFun copy)", CDN + "6/c/3/7/9/tpl5110.pdf", "pin functions (DONE, DRV, DELAY/M_DRV), supply range"),
       extra_sources=[("SparkFun Nano Power Timer Eagle schematic", gh(15353, "Hardware/SparkFun_TPL5110_Nano_Power_Switch.sch"), "net names of the header pins"),
                      ("SparkFun Nano Power Timer schematic (PDF)", CDN + "a/8/0/9/1/SparkFun_TPL5110_Nano_Power_Switch.pdf", "board circuit")],
       wiring=[dict(pin="DONE", to=f"{UNO}:D4"), dict(pin="GND_OUT", to=f"{UNO}:GND_1")],
       sketch=TPL_SKETCH, sketch_name="done_signal", code_title="Tell the timer you are done",
       chip_text="The TPL5110 from Texas Instruments: a nano-power system timer with a power-gating output (guide).",
       note="The LiPo connector, the DIP switch and the push button are drawn as simple boxes.")

    # ------------------------------------------------------------ 3/4. PIR breakouts
    for pid, cid, chip, nm, spec_rows, ds, extra, supply, acc in (
            (17372, "sparkfun-pir-breakout-170ua", "EKMC4607112K", "PIR breakout 170 uA (EKMC4607112K)",
             [["Operating voltage", "3.3 V to 6.0 V (product page)"], ["Standby current", "170 uA (product page)"]],
             ("Panasonic EKMC460711xK spec sheet (SparkFun copy)", CDN + "7/2/a/4/3/EKMC460711xK_Spec.pdf", "sensor characteristics"),
             "This is the 170 uA version: it works best on continuous power and senses a bit better than the 1 uA version (guide).", "5V", (3.3, 6.0)),
            (17373, "sparkfun-pir-breakout-1ua", "EKMB1107112", "PIR breakout 1 uA (EKMB1107112)",
             [["Operating voltage", "2.3 V to 4.0 V (product page)"], ["Standby current", "1 uA (product page)"]],
             ("Panasonic EKMB110711x spec sheet (SparkFun copy)", CDN + "c/e/8/7/5/EKMB110711x_Spec.pdf", "sensor characteristics"),
             "This is the 1 uA version, best for battery use; its detection range is a little shorter than the 170 uA version (guide). Its supply must stay at or below 4.0 V.", "3V3", (2.3, 4.0))):
        bd(pid, cid, f"SparkFun {nm}", chip,
           "A motion detector for a small area: a Panasonic infrared PIR sensor on a three-pin board that gives a digital output when it sees movement.",
           spec_rows + [["Detection", "5 m detection distance, 90 x 90 degree area (product page)"], ["Board", "0.50 in x 0.85 in (guide)"]],
           [extra,
            "After power-up the sensor needs a settling time before OUT means anything: 30 s for the 170 uA sensor, and 25 s typical with up to 210 s for the 1 uA sensor (guide).",
            "OUT is high while the sensor sees motion. It has no I2C and no address; for those use the Qwiic PIR.",
            "The sensitivity of PIR sensors depends on the room, so test the board where it will be used (product page)."],
           [("J1", ["=GND@GND", "=OUT@OUT", "=3V3@3V3"])],
           {"OUT": ("sig_out", "Digital output of the PIR: high while motion is detected. The sensor datasheet gives the output at least VDD minus 0.5 V (guide).", {"drives_v": "vcc"}),
            "3V3": ("power", "Supply in (schematic net 3.3V): %s (product page)." % ("3.3 V to 6.0 V" if pid == 17372 else "2.3 V to 4.0 V"), {"accepts": list(acc)})},
           guide=LEARN + "sparkfun-pir-breakout-hookup-guide", accepts=acc, category="sensor", interfaces=("Digital",), logic_v=3.3, drives="vcc",
           datasheet=ds,
           extra_sources=[("SparkFun PIR Breakout Eagle schematic", gh(17372, "Hardware/SparkFun_PIR_Breakout.sch"), "net names of the three pins (GND, PIR_OUT, 3.3V)"),
                          ("SparkFun PIR Breakout schematic (PDF)", CDN + "a/b/3/8/7/SparkFun_PIR_Breakout-Schematic.pdf", "board circuit")],
           wiring=[dict(pin="3V3", to=f"{UNO}:{supply}"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="OUT", to=f"{UNO}:D2")],
           sketch=PIR_SKETCH.format(supply=supply), sketch_name="read_pir", code_title="Read the PIR output",
           chip_text=f"The Panasonic {chip} PIR motion sensor (guide).",
           note="The PIR sensor is drawn as a box with a dome lens approximation.")

    # ------------------------------------------------------------ 5. 16-channel mux
    pt = {"VCC": ("power", "Supply in: the product page gives 2 V to 6 V operation. The signals can only go between ground and VCC.", {"accepts": [2.0, 6.0]}),
          "EN": ("sig_in", "Enable, active low: driven high, it disconnects the common pin from every channel (product page). Tie it to ground to keep the mux on."),
          "S0": ("sig_in", "Address select bit 0 (least significant)."), "S1": ("sig_in", "Address select bit 1."),
          "S2": ("sig_in", "Address select bit 2."), "S3": ("sig_in", "Address select bit 3 (most significant)."),
          "SIG": ("io", "The common pin (COM on the chip): the signal that is routed to the selected channel, in either direction (product page).")}
    for n in range(16):
        pt[f"C{n}"] = ("io", f"Channel {n} (chip pin I{n}): connected to SIG when the address S3..S0 equals {n}.")
    bd(9056, "sparkfun-mux-cd74hc4067", "16-channel analog/digital mux breakout CD74HC4067 (SparkFun)", "4067",
       "A 16-way rotary switch for signals: it connects one common pin to any of 16 channels, chosen by a 4-bit address, for analog or digital signals in either direction.",
       [["Channels", "16, bidirectional (product page)"], ["Supply", "2 V to 6 V operation (product page)"], ["On resistance", "70 ohm at 4.5 V (product page)"],
        ["Switching", "6 ns break-before-make at 4.5 V (product page)"], ["Temperature range", "-55 to 125 C (product page)"]],
       ["The signals must stay between ground and VCC (product page). Power the board from the same voltage as the signals you switch.",
        "The switch has about 70 ohm of on-resistance, so use a high-impedance input (such as an ADC pin) behind it, not a heavy load.",
        "Select the channel with the binary address on S0 to S3 (S0 is the least significant bit, datasheet truth table). EN must be low for any channel to connect.",
        "Only one channel is connected at a time; unselected channels float. Add pull-down resistors on the channels if you need a defined level."],
       [("JP1", [f"C{n}" for n in range(16)]), ("JP3", ["GND", "VCC", "EN", "S0", "S1", "S2", "S3", "SIG"])],
       pt,
       guide=None, accepts=(2.0, 6.0), category="module", interfaces=("Analog/digital",), logic_v=5.0, drives=0,
       datasheet=("TI CD74HC4067 datasheet (SparkFun copy)", CDN + "5/9/a/d/2/cd74hc4067.pdf", "pinout, truth table, break-before-make"),
       extra_sources=[("SparkFun Analog/Digital MUX Breakout Eagle schematic", gh(9056, "Hardware/Analog-Digital-Mux-Breakout.sch"), "net names of the 16 channel pins and the control header")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="S0", to=f"{UNO}:D4"), dict(pin="S1", to=f"{UNO}:D5"),
               dict(pin="S2", to=f"{UNO}:D6"), dict(pin="S3", to=f"{UNO}:D7"), dict(pin="SIG", to=f"{UNO}:A0"), dict(pin="EN", to=f"{UNO}:GND_1", tie=True)],
       sketch=MUX_SKETCH, sketch_name="scan_channels", code_title="Read all 16 channels", max_input_v=5.0,
       chip_text="The CD74HC4067 from Texas Instruments (originally Harris): a 16-channel analog multiplexer and demultiplexer with high-speed CMOS logic (product page).",
       note="The 16 channel pads of JP1 and the 8 control pads of JP3 are modelled.")

    # ------------------------------------------------------------ 6. INA169
    bd(12040, "sparkfun-ina169-current-sensor", "INA169 current sensor breakout (SparkFun)", "INA169",
       "A high-side current monitor: the current to your load flows through a shunt resistor on the board and the INA169 gives out a voltage that rises with that current.",
       [["Supply and common mode", "2.7 V to 60 V, independent (product page)"], ["Quiescent current", "60 uA (product page)"], ["Transconductance", "1000 uA per V (INA169 datasheet)"],
        ["Shunt resistor Rs", "10 ohm as shipped (guide)"], ["Output resistor Rl", "10 kOhm as shipped (guide)"]],
       ["It measures DC only: VIN+ must be at a higher potential than VIN- (guide).",
        "The current is I = Vout x 1000 / (Rs x Rl). With the shipped 10 ohm and 10 kOhm, that is Vout divided by 100 in amps (guide). The 10 ohm shunt drops 10 mV per mA, so it is for small currents; change Rs for larger ones.",
        "The shunt sits on the positive rail (high side), between VIN+ and VIN-. The load's ground does not go through the board.",
        "The output swings only up to the supply. Check that Vout stays below VCC minus about 1 V for the readings to be linear (datasheet)."],
       [("JP1", ["VIN+@VIN_P"]), ("JP7", ["VOUT"]), ("JP2", ["VIN-@VIN_N"]), ("JP5", ["VCC"]), ("JP6", ["GND"])],
       {"VIN+": ("lead", "High side of the shunt resistor (schematic net VIN+). The supply side of the current goes here."),
        "VIN-": ("lead", "Load side of the shunt resistor (schematic net VIN-)."),
        "VCC": ("power", "Supply for the INA169: 2.7 V to 60 V (product page).", {"accepts": [2.7, 60.0]}),
        "VOUT": ("analog", "Output voltage across the output resistor Rl; proportional to the current through the shunt (guide).")},
       guide=LEARN + "ina169-breakout-board-hookup-guide", accepts=(2.7, 60.0), category="sensor", interfaces=("Analog",), logic_v=5.0, drives=5.0,
       datasheet=("TI INA169 datasheet (SparkFun copy)", "http://cdn.sparkfun.com/datasheets/Sensors/Current/ina169.pdf", "supply range, transconductance"),
       extra_sources=[("SparkFun INA169 breakout Eagle schematic", gh(12040, "Hardware/INA169_Breakout.sch"), "net names of the five pads")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="VOUT", to=f"{UNO}:A0")],
       sketch=INA_SKETCH, sketch_name="read_current", code_title="Read current from VOUT",
       chip_text="The INA169 from Texas Instruments: a high-side, unipolar current-shunt monitor in a SOT23-5 package (product page).",
       note="The single pads JP1, JP2, JP5, JP6 and JP7 are drawn as one row.")

    # ------------------------------------------------------------ 7. AT42QT1010
    bd(12041, "sparkfun-at42qt1010-touch", "AT42QT1010 capacitive touch breakout (SparkFun)", "AT42QT1010",
       "A single capacitive touch button: the round pad on the board (or one you wire to the PAD pin) switches a digital output when a finger touches it.",
       [["Supply", "1.8 V to 5 V (product page)"], ["Chip supply", "1.8 V to 5.5 V; 17 uA at 1.8 V typical (AT42QT1010 datasheet)"], ["Output", "high while touched, low otherwise (guide)"]],
       ["The board runs at 1.8 V to 5 V, so it works from a 3.3 V or a 5 V board (product page).",
        "The on-board LED follows OUT unless you open the LED Enable jumper on the back; after that the LED pin controls it separately (guide).",
        "PAD is an extra electrode pad for your own sensing surface (guide). Keep wires to it short.",
        "The chip calibrates at power-up: do not touch the pad while the board powers on."],
       [("J1", ["GND", "OUT", "VDD", "LED"]), ("JP5", ["PAD"])],
       {"OUT": ("sig_out", "Output of the AT42QT1010: high while the pad is touched, low otherwise (guide).", {"drives_v": "vcc"}),
        "VDD": ("power", "Supply in (schematic net VCC): 1.8 V to 5 V (guide).", {"accepts": [1.8, 5.0]}),
        "LED": ("sig_in", "Controls the on-board LED. By default it is connected to OUT; open the LED Enable jumper on the back to control it yourself (guide)."),
        "PAD": ("analog", "External electrode input: connect your own touch surface here (guide).")},
       guide=LEARN + "at42qt1010-capacitive-touch-breakout-hookup-guide", accepts=(1.8, 5.0), category="sensor", interfaces=("Digital",), logic_v=3.3, drives="vcc",
       datasheet=("Microchip AT42QT1010 datasheet (SparkFun copy)", "http://cdn.sparkfun.com/datasheets/Sensors/Capacitive/AT42QT1010_Datasheet.pdf", "supply range"),
       extra_sources=[("SparkFun AT42QT1010 breakout Eagle schematic", gh(12041, "Hardware/AT42QT1010_Capacitive_Touch_Breakout.sch"), "net names of the header pins")],
       wiring=[dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="OUT", to=f"{UNO}:D2")],
       sketch=QT_SKETCH, sketch_name="read_touch", code_title="Read the touch output",
       chip_text="The AT42QT1010 from Atmel (now Microchip): a dedicated single-button capacitive sense chip (guide).",
       note="The touch electrode is drawn as a flat disc.")

    # ------------------------------------------------------------ 8. VM2020 microphone
    bd(21537, "sparkfun-vm2020-mems-mic", "VM2020 analog MEMS microphone breakout (SparkFun)", "VM2020",
       "A microphone for very loud places: a Vesper piezoelectric MEMS microphone that handles 152 dB SPL without clipping, with a differential analog output.",
       [["Supply", "1.6 V to 3.6 V (product page)"], ["Supply current", "248 uA typical (product page)"], ["Output", "differential analog (product page)"],
        ["Acoustic overload point", "152 dB SPL at 10 percent distortion (product page)"], ["Frequency range", "80 Hz to 10 kHz (product page)"], ["Sensitivity", "-63 dBV typical at 94 dB SPL (datasheet)"],
        ["SNR", "50 dBA (product page)"], ["Output impedance", "1100 ohm (product page)"]],
       ["The output is differential and there is no op amp on the board: the signal is the difference between OUT+ and OUT-, and it is small (sensitivity -63 dBV). You need an amplifier or a codec with a differential input to use it well (product page).",
        "Both outputs sit at about 0.8 V DC (datasheet), so do not connect them to a single-ended input without coupling capacitors.",
        "It is a 3.3 V part at most (1.6 V to 3.6 V). Do not give it 5 V.",
        "The sound port is on the bottom of the board, so you can mount it flush against an enclosure wall (product page)."],
       [("J1", ["=GND@GND", "=VCC@VCC", "=OUT+@OUT_P", "=OUT-@OUT_N"])],
       {"VCC": ("power", "Supply in: 1.6 V to 3.6 V, about 248 uA (guide).", {"accepts": [1.6, 3.6]}),
        "OUT+": ("analog", "Differential audio output, positive. About 0.8 V DC offset (datasheet)."),
        "OUT-": ("analog", "Differential audio output, negative. About 0.8 V DC offset (datasheet).")},
       guide=LEARN + "2913", accepts=(1.6, 3.6), category="sensor", interfaces=("Analog (differential)",), logic_v=3.3, drives=3.3,
       datasheet=("Vesper VM2020 datasheet (SparkFun copy)", CDN + "5/6/9/4/b/VM2020_Datasheet-3.pdf", "supply range, sensitivity, output offset"),
       extra_sources=[("SparkFun VM2020 breakout Eagle schematic", gh(21537, "Hardware/SparkFun_Analog_MEMS_Microphone_Breakout_VM2020.sch"), "net names of the four pins"),
                      ("SparkFun VM2020 breakout schematic (PDF)", CDN + "9/2/8/5/2/SparkFun_Analog_MEMS_Microphone_Breakout_VM2020_Schematic_v10.pdf", "board circuit")],
       wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="OUT_P", to=f"{UNO}:A0"), dict(pin="OUT_N", to=f"{UNO}:A1")],
       sketch=VM_SKETCH, sketch_name="read_level", code_title="Measure the sound level",
       chip_text="The VM2020 from Vesper: an ultra-high AOP piezoelectric MEMS microphone with a differential analog output (product page).",
       note="The microphone is a tiny part and is drawn as a box; its port is on the bottom of the board.")

    # ------------------------------------------------------------ 9. TMC6300
    bd(21867, "sparkfun-tmc6300-driver", "Three-phase brushless motor driver TMC6300 (SparkFun)", "TMC6300",
       "A small driver for brushless (BLDC) or permanent-magnet motors, or one brushed DC motor, with three half-bridges you switch through six logic inputs, one high-side and one low-side for each phase.",
       [["Motor supply", "2.0 V to 11.0 V (guide)"], ["I/O supply VIO", "1.8 V to 5.25 V (guide)"], ["Load current", "2 A maximum (guide)"], ["Operating current", "7 mA (guide)"],
        ["Standby current", "30 nA (guide)"], ["Protection", "overtemperature at 150 C and short protection (guide)"]],
       ["VIO does two jobs: it is the logic supply for the I/O pins (1.8 V to 5.25 V) and also the standby pin. Pulling it low resets the chip and puts it in standby (guide).",
        "Each phase has a separate high-side and low-side input. Do not turn both on at once for the same phase (shoot-through).",
        "Even though VIN goes down to 2 V, you must give the motor its own minimum voltage (guide). A 2 A load needs a heat sink and monitoring of the SEN pin.",
        "On a short or overtemperature all bridges switch off and DIAG goes high; you must disable and restart the chip to run the motor again (guide)."],
       [("J1", ["=VCP@VCP", "=WH@WH", "=WL@WL", "=VH@VH", "=VL@VL", "=UH@UH", "=UL@UL", "=VIO@VIO"]),
        ("J2", ["=VIN@VIN", "=GND@GND", "=U@U", "=V@V", "=W@W", "=SEN@SEN", "=DIAG@DIAG", "=GND 2@GND_2"])],
       {"VCP": ("analog", "Charge pump voltage pin. A 1 nF to 100 nF capacitor rated 10 V can be added here to stabilise it (guide)."),
        "WH": ("sig_in", "Phase W high-side input (schematic net WH)."), "WL": ("sig_in", "Phase W low-side input (schematic net WL)."),
        "VH": ("sig_in", "Phase V high-side input (schematic net VH)."), "VL": ("sig_in", "Phase V low-side input (schematic net VL)."),
        "UH": ("sig_in", "Phase U high-side input (schematic net UH)."), "UL": ("sig_in", "Phase U low-side input (schematic net UL)."),
        "VIO": ("power", "I/O supply, 1.8 V to 5.25 V; also the standby pin: low puts the chip in standby and resets it (guide).", {"accepts": [1.8, 5.25]}),
        "VIN": ("power", "Motor power supply: 2.0 V to 11.0 V (guide).", {"accepts": [2.0, 11.0]}),
        "GND 2": ("gnd", "Second ground pin (schematic net GND)."),
        "U": ("lead", "Motor phase U output (half-bridge U)."), "V": ("lead", "Motor phase V output (half-bridge V)."), "W": ("lead", "Motor phase W output (half-bridge W)."),
        "SEN": ("analog", "Current sense output (schematic net SENSE): watch it to limit the current (guide)."),
        "DIAG": ("sig_out", "Diagnostic output: set on a short or overtemperature (guide). Its level follows the I/O supply.", {"drives_v": "vcc"})},
       guide=RAWGH + EG[21867][0] + "/" + EG[21867][1] + "/docs/hardware_overview.md", accepts=(1.8, 5.25), category="module", interfaces=("Logic inputs",), logic_v=5.0, drives="vcc",
       datasheet=("Trinamic TMC6300 datasheet (SparkFun docs copy)", "https://docs.sparkfun.com/SparkFun_Three_Phase_Motor_Driver-TMC6300/component_documentation/TMC6300.pdf", "the driver chip"),
       extra_sources=[("SparkFun TMC6300 Eagle schematic", gh(21867, "Hardware/SparkFun_TMC6300_Breakout.sch"), "net names of the two headers")],
       wiring=[dict(pin="VIO", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="UH", to=f"{UNO}:D9"), dict(pin="UL", to=f"{UNO}:D8"),
               dict(pin="VH", to=f"{UNO}:D10"), dict(pin="VL", to=f"{UNO}:D7"), dict(pin="WH", to=f"{UNO}:GND_1", tie=True), dict(pin="WL", to=f"{UNO}:GND_1", tie=True)],
       sketch=TMC_SKETCH, sketch_name="dc_motor_uv", code_title="Run a DC motor between phases U and V", max_input_v=5.25,
       chip_text="The TMC6300 from Trinamic (now Analog Devices): a low voltage three-phase motor driver with six MOSFETs and short protection (guide).",
       guide_used_for="power, VIO and standby, VCP pin, protections (the repository's hardware overview page)",
       note="The board has a large grey chip package drawn as a box.")

    # ------------------------------------------------------------ 10. PCA9306 level translator
    bd(15439, "sparkfun-pca9306-level-translator", "PCA9306 I2C level translator breakout (SparkFun)", "PCA9306",
       "Lets a 3.3 V (or 1.8 V) I2C device talk to a 5 V I2C bus, or the other way round, with two pins per side and no direction pin.",
       [["Low side VREF1", "1.0 V to 3.6 V (product page)"], ["High side VREF2", "1.8 V to 5.5 V (product page)"], ["Translation pairs", "1.2 V with 1.8, 2.5, 3.3 or 5 V; 1.8 V with 2.5, 3.3 or 5 V; 2.5 V with 3.3 or 5 V; 3.3 V with 5 V (guide)"]],
       ["The low side (VREF1) must be the lower voltage and the high side (VREF2) the higher. Swapping them does not work (guide).",
        "You need pull-up resistors on both sides, normally on the devices or the bus itself; the board is a switch-style translator, not a buffer.",
        "EN is only used if you cut the ON trace and close the Switch jumper on the back; then the high side can switch the translator on and off (guide).",
        "It is for I2C and SMBus, which are open drain. Do not use it for push-pull signals like SPI."],
       [("J1", ["=GND@GND", "=VREF1@VREF1", "=SDA1@SDA1", "=SCL1@SCL1"]), ("J2", ["=GND 2@GND_2", "=VREF2@VREF2", "=SDA2@SDA2", "=SCL2@SCL2", "=EN@EN"])],
       {"VREF1": ("power", "Low-side reference voltage in (guide: 1.2 V to 3.3 V in the guide's table; the PCA9306 low side runs from 1.0 V to 3.6 V).", {"accepts": [1.0, 3.6]}),
        "SDA1": ("io", "I2C data on the low-voltage side."), "SCL1": ("io", "I2C clock on the low-voltage side."),
        "GND 2": ("gnd", "Ground on the high-voltage side (schematic net GND, the same ground)."),
        "VREF2": ("power", "High-side reference voltage in: 1.8 V to 5.5 V (product page).", {"accepts": [1.8, 5.5]}),
        "SDA2": ("io", "I2C data on the high-voltage side."), "SCL2": ("io", "I2C clock on the high-voltage side."),
        "EN": ("sig_in", "Enable. It only has a function after you cut the ON trace and close the Switch jumper on the back: then pulling it high enables the translator (guide).")},
       guide=LEARN + "pca9306-logic-level-translator-hookup-guide-v2", accepts=(1.0, 3.6), category="module", interfaces=("I2C",), logic_v=3.3, drives=0,
       datasheet=("NXP PCA9306 datasheet (SparkFun copy)", CDN + "d/2/f/7/c/pca9306.pdf", "translation ranges"),
       extra_sources=[("SparkFun PCA9306 breakout Eagle schematic", gh(15439, "Hardware/SparkFun_Level_Translator_PCA9306.sch"), "net names of the two headers"),
                      ("SparkFun PCA9306 breakout schematic (PDF)", CDN + "0/1/7/0/9/SparkFun_Level_Translator_PCA9306.pdf", "board circuit")],
       wiring=[dict(pin="VREF2", to=f"{UNO}:5V"), dict(pin="VREF1", to=f"{UNO}:3V3"), dict(pin="GND_2", to=f"{UNO}:GND_1"),
               dict(pin="SDA2", to=f"{UNO}:SDA"), dict(pin="SCL2", to=f"{UNO}:SCL")],
       sketch=None, expect="Connect a 3.3 V I2C device on the low side; this scan then finds it through the translator.",
       chip_text="The PCA9306 from NXP: a dual bidirectional I2C and SMBus voltage-level translator (product page).",
       note="The on-board jumpers are not modelled.")

    # ------------------------------------------------------------ 11. MPR121
    el = lambda n: f"=E{n}@E{n}"
    pt = {"IRQ": ("sig_out", "Interrupt output, active low open drain (datasheet): goes low when the touch status changes. A 10 kOhm pull-up is on the board by default (product page).", {"drives_v": 0}),
          "3V3": ("power", "3.3 V supply in. The board has no regulator: the voltage should be between 2.5 V and 3.6 V (product page).", {"accepts": [2.5, 3.6]}),
          "ADDR": ("sig_in", "Address select. The default I2C address 0x5A comes from a jumper that ties ADDR to ground; open the jumper first, then tie ADDR to another pin to change it (product page).")}
    for n in range(12):
        pt[f"E{n}"] = ("io", f"Electrode {n}. Wire it to your touch surface. Electrodes 4 to 11 can also drive LEDs or act as GPIO (guide).")
    bd(9695, "sparkfun-mpr121-touch", "MPR121 capacitive touch sensor breakout (SparkFun)", "MPR121",
       "Reads up to 12 touch pads (foil, coins, copper tape) over I2C, with an interrupt line, from a Freescale MPR121 chip.",
       [["Electrodes", "twelve, plus a simulated thirteenth (product page)"], ["I2C address", "0x5A default, 0x5A to 0x5D by the ADDR pin (product page, datasheet)"],
        ["Supply on this board", "2.5 V to 3.6 V (product page)"], ["Chip supply", "1.71 V to 3.6 V (datasheet)"], ["Current", "29 uA at a 16 ms sampling interval (datasheet)"]],
       ["The product is retired from SparkFun's catalog (product page). The files and guide are still online.",
        "There is no regulator on the board, so keep it at 3.6 V or less. The VREG pin has a capacitor, so the chip cannot run in its low-voltage mode of 1.71 V to 2.75 V unless you modify the board (product page).",
        "The chip does nothing until you set the touch thresholds and enable the electrodes (registers 0x41 to 0x5A and 0x5E, datasheet); libraries do that for you.",
        "SDA, SCL and IRQ have 10 kOhm pull-ups on the board through jumpers on the back (product page)."],
       [("JP2", ["IRQ", "SCL", "SDA"]), ("JP4", ["=3V3@3V3"]), ("JP5", ["=GND@GND"]), ("JP1", ["=ADDR@ADDR"]),
        ("JP3", [el(n) for n in range(11, -1, -1)])],
       pt,
       guide=LEARN + "mpr121-hookup-guide", accepts=(2.5, 3.6),
       datasheet=("NXP MPR121 datasheet (SparkFun copy)", CDN + "8/5/c/b/6/MPR121.pdf", "register map, supply range, IRQ pin"),
       extra_sources=[("SparkFun MPR121 breakout Eagle schematic", gh(9695, "Hardware/MPR121-Breakout-v13.sch"), "net names of the I2C and power pads")],
       sketch=MPR_SKETCH, sketch_name="read_touch", code_title="Read the touched electrodes",
       expect="Expect 0x5A.",
       chip_text="The MPR121QR2 from Freescale (now NXP): a capacitive touch controller with 12 electrodes and an I2C interface (product page).",
       note="The 12 electrode pads of JP3 are numbered from the top pad down in the Eagle file (11 to 0).")


    # ------------------------------------------------------------ 12. Noisy Cricket
    bd(14475, "sparkfun-noisy-cricket-lm4853", "Noisy Cricket stereo amplifier LM4853 (SparkFun)", "LM4853",
       "A small audio amplifier with a volume knob that doubles as the power switch: 300 mW per channel in stereo into 8 ohm, or 1.5 W in mono into 4 ohm.",
       [["Supply", "2.4 V to 5.5 V (product page)"], ["Mono output", "1.5 W into 4 ohm (product page)"], ["Stereo output", "300 mW per channel into 8 ohm (product page)"],
        ["Pot switch rating", "3 A (guide)"]],
       ["The product is retired from SparkFun's catalog (product page); the guide and files are still online.",
        "VCC is on the input side of the pot's switch (the amplifier is off with the knob fully counter-clockwise), while VCC OUT is on the output side: power on VCC OUT keeps it on whatever the switch says (guide).",
        "For the full 1.5 W you must solder the ENABLE MONO OUTPUT pads on the back, and one speaker then goes between MONO and ground (guide). Stereo is the factory setting.",
        "It is a class AB amplifier set up for a headphone-level input. The gain is set by external resistors and the pot, and a full-scale input can clip on purpose (guide)."],
       [("J1", ["=MONO OUT@MONO", "=GND OUT@GND_OUT", "=LEFT OUT@LOUT", "=RIGHT OUT@ROUT", "=GND IN@GND_IN", "=RIGHT IN@RIN", "=LEFT IN@LIN", "=GND PWR@GND_PWR", "=VCC OUT@VCC_OUT", "=VCC@VCC"])],
       {"MONO OUT": ("lead", "Mono speaker output (schematic net MONO_OUT), used when the ENABLE MONO OUTPUT pads are soldered (guide)."),
        "GND OUT": ("gnd", "Ground on the output side; the stereo speakers' other wire goes here (guide)."),
        "LEFT OUT": ("lead", "Left speaker output (schematic net LOUT)."), "RIGHT OUT": ("lead", "Right speaker output (schematic net ROUT)."),
        "GND IN": ("gnd", "Ground of the audio input section (guide)."),
        "RIGHT IN": ("sig_in", "Right audio input (schematic net RIN)."), "LEFT IN": ("sig_in", "Left audio input (schematic net LIN)."),
        "GND PWR": ("gnd", "Ground of the power section (guide)."),
        "VCC OUT": ("power", "Power input on the output side of the volume pot's switch: the amplifier is on whenever this pin has power (guide). 2.4 V to 5.5 V.", {"accepts": [2.4, 5.5]}),
        "VCC": ("power", "Power input on the input side of the volume pot's switch: the amplifier turns on when the knob clicks on (guide). 2.4 V to 5.5 V.", {"accepts": [2.4, 5.5]})},
       guide=LEARN + "noisy-cricket-stereo-amplifier---15w-hookup-guide", accepts=(2.4, 5.5), category="module", interfaces=("Analog audio",), logic_v=5.0, drives=0,
       datasheet=("TI LM4853 datasheet (SparkFun copy)", CDN + "0/f/e/b/b/lm4853.pdf", "the amplifier chip"),
       extra_sources=[("SparkFun Noisy Cricket Eagle schematic", gh(14475, "Hardware/SparkFun_Noisy_Cricket.sch"), "net names of the 10 header pins"),
                      ("SparkFun Noisy Cricket schematic (PDF)", CDN + "7/2/4/6/4/SparkFun_Noisy_Cricket.pdf", "board circuit")],
       wiring=[dict(pin="VCC_OUT", to=f"{UNO}:5V"), dict(pin="GND_PWR", to=f"{UNO}:GND_1"), dict(pin="LIN", to=f"{UNO}:D9"), dict(pin="GND_IN", to=f"{UNO}:GND_1")],
       sketch=TPA_SKETCH.replace("SparkFun Mono Audio Amp (TPA2005D1)", "SparkFun Noisy Cricket (LM4853)").replace(
           "VCC -> 5V, GND -> GND, IN+ -> D9, IN- -> GND, speaker (8 ohm) across OUT+ and OUT- (not to ground).",
           "VCC OUT -> 5V, GND (power) -> GND, LEFT IN -> D9, GND (input) -> GND, speaker (8 ohm) between LEFT OUT and GND.").replace(
           "// Leave SDN alone: it has a pull-up, so the amplifier is on. A raw 5 V square wave is loud; add a volume pot on the volume header or a resistor in series.",
           "// VCC OUT keeps the amplifier on whatever the knob says. A raw 5 V square wave is loud; turn the volume down first."),
       sketch_name="play_tone", code_title="Play a tone through the amplifier",
       chip_text="The LM4853 from Texas Instruments: a Boomer audio power amplifier, mono 1.5 W or stereo 300 mW (product page).",
       note="The dual-ganged volume pot is drawn as a box; the resistors that set the gain are not modelled.")


if __name__ == "__main__":
    run()
