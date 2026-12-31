"""Batch: M5Stack Atomic Bases and Units, round 15, group m5more (file 1 of 3).

Every SKU, Product Size, spec value and PinMap row below was copied from the product's page on docs.m5stack.com
(downloaded with curl, read as text). The Atomic-Bus rows follow the docs' table: the first pair of cells is
position 1 and 2, and so on. The Units use the docs' HY2.0-4P PinMap (wire colours Black, Red, Yellow, White).
atomic() and unit() come from batch_m5_10.py and batch_m5_12.py; importing them also rewrites those files' parts
with the same content.
"""
from batch_m5_10 import atomic, gnd as bus_gnd, v33, v5 as bus_v5, nc as bus_nc, bus_sig
from batch_m5_12 import unit, uno, gnd, v5, scan, uart_echo


def sig_in(label, text):
    return (label, "sig_in", text, {})


def sig_out(label, text):
    return (label, "sig_out", text, dict(drives_v=0))


def analog(label, text):
    return (label, "analog", text, {})


def nc():
    return ("NC", "nc", "", {})


def esp_scan(title, expect):
    """I2C scan for an ESP32 Atom host. The pins are the ESP32 defaults: set them from the docs' host table."""
    return f"""// {title}
// Scans the I2C bus of the Atom host and prints each address that answers.
// Expected on this base: {expect}.
// SDA_PIN and SCL_PIN are the ESP32 default I2C pins. Change them to the host's pins from the docs page.
#include <Wire.h>

#define SDA_PIN 21
#define SCL_PIN 22

void setup() {{
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  delay(500);
  Serial.println("I2C scan starting");
}}

void loop() {{
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {{
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {{
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }}
  }}
  if (found == 0) Serial.println("Nothing found. Check the base is on the Atom and the pins are right.");
  Serial.println("---");
  delay(3000);
}}
"""


# ------------------------------------------------------------------ 1. Atomic Display Base
atomic(
    cid="m5-atomic-display-base", name="M5Stack Atomic Display Base", slug="Atomic_Display_Base",
    summary="A monitor driver base for the Atom hosts: a Gowin GW1NR-9C FPGA turns the host's SPI display data into an HD video signal through an LT8618SX chip, up to 720P.",
    specs=[("SKU", "A115"), ("FPGA", "Gowin GW1NR-9C"), ("RGB-to-HD chip", "LT8618SX (24-bit color)"),
           ("Max Image Output", "720P (1280x720)"), ("Output Frame Rate", "1280x720 60Hz"),
           ("Product Size", "64.0 x 24.0 x 29.0mm")],
    size=(64, 24, 29),
    bus=[v33(), bus_sig("I2C_SCL", "I2C clock on the Atomic bus (docs PinMap, bus position 2)."),
         bus_sig("SPI_MISO", "SPI data from the base to the host (docs PinMap, bus position 3)."),
         bus_sig("I2C_SDA", "I2C data on the Atomic bus (docs PinMap, bus position 4)."),
         bus_sig("SPI_MOSI", "SPI data from the host to the base (docs PinMap, bus position 5)."),
         bus_v5(),
         bus_sig("SPI_CLK", "SPI clock from the host (docs PinMap, bus position 7)."),
         bus_gnd(),
         bus_sig("CS", "SPI chip select from the host (docs PinMap, bus position 9).")],
    tops=[("fpga", 14, 14, 2.5, -10, 0, "ic"), ("lt8618", 8, 8, 1.2, 12, 0, "ic")],
    parts=[("fpga", "Gowin GW1NR-9C FPGA", "The FPGA that simulates a parallel SPI TFT-LCD data output (docs: GW1NR-9C)."),
           ("lt8618", "LT8618SX RGB-to-HD chip", "The chip that converts the RGB data to an HD multimedia signal (docs: LT8618SX, 24-bit color).")],
    gotchas=["The docs say the base must be used with monitors that have adaptive resolution scaling. Some monitors without it show display errors.",
             "The docs give the output as up to 720P (1280x720) at 60 Hz. The base is for an Atom host, not for an Uno.",
             "The docs' examples use the M5GFX library: this sketch only scans the I2C bus, to show the wiring is right."],
    title="Atomic Display Base: I2C scan on the Atom host",
    sname="atomic_display_scan",
    stext=esp_scan("Atomic Display Base: I2C scan on the Atom host.", "the LT8618SX's address as the docs' software gives it"),
    interfaces=("SPI", "I2C"), category="display")

# ------------------------------------------------------------------ 2. Atomic GPS Base (v1)
atomic(
    cid="m5-atomic-gps-base", name="M5Stack Atomic GPS Base", slug="Atomic_GPS_Base",
    summary="A GPS receiver base for the Atom hosts: an M8030-KT GNSS chip with built-in flash and a coin cell, sending NMEA-0183 sentences at 9600 baud on the Atomic bus.",
    specs=[("SKU", "A134"), ("GNSS chip", "M8030-KT"), ("Number of Channels", "72 search channels"),
           ("Update Rate", "1-10Hz"), ("Accuracy", "Horizontal: 2m"), ("Start Time", "Cold Start: 26 seconds, Hot Start: 1 second"),
           ("Baud Rate", "9600bps"), ("Output Protocol", "NMEA-0183"), ("Product Size", "48.0 x 24.0 x 17.5mm")],
    size=(48, 24, 17.5),
    bus=[v33(), bus_nc(), bus_sig("UART_TX", "UART from the GNSS chip to the host (docs PinMap, bus position 3)."), bus_nc(),
         bus_sig("SPI_MOSI", "SPI line on the bus (docs PinMap, bus position 5). The docs' PinMap lists it; the GPS sketch does not use it."),
         bus_v5(),
         bus_sig("SPI_CLK", "SPI line on the bus (docs PinMap, bus position 7). The GPS sketch does not use it."),
         bus_gnd(),
         bus_sig("SPI_MISO", "SPI line on the bus (docs PinMap, bus position 9). The GPS sketch does not use it.")],
    tops=[("gnss", 16, 16, 2.5, -8, 0, "ic")],
    parts=[("gnss", "M8030-KT GNSS chip", "The positioning chip with built-in flash and a coin cell (docs: M8030-KT). It keeps its settings when the power is off.")],
    gotchas=["The docs give a cold start of 26 seconds: the first fix outdoors from a cold start takes that long.",
             "The docs name the bus line UART_TX only: this base sends NMEA sentences and does not read commands in the docs' PinMap."],
    title="Atomic GPS Base: read NMEA sentences at 9600 baud",
    sname="atomic_gps_base_nmea",
    stext="""// Atomic GPS Base (v1): prints the NMEA sentences from the M8030-KT on its UART at 9600 baud (docs).
// RX_PIN is the host pin that receives the base's UART_TX line. Set it from the docs' host table.
// The ESP32 default is used here; change it if the host table says otherwise.
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial gps(1);

void setup() {
  Serial.begin(115200);
  gps.begin(9600, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}
""",
    interfaces=("UART",), category="sensor")

# ------------------------------------------------------------------ 3. Atomic Voice Base
atomic(
    cid="m5-atomic-voice-base", name="M5Stack Atomic Voice Base", slug="Atomic_Voice_Base",
    summary="A voice base for the Atom series: an ES8311 audio codec, a MEMS microphone and an NS4150B class D amplifier driving a 1 W speaker, on the Atomic bus over I2S.",
    specs=[("SKU", "A149"), ("Audio Codec", "ES8311: 24-bit resolution, I2S protocol"),
           ("MEMS Microphone", "MSM381A3729H9BPC, SNR: ≥65 dB"), ("Power Amplifier", "NS4150B: Class D power amplifier"),
           ("Speaker", "2014 cavity speaker: 1W @ 8Ω"), ("Sampling rate", "16KHz to 64KHz"),
           ("Operating Current", "DC3.3V/14.84mA"), ("Product Size", "24.0 x 24.0 x 14.1mm")],
    size=(24, 24, 14.1),
    bus=[v33(), bus_sig("SCL", "I2C clock to the codec (docs PinMap, bus position 2)."),
         bus_sig("DIN", "I2S data into the codec (docs PinMap, bus position 3)."),
         bus_sig("SDA", "I2C data to the codec (docs PinMap, bus position 4)."),
         bus_sig("LRCK", "I2S word select (docs PinMap, bus position 5)."),
         bus_v5(),
         bus_sig("DOUT", "I2S data out of the microphone path (docs PinMap, bus position 7)."),
         bus_gnd(),
         bus_sig("SCK", "I2S bit clock (docs PinMap, bus position 9).")],
    tops=[("codec", 6, 6, 1.0, -6, 4, "ic"), ("amp", 4, 4, 1.0, 6, 4, "ic"), ("mic", 3, 3, 1.2, 0, -6, "ceramic")],
    parts=[("codec", "ES8311 audio codec", "The mono audio codec: 24-bit, I2S (docs: ES8311)."),
           ("amp", "NS4150B amplifier", "The Class D power amplifier for the 1 W speaker (docs: NS4150B)."),
           ("mic", "MEMS microphone", "The digital MEMS microphone with SNR of 65 dB or more (docs: MSM381A3729H9BPC).")],
    gotchas=["The docs give the codec's sampling rate as 16 kHz to 64 kHz. Set the same rate in the host's I2S driver.",
             "The docs do not give the codec's I2C address: the scan below shows what answers on the bus.",
             "The docs name the audio lines (SCL, SDA, DIN, LRCK, DOUT, SCK) on the bus, not the host's pins: check the host table before you wire it."],
    title="Atomic Voice Base: I2C scan on the Atom host",
    sname="atomic_voice_scan",
    stext=esp_scan("Atomic Voice Base: I2C scan on the Atom host.", "the ES8311 codec at the address its datasheet gives (not printed in the docs text)"),
    interfaces=("I2S", "I2C"), category="module")

# ------------------------------------------------------------------ 4. Atomic Audio-3.5 Base
atomic(
    cid="m5-atomic-audio-3-5-base", name="M5Stack Atomic Audio-3.5 Base", slug="Atomic_Audio-3.5_Base",
    summary="An audio base for the Atom series with a 3.5 mm headphone jack and a 4-pole TRRS plug: an ES8311 codec, an ME1502AM5G microphone and an NS4150B amplifier on the Atomic bus.",
    specs=[("SKU", "A166"), ("Audio Codec", "ES8311"), ("MEMS Microphone", "ME1502AM5G"),
           ("Speaker", "1W @ 8Ω NS4150B"), ("Audio Interface", "3.5mm headphone jack, 4-pole TRRS interface (CTIA standard)"),
           ("Voltage Regulator", "TPS7A2033PDQNR"), ("GPIO Expander", "PI4IOE5V6408ZTAEX"),
           ("Standby Mode", "5V@1.83mA"), ("Product Size", "48.0 x 24.0 x 17.5mm")],
    size=(48, 24, 17.5),
    bus=[v33(), bus_sig("SCL", "I2C clock on the bus (docs PinMap, bus position 2): the GPIO expander and codec sit on it."),
         bus_sig("DSDIN", "I2S data into the codec (docs PinMap, bus position 3)."),
         bus_sig("SDA", "I2C data on the bus (docs PinMap, bus position 4)."),
         bus_sig("LRCK", "I2S word select (docs PinMap, bus position 5)."),
         bus_v5(),
         bus_sig("ASDOUT", "I2S data out of the codec (docs PinMap, bus position 7)."),
         bus_gnd(),
         bus_sig("SCLK", "I2S bit clock (docs PinMap, bus position 9).")],
    tops=[("codec", 6, 6, 1.0, -8, 4, "ic"), ("amp", 4, 4, 1.0, 2, 4, "ic"), ("jack", 7, 9, 6.0, 14, 0, "steel")],
    parts=[("codec", "ES8311 audio codec", "The mono audio codec (docs: ES8311)."),
           ("amp", "NS4150B amplifier", "The Class D amplifier for the 1 W speaker (docs: NS4150B)."),
           ("jack", "3.5 mm TRRS jack", "The 4-pole headphone jack (CTIA standard). It takes a 15 mm standard plug (docs).")],
    gotchas=["The docs' PinMap puts the GPIO expander PI4IOE5V6408 at address 0x43: the I2C scan shows it if the base is on the host.",
             "The docs' microphone switch changes whether the built-in microphone stays on when a speaker is plugged in. Read the docs' Learn section before you rely on it.",
             "The base is not compatible with the Atom Voice (docs)."],
    title="Atomic Audio-3.5 Base: I2C scan on the Atom host",
    sname="atomic_audio35_scan",
    stext=esp_scan("Atomic Audio-3.5 Base: I2C scan on the Atom host.", "the PI4IOE5V6408 GPIO expander at 0x43 (docs PinMap)"),
    interfaces=("I2S", "I2C"), category="module")

# ------------------------------------------------------------------ 5. Unit MIDI
unit(
    cid="m5-unit-midi", name="M5Stack Unit MIDI", slug="Unit_MIDI",
    summary="A MIDI channel and synthesis Unit: a SAM2695 synthesizer chip with two 5-pin DIN MIDI ports and 3.5 mm headphone jacks, driven over UART at 31250 baud on PORT C.",
    specs=[("SKU", "U187"), ("MIDI Processing Chip", "SAM2695"), ("Communication Protocol", "MIDI 1.0 standard protocol (16 channels)"),
           ("Polyphony", "64 voices (without effects) / 38 voices (with effects)"),
           ("Communication Interface", "Serial communication (UART) Baud rate: 31250 bps"),
           ("Audio Output Interface", "3x3.5mm stereo headphone jack + 2xDIN 5-pin female socket"),
           ("Standby Current", "DC 5V@18.59mA"), ("Product Size", "48.0 x 40.0 x 25.0mm")],
    size=(48, 40, 25),
    pins=[gnd(), v5(), sig_in("UART_RX", "UART receive on the Unit (yellow wire, docs: UART_RX). The docs connect it to the SAM2695 digital input. Connect it to the host's TX."),
          sig_out("UART_TX", "UART transmit from the Unit (white wire, docs: UART_TX). The docs connect it to the left MIDI port.")],
    chip=("SAM2695 synthesizer", "The MIDI audio synthesis chip with 64 voices (docs: SAM2695)."),
    chip_size=(10.0, 10.0, 2.0), chip_at=(-8.0, 0.0),
    gotchas=["MIDI runs at 31250 baud (docs). The sketch sends with SoftwareSerial on D3 and keeps the Uno's hardware UART free for USB. It only transmits: the receive side is not read.",
             "The docs name the Grove wires from the Unit's side (UART_RX is the input). The docs give no logic level for these lines: check the Unit's schematic before you wire a 3.3 V board.",
             "The docs give 64 voices without effects and 38 with effects (docs): the effects setting is not in this sketch."],
    title="Unit MIDI: play a note on the hardware UART at 31250 baud",
    sname="midi_note_on",
    stext="""// Unit MIDI: sends a MIDI Note On and Note Off for middle C (note 60) once a second.
// MIDI is 31250 baud. SoftwareSerial sends it on D3; the Serial Monitor is not used.
// Wiring: Grove black to GND, red to 5V, yellow (UART_RX on the Unit) to D3, white (UART_TX) is not used here.
#include <SoftwareSerial.h>

SoftwareSerial midi(2, 3);   // RX (unused), TX on D3

void setup() {
  midi.begin(31250);
}

void loop() {
  midi.write((uint8_t)0x90);  // Note On, channel 1
  midi.write((uint8_t)60);    // middle C
  midi.write((uint8_t)100);   // velocity
  delay(1000);
  midi.write((uint8_t)0x80);  // Note Off, channel 1
  midi.write((uint8_t)60);
  midi.write((uint8_t)0);
  delay(1000);
}
""",
    wiring=uno(sig=(("UART_RX", "D3"),)),
    interfaces=("UART",), category="output")

# ------------------------------------------------------------------ 6. Unit MQTT
unit(
    cid="m5-unit-mqtt", name="M5Stack Unit MQTT", slug="Unit_MQTT",
    summary="An MQTT Unit: a Cortex-M3 module with an RJ45 10/100M Ethernet port that takes UART commands and publishes MQTT topics, on PORT C at 9600 baud.",
    specs=[("SKU", "U129"), ("Module Processor", "ARM Cortex-M3"), ("Communication Interface", "UART: baud 9600bps 8N1 default"),
           ("MQTT", "Supports 4x Topic subscriptions, does not support MQTTS"), ("Ethernet Port", "RJ45 adaptive 10/100M Ethernet port"),
           ("Standby Current", "40.4mA"), ("Product Size", "72 x 26 x 19mm")],
    size=(72, 26, 19),
    pins=[gnd(), v5(), sig_in("UART_RX", "UART receive on the Unit (yellow wire, docs: UART_RX). Connect it to the host's TX."),
          sig_out("UART_TX", "UART transmit from the Unit (white wire, docs: UART_TX). Connect it to the host's RX.")],
    chip=("ARM Cortex-M3 module", "The Cortex-M3 module that runs the MQTT stack and the RJ45 port (docs: Module Processor ARM Cortex-M3)."),
    chip_size=(14.0, 14.0, 2.5), chip_at=(-16.0, 0.0),
    gotchas=["The docs give 9600 baud, 8N1 as the default. Each command must end with a carriage return and a line feed (docs Protocol note).",
             "The module takes 4 topic subscriptions and does not support MQTTS (docs). Plan the topics before you write the sketch.",
             "The docs give no logic level for the UART lines: check the Unit's schematic before you wire a 3.3 V board."],
    title="Unit MQTT: UART pins at 9600 baud (echo demo)",
    sname="mqtt_uart_echo",
    stext=uart_echo("Unit MQTT: shows the UART wiring on PORT C at 9600 baud. Commands need CR LF at the end (docs).",
                    "The MQTT command list is in the docs' Protocol section; this sketch only forwards bytes.", 9600),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART", "Ethernet"), category="wireless")

# ------------------------------------------------------------------ 7. Unit HEX
unit(
    cid="m5-unit-hex", name="M5Stack Unit HEX", slug="Unit_HEX",
    summary="A hexagon light Unit of 37 SK6812 RGB LEDs on a hex board, lit from one LED Signal wire on PORT B.",
    specs=[("SKU", "A045"), ("RGB LED", "SK6812 x 37"), ("Product Size", "31.2 x 36.0 x 7.0mm"), ("Product Weight", "4.6g")],
    size=(31.2, 36.0, 7.0),
    pins=[gnd(), v5(), sig_in("LED_SIGNAL", "LED data in (yellow wire, docs: LED Signal). Connect it to your board's data pin."),
          nc()],
    chip=("SK6812 LED chain", "The 37 SK6812 RGB LEDs on the hex board (docs: SK6812 x 37)."),
    chip_size=(26.0, 26.0, 1.0), chip_at=(0.0, 0.0), chip_mat="red",
    gotchas=["The docs give 37 LEDs. The sketch's NUM_LEDS must be 37, or the pattern will not match the layout the docs show.",
             "The white wire is marked '/' in the docs' PinMap: it is not connected. Do not connect it.",
             "The docs give the layout order in a separate 'LED layout' figure. The sketch lights LEDs in data order only."],
    title="Unit HEX: a chase across 37 LEDs",
    sname="hex_chase",
    stext="""// Unit HEX: 37 SK6812 LEDs, data on the Grove yellow wire (LED Signal).
// Library: FastLED (the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6. The white wire is not connected.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 37

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<SK6812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(40);
}

void loop() {
  static uint8_t lit = 0;
  fill_solid(leds, NUM_LEDS, CRGB::Black);
  leds[lit] = CRGB::Blue;
  FastLED.show();
  lit = (lit + 1) % NUM_LEDS;
  delay(120);
}
""",
    libs=("FastLED",),
    wiring=uno(sig=(("LED_SIGNAL", "D6"),)),
    interfaces=("LED",), category="output")

# ------------------------------------------------------------------ 8. Unit RF433T
unit(
    cid="m5-unit-rf433t", name="M5Stack Unit RF433T", slug="Unit_RF433T",
    summary="A 433 MHz radio transmitter Unit: a SYN115 transmitter with a PCB antenna on PORT B, paired with the RF433R receiver Unit.",
    specs=[("SKU", "U114"), ("Transmitter IC", "SYN115"), ("Operating Current", "12mA"), ("Stable Range", "10M"),
           ("Output Power", "10dBm"), ("Antenna Type", "PCB antenna"), ("Product Size", "48.0 x 24.0 x 8.0mm"),
           ("Product Weight", "6.6g")],
    size=(48, 24, 8),
    pins=[gnd(), v5(), sig_in("RF_TX", "Transmit data into the SYN115 (yellow wire, docs: RF_TX). The docs give no data format: use the docs' RF433 example."),
          nc()],
    chip=("SYN115 transmitter", "The 433 MHz transmitter IC (docs: SYN115)."),
    chip_size=(6.0, 6.0, 1.5), chip_at=(-12.0, 0.0),
    gotchas=["The docs give a stable range of 10 m and 10 dBm output (docs). Radio use is limited by local rules: the docs ask you to comply with them.",
             "The white wire is NC in the docs' PinMap. Do not connect it.",
             "The sketch below only pulses the pin so you can see the wiring. A real link needs the docs' RF433 T/R example, which sets the data format."],
    title="Unit RF433T: pulse the transmit pin (wiring demo)",
    sname="rf433t_pulse",
    stext="""// Unit RF433T: pulses the RF_TX line so you can check the wiring with a meter or a receiver.
// This is not a data link: the docs' RF433 T/R example sets the real format.
// Wiring: Grove black to GND, red to 5V, yellow (RF_TX) to D2. The white wire is not connected.
#define RF_TX_PIN 2

void setup() {
  pinMode(RF_TX_PIN, OUTPUT);
  digitalWrite(RF_TX_PIN, LOW);
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(RF_TX_PIN, HIGH);
    delay(50);
    digitalWrite(RF_TX_PIN, LOW);
    delay(50);
  }
  delay(2000);
}
""",
    wiring=uno(sig=(("RF_TX", "D2"),)),
    interfaces=("RF",), category="wireless")

# ------------------------------------------------------------------ 9. Unit RollerCAN
unit(
    cid="m5-unit-rollercan", name="M5Stack Unit RollerCAN", slug="Unit_RollerCAN",
    summary="A CAN-bus motor Unit: a D3504 200KV brushless motor with a DRV8311 driver and an STM32G431 controller, with 2x CAN on XT30 and an I2C port on PORT A.",
    specs=[("SKU", "U188"), ("MCU", "STM32G431CBU6@Cortex-M4, 128KB-Flash, 32KB-SRAM, 170MHz"),
           ("Motor Type", "D3504 200KV brushless motor@Diameter: 41mm"), ("Driver Chip", "DRV8311HRRWR"),
           ("Angle Sensor", "TLI5012BE1000"), ("Communication Interface", "2x CAN (XT30 interface) @XT30 (2+2) PW-M 2x I2C (0x64)"),
           ("Display", "0.66-inch OLED display, resolution: 64 x 48, SPI communication"), ("RGB LEDs", "2x WS2812-2020"),
           ("Product Size", "40.0 x 40.0 x 41.0mm")],
    size=(40, 40, 41),
    pins=[gnd(), v5(), sig_in("SDA", "I2C data (yellow wire, docs: SDA). Connect it to your board's SDA. The docs give no logic level for this bus."),
          sig_in("SCL", "I2C clock (white wire, docs: SCL). Connect it to your board's SCL.")],
    chip=("STM32G431CBU6 controller", "The Cortex-M4 controller that runs the motor, the CAN bus and the OLED (docs: STM32G431CBU6)."),
    chip_size=(10.0, 10.0, 1.5), chip_at=(0.0, 0.0),
    gotchas=["The docs list the motor supply as the CAN port (XT30, 6-16 V) and list the Grove 5 V as a separate supply: check which one your build uses.",
             "The docs list the I2C address as 0x64. The scan below shows what answers.",
             "The docs give no logic level for the I2C lines: check the Unit's schematic before you wire a 3.3 V board."],
    title="Unit RollerCAN: scan the I2C bus for 0x64",
    sname="rollercan_scan",
    stext=scan("Unit RollerCAN: I2C scan (the docs give the I2C address 0x64).", "0x64"),
    wiring=uno(sig=(("SDA", "SDA"), ("SCL", "SCL"))),
    interfaces=("I2C", "CAN"), category="output")

# ------------------------------------------------------------------ 10. Unit RollerCAN-Lite
unit(
    cid="m5-unit-rollercan-lite", name="M5Stack Unit RollerCAN-Lite", slug="Unit_RollerCAN-Lite",
    summary="The Lite version of the CAN-bus motor Unit: the same STM32G431 controller and D3504 motor with one I2C address (0x64) on PORT A, and two CAN ports on XT30.",
    specs=[("SKU", "U188-Lite"), ("MCU", "STM32G431CBU6@Cortex-M4, 128KB-Flash, 32KB-SRAM, 170MHz"),
           ("Motor Type", "D3504 200KV brushless motor@d"), ("Driver Chip", "DRV8311HRRWR"),
           ("Angle Sensor", "TLI5012BE1000"), ("Communication Interfaces", "2x CAN (XT30 interface) @XT30 (2+2) PW-M 1x I2C (0x64)"),
           ("Display", "0.66-inch OLED display, resolution: 64 x 48, SPI communication"), ("RGB LEDs", "2x WS2812-2020"),
           ("Product Size", "40.0 x 40.0 x 40.0mm")],
    size=(40, 40, 40),
    pins=[gnd(), v5(), sig_in("SDA", "I2C data (yellow wire, docs: SDA). Connect it to your board's SDA. The docs give no logic level for this bus."),
          sig_in("SCL", "I2C clock (white wire, docs: SCL). Connect it to your board's SCL.")],
    chip=("STM32G431CBU6 controller", "The Cortex-M4 controller that runs the motor, the CAN bus and the OLED (docs: STM32G431CBU6)."),
    chip_size=(10.0, 10.0, 1.5), chip_at=(0.0, 0.0),
    gotchas=["The Lite Unit has one I2C address, 0x64 (docs). The docs list the motor supply as the CAN port (6-16 V) and the Grove 5 V as a separate supply.",
             "The docs' motor spec line reads 'D3504 200KV brushless motor@d'. The docs give no further motor data on this page: do not infer it.",
             "The docs give no logic level for the I2C lines: check the Unit's schematic before you wire a 3.3 V board."],
    title="Unit RollerCAN-Lite: scan the I2C bus for 0x64",
    sname="rollercan_lite_scan",
    stext=scan("Unit RollerCAN-Lite: I2C scan (the docs give the I2C address 0x64).", "0x64"),
    wiring=uno(sig=(("SDA", "SDA"), ("SCL", "SCL"))),
    interfaces=("I2C", "CAN"), category="output")
