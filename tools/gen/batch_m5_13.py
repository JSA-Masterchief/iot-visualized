"""Batch: M5Stack Units, round 15, group m5more (file 4 of 4).

Every SKU, Product Size, wire-colour pin name and spec below was copied from the unit's page on docs.m5stack.com
(downloaded with curl, read as text). The HY2.0-4P PinMap is the docs' table: wire colours in the order Black, Red,
Yellow, White. The unit() builder, the Uno wiring and the sketch helpers come from batch_m5_12.py: importing it also
rewrites that file's ten parts with the same content.
"""
from batch_m5_12 import unit, uno, gnd, v5, sda, scl, scan, uart_echo


def sig_in(label, text):
    return (label, "sig_in", text, {})


def sig_out(label, text):
    return (label, "sig_out", text, dict(drives_v=0))


def analog(label, text):
    return (label, "analog", text, {})


def nc():
    return ("NC", "nc", "", {})


# ------------------------------------------------------------------ 1. DMX
unit(
    cid="m5-unit-dmx", name="M5Stack Unit DMX", slug="Unit_DMX",
    summary="A DMX-512 lighting Unit: an isolated RS-485 transceiver (CA-IS3092W) with an XLR-3 female socket, on PORT C.",
    specs=[("SKU", "U183"), ("Communication protocol", "DMX512"), ("Isolation voltage", "5kVrms"),
           ("Data transfer rate", "Up to 500Kbps (DMX protocol fixed rate: 250 Kbps)"), ("Socket", "XLR-3 female"),
           ("Product Size", "51.6 x 24.0 x 32.0mm")],
    size=(51.6, 24.0, 32.0),
    pins=[gnd(), v5(), sig_in("UART_RX", "UART receive for the Unit (yellow wire, docs: UART_RX)."),
          sig_out("UART_TX", "UART transmit from the Unit (white wire, docs: UART_TX).")],
    chip=("CA-IS3092W transceiver", "The isolated half-duplex RS-485 transceiver with 5 kVrms isolation (docs: CA-IS3092W)."),
    chip_size=(8.0, 8.0, 2.0), chip_at=(-10.0, 0.0),
    gotchas=["DMX runs at a fixed 250 kbps (docs). SoftwareSerial cannot do that rate: the sketch below only shows the pins at 9600 baud.",
             "The XLR-3 socket is the DMX output: the docs' DMX Arduino library is the reference for the frames."],
    title="Unit DMX: UART pins on PORT C (9600 baud demo)",
    sname="dmx_uart_pins",
    stext=uart_echo("Unit DMX: shows the UART wiring on PORT C at 9600 baud. Real DMX needs 250 kbps on a hardware UART.",
                    "DMX is 250 kbps: use the docs' DMX library on a board with a hardware UART.", 9600),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="output")

# ------------------------------------------------------------------ 2. Fingerprint2
unit(
    cid="m5-unit-fingerprint2", name="M5Stack Unit Fingerprint2", slug="Unit_Fingerprint2",
    summary="A capacitive fingerprint sensor Unit: an A-K323CP fingerprint module with an STM32 controller and an RGB status ring, on UART at 115200 8N1.",
    specs=[("SKU", "U203"), ("Communication method", "UART 115200bps @ 8N1"),
           ("Power consumption (breathing light ON)", "40mA"), ("Power consumption (breathing light OFF)", "37.25mA"),
           ("Product Size", "40.0 x 24.0 x 8.0mm")],
    size=(40.0, 24.0, 8.0),
    pins=[gnd(), v5(), sig_in("UART_RX", "UART receive for the Unit (yellow wire, docs: UART_RX)."),
          sig_out("UART_TX", "UART transmit from the Unit (white wire, docs: UART_TX).")],
    chip=("A-K323CP fingerprint module", "The all-in-one capacitive fingerprint module behind an STM32 controller (docs: A-K323CP)."),
    chip_size=(14.0, 12.0, 4.0), chip_at=(-6.0, 0.0),
    gotchas=["The docs give UART at 115200 8N1. SoftwareSerial on an Uno may drop bytes at that rate: use a board with a second hardware UART.",
             "The RGB ring draws about 40 mA with the breathing light on (docs): power it from the 5 V pin, not from a logic pin."],
    title="Unit Fingerprint2: read the module's UART output",
    sname="fingerprint2_uart",
    stext=uart_echo("Unit Fingerprint2: prints what the fingerprint module sends and forwards what you type.",
                    "The enrol and match commands are in the docs' Arduino library; this sketch only forwards bytes.", 115200),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="sensor")

# ------------------------------------------------------------------ 3. AC Measure
unit(
    cid="m5-unit-ac-measure", name="M5Stack Unit AC Measure", slug="Unit_AC_Measure",
    summary="An isolated single-phase AC meter Unit: an HLW8032 measurement chip with an STM32, reporting current, voltage and power over I2C on PORT A.",
    specs=[("SKU", "U164"), ("AC acquisition chip", "HLW8032"), ("Isolation chip", "B0505ST16-W5"),
           ("Optocoupler communication chip", "EL357NB"), ("Operating measurement range", "AC 100 ~ 240V@10A"),
           ("Terminal", "HT3.96-4P"), ("Product Size", "56.0 x 24.0 x 10.3mm")],
    size=(56.0, 24.0, 10.3),
    pins=[gnd(), v5(), sda("I2C data (yellow wire, docs: SDA). Connect it to your board's SDA."),
          scl("I2C clock (white wire, docs: SCL). Connect it to your board's SCL.")],
    chip=("HLW8032 measurement chip", "The single-phase energy measurement chip (docs: HLW8032) behind the isolation barrier."),
    chip_size=(8.0, 8.0, 2.0), chip_at=(-10.0, 0.0),
    gotchas=["The docs say the measured range must be AC 100 to 240 V at 10 A, otherwise the device will not work properly. This is mains voltage: work with the power off.",
             "The mains side is isolated from the Grove side by the B0505ST16-W5 and EL357NB (docs): keep the mains terminal away from the Uno."],
    title="Unit AC Measure: scan the I2C bus",
    sname="acmeasure_scan",
    stext=scan("Unit AC Measure: I2C scan. Read the register map in the docs before you read power values.", "the address the Unit's docs give"),
    wiring=uno(sig=(("SDA", "SDA"), ("SCL", "SCL"))),
    interfaces=("I2C",), category="sensor")

# ------------------------------------------------------------------ 4. RCA
unit(
    cid="m5-unit-rca", name="M5Stack Unit RCA", slug="Unit_RCA",
    summary="A two-channel RCA audio Unit: a female RCA socket fed from two analog inputs (AIN-1 and AIN-2) on PORT B, with an internal channel switch.",
    specs=[("SKU", "U155"), ("Interface", "RCA female"), ("Switch", "Internal dual-channel switching"),
           ("Output", "Single-channel RCA audio output"), ("Product Size", "36.4 x 24.0 x 8.0mm"), ("Product Weight", "5.4g")],
    size=(36.4, 24.0, 8.0),
    pins=[gnd(), v5(), analog("AIN_2", "Analog input 2 (yellow wire, docs: AIN-2)."),
          analog("AIN_1", "Analog input 1 (white wire, docs: AIN-1).")],
    chip=("RCA female socket", "The RCA socket on the Unit that carries the audio (docs: RCA female)."),
    chip_size=(10.0, 10.0, 8.0), chip_at=(-6.0, 0.0), chip_mat="plastic",
    gotchas=["The docs do not give the voltage range of the analog inputs: check it before you feed a line-level signal.",
             "The Unit's internal switch chooses the channel (docs: internal dual-channel switching); the sketch reads both inputs and does not change it."],
    title="Unit RCA: read the two analog inputs",
    sname="rca_read_inputs",
    stext="""// Unit RCA: two analog inputs (docs: AIN-1 and AIN-2) on the Grove yellow and white wires.
// Wiring: Grove black to GND, red to 5V, yellow (AIN-2) to A1, white (AIN-1) to A0.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int ain1 = analogRead(A0);
  int ain2 = analogRead(A1);
  Serial.print("AIN-1 ");
  Serial.print(ain1);
  Serial.print("   AIN-2 ");
  Serial.println(ain2);
  delay(200);
}
""",
    wiring=uno(sig=(("AIN_2", "A1"), ("AIN_1", "A0"))),
    interfaces=("Analog",), category="sensor")

# ------------------------------------------------------------------ 5. RS485-ISO
unit(
    cid="m5-unit-rs485-iso", name="M5Stack Unit RS485-ISO", slug="Unit_RS485-ISO",
    summary="An isolated RS-485 Unit: a CA-IS3082W transceiver that converts the Grove UART to RS-485 with 1000 VRMS isolation, on PORT C.",
    specs=[("SKU", "U094"), ("Isolation chip", "CA-IS3082W"), ("Signal transmission rate", "Up to 500 Kbps"),
           ("Isolation withstand voltage", "1000 VRMS"), ("Product Size", "56.0 x 24.0 x 10.2mm")],
    size=(56.0, 24.0, 10.2),
    pins=[gnd(), v5(), sig_in("UART_RX", "UART receive for the Unit (yellow wire, docs: UART_RX)."),
          sig_out("UART_TX", "UART transmit from the Unit (white wire, docs: UART_TX).")],
    chip=("CA-IS3082W transceiver", "The isolated half-duplex RS-485 transceiver with 1000 VRMS isolation (docs: CA-IS3082W, ISO485)."),
    chip_size=(8.0, 8.0, 2.0), chip_at=(-10.0, 0.0),
    gotchas=["The bus is half-duplex (docs: half-duplex transceiver): the sketch that sends must not listen to its own echo without a protocol.",
             "The docs' rate is up to 500 Kbps; the demo runs at 9600 baud, which SoftwareSerial handles."],
    title="Unit RS485-ISO: UART pins on PORT C (9600 baud demo)",
    sname="rs485iso_uart_pins",
    stext=uart_echo("Unit RS485-ISO: shows the UART wiring on PORT C at 9600 baud. Half-duplex: one talker at a time.",
                    "The docs' Modbus examples are the reference for frames; this sketch only forwards bytes.", 9600),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="module")

# ------------------------------------------------------------------ 6. Reflective IR
unit(
    cid="m5-unit-reflective-ir", name="M5Stack Unit Reflective IR", slug="Unit_Reflective_IR",
    summary="A reflective infrared sensor Unit on PORT B: an IR emitter and receiver with an LM393 comparator (digital output) and an analog output.",
    specs=[("SKU", "U175"), ("Comparator", "LM393"), ("Potentiometer", "10k adjustable"),
           ("Comparator threshold (factory)", "1.65V"), ("Product Size", "32.0 x 24.0 x 12.0mm")],
    size=(32.0, 24.0, 12.0),
    pins=[gnd(), v5(), sig_out("DIGITAL_OUT", "Digital output from the LM393 comparator (yellow wire, docs: Digital Output). The docs do not say it has a pull-up."),
          analog("ANALOG_OUT", "Analog output: the reflected IR as a voltage (white wire, docs: Analog Output).")],
    chip=("LM393 comparator", "The comparator that turns the analog reading into a digital output (docs: LM393)."),
    chip_size=(6.0, 6.0, 2.0), chip_at=(0.0, 0.0),
    gotchas=["The docs say the rear potentiometer is pre-set at the factory to a 1.65V threshold and should not be changed without reason.",
             "The docs' digital output comes from an LM393 comparator; check whether the Unit has a pull-up before you rely on a high level."],
    title="Unit Reflective IR: read the digital and analog outputs",
    sname="reflective_ir_read",
    stext="""// Unit Reflective IR: digital output (docs: Digital Output) on the yellow wire, analog on the white wire.
// Wiring: Grove black to GND, red to 5V, yellow (Digital Output) to D2, white (Analog Output) to A0.
const int DIGITAL_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(DIGITAL_PIN, INPUT);
}

void loop() {
  int dig = digitalRead(DIGITAL_PIN);
  int ana = analogRead(A0);
  Serial.print("digital ");
  Serial.print(dig);
  Serial.print("   analog ");
  Serial.println(ana);
  delay(200);
}
""",
    wiring=uno(sig=(("DIGITAL_OUT", "D2"), ("ANALOG_OUT", "A0"))),
    interfaces=("GPIO", "Analog"), category="sensor")

# ------------------------------------------------------------------ 7. SSR
unit(
    cid="m5-unit-ssr", name="M5Stack Unit SSR", slug="Unit_SSR",
    summary="A zero-crossing AC solid-state relay Unit on PORT B: a MOC3043M optocoupler drives a 2 A AC load from a 3.3 to 5 V control signal.",
    specs=[("SKU", "U122"), ("Isolation", "MOC3043M optocoupler"), ("Control signal", "DC 3.3 ~ 5V"),
           ("Switching voltage", "Single-phase AC 220 ~ 250V"), ("Maximum load current", "2A"), ("Control channels", "1"),
           ("Product Size", "56.0 x 24.0 x 10.2mm")],
    size=(56.0, 24.0, 10.2),
    pins=[gnd(), v5(), sig_in("DIN", "Control input (yellow wire, docs: DIN). A 3.3 to 5 V signal turns the relay on."), nc()],
    chip=("MOC3043M and BT136S", "The zero-crossing optocoupler and the triac it drives (docs: MOC3043M, BT136S datasheets)."),
    chip_size=(12.0, 8.0, 6.0), chip_at=(-6.0, 0.0),
    gotchas=["The load is single-phase AC, 220 to 250 V at 2 A maximum (docs). Use it for AC loads only: the docs warn against DC loads.",
             "The white wire is NC per the docs. Work with the power off when you wire the mains side."],
    title="Unit SSR: switch an AC load on and off",
    sname="ssr_toggle",
    stext="""// Unit SSR: DIN (yellow wire) turns the zero-crossing relay on when driven high.
// Wiring: Grove black to GND, red to 5V, yellow (DIN) to D6. The white wire is NC.
// The load is mains AC (docs: 220 to 250 V, 2 A max): switch it with the power off while you wire it.
const int DIN_PIN = 6;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
  digitalWrite(DIN_PIN, LOW);
}

void loop() {
  digitalWrite(DIN_PIN, HIGH);   // relay on
  delay(2000);
  digitalWrite(DIN_PIN, LOW);    // relay off
  delay(2000);
}
""",
    wiring=uno(sig=(("DIN", "D6"),)),
    interfaces=("GPIO",), category="output")

# ------------------------------------------------------------------ 8. RF433R
unit(
    cid="m5-unit-rf433r", name="M5Stack Unit RF433R", slug="Unit_RF433R",
    summary="A 433 MHz ASK receiver Unit on PORT B: picks up 433 MHz ASK signals and outputs the demodulated data on the RF_RX wire.",
    specs=[("SKU", "U113"), ("Operating frequency", "433.92MHz"), ("Typical sensitivity", "-109dBm"),
           ("Reception rate", "1Kbps (ASK modulation)"), ("Product Size", "48.0 x 24.0 x 8.0mm")],
    size=(48.0, 24.0, 8.0),
    pins=[gnd(), v5(), nc(), sig_out("RF_RX", "Demodulated data from the receiver (white wire, docs: RF_RX). Digital output of the receiver.")],
    chip=("SYN531R receiver", "The SYN531R 433.92 MHz ASK radio receiver with a PCB antenna (docs: SYN531R)."),
    chip_size=(12.0, 8.0, 3.0), chip_at=(0.0, 0.0),
    gotchas=["The docs give the reception rate as 1 Kbps with ASK modulation. A sender at a higher rate will not be decoded.",
             "The yellow wire is NC in the docs' PinMap: do not connect it."],
    title="Unit RF433R: read the received ASK data",
    sname="rf433r_read",
    stext="""// Unit RF433R: the demodulated ASK data is on the Grove white wire (RF_RX).
// Wiring: Grove black to GND, red to 5V, white (RF_RX) to D2. The yellow wire is NC.
const int RX_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(RX_PIN, INPUT);
}

void loop() {
  static int last = -1;
  int level = digitalRead(RX_PIN);
  if (level != last) {
    Serial.println(level ? "1" : "0");
    last = level;
  }
}
""",
    wiring=uno(sig=(("RF_RX", "D2"),)),
    interfaces=("GPIO",), category="sensor")

# ------------------------------------------------------------------ 9. NB-IoT
unit(
    cid="m5-unit-nbiot", name="M5Stack Unit NBIoT", slug="Unit_NBIoT",
    summary="An NB-IoT Unit on PORT C: a SIM7020G module with an SMA antenna, driven by AT commands over UART at 115200 bps.",
    specs=[("SKU", "U111"), ("Communication module", "SIM7020G"), ("Serial communication", "UART 115200bps"),
           ("Antenna", "SMA antenna"), ("Product Size", "71.5 x 24 x 8mm")],
    size=(71.5, 24.0, 8.0),
    pins=[gnd(), v5(), sig_in("UART_RX", "UART receive for the Unit (yellow wire, docs: UART_RX)."),
          sig_out("UART_TX", "UART transmit from the Unit (white wire, docs: UART_TX).")],
    chip=("SIM7020G module", "The NB-IoT module with AT command control (docs: SIM7020G, UART 115200bps)."),
    chip_size=(16.0, 16.0, 2.5), chip_at=(-10.0, 0.0),
    gotchas=["The docs give UART 115200bps. SoftwareSerial on an Uno may drop bytes at that rate: use a board with a second UART.",
             "The module needs a SIM card and a network plan; the sketch only sends AT and prints the reply."],
    title="Unit NBIoT: send AT and read the reply",
    sname="nbiot_at",
    stext=uart_echo("Unit NBIoT: sends AT to the SIM7020G and prints the reply.",
                    "Send AT and read the reply; the SIM7020 command set is in the module's datasheet.", 115200),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="module")

# ------------------------------------------------------------------ 10. NeoFlash
unit(
    cid="m5-unit-neoflash", name="M5Stack Unit NeoFlash", slug="Unit_NeoFlash",
    summary="A 192-LED RGB light panel (24 x 8) with a PIR motion sensor on PORT B: one LED data wire and one PIR output wire.",
    specs=[("SKU", "A042"), ("RGB LED", "x 192"), ("LED layout", "24 x 8"), ("Motion sensor", "PIR human motion sensor"),
           ("I2C expansion interfaces", "3"), ("Net Weight", "119g"), ("Product Size", "220 x 53 x 10mm")],
    size=(220, 53, 10),
    pins=[gnd(), v5(), sig_in("LED_SIGNAL", "LED data in (yellow wire, docs: LED Signal). Connect it to your board's data pin."),
          sig_out("PIR_INPUT", "PIR motion output to the host (white wire, docs: PIR Input). The docs say the PIR is on the host's G36 on the M5Core.")],
    chip=("192-LED panel", "The 192 RGB LEDs in a 24 x 8 panel plus the PIR sensor (docs: RGB LED x 192, PIR human motion sensor)."),
    chip_size=(200.0, 40.0, 2.0), chip_at=(0.0, 0.0), chip_mat="ic",
    gotchas=["192 LEDs at full white draw far more than an Uno's 5 V pin can supply: keep the brightness low in the sketch and power the panel from a separate 5 V supply.",
             "The docs' PIR is wired to the host's G36 on an M5Core; on an Uno the sketch reads it from D7."],
    title="Unit NeoFlash: a rainbow on the panel, dim when PIR sees no motion",
    sname="neoflash_pir",
    stext="""// Unit NeoFlash: 192 WS2812 LEDs (24 x 8) on the yellow wire (LED Signal); the PIR output on the white wire.
// Library: FastLED (the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6, white (PIR Input) to D7.
// The panel is driven as one strip here; the 24 x 8 layout is not mapped.
#include <FastLED.h>

#define DATA_PIN 6
#define PIR_PIN 7
#define NUM_LEDS 192

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  pinMode(PIR_PIN, INPUT);
}

void loop() {
  static uint8_t hue = 0;
  FastLED.setBrightness(digitalRead(PIR_PIN) ? 60 : 10);
  fill_rainbow(leds, NUM_LEDS, hue, 2);
  FastLED.show();
  hue++;
  delay(30);
}
""",
    wiring=uno(sig=(("LED_SIGNAL", "D6"), ("PIR_INPUT", "D7"))), libs=["FastLED"],
    interfaces=("GPIO",), category="output")
