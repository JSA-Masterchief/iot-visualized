"""Batch: Waveshare sensor modules (round 15, group waveshare3, second run).

Each module's wiki page (waveshare.com/wiki/<name>) gives a specification list (voltage, chip, size) and a pin table.
Pin order is the wiki table's order (no connector numbering is printed); sizes are the wiki's dimension line.

    python tools/gen/batch_waveshare_7.py      (from the repo root; writes components/<id>/)
"""
from ws_common import *

AD = SK_AD.format(dline=" and DOUT to D2", ddecl="const int PIN_DOUT = 2;", dsetup="  pinMode(PIN_DOUT, INPUT);\n",
                  dprint='  Serial.print("  DOUT = ");\n  Serial.println(digitalRead(PIN_DOUT));\n')
SDA = pin("SDA", "SDA", "io", "I2C data (bidirectional). The host bus needs pull-ups.", ["I2C SDA"])
SCL = pin("SCL", "SCL", "sig_in", "I2C clock from the host.", ["I2C SCL"])
I2C_W = {"SDA": "arduino-uno-r3:SDA", "SCL": "arduino-uno-r3:SCL"}
SCAN = ("Scan the I2C bus (wiring check)", SK_SCAN)
CMP = "The wiki lists an LM393 comparator with adjustable sensitivity and a signal indicator on this module. "

sensor_module("waveshare-tsl25911-light-sensor", "Waveshare TSL25911 Light Sensor",
    "An ambient light sensor module with the TSL25911FN, I2C at address 0x29, with an interrupt output and an onboard voltage translator.",
    ["I2C"],
    [["Light sensor", "TSL25911FN (wiki)"], ["Communication interface", "I2C, constant address 0x29 (wiki)"], ["Effective range", "0~88000 Lux (wiki)"],
     ["Operating voltage", "3.3V/5V (wiki)"], ["Dimensions", "27 mm x 20 mm (wiki)"], ["Mounting hole size", "2.0 mm (wiki)"], ["Sensitivity", "up to 188 uLux (wiki)"]],
    [vccp(3.3, 5.0, "Power input, 3.3V/5V (wiki pin table); the wiki lists an onboard voltage translator."), GNDP, SDA, SCL,
     pin("INT", "INT", "sig_out", "Interrupt output, optional (wiki), with programmable upper and lower thresholds.", ["interrupt"])],
    ["The address is fixed at 0x29 (wiki), so two of these cannot share one bus.", "INT is optional (wiki): leave it unconnected if you poll the sensor."],
    "TSL25911_Light_Sensor", "specification (TSL25911FN, I2C address 0x29, 0~88000 Lux, 3.3V/5V, 27mm x 20mm, hole 2.0mm, 188uLux) and pin table VCC GND SDA SCL INT",
    (27.0, 20.0), SCAN, "i2c_scan", W5(**I2C_W), "Dimensions are the wiki's.")

sensor_module("waveshare-light-sensor-tsl2581", "Waveshare Light Sensor (I2C)",
    "A small ambient light sensor module on I2C with a four-pin header; the wiki describes the TSL2581 I2C protocol for it.",
    ["I2C"],
    [["Operating voltage", "3.3V ~ 5V (wiki)"], ["Effective range", "0-10000 Lux (wiki)"], ["Output form", "digital (wiki)"], ["Communication method", "I2C (wiki)"],
     ["Size", "25.04 mm x 15.47 mm (wiki)"], ["Fixing hole size", "2.0 mm (wiki)"]],
    [vccp(3.3, 5.0, "Power positive. The spec line says 3.3V ~ 5V; the pin table says 2.7V-5V (wiki)."), GNDP, SDA, SCL],
    ["The wiki's pin table gives VCC as 2.7V-5V while its specification says 3.3V ~ 5V: the stricter range is used here."],
    "Light_Sensor", "specification (3.3V ~ 5V, 0-10000 Lux, I2C, 25.04 mm x 15.47 mm, hole 2.0 mm) and interface table pins 1-4 VCC GND SDA SCL",
    (25.04, 15.47), SCAN, "i2c_scan", W5(**I2C_W), "Size is the wiki's.")

sensor_module("waveshare-tcs34725-color-sensor", "Waveshare TCS34725 Color Sensor",
    "An RGBC colour sensor module with the TCS34725FN on I2C, an interrupt output and an onboard fill-light LED with a pin.",
    ["I2C"],
    [["Sensor", "TCS34725FN (wiki)"], ["Communication interface", "I2C (wiki)"], ["Operating voltage", "3.3V/5V (wiki)"], ["Dimension", "27mm x 20mm (wiki)"],
     ["Resolution", "4-ch RGBC, 16-bit per channel (wiki)"], ["Recommended measuring distance", "2mm (wiki)"]],
    [vccp(3.3, 5.0, "Power input 3.3V/5V (wiki pin table)."), GNDP, SDA, SCL,
     pin("INT", "INT", "sig_out", "Interrupt output, open drain (wiki).", ["interrupt", "open drain"]),
     pin("LED", "LED", "sig_in", "Fill-light LED control (wiki: brightness adjustable by PWM).", ["PWM"])],
    ["INT is open drain (wiki): it needs a pull-up when used."],
    "TCS34725_Color_Sensor", "specification (TCS34725FN, I2C, 3.3V/5V, 27mm x 20mm, 4-ch RGBC 16-bit, 2mm) and pin table VCC GND SDA SCL INT LED",
    (27.0, 20.0), SCAN, "i2c_scan", W5(**I2C_W), "Dimension is the wiki's.")

TCS3200_SK = ("Read the TCS3200 red output frequency (wiring check)", """
// Select the red filter (S2 low, S3 low) at 20% scaling (S0 high, S1 low) and print the output pulse width.
// Library-free. Wiring: S0 D4, S1 D5, S2 D6, S3 D7, OUT D8, LED D9 (the wiki's pin names).
const int S0 = 4, S1 = 5, S2 = 6, S3 = 7, OUT = 8, LED = 9;

void setup() {
  Serial.begin(9600);
  pinMode(S0, OUTPUT); pinMode(S1, OUTPUT); pinMode(S2, OUTPUT); pinMode(S3, OUTPUT);
  pinMode(LED, OUTPUT); pinMode(OUT, INPUT);
  digitalWrite(S0, HIGH); digitalWrite(S1, LOW);
  digitalWrite(S2, LOW); digitalWrite(S3, LOW);
  digitalWrite(LED, HIGH);
}

void loop() {
  Serial.print("red pulse (us) = ");
  Serial.println(pulseIn(OUT, LOW));
  delay(500);
}
""")
sensor_module("waveshare-tcs3200-color-sensor", "Waveshare Color Sensor (TCS3200)",
    "A colour sensor module with the TCS3200 (RGB), a square-wave frequency output and four white fill-light LEDs.",
    ["frequency output"],
    [["Sensor Chip", "TCS3200 (RGB) (wiki)"], ["Power", "3.3V-5.5V (wiki)"], ["Identification Type", "Static (wiki)"], ["Ideal detection distance", "10mm (wiki)"],
     ["Dimension", "36.0mm * 20.6mm (wiki)"], ["Mounting holes size", "2.0mm (wiki)"]],
    [vccp(2.7, 5.5, "Power input. The pin list says 2.7V ~ 5.5V; the specification says 3.3V-5.5V (wiki)."), GNDP,
     pin("LED", "LED", "sig_in", "Controls the 4 white LEDs (wiki).", ["LED"]),
     pin("OUT", "OUT", "sig_out", "RGB colour output: a square wave whose frequency follows the selected colour's intensity (wiki).", ["frequency out"], drives_v="vcc"),
     pin("S0", "S0", "sig_in", "Output frequency scaling select, with S1 (wiki).", []), pin("S1", "S1", "sig_in", "Output frequency scaling select, with S0 (wiki).", []),
     pin("S2", "S2", "sig_in", "Photodiode filter select, with S3: L,L red; L,H blue; H,L clear (wiki).", []), pin("S3", "S3", "sig_in", "Photodiode filter select, with S2 (wiki).", [])],
    ["The wiki says white balance is needed the first time, after a reset, or when the light source changes.",
     "The pin list says 2.7V ~ 5.5V and the specification says 3.3V-5.5V; the stricter 3.3V low end is safer.",
     "The wiki's pin list names S0/S1 and S2/S3 together; the order VCC GND LED OUT S0 S1 S2 S3 is the list's order, not a printed numbering."],
    "Color_Sensor", "specification (TCS3200, 3.3V-5.5V, 10mm, 36.0mm * 20.6mm, hole 2.0mm), pin list (VCC 2.7V ~ 5.5V, GND, LED, OUT, S0/S1, S2/S3) and the S2/S3 filter table",
    (36.0, 20.6), TCS3200_SK, "tcs3200_read",
    W5(S0="arduino-uno-r3:D4", S1="arduino-uno-r3:D5", S2="arduino-uno-r3:D6", S3="arduino-uno-r3:D7", OUT="arduino-uno-r3:D8", LED="arduino-uno-r3:D9"), "Dimension is the wiki's.")

sensor_module("waveshare-uv-sensor", "Waveshare UV Sensor",
    "An ultraviolet sensor module (SGM8521) with an analog output and an amplifier of adjustable gain.",
    ["analog"],
    [["Chip", "SGM8521 (wiki)"], ["Voltage", "3.3V- 5V (wiki)"], ["Output type", "Analog output (wiki)"], ["Response spectrum", "200nm-370nm (wiki)"],
     ["Dimension", "22.0mm * 16.0mm (wiki)"], ["Mounting holes size", "2.0mm (wiki)"], ["Available distance", "0.8m (typ.), 1.5m(max) (wiki)"]],
    [vccp(3.3, 5.0, "Power 3.3V ~ 5.0V (wiki)."), GNDP, aout("Analog output (wiki: the output voltage rises as the ultraviolet intensity rises).")],
    ["The wiki lists an amplifier circuit with an adjustable amplification factor: the reading depends on that setting."],
    "UV_Sensor", "specification (SGM8521, 3.3V- 5V, analog, 200nm-370nm, 22.0mm * 16.0mm, hole 2.0mm, 0.8m, 1.5m) and pin list VCC GND AOUT",
    (22.0, 16.0), ("Read the UV sensor analog output", SK_AOUT), "uv_read", W5(AOUT="arduino-uno-r3:A0"), "Dimension is the wiki's.")

sensor_module("waveshare-bme280-environmental-sensor", "Waveshare BME280 Environmental Sensor",
    "A BME280 breakout for temperature, humidity and pressure, I2C by default (address 0x77, or 0x76 with ADDR low) or SPI, with a voltage translator.",
    ["I2C", "SPI"],
    [["Operating voltage", "5V/3.3V (wiki)"], ["Communication interface", "I2C/SPI (wiki)"], ["Temperature sensing", "-40~85 C, resolution 0.01 C, accuracy +/-1 C (wiki)"],
     ["Humidity sensing", "0~100%RH, resolution 0.008%RH, accuracy +/-3%RH (wiki)"], ["Pressure sensing", "300~1100 hPa, resolution 0.18Pa, accuracy +/-1hPa (wiki)"],
     ["Dimension", "27mm x 20mm (wiki)"], ["Mounting hole size", "2.0mm (wiki)"], ["I2C address", "0x77 default, 0x76 with ADDR low (wiki)"]],
    [vccp(3.3, 5.0, "Power input 3.3V/5V (wiki pin table)."), GNDP, SDA, SCL,
     pin("ADDR", "ADDR", "sig_in", "Address select (wiki): high gives 0x77 (default), low gives 0x76; the table lists NC/GND.", ["address"]),
     pin("CS", "CS", "sig_in", "SPI chip select, active low (wiki SPI table); NC in I2C mode (wiki I2C table).", ["SPI CS"])],
    ["The wiki gives separate I2C and SPI tables (SPI: MOSI, SCK, MISO, CS). It does not say which header pins carry them, so only the I2C table's pins are modelled.",
     "The default I2C address is 0x77; grounding ADDR changes it to 0x76 (wiki)."],
    "BME280_Environmental_Sensor", "product parameters (5V/3.3V, I2C/SPI, temperature, humidity, pressure ranges, 27mm x 20mm, hole 2.0mm) and the I2C interface table VCC GND SDA SCL ADDR CS and its 0x77/0x76 address text",
    (27.0, 20.0), SCAN, "i2c_scan", W5(**I2C_W), "Dimension is the wiki's.")

sensor_module("waveshare-sound-sensor", "Waveshare Sound Sensor",
    "A microphone module with an LM386 amplifier (gain 200), analog and digital outputs and a signal indicator.",
    ["analog", "digital"],
    [["Audio Amplifier Chips", "LM386 (Magnification 200x) (wiki)"], ["Operating Voltage", "3.3V-5.5V (wiki)"], ["Dimensions", "39.0mm*21.0mm (wiki)"], ["Fixed hole size", "2.0mm (wiki)"]],
    [dout(), aout(), GNDP, vccp(3.3, 5.3, "Power input 3.3V~5.3V (wiki pin table); the specification says 3.3V-5.5V.")],
    ["The pin table gives VCC as 3.3V~5.3V and the specification says 3.3V-5.5V: the 5.3V top of the pin table is used."],
    "Sound_Sensor", "specification (LM386 200x, 3.3V-5.5V, 39.0mm*21.0mm, hole 2.0mm) and pin table DOUT AOUT GND VCC (3.3V~5.3V)",
    (39.0, 21.0), ("Read the sound sensor outputs", AD), "sound_read", W5(AOUT="arduino-uno-r3:A0", DOUT="arduino-uno-r3:D2"), "Dimensions are the wiki's.")

sensor_module("waveshare-flame-sensor", "Waveshare Flame Sensor",
    "A flame detector module (760 nm to 1100 nm) with an LM393 comparator, adjustable sensitivity and analog and digital outputs.",
    ["analog", "digital"],
    [["Spectrum range", "760nm ~ 1100nm (wiki)"], ["Detection angle", "0 - 60 degree (wiki)"], ["Power", "3.3V ~ 5.3V (wiki)"], ["Operating temperature", "-25 C ~ 85 C (wiki)"],
     ["Dimension", "27.3mm * 15.4mm (wiki)"], ["Mounting holes size", "2.0mm (wiki)"]],
    [dout(CMP + "Digital data output (wiki)."), aout(), GNDP, vccp(3.3, 5.3, "Power input 3.3V ~ 5.3V (wiki).")],
    ["It senses infrared in the flame spectrum (wiki), so strong sunlight or heaters can also trigger it."],
    "Flame_Sensor", "specification (760nm ~ 1100nm, 0 - 60 degree, 3.3V ~ 5.3V, -25 ~ 85, 27.3mm * 15.4mm, hole 2.0mm, LM393) and pin table DOUT AOUT GND VCC",
    (27.3, 15.4), ("Read the flame sensor outputs", AD), "flame_read", W5(AOUT="arduino-uno-r3:A0", DOUT="arduino-uno-r3:D2"), "Dimension is the wiki's.")

sensor_module("waveshare-hall-sensor", "Waveshare Hall Sensor",
    "A magnetic field module with a 49E linear Hall sensor and an LM393 comparator, with analog and digital outputs.",
    ["analog", "digital"],
    [["Sensor", "49E hall sensor (wiki)"], ["Power", "2.3V ~ 5.3V (wiki)"], ["Dimension", "27.0mm * 15.5mm (wiki)"], ["Mounting holes size", "2.0mm (wiki)"]],
    [vccp(2.3, 5.3, "Power input 2.3V ~ 5.3V (wiki)."), GNDP, aout(), dout(CMP + "Digital data output (wiki).")],
    ["The pin order of this module (VCC GND AOUT DOUT) differs from the sound and flame modules (DOUT AOUT GND VCC): follow the wiki table for this one."],
    "Hall_Sensor", "specification (49E hall sensor, LM393, 2.3V ~ 5.3V, 27.0mm * 15.5mm, hole 2.0mm) and pin table VCC GND AOUT DOUT",
    (27.0, 15.5), ("Read the Hall sensor outputs", AD), "hall_read", W5(AOUT="arduino-uno-r3:A0", DOUT="arduino-uno-r3:D2"), "Dimension is the wiki's.")

sensor_module("waveshare-laser-sensor", "Waveshare Laser Sensor",
    "A reflective laser obstacle sensor with a PT1301 boost chip and a digital output, effective distance 0.01-0.8 m.",
    ["digital"],
    [["Boost chip", "PT1301 (wiki)"], ["Effective distance", "0.01-0.8m(typ), 1.5m(max) (wiki)"], ["Power", "2.5V ~ 5.0V (wiki)"], ["Dimension", "53.0mm*18.0mm (wiki)"], ["Mounting holes size", "2.0mm (wiki)"]],
    [vccp(2.5, 5.0, "Power 2.5V ~ 5.0V (wiki)."), GNDP, dout("Digital output (wiki).")],
    ["The wiki lists the laser emitter driven by a 180 kHz oscillator; the receiver is tuned to it, so ambient light matters less."],
    "Laser_Sensor", "specification (PT1301, 0.01-0.8m(typ), 1.5m(max), 2.5V ~ 5.0V, 53.0mm*18.0mm, hole 2.0mm, 180KHz) and pinouts VCC GND DOUT",
    (53.0, 18.0), ("Read the laser sensor output", SK_DOUT), "laser_read", W5(DOUT="arduino-uno-r3:D2"), "Dimension is the wiki's.")

sensor_module("waveshare-tilt-sensor", "Waveshare Tilt Sensor",
    "A ball-switch tilt and shake sensor with a TTL digital output.",
    ["digital"],
    [["Voltage", "3.3V ~ 5.5V (wiki)"], ["Output Type", "TTL (wiki)"], ["Dimension", "19.0mm * 16.0mm (wiki)"]],
    [vccp(3.0, 5.5, "Power. The wiki's pinout says 3.0V ~ 5.5V and its specification says 3.3V ~ 5.5V."), GNDP, dout("Digital output, TTL (wiki).")],
    ["The sensor is a ball switch that closes and opens on tilt or vibration (wiki), so expect bouncing: debounce in software."],
    "Tilt_Sensor", "specification (3.3V ~ 5.5V, TTL, 19.0mm * 16.0mm) and pinouts VCC 3.0V ~ 5.5V, GND, DOUT",
    (19.0, 16.0), ("Read the tilt sensor output", SK_DOUT), "tilt_read", W5(DOUT="arduino-uno-r3:D2"), "Dimension is the wiki's.")

ROT = ("Count rotary encoder steps", """
// Count steps of the incremental encoder: SIA on D2, SIB on D3, SW (button) on D4. Library-free.
const int SIA = 2, SIB = 3, SW = 4;
int last;
long pos = 0;

void setup() {
  Serial.begin(9600);
  pinMode(SIA, INPUT); pinMode(SIB, INPUT); pinMode(SW, INPUT);
  last = digitalRead(SIA);
}

void loop() {
  int now = digitalRead(SIA);
  if (now != last && now == LOW) {
    pos += (digitalRead(SIB) == LOW) ? 1 : -1;
    Serial.print("position = ");
    Serial.println(pos);
  }
  last = now;
  if (digitalRead(SW) == LOW) Serial.println("button");
  delay(1);
}
""")
sensor_module("waveshare-rotation-sensor", "Waveshare Rotation Sensor",
    "An incremental rotary encoder module with a push button, 20 pulses per lap.",
    ["digital"],
    [["Operating voltage", "3.0V-5.3V (wiki)"], ["Pulses per lap", "20 (wiki)"], ["Dimensions", "32.0mm*15.0mm (wiki)"], ["Mounting holes size", "2.0mm (wiki)"]],
    [vccp(3.0, 5.3, "Power 3.0V ~ 5.3V (wiki)."), GNDP,
     pin("SW", "SW", "sig_out", "Encoder button status (wiki).", ["button"], drives_v="vcc"),
     pin("SIB", "SIB", "sig_out", "Encoder output B (wiki: output status).", ["quadrature B"], drives_v="vcc"),
     pin("SIA", "SIA", "sig_out", "Encoder output A (wiki: output status).", ["quadrature A"], drives_v="vcc")],
    ["Which of SIA or SIB leads for clockwise rotation is shown only in the wiki's waveform pictures: check it with your own count and swap if the direction is reversed."],
    "Rotation_Sensor", "specification (3.0V-5.3V, 20 pulses per lap, 32.0mm*15.0mm, hole 2.0mm) and pinouts VCC GND SW SIB SIA",
    (32.0, 15.0), ROT, "encoder_read", W5(SIA="arduino-uno-r3:D2", SIB="arduino-uno-r3:D3", SW="arduino-uno-r3:D4"), "Dimensions are the wiki's.")

sensor_module("waveshare-infrared-reflective-sensor", "Waveshare Infrared Reflective Sensor",
    "A reflective infrared sensor module (ST188) with an LM393 comparator, adjustable sensitivity and analog and digital outputs.",
    ["analog", "digital"],
    [["Sensor", "ST188 (wiki)"], ["Power", "3.0V ~ 5.3V (wiki)"], ["Dimension", "25mm * 15.9mm (wiki)"], ["Mounting holes size", "2.0mm (wiki)"], ["Voltage comparator chip", "Wide voltage LM393 (wiki)"]],
    [dout(CMP + "Digital data output (wiki)."), aout(), GNDP, vccp(3.3, 5.3, "Power input 3.3V~5.3V (wiki pin table); the specification says 3.0V ~ 5.3V.")],
    ["The pin table gives VCC as 3.3V~5.3V and the specification says 3.0V ~ 5.3V: the pin table's range is used."],
    "Infrared_Reflective_Sensor", "specification (ST188, 3.0V ~ 5.3V, 25mm * 15.9mm, hole 2.0mm, LM393) and pin table DOUT AOUT GND VCC (3.3V~5.3V)",
    (25.0, 15.9), ("Read the reflective sensor outputs", AD), "ir_reflective_read", W5(AOUT="arduino-uno-r3:A0", DOUT="arduino-uno-r3:D2"), "Dimension is the wiki's.")
