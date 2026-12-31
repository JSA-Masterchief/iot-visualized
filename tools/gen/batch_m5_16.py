"""Batch: M5Stack LoRa, sensor, power and motor Units, round 15, group m5more (file 3 of 3).

Every SKU, Product Size, spec value and PinMap row below was copied from the Unit's page on docs.m5stack.com
(downloaded with curl, read as text). The Grove to Grove polarity (PWR_EN HIGH = on) is from the docs' own example
sketch on that page. The unit() builder and the scan sketch come from batch_m5_12.py: importing it also rewrites that
file's ten parts with the same content.
"""
from batch_m5_12 import unit, uno, gnd, v5, scan, uart_echo


def sig_in(label, text):
    return (label, "sig_in", text, {})


def sig_out(label, text):
    return (label, "sig_out", text, dict(drives_v=0))


def analog(label, text):
    return (label, "analog", text, {})


def nc():
    return ("NC", "nc", "", {})


def i2c_pins(sda_text, scl_text):
    return [gnd(), v5(),
            sig_in("SDA", sda_text),
            sig_in("SCL", scl_text)]


def uart_pins(rx_text, tx_text):
    return [gnd(), v5(),
            sig_in("UART_RX", rx_text),
            sig_out("UART_TX", tx_text)]


UART_WIRING = uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3")))
I2C_WIRING = uno(sig=(("SDA", "SDA"), ("SCL", "SCL")))
RX_NOTE = "UART receive on the Unit (yellow wire, docs: UART_RX). Connect it to the host's TX."
TX_NOTE = "UART transmit from the Unit (white wire, docs: UART_TX). Connect it to the host's RX."
SDA_NOTE = "I2C data (yellow wire, docs: SDA). Connect it to your board's SDA."
SCL_NOTE = "I2C clock (white wire, docs: SCL). Connect it to your board's SCL."
LEVEL_NOTE = "The docs give no logic level for these lines: check the Unit's schematic before you wire a 3.3 V board."


def pwr5(text):
    return ("5V", "power", text, dict(volts=5.0))


def wiring_scan(title, addr, note):
    """Scan sketch for a 3.3 V board (no Uno wiring): the same scan, with the wiring note changed."""
    return f"""// {title}
// Scans the I2C bus and prints each address that answers. Expected on this Unit: {addr}.
// Wiring: this Unit's docs give 3.3 V logic, so do not wire it straight to a 5 V Uno. {note}
#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
  delay(500);
  Serial.println("I2C scan starting");
}}

void loop() {{
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {{
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {{
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }}
  }}
  if (found == 0) Serial.println("Nothing found. Check the wiring and the logic level.");
  Serial.println("---");
  delay(3000);
}}
"""


# ------------------------------------------------------------------ 1. LoRaWAN 915
unit(
    cid="m5-unit-lorawan915", name="M5Stack Unit LoRaWAN915", slug="Unit_LoRaWAN915",
    summary="A LoRaWAN Unit for 915 MHz: an ASR6501 LoRa chip with a LoRaWAN v1.0.1 stack, on PORT C with UART at 115200 bps.",
    specs=[("SKU", "U115"), ("Communication chip", "ASR6501"), ("Operating frequency", "915MHz"),
           ("LoRaWAN version", "v1.0.1"), ("Minimum receive sensitivity", "-137dBm (SF=12/BW=125KHz)"),
           ("Maximum transmit power", "+21dBm"), ("Communication method", "UART 115200bps"), ("Net weight", "12.8g"),
           ("Product Size", "71.5 x 24 x 8mm")],
    size=(71.5, 24, 8),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("ASR6501 LoRa chip", "The LoRa SoC with the LoRaWAN stack (docs: ASR6501)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-16.0, 0.0),
    gotchas=["This is the 915 MHz version. The docs ask you to comply with local radio rules and to set the band before use.",
             "The docs give -137 dBm receive sensitivity at SF=12 and 125 kHz bandwidth (docs). The sketch does not change those settings.",
             "115200 baud is too fast for SoftwareSerial on an Uno to be reliable: use a board with a second hardware UART for real traffic."],
    title="Unit LoRaWAN915: UART pins at 115200 baud (echo demo)",
    sname="lorawan915_uart_echo",
    stext=uart_echo("Unit LoRaWAN915: shows the UART wiring on PORT C at 115200 baud. The docs' AT commands drive the join.",
                    "The docs' AT command list is the reference; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "LoRaWAN"), category="wireless")

# ------------------------------------------------------------------ 2. LoRaWAN CN470 (STM32WLE5)
unit(
    cid="m5-unit-lorawan-cn470", name="M5Stack Unit LoRaWAN-CN470", slug="Unit_LoRaWAN-CN470",
    summary="A LoRaWAN Unit for the CN470 band (470 to 510 MHz) with an STM32WLE5 radio, supporting LoRaWAN 1.0.3 Class A, B and C and point-to-point, on PORT C at 115200 baud.",
    specs=[("SKU", "U184-CN470"), ("LoRa Solution", "STM32WLE5 @256 KB Flash, 64 KB RAM"), ("Supported Frequency Band", "CN470 (470-510 MHz)"),
           ("Protocol Support", "LoRaWAN 1.0.3 protocol (Class A, Class B, Class C)"), ("Receiver Sensitivity", "-137 dBm"),
           ("LoRaWAN Activation Modes", "OTAA, ABP"), ("Communication Modes", "LoRaWAN and point-to-point (P2P)"),
           ("Communication Range (P2P)", "2300m (125Kbps), 1300m (500Kbps)"),
           ("Interface Type", "UART serial port @ default baud rate 115200, supports AT commands"), ("Product Size", "71.4 x 24.0 x 8.0mm")],
    size=(71.4, 24.0, 8.0),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("STM32WLE5 LoRa radio", "The STM32 with a built-in LoRa radio that runs the LoRaWAN stack (docs: STM32WLE5)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-16.0, 0.0),
    gotchas=["The docs give 470 to 510 MHz for CN470. Check that the band is allowed where you use it.",
             "The docs' default is 115200 baud with AT commands: SoftwareSerial may drop bytes at that rate on an Uno.",
             "The docs give P2P range as 2300 m at 125 kbps and 1300 m at 500 kbps: the figures are the docs', not a field test."],
    title="Unit LoRaWAN-CN470: UART pins at 115200 baud (AT echo demo)",
    sname="lorawan_cn470_uart_echo",
    stext=uart_echo("Unit LoRaWAN-CN470: shows the UART wiring on PORT C at 115200 baud. The AT commands are in the docs.",
                    "The docs' AT command list is the reference; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "LoRaWAN"), category="wireless")

# ------------------------------------------------------------------ 3. Glass2 (OLED)
unit(
    cid="m5-unit-glass2", name="M5Stack Unit Glass2", slug="Unit_Glass2",
    summary="A transparent 1.51-inch blue OLED Unit (128 x 64, SSD1309 driver) on PORT A, for a display you can see through: I2C at 0x3C by default.",
    specs=[("SKU", "U158-B"), ("Display", "1.51-inch transparent OLED screen"), ("Resolution", "128 x 64"),
           ("Display Color", "Blue"), ("Display Area", "35.05 x 18 mm"), ("Panel Size", "42.04 x 27.22 x 1.25 mm"),
           ("Logic Voltage", "3.3V"), ("Communication Interface", "Default I2C Communication @0x3C, can be switched to 0x3D via solder pads"),
           ("Product Size", "42.0 x 40.0 x 6.35 mm")],
    size=(42.0, 40.0, 6.35),
    pins=i2c_pins(SDA_NOTE + " The logic level is 3.3 V (docs).", SCL_NOTE + " The logic level is 3.3 V (docs)."),
    chip=("SSD1309 OLED driver", "The OLED driver chip behind the transparent panel (docs: SSD1309)."),
    chip_size=(14.0, 14.0, 1.0), chip_at=(0.0, 0.0), chip_mat="ic",
    gotchas=["The docs give a logic voltage of 3.3 V. Do not wire the bus straight to a 5 V Uno: use a 3.3 V board or a level shifter. No Uno wiring is given here.",
             "The default address is 0x3C. The docs say solder pads switch it to 0x3D.",
             "The docs' display area is 35.05 x 18 mm: the image is smaller than the panel outline."],
    title="Unit Glass2: I2C scan at 0x3C on a 3.3 V board",
    sname="glass2_scan",
    stext=wiring_scan("Unit Glass2: I2C scan for the OLED at 0x3C (or 0x3D if the solder pads are moved).", "0x3C",
                      "Use a 3.3 V board (or a level shifter) on SDA and SCL."),
    wiring=[],
    interfaces=("I2C",), category="display")

# ------------------------------------------------------------------ 4. CardKB v1.1
unit(
    cid="m5-unit-cardkb-v1-1", name="M5Stack Unit CardKB v1.1", slug="Unit_CardKB_v1.1",
    summary="A 50-key keyboard Unit (ATmega8A controller, one RGB LED) on PORT A: it sends each key press over I2C at 0x5F.",
    specs=[("SKU", "U035-B"), ("MCU", "ATMega8A"), ("Number of Keys", "50"), ("RGB LED", "1 pc"),
           ("Communication Interface", "I2C Communication @0x5F"), ("Product Size", "84.0 x 54.0 x 6.3mm"),
           ("Product Weight", "14.3g")],
    size=(84.0, 54.0, 6.3),
    pins=i2c_pins(SDA_NOTE, SCL_NOTE),
    chip=("ATmega8A controller", "The keyboard controller that scans the 50 keys (docs: ATMega8A)."),
    chip_size=(12.0, 12.0, 1.5), chip_at=(-20.0, 0.0),
    gotchas=["The docs say a press outputs the first key value, and letter keys come out in lowercase. The key codes are in the docs' protocol page.",
             "The docs give I2C address 0x5F. The scan shows what answers on the bus.",
             LEVEL_NOTE],
    title="Unit CardKB v1.1: scan the I2C bus for 0x5F",
    sname="cardkb_v11_scan",
    stext=scan("Unit CardKB v1.1: I2C scan (the docs give the address 0x5F).", "0x5F"),
    wiring=I2C_WIRING,
    interfaces=("I2C",), category="sensor")

# ------------------------------------------------------------------ 5. KMeter-ISO
unit(
    cid="m5-unit-kmeter-iso", name="M5Stack Unit KMeter-ISO", slug="Unit_KMeter-ISO",
    summary="An isolated K-type thermocouple Unit: a MAX31855 converter behind a CA-IS3641HW isolator, read over I2C at 0x66 on PORT A.",
    specs=[("SKU", "U133-V11"), ("MCU", "STM32F030F4P6"), ("Temperature sensor chip", "MAX31855KASA+T"),
           ("Signal isolation chip", "CA-IS3641HW"), ("Resolution", "14-bit"), ("Thermocouple type", "K-type"),
           ("Thermocouple operating range", "-200°C to 1350°C"), ("Maximum sampling rate", "10 Hz"),
           ("Thermocouple measurement accuracy", "±2°C"), ("Communication Interface", "I2C @0x66"),
           ("Product Size", "56.0 x 24.0 x 8.0mm")],
    size=(56.0, 24.0, 8.0),
    pins=i2c_pins(SDA_NOTE, SCL_NOTE),
    chip=("MAX31855 converter", "The cold-junction and thermocouple converter with SPI (docs: MAX31855KASA+T)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-14.0, 0.0),
    gotchas=["The docs give a K-type thermocouple and a range of -200 to 1350 degrees C. The thermocouple itself is not in the Unit: it is a separate probe.",
             "The docs give a maximum sampling rate of 10 Hz. Do not read faster than that.",
             "The docs give I2C address 0x66, and the Unit's fault detection covers open circuit and short circuit."],
    title="Unit KMeter-ISO: scan the I2C bus for 0x66",
    sname="kmeter_iso_scan",
    stext=scan("Unit KMeter-ISO: I2C scan (the docs give the address 0x66).", "0x66"),
    wiring=I2C_WIRING,
    interfaces=("I2C", "SPI"), category="sensor")

# ------------------------------------------------------------------ 6. Grove to Grove
unit(
    cid="m5-unit-grove-to-grove", name="M5Stack Unit Grove to Grove", slug="Unit_Grove_to_Grove",
    summary="A 1-in-1-out Grove switch Unit on PORT B: a 5 V, 1 A on/off output with a current measurement that reads 0 to 1000 mA on an analog line.",
    specs=[("SKU", "U148"), ("Operating Voltage", "5V"), ("On/Off Current", "1000mA"), ("On/Off Loop Voltage", "5V"),
           ("Current Measurement Range", "0~1000mA"), ("Product Size", "32.0 x 24.0 x 8.1mm"), ("Product Weight", "4.9g")],
    size=(32.0, 24.0, 8.1),
    pins=[gnd(), v5(),
          sig_in("PWR_EN", "On/off control input (yellow wire, docs: PWR_EN). The docs' example sets it HIGH to turn the output on."),
          analog("Analog Output", "Current measurement as an analog level, for 0 to 1000 mA (white wire, docs: Analog Output).")],
    chip=("On/off switch and current sense", "The output switch and the current sense on the Unit (the docs do not name the chips)."),
    chip_size=(10.0, 8.0, 2.0), chip_at=(-6.0, 0.0),
    gotchas=["The docs' example sketch defines the on state as HIGH on the PWR_EN line. Keep the output's 5 V and 1 A limit in mind.",
             "The docs give 0 to 1000 mA as the measurement range, but not the voltage-to-current scale. Read the docs' example for the conversion.",
             "The output is 5 V at 1 A per the docs: do not connect a load above that."],
    title="Unit Grove to Grove: switch the output on and off",
    sname="grove_to_grove_switch",
    stext="""// Unit Grove to Grove: switches the 5 V output on and off and prints the analog current reading.
// The docs' example defines the on state as HIGH on PWR_EN. The reading is raw: convert it with the docs' example.
// Wiring: Grove black to GND, red to 5V, yellow (PWR_EN) to D4, white (Analog Output) to A0.
#define PWR_EN_PIN 4

void setup() {
  Serial.begin(9600);
  pinMode(PWR_EN_PIN, OUTPUT);
  digitalWrite(PWR_EN_PIN, LOW);
}

void loop() {
  digitalWrite(PWR_EN_PIN, HIGH);   // output on
  for (int i = 0; i < 10; i++) {
    Serial.print("on  raw ");
    Serial.println(analogRead(A0));
    delay(200);
  }
  digitalWrite(PWR_EN_PIN, LOW);    // output off
  for (int i = 0; i < 10; i++) {
    Serial.print("off raw ");
    Serial.println(analogRead(A0));
    delay(200);
  }
}
""",
    wiring=uno(sig=(("PWR_EN", "D4"), ("Analog_Output", "A0"))),
    interfaces=("Digital", "Analog"), category="output")

# ------------------------------------------------------------------ 7. Power
unit(
    cid="m5-unit-power", name="M5Stack Unit Power", slug="Unit_Power",
    summary="A DC-to-5 V power Unit: a ME3116AM6G buck converter that takes 6 to 24 V from a barrel jack and gives 5 V at 1 A on an HY2.0-4P port.",
    specs=[("SKU", "U125"), ("Buck Chip", "ME3116AM6G"), ("Output Capability", "5V (±5%) @1A"),
           ("DC 5V Output Port", "HY2.0-4P"), ("DC Female Socket", "Input voltage: DC 6 ~ 24V, compatible with DC35135 3.5 x 1.35mm (center positive, outer negative)"),
           ("Power Indicator", "Red"), ("Product Size", "40.3 x 14.0 x 12.0mm")],
    size=(40.3, 14.0, 12.0),
    pins=[gnd(), pwr5("5 V output from the buck converter on the Grove port (red wire, docs: 5V output, 1 A). This is an output: do not feed 5 V into it."),
          nc(), nc()],
    chip=("ME3116AM6G buck converter", "The DC-DC step-down converter (docs: ME3116AM6G)."),
    chip_size=(6.0, 6.0, 1.5), chip_at=(-12.0, 0.0),
    gotchas=["The 5 V on the Grove port is an output (docs). Connecting a 5 V source to it can back-feed the converter.",
             "The barrel jack takes 6 to 24 V (docs): the 5 V output is for 5 V loads, up to 1 A.",
             "The white and yellow wires are NC in the docs' PinMap: no data pins on this Unit."],
    title="Unit Power: blink the Uno's LED (no Unit signal)",
    sname="power_unit_blink",
    stext="""// Unit Power: the Unit has no data pins, so this sketch only blinks the Uno's own LED on D13.
// It shows the Uno is running while the Unit powers a 5 V load from its barrel jack (6 to 24 V, docs).
// Wiring: none. The Grove port's 5 V is an output of the Unit: do not connect the Uno's 5V pin to it.
void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
""",
    wiring=[],
    interfaces=("Power",), category="power")

# ------------------------------------------------------------------ 8. ADC v1.1
unit(
    cid="m5-unit-adc-v1-1", name="M5Stack Unit ADC v1.1", slug="Unit_ADC_v1.1",
    summary="A 16-bit I2C ADC Unit (ADS1110) with a programmable gain amplifier, reading 0 to 12 V on PORT A at I2C address 0x48.",
    specs=[("SKU", "U013-V11"), ("Programmable Gain Amp", "PGA=1, 2, 4, or 8"), ("Input Voltage Range", "DC 0 ~ 12V"),
           ("Communication Port", "I2C @0x48"), ("Temperature Drift", "5ppm/℃"), ("INL", "0.01% of full-scale range (Max)"),
           ("Reference Voltage", "Internal 2.048V reference"), ("Sampling Rate", "15, 30, 60, 240 SPS"),
           ("ADS1110 Resolution", "16-bit"), ("Operating Temp.", "0 ~ 40°C"), ("Product Size", "32.0 x 24.0 x 10.2mm")],
    size=(32.0, 24.0, 10.2),
    pins=i2c_pins(SDA_NOTE, SCL_NOTE),
    chip=("ADS1110 ADC", "The 16-bit delta-sigma converter with a PGA (docs: ADS1110 Datasheet)."),
    chip_size=(6.0, 6.0, 1.5), chip_at=(-8.0, 0.0),
    gotchas=["The docs give an input range of DC 0 to 12 V. The docs' spec does not list a negative input: keep the input inside 0 to 12 V.",
             "The docs give an internal 2.048 V reference, so the PGA setting changes the full-scale range the sketch must use.",
             "The docs give I2C address 0x48. The scan shows what answers on the bus."],
    title="Unit ADC v1.1: scan the I2C bus for 0x48",
    sname="adc_v11_scan",
    stext=scan("Unit ADC v1.1: I2C scan (the docs give the address 0x48). Conversions use the ADS1110 register map.", "0x48"),
    wiring=I2C_WIRING,
    interfaces=("I2C",), category="sensor")

# ------------------------------------------------------------------ 9. HBridge v1.1
unit(
    cid="m5-unit-hbridge-v1-1", name="M5Stack Unit HBridge v1.1", slug="Unit_HBridge_v1.1",
    summary="A DC motor driver Unit: an RZ7899 H-bridge with an INA199A1 current sense and a 5 V buck, controlled over I2C at 0x20 on PORT A, up to 3 A.",
    specs=[("SKU", "U160-V11"), ("MCU", "STM32F030F4P6"), ("DC Bidirectional Motor Driver Chip", "RZ7899"),
           ("Current Collection Chip", "INA199A1DCKR"), ("Shunt Resistor", "10mΩ"), ("External DC Voltage Input", "MAX 12V"),
           ("Protocol", "I2C @0x20 (can be modified via DIP switch)"), ("Maximum Load Current", "3A"),
           ("Operating Temperature", "0 ~ 40°C"), ("Product Size", "56.0 x 24.0 x 10.2mm")],
    size=(56.0, 24.0, 10.2),
    pins=i2c_pins(SDA_NOTE, SCL_NOTE),
    chip=("RZ7899 H-bridge", "The DC bidirectional motor driver (docs: RZ7899)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-14.0, 0.0),
    gotchas=["The docs say to connect a 470 uF aluminium electrolytic capacitor across the power input, and to watch the polarity: it can be damaged in reverse.",
             "The docs give an I2C address of 0x20, which a DIP switch can change. The scan shows the address the Unit is set to.",
             "The docs give a maximum load current of 3 A and an external input of 6 to 12 V through the 3.96 terminal. The motor needs its own supply, not the Grove 5 V."],
    title="Unit HBridge v1.1: scan the I2C bus for 0x20",
    sname="hbridge_v11_scan",
    stext=scan("Unit HBridge v1.1: I2C scan (the docs give the address 0x20, changeable by DIP switch).", "0x20"),
    wiring=I2C_WIRING,
    interfaces=("I2C",), category="output")

# ------------------------------------------------------------------ 10. Mini BPS v1.1
unit(
    cid="m5-unit-mini-bps-v1-1", name="M5Stack Unit Mini BPS v1.1", slug="Unit_Mini_BPS_v1.1",
    summary="A barometric pressure Unit (QMP6988 sensor, HT7533 LDO) on PORT A: 30 to 110 kPa with 0.06 Pa resolution over I2C at 0x70, from a 5 V supply.",
    specs=[("SKU", "U090-B"), ("Sensor", "QMP6988"), ("LDO", "HT7533"), ("Pressure Range", "30kPa to 110kPa"),
           ("Relative Pressure Accuracy", "±3.9 Pa (typical, Ultra High Accuracy mode)"), ("Pressure Resolution", "0.06 Pa"),
           ("Temperature Resolution", "0.0002°C"), ("Temperature Range", "-40 ~ 80°C"), ("Communication Interface", "I2C @0x70"),
           ("Operating Voltage", "5v"), ("Product Size", "24.0 x 24.0 x 8.0mm")],
    size=(24.0, 24.0, 8.0),
    pins=i2c_pins(SDA_NOTE, SCL_NOTE),
    chip=("QMP6988 pressure sensor", "The barometric pressure and temperature sensor (docs: QMP6988)."),
    chip_size=(4.0, 4.0, 1.0), chip_at=(-6.0, 0.0),
    gotchas=["The docs give I2C address 0x70 for this Unit. The scan shows what answers on the bus.",
             "The docs give a pressure range of 30 to 110 kPa: readings outside that range are not in the spec.",
             LEVEL_NOTE],
    title="Unit Mini BPS v1.1: scan the I2C bus for 0x70",
    sname="mini_bps_v11_scan",
    stext=scan("Unit Mini BPS v1.1: I2C scan (the docs give the address 0x70).", "0x70"),
    wiring=I2C_WIRING,
    interfaces=("I2C",), category="sensor")
