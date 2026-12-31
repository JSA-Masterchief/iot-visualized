"""Batch: Adafruit I2S DACs, NeoPot, solenoid driver, 1-Wire extender (adafruit5 group, second run, round 15, batch 14).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin
labels from the guides' silkscreen names, pin texts from the adafruit.com product page and the
learn.adafruit.com guide named in each part's sources.

    python batch_adafruit_14.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, scan_sketch, sensor_code, part, SENSOR_WIRING, GND, p_3vo, UNO)

NOTE_NETS = "Header pads are named from the Eagle net names and the guide because the silkscreen is drawn as shapes."
I2S_30 = "ESP32 I2S: tone with the core's ESP_I2S library on GPIO 26 (BCK), 25 (WSEL), 22 (DIN)."


def dac_sketch(name):
    return f"""
// Play a 440 Hz tone through the {name} on an ESP32, using the core's ESP_I2S library.
// Wiring: VIN -> 3V3 (or 5V), GND -> GND, BCK -> GPIO 26, WSEL -> GPIO 25, DIN -> GPIO 22. The I2S data lines are 3.3V only.
// Plug line-level audio gear into the jack: the output cannot drive headphones.

#include <ESP_I2S.h>
#include <math.h>

I2SClass i2s;
const int PIN_BCLK = 26;
const int PIN_WSEL = 25;
const int PIN_DIN = 22;
const int SAMPLE_RATE = 44100;
const float FREQ = 440.0;

void setup() {{
  Serial.begin(115200);
  i2s.setPins(PIN_BCLK, PIN_WSEL, PIN_DIN);
  if (!i2s.begin(I2S_MODE_STD, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO)) {{
    Serial.println("I2S did not start");
    while (true) delay(1000);
  }}
}}

void loop() {{
  static float phase = 0;
  int16_t frames[256];   // 128 stereo frames: left, right, left, right ...
  for (int i = 0; i < 256; i += 2) {{
    int16_t s = (int16_t)(8000.0 * sin(phase));
    frames[i] = s;
    frames[i + 1] = s;
    phase += 2.0 * PI * FREQ / SAMPLE_RATE;
    if (phase > 2.0 * PI) phase -= 2.0 * PI;
  }}
  i2s.write((uint8_t *)frames, sizeof(frames));
}}
"""


NEOPOT_SKETCH = """
// Read the NeoPot wiper and show it on the NeoPixel under the knob with the Adafruit NeoPixel library.
// Wiring: Vcc -> 5V, GND -> GND, NIn -> D6, POT -> A0. For the pot to work, solder the V+/Vcc and V-/G jumpers on the back closed.

#include <Adafruit_NeoPixel.h>

const int PIN_NEO = 6;
const int PIN_POT = A0;
Adafruit_NeoPixel px(1, PIN_NEO, NEO_GRB + NEO_KHZ800);

void setup() {
  px.begin();
  px.setBrightness(60);
}

void loop() {
  int v = analogRead(PIN_POT);                     // 0..1023
  px.setPixelColor(0, px.ColorHSV((uint32_t)v * 64UL));
  px.show();
  delay(20);
}
"""

SOL_SKETCH = """
// Click each of the eight solenoid outputs in turn through the MCP23017 on the board. Library-free: only Wire.
// Wiring: Vcc -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA. Power the solenoids from the terminal block (3-24V), never from the Arduino.
// The outputs are on port A (A0-A7). Address 0x20 with no address jumpers closed.

#include <Wire.h>

const byte ADDR = 0x20;
const byte IODIRA = 0x00;
const byte GPIOA = 0x12;

void write8(byte reg, byte val) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  write8(IODIRA, 0x00);   // port A all outputs
  write8(GPIOA, 0x00);
}

void loop() {
  for (byte i = 0; i < 8; i++) {
    write8(GPIOA, 1 << i);     // fire output i
    delay(60);
    write8(GPIOA, 0x00);
    delay(400);
  }
}
"""

OW_SKETCH = """
// Read a DS18B20 wired to the Chainable DS18B20 Extender with the OneWire and DallasTemperature libraries.
// Wiring: V+ -> 5V, Signal -> D2, GND -> GND, on the terminal block or the JST PH port. The board has a 4.7K pullup on the signal line.

#include <OneWire.h>
#include <DallasTemperature.h>

const int PIN_ONEWIRE = 2;
OneWire oneWire(PIN_ONEWIRE);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(9600);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();
  float c = sensors.getTempCByIndex(0);
  if (c == DEVICE_DISCONNECTED_C) Serial.println("no DS18B20 found");
  else Serial.println(c);
  delay(1000);
}
"""

if __name__ == "__main__":
    # ============================================================= 1. PCM5102
    add_board(
        "adafruit-pcm5102-i2s-dac", "Adafruit-PCM510x-I2S-DAC-PCB", "Adafruit PCM510x I2S DAC.brd",
        {"JP2": ["VIN", "GND", "WSEL", "DIN", "BCK", "Lout", "G", "Rout"], "JP1": ["3V", "FM", "MU", "MCK", "FIL", "DE"]}, {},
        "PCM5102 I2S DAC with line level output (Adafruit)", "module",
        "A TI PCM5102 stereo I2S DAC with a 3.5mm line-level jack, 112dB SNR and no MCLK or I2C setup needed.",
        ["I2S", "analog"],
        [["SNR / dynamic range", "112dB; THD+N at -1dBFS -93dB (product page)"],
         ["Audio data", "16-, 24- and 32-bit, I2S or left-justified, 8kHz to 384kHz (product page)"],
         ["Full scale output", "2.1VRMS, centered on GND (product page)"],
         ["Power", "3.3 to 5VDC on VIN; data lines are 3.3V logic only (guide)"],
         ["Output load", "no less than 1K ohm (guide)"],
         ["Board", "32.5mm x 20.3mm x 6.2mm (product page)"]],
        ["The data lines are 3.3V logic only even when VIN is 5V (guide).",
         "The output is line level, centered on ground and not AC-coupled; the jack cannot drive headphones (output is for no less than 1K ohm loads) (guide).",
         "MCK is optional: the chip generates its main clock from BCK (guide).",
         "FIL pulled high selects the low-latency filter; FM pulled high changes the format from I2S to left justified; MU pulled low mutes to ground; DE is the 44.1kHz de-emphasis pin, off by default (guide).",
         "The same guide covers the PCM5100 board, which differs only in SNR (100dB instead of 112dB) (guide)."],
        srcs("6250", "Adafruit PCM5102 I2S DAC with Line Level Output - 112dB SNR",
             "112dB SNR, THD+N, 16/24/32-bit, 8kHz to 384kHz, 2.1VRMS full scale, board dimensions",
             "adafruit-pcm510x-i2s-dac", "pinouts", "Adafruit PCM510x I2S DAC: pinouts",
             "VIN (3.3 to 5VDC), 3V output, GND, WSEL, DIN, BCK, MCK, Lout, Rout, G, 3.5mm jack (1K ohm minimum load), DE, FIL, MU, FM",
             "Adafruit-PCM510x-I2S-DAC-PCB", "Adafruit PCM510x I2S DAC.brd",
             "board outline, holes, the 8-pin and 6-pin headers (labels from the guide), the PCM510x and regulator positions"),
        {"VIN": ("power", "Power in, 3.3 to 5VDC; the data lines are 3.3V logic only (guide).", dict(accepts=[3.3, 5.0])),
         "GND": GND,
         "WSEL": ("sig_in", "Word select (left/right clock): tells the DAC whether the data is for the left or right channel. 3.3V logic only (guide).", {}),
         "DIN": ("sig_in", "I2S data in, left and right on one pin. 3.3V logic only (guide).", {}),
         "BCK": ("sig_in", "Bit clock: tells the DAC when to read the data pin. 3.3V logic only (guide).", {}),
         "Lout": ("analog", "Left channel audio output, line level centered on ground (guide).", {}),
         "G": ("gnd", "Clean analog ground for the audio output (guide).", {}),
         "Rout": ("analog", "Right channel audio output, line level centered on ground (guide).", {}),
         "3V": ("power", "3.3V output from the onboard regulator (guide). Do not feed power into it.", dict(volts=3.3)),
         "FM": ("sig_in", "Format pin: pull high to change from I2S to left justified (guide).", {}),
         "MU": ("sig_in", "Mute pin: pull low to set the outputs to ground (guide).", {}),
         "MCK": ("sig_in", "Main clock, optional: the chip makes its own from BCK (guide).", {}),
         "FIL": ("sig_in", "Filter pin: pull high for the low-latency filter (guide).", {}),
         "DE": ("sig_in", "De-emphasis pin for 44.1kHz audio, off by default (guide).", {})},
        [part("chip", "PCM5102 DAC (Eagle file X1, TSSOP-20)", "The PCM510x DAC (Eagle file X1, 20-pin TSSOP)."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2) that makes the 3V pin.")],
        {"chip": "X1", "regulator": "U2"}, None,
        dict(title="Play a 440 Hz tone over I2S (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]),
        "tone_pcm5102", dac_sketch("PCM5102 board"),
        note=NOTE_NETS + " The TRRS jack is on the back and is not modelled; no Uno wiring because the Uno has no I2S.")

    # ============================================================= 2. PCM5122
    add_board(
        "adafruit-pcm5122-i2s-dac", "Adafruit-PCM5122-I2S-DAC-PCB", "Adafruit PCM5122 I2S DAC.brd",
        {"JP3": ["VIN", "GND", "WSEL", "DIN", "BCK", "MCK", "MUTE", "Lout", "GND", "Rout"],
         "JP2": ["A1", "A2", "AGN", "MOD1", "MOD2", "SDA", "SCL", "ATT0", "FILT", "DEEM"]}, {},
        "PCM5122 I2S DAC, hardware, I2C or SPI (Adafruit)", "module",
        "A TI PCM5122 stereo I2S DAC with a 3.5mm line-level jack, working in hardware mode by default, with optional I2C or SPI control.",
        ["I2S", "I2C", "SPI", "analog"],
        [["SNR / dynamic range", "112dB; THD+N at -1dBFS -93dB (product page)"],
         ["Audio data", "16-, 20-, 24- and 32-bit; DAC functionality to 384-kHz fS (product page)"],
         ["Power", "3.3 to 5VDC on VIN; data lines are 3.3V logic only (guide)"],
         ["I2C address", "0x4C default; 0x4D-0x4F with A1 and A2 pulled high (guide)"],
         ["Output load", "no less than 1K ohm (guide)"],
         ["Board", "37.6mm x 22.8mm x 6.4mm (product page)"]],
        ["The data lines are 3.3V logic only even when VIN is 5V (guide).",
         "Hardware mode is the default with MOD1 and MOD2 open. Pulling MOD1 and MOD2 high or low selects I2C or SPI; in SPI mode MOD2 is the chip select (guide).",
         "In hardware mode the DEEM, FILT, FMT (shares the A1 pad), AGN and ATT0-ATT2 pins set de-emphasis, filter, format, analog gain (0 dB, or -6 dB when high) and output level. ATT1 is labeled SCL and ATT2 is labeled SDA on the silkscreen (guide).",
         "The jack cannot drive headphones: output is for no less than 1K ohm loads. The output is centered on ground and not AC-coupled (guide).",
         "The I2S clock-direction jumper on the back is open by default (clock input from the microcontroller); closed, the board generates its own clock (guide)."],
        srcs("6421", "Adafruit PCM5122 I2S DAC with Line Level Output - HW, I2C or SPI",
             "112dB SNR, 16/20/24/32-bit, 384-kHz fS, hardware, I2C or SPI control, board dimensions",
             "adafruit-pcm5122-i2s-dac", "pinouts", "Adafruit PCM5122 I2S DAC: pinouts",
             "default I2C address 0x4C, VIN (3.3 to 5VDC), GND, WSEL, DIN, BCK, MCK, MUTE, Lout, Rout, MOD1, MOD2, DEEM, FILT, FMT, AGN, ATT0-ATT2, A1, A2, SDA, SCL",
             "Adafruit-PCM5122-I2S-DAC-PCB", "Adafruit PCM5122 I2S DAC.brd",
             "board outline, holes, both 10-pin headers (labels from the guide and Eagle nets), the PCM5122 and regulator positions"),
        {"VIN": ("power", "Power in, 3.3 to 5VDC; the data lines are 3.3V logic only (guide).", dict(accepts=[3.3, 5.0])),
         "GND": GND, "GND_2": ("gnd", "Second ground pad of the audio header (AGND in the Eagle file), same ground (guide).", {}),
         "WSEL": ("sig_in", "Word select (left/right clock). 3.3V logic only (guide).", {}),
         "DIN": ("sig_in", "I2S data in. 3.3V logic only (guide).", {}),
         "BCK": ("sig_in", "Bit clock. 3.3V logic only (guide).", {}),
         "MCK": ("sig_in", "Main clock, optional: the chip makes its own from BCK (guide).", {}),
         "MUTE": ("sig_in", "Mute pin: pull low to set the outputs to ground; works in all modes (guide).", {}),
         "Lout": ("analog", "Left channel audio output, line level (guide).", {}),
         "Rout": ("analog", "Right channel audio output, line level (guide).", {}),
         "A1": ("sig_in", "I2C address bit 0 (connect to VIN to add 1 to 0x4C); in hardware mode the format pin FMT; in SPI mode MISO (guide).", {}),
         "A2": ("sig_in", "I2C address bit 1 (connect to VIN to add 2 to 0x4C) (guide).", {}),
         "AGN": ("sig_in", "Analog gain select: low is 0 dB, high is -6 dB (guide).", {}),
         "MOD1": ("sig_in", "Control mode select 1: with MOD2 picks hardware, I2C or SPI (guide).", {}),
         "MOD2": ("sig_in", "Control mode select 2; also the SPI chip select (guide).", {}),
         "SDA": ("io", "I2C data; also ATT2 in hardware mode and MOSI in SPI mode (guide).", {}),
         "SCL": ("io", "I2C clock; also ATT1 in hardware mode and SCK in SPI mode (guide).", {}),
         "ATT0": ("sig_in", "Gain and attenuation control 0 in hardware mode (guide).", {}),
         "FILT": ("sig_in", "Filter pin: pull high for the low-latency filter (guide).", {}),
         "DEEM": ("sig_in", "De-emphasis pin for 44.1kHz audio, off by default (guide).", {})},
        [part("chip", "PCM5122 DAC (Eagle file U1, SSOP-28)", "The PCM5122 DAC (Eagle file U1, 28-pin SSOP)."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2).")],
        {"chip": "U1", "regulator": "U2"}, None,
        dict(title="Play a 440 Hz tone over I2S (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]),
        "tone_pcm5122", dac_sketch("PCM5122 board"),
        note=NOTE_NETS + " The TRRS jack is on the back and is not modelled; no Uno wiring because the Uno has no I2S.")

    # ============================================================= 3. TLV320DAC3100
    add_board(
        "adafruit-tlv320dac3100", "Adafruit-TLV320DAC3100-I2S-DAC-PCB", "Adafruit TLV320DAC3100 I2S DAC.brd",
        {"JP3": ["VIN", "GND", "SCL", "SDA", "DIN", "WSEL", "BCK", "MCK", "SPK-", "SPK+"],
         "JP1": ["BIAS", "AIN1", "AIN2", "IO", "RST", "HPR", "HPL", "MIC"]},
        {"SPK-": "SPKM", "SPK+": "SPKP"},
        "TLV320DAC3100 I2S DAC with headphone and speaker out (Adafruit)", "module",
        "A TI TLV320DAC3100 stereo I2S DAC with a headphone jack and a class-D mono speaker output, configured over I2C.",
        ["I2S", "I2C", "analog"],
        [["Stereo DAC", "95-dB SNR, 8-kHz to 192-kHz sample rates (product page)"],
         ["Speaker driver", "mono class-D BTL, 2.5 W into 4-Ω or 1.6 W into 8-Ω (product page)"],
         ["Headphones", "stereo, drives 16Ω headphones directly (guide)"],
         ["Power", "3.3 to 5VDC on VIN; 5V needed for the speaker output; data lines 3.3V logic only (guide)"],
         ["Board", "33.7mm x 25.4mm x 7.1mm (product page)"]],
        ["This DAC needs I2C configuration: you need a microcontroller with the Adafruit library (Arduino, CircuitPython or Python) to set it up for playback (guide).",
         "The board must be powered with 5V if you use the speaker output (guide).",
         "Disable the speaker output when using the headphone output: the class-D amplifier can add noise to the headphones (guide).",
         "RST must be toggled low to high before use (guide).",
         "MCK is optional: you can configure the chip to use BCK as the PLL input (guide).",
         "MIC and BIAS connect to the fourth contact of the jack; the mic-detect jumper on the back can be cut (guide).",
         "The speaker output is also on a JST PH port (guide); that port is not modelled."],
        srcs("6309", "Adafruit TLV320DAC3100 - I2S DAC with Headphone and Speaker Out",
             "95-dB SNR, 8-kHz to 192-kHz, class-D speaker driver 2.5 W into 4-ohm, board dimensions",
             "adafruit-tlv320dac3100-i2s-dac", "pinouts", "Adafruit TLV320DAC3100 I2S DAC: pinouts",
             "VIN (3.3 to 5VDC, 5V for the speaker), GND, SCL, SDA, DIN, WSEL, BCK, MCK, SPK+, SPK-, HPR, HPL, MIC, BIAS, AIN1, AIN2, IO, RST",
             "Adafruit-TLV320DAC3100-I2S-DAC-PCB", "Adafruit TLV320DAC3100 I2S DAC.brd",
             "board outline, holes, both headers (labels from the guide and Eagle nets), the DAC and regulator positions"),
        {"VIN": ("power", "Power in, 3.3 to 5VDC; use 5V for the speaker output. The data lines are 3.3V logic only (guide).", dict(accepts=[3.3, 5.0])),
         "GND": GND,
         "SCL": ("io", "I2C clock, 10K pullup (guide).", {}), "SDA": ("io", "I2C data, 10K pullup (guide).", {}),
         "DIN": ("sig_in", "I2S data in, left and right on one pin (guide).", {}),
         "WSEL": ("sig_in", "Word select (left/right clock) (guide).", {}),
         "BCK": ("sig_in", "Bit clock (guide).", {}),
         "MCK": ("sig_in", "Main clock, optional (guide).", {}),
         "SPKM": ("analog", "Speaker negative output (guide).", {}),
         "SPKP": ("analog", "Speaker positive output (guide).", {}),
         "BIAS": ("analog", "Microphone bias pin: configurable to give a 2V bias for headset detection (guide).", {}),
         "AIN1": ("analog", "Alternative audio mix-in input 1 (guide).", {}),
         "AIN2": ("analog", "Alternative audio mix-in input 2 (guide).", {}),
         "IO": ("io", "Additional GPIO pin, usable as an interrupt line (guide).", {}),
         "RST": ("sig_in", "Reset pin: toggle low to high before use (guide).", {}),
         "HPR": ("analog", "Right channel headphone output (guide).", {}),
         "HPL": ("analog", "Left channel headphone output (guide).", {}),
         "MIC": ("analog", "Microphone detection pin, connected to the jack's fourth contact (guide).", {})},
        [part("chip", "TLV320DAC3100 (Eagle file U1)", "The TLV320DAC3100 DAC (Eagle file U1)."),
         part("reg33", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2)."),
         part("reg18", "1.8V regulator (Eagle file U3)", "The 1.8V regulator (Eagle file U3).")],
        {"chip": "U1", "reg33": "U2", "reg18": "U3"}, None,
        dict(title="Play a 440 Hz tone over I2S (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]),
        "tone_tlv320dac3100", dac_sketch("TLV320DAC3100 board").replace("Plug line-level audio gear into the jack: the output cannot drive headphones.", "The DAC must first be configured over I2C with the Adafruit TLV320 library (not shown): without that, nothing plays."),
        note=NOTE_NETS + " The sketch only produces the I2S stream; the I2C setup is left to the Adafruit library. No Uno wiring because the Uno has no I2S.")

    # ============================================================= 4. NeoPot
    add_board(
        "adafruit-neopot", "Adafruit-NeoPot-PCB", "Adafruit NeoPot Breakout.brd",
        {"JP1": ["P-", "POT", "P+", "GND", "NIn", "Vcc"], "JP2": ["P-", "POT", "P+", "GND", "NOut", "Vcc"]},
        {"P-": "PM", "P+": "PP"},
        "NeoPot clear shaft potentiometer with NeoPixel (Adafruit)", "module",
        "An RK09K1130D62 10K clear-shaft linear potentiometer with an SK6812 NeoPixel under the knob, on a breakout with pads on both long edges.",
        ["analog", "GPIO"],
        [["Potentiometer", "RK09K1130D62, 10KΩ linear (guide)"],
         ["NeoPixel supply", "3V to 5V on Vcc (guide)"],
         ["Board", "25.3mm x 21.6mm x 17.7mm (product page)"]],
        ["The pot's ends are not wired to power by default: solder the V+/Vcc jumper (joins Vcc to P+) and the V-/G jumper (joins GND to P-) on the back to use it as a 0-to-Vcc divider (guide).",
         "NIn is the NeoPixel data input; NOut passes the data on, so several NeoPots can be daisy chained (guide).",
         "Give Vcc the same voltage as your microcontroller's logic: 5V for an Arduino, 3.3V for an RP2040 (guide).",
         "Both long edges carry the same pot, power and ground pads; one edge has NIn and the other has NOut (Eagle file)."],
        srcs("6387", "Adafruit NeoPot - Clear Shaft Potentiometer with RGB NeoPixel",
             "RK09K1130D62 clear shaft 10K linear pot, NeoPixel under the knob, board dimensions",
             "adafruit-neopot", "pinouts", "Adafruit NeoPot: pinouts",
             "Vcc (3V to 5V), GND, P+, POT, P-, NIn, NOut, V+/Vcc and V-/G jumpers",
             "Adafruit-NeoPot-PCB", "Adafruit NeoPot Breakout.brd",
             "board outline, holes, both 6-pin headers (labels from the guide), the potentiometer pads and the NeoPixel position"),
        {"PM": ("analog", "Negative lead of the potentiometer (P-); the V-/G jumper on the back ties it to GND (guide).", {}),
         "POT": ("analog", "Wiper of the potentiometer (guide).", {}),
         "PP": ("analog", "Positive lead of the potentiometer (P+); the V+/Vcc jumper on the back ties it to Vcc (guide).", {}),
         "GND": GND,
         "NIn": ("sig_in", "NeoPixel data input (guide).", {}),
         "Vcc": ("power", "Power for the NeoPixel, 3V to 5V (guide).", dict(accepts=[3.0, 5.0])),
         "PM_2": ("analog", "Same net as P- on the other edge (Eagle file).", {}),
         "POT_2": ("analog", "Same net as POT on the other edge (Eagle file).", {}),
         "PP_2": ("analog", "Same net as P+ on the other edge (Eagle file).", {}),
         "GND_2": ("gnd", "Same net as GND on the other edge (Eagle file).", {}),
         "NOut": ("sig_out", "NeoPixel data output, to daisy chain more pixels (guide).", dict(drives_v="vcc")),
         "Vcc_2": ("power", "Same net as Vcc on the other edge (Eagle file).", dict(accepts=[3.0, 5.0]))},
        [part("led", "SK6812 NeoPixel (Eagle file LED1)", "The SK6812 NeoPixel under the potentiometer (Eagle file LED1).")],
        {"led": "LED1"},
        [dict(pin="Vcc", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="NIn", to=f"{UNO}:D6"), dict(pin="POT", to=f"{UNO}:A0")],
        dict(title="Show the pot position as a color", fqbn="arduino:avr:uno", libraries=["Adafruit NeoPixel"]),
        "neopot_color", NEOPOT_SKETCH,
        note=NOTE_NETS + " The potentiometer is drawn as pads, not as a body.")

    # ============================================================= 5. Solenoid driver
    add_board(
        "adafruit-solenoid-driver-8ch", "Adafruit-I2C-to-8-Channel-Solenoid-Driver-PCB", "Adafruit I2C to 8 Channel Solenoid Driver.brd",
        {"JP3": ["Vcc", "GND", "SCL", "SDA"], "JP4": ["INT", "A2", "A1", "A0"],
         "JP6": ["B0", "B1", "B2", "B3", "B4", "B5", "B6", "B7"],
         "JP2": ["0", "+", "1", None, "2", None, "3", None], "JP8": ["4", None, "5", None, "6", None, "7", None]},
        {"+": "VPLUS", "0": "OUT0", "1": "OUT1", "2": "OUT2", "3": "OUT3", "4": "OUT4", "5": "OUT5", "6": "OUT6", "7": "OUT7"},
        "8-channel I2C solenoid driver (Adafruit, STEMMA QT)", "module",
        "An MCP23017 I2C expander driving eight N-channel MOSFET outputs with flyback diodes and indicator LEDs for solenoids, plus eight spare GPIO, on a STEMMA QT board.",
        ["I2C", "GPIO"],
        [["Solenoid supply", "3V to 24V DC maximum on the terminal block V+ (guide)"],
         ["I2C address", "0x20 default; up to 8 boards with the A0, A1, A2 jumpers (guide)"],
         ["Outputs", "8 solenoid outputs on port A (A0-A7) and 8 spare GPIO on port B (B0-B7) (guide)"],
         ["Board", "51.0mm x 28.0mm x 10.2mm (product page)"]],
        ["Power the solenoids from the terminal block V+ (3V to 24V), not from the logic pin Vcc (guide).",
         "The numbered terminals 0 to 7 (A0-A7 on the back) connect to the negative side of each solenoid; the + terminals connect to its positive side and are all tied to V+ (guide).",
         "Port B pins B0-B7 along the bottom edge are plain MCP23017 GPIO for LEDs or buttons; INT is the port B interrupt (INTB) (guide).",
         "Each output has a red indicator LED that turns on when it is driven (guide).",
         "Only the first + pad of each terminal row is listed as VPLUS; the others are on the same V+ net. The row of eight discrete GND pads is drawn but not listed."],
        srcs("6318", "Adafruit I2C to 8 Channel Solenoid Driver - STEMMA QT / Qwiic",
             "8 solenoid outputs from N-channel MOSFETs and the MCP23017, board dimensions",
             "adafruit-i2c-to-8-channel-solenoid-driver", "pinouts", "Adafruit I2C to 8 Channel Solenoid Driver: pinouts",
             "default I2C address 0x20, Vcc, V+ (3V to 24V DC), GND, SCL, SDA, outputs 0-7, B0-B7, INT, A0 A1 A2 pins and jumpers",
             "Adafruit-I2C-to-8-Channel-Solenoid-Driver-PCB", "Adafruit I2C to 8 Channel Solenoid Driver.brd",
             "board outline, holes, the headers and terminal rows (labels from the guide and Eagle nets), the MCP23017 and MOSFET positions"),
        {"Vcc": ("power", "Logic power in: give it the same voltage as your microcontroller's logic (5V for an Arduino, 3V for a Feather) (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND, "SCL": ("io", "I2C clock. 3-5V logic, 10K pullup (guide).", {}), "SDA": ("io", "I2C data. 3-5V logic, 10K pullup (guide).", {}),
         "INT": ("sig_out", "Interrupt pin (INTB) for port B of the MCP23017 (guide).", {}),
         "A0": ("sig_in", "Address bit 0: connect to Vcc to add 1 to 0x20 (guide).", {}),
         "A1": ("sig_in", "Address bit 1: connect to Vcc to add 2 to 0x20 (guide).", {}),
         "A2": ("sig_in", "Address bit 2: connect to Vcc to add 4 to 0x20 (guide).", {}),
         **{f"B{i}": ("io", f"MCP23017 port B pin B{i}, a general-purpose I/O along the bottom edge (guide).", {}) for i in range(8)},
         "VPLUS": ("power", "Solenoid power input (V+): 3V to 24V DC maximum, on the terminal block; the + terminals are all tied to it (guide).", dict(accepts=[3.0, 24.0])),
         **{f"OUT{i}": ("sig_out", f"Solenoid output {i}: the MOSFET's drain, connects to the negative lead of the solenoid (guide).", {}) for i in range(8)}},
        [part("chip", "MCP23017 expander (Eagle file IC1, QFN-28)", "The MCP23017 I2C expander (Eagle file IC1, 28-pin QFN)."),
         part("fet0", "Output MOSFET (Eagle file Q1)", "AO3406 N-channel MOSFET (Eagle file Q1) for one solenoid output.")],
        {"chip": "IC1", "fet0": "Q1"},
        [dict(pin="Vcc", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
         dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")],
        dict(title="Click each solenoid output in turn", fqbn="arduino:avr:uno", libraries=[]),
        "click_solenoids", SOL_SKETCH,
        note=NOTE_NETS + " Terminal pads: the guide numbers the outputs 0-7 and marks the + pads; only OUT0-OUT7 and one + pad are listed.")

    # ============================================================= 6. Chainable DS18B20 extender
    add_board(
        "adafruit-chainable-ds18b20-extender", "Adafruit-Chainable-DS18B20-Extender-Breakout-PCB", "Adafruit Chainable DS18B20 Extender Breakout.brd",
        {"JP3": ["V+", "Signal", "GND"]}, {"V+": "VPLUS", "Signal": "SIG"},
        "Chainable DS18B20 extender breakout (Adafruit, STEMMA JST PH)", "module",
        "An adapter with a 3-pin terminal block for a DS18B20 and two STEMMA JST PH ports so several can be chained on one 1-Wire line, with a 4.7K pullup.",
        ["1-Wire"],
        [["Terminal block", "V+, Signal and GND for one DS18B20 (guide)"],
         ["Pullup", "4.7K on the signal line, cut with the PU jumper (guide)"],
         ["Board", "25.3mm x 18.0mm x 10.2mm (product page)"]],
        ["The board does not come with a DS18B20 sensor or a JST PH cable: you supply them (guide).",
         "The two JST PH ports carry GND (black), VIN (red) and Sig (white) and let you chain boards (guide).",
         "Give VIN the same voltage as your microcontroller's logic: 5V for an Arduino (guide).",
         "The PU jumper on the front connects the 4.7K signal pullup; cutting its trace disconnects the pullup (guide).",
         "The JST ports are not modelled; the terminal block is."],
        srcs("5971", "Adafruit Chainable DS18B20 Extender Breakout - STEMMA JST PH 2mm",
             "chainable DS18B20 extender, JST PH ports, board dimensions",
             "adafruit-chainable-ds18b20-extender-breakout", "pinouts", "Adafruit Chainable DS18B20 Extender Breakout: pinouts",
             "terminal block V+ / Signal / GND, two STEMMA JST PH ports (GND, Vin, Sig), 4.7K pullup and PU jumper, LEDs and jumpers",
             "Adafruit-Chainable-DS18B20-Extender-Breakout-PCB", "Adafruit Chainable DS18B20 Extender Breakout.brd",
             "board outline, holes and the 3-pin terminal block (labels from the guide)"),
        {"VPLUS": ("power", "Power for the DS18B20 (V+); it takes the VIN voltage from the JST port, same level as your microcontroller's logic (guide).", dict(accepts=[3.0, 5.0])),
         "SIG": ("io", "The DS18B20 1-Wire signal line (guide); a 4.7K pullup is on the board.", {}),
         "GND": GND},
        [],
        {},
        [dict(pin="VPLUS", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D2")],
        dict(title="Read a DS18B20 through the extender", fqbn="arduino:avr:uno", libraries=["OneWire", "DallasTemperature"]),
        "read_ds18b20_ext", OW_SKETCH,
        note=NOTE_NETS + " The terminal block pad order (V+, Signal, GND) is from the Eagle nets (VIN, SIGNAL, GND); the JST pad rows are drawn but not listed.")
