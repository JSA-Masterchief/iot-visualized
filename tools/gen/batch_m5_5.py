"""Batch: M5Stack HATs and one Unit, round 11, group m5stack5.

Every Hat-Bus pin name, I2C address, register, specification and Product Size below was copied from the product's page
on docs.m5stack.com (text downloaded and read in scratchpad/agents/m5stack4/dl/). The Hat-Bus row is the docs' front-view
PinMap text (positions 8 to 1, left to right), placed along the bottom edge by eye.

Parts with a PinMap that is only a picture, or with a GPIO that the text does not name, were left out:
Hat Servo, Hat Vibrator, Hat NeoFlash, Hat RS485, Hat Finger, Hat Proto-Plus, Unit Mini Proto.

Wiring: HATs are 3.3 V I2C or GPIO, so they wire to the 3.3 V ESP32 board (esp32-devkitc), not to the 5 V Uno.
The Unit Hub has 5 V Grove I2C and wires to the Uno. The Hat bus 5V pins are not wired in the examples, because the
docs name them but do not say what they power for each Hat.
"""
from common import S, pin, part, emit

DOCS = "https://docs.m5stack.com/en/"
UNO = "arduino-uno-r3"
ESP = "esp32-devkitc"
ESP_FQBN = "esp32:esp32:esp32"


# ------------------------------------------------------------------ shared pins
def gnd():
    return pin("GND", "GND", "gnd", "Ground. The black wire of the Grove cable. Connect it to your board's ground.", ["black wire"])


def v5():
    return pin("5V", "5V", "power", "5 V supply in (red wire). The docs give 5 V, so supply 5 V.",
               ["red wire"], accepts=[5.0, 5.0])


def sda():
    return pin("SDA", "SDA", "io", "I2C data (yellow wire). Connect it to your board's SDA.", ["yellow wire"], drives_v=0)


def scl():
    return pin("SCL", "SCL", "sig_in", "I2C clock (white wire). Connect it to your board's SCL.", ["white wire"])


def uno_wires(pairs):
    return [{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "5V", "to": f"{UNO}:5V"}] + \
           [{"pin": a, "to": f"{UNO}:{b}"} for a, b in pairs]


def esp_wires(extra=(), i2c=True):
    """3.3 V bus: HAT 3V3 from the board's 3V3 (J2_1), GND to GND (J3_1), SDA on IO21 (J3_6), SCL on IO22 (J3_3)."""
    w = [{"pin": "3V3", "to": f"{ESP}:J2_1"}, {"pin": "GND", "to": f"{ESP}:J3_1"}]
    if i2c:
        w += [{"pin": "I2C_SDA", "to": f"{ESP}:J3_6"}, {"pin": "I2C_SCL", "to": f"{ESP}:J3_3"}]
    return w + list(extra)


# ------------------------------------------------------------------ Hat-Bus pins (names as the docs print them)
BUS_PINS = {
    "3V3": pin("3V3", "3V3", "power", "3.3 V on the Hat-Bus (docs). The host supplies it; the example takes it from the board's 3V3 pin.",
               ["bus pin"], accepts=[3.3, 3.3]),
    "5V": pin("5V", "5V", "power", "5 V on the Hat-Bus (docs). The docs name the pin but do not say what it powers for this Hat, so the example does not wire it.",
              ["bus pin"], accepts=[5.0, 5.0]),
    "5V_IN": pin("5V_IN", "5V_IN", "power", "5 V input on the Hat-Bus (docs name it 5V_IN). The docs do not say what it powers, so the example does not wire it.",
                 ["bus pin"], accepts=[5.0, 5.0]),
    "GND": pin("GND", "GND", "gnd", "Ground on the Hat-Bus.", ["bus pin"]),
    "I2C_SDA": pin("I2C_SDA", "I2C_SDA", "io", "I2C data on the Hat-Bus (docs name it I2C_SDA).", ["bus pin"], drives_v=0),
    "I2C_SCL": pin("I2C_SCL", "I2C_SCL", "sig_in", "I2C clock on the Hat-Bus (docs name it I2C_SCL).", ["bus pin"]),
    "I2S_BCLK": pin("I2S_BCLK", "I2S_BCLK", "sig_in", "I2S bit clock on the Hat-Bus (docs name it I2S_BCLK).", ["bus pin"]),
    "I2S_LRCK": pin("I2S_LRCK", "I2S_LRCK", "sig_in", "I2S word select (left/right clock) on the Hat-Bus (docs name it I2S_LRCK).", ["bus pin"]),
    "I2S_DOUT": pin("I2S_DOUT", "I2S_DOUT", "sig_in", "I2S audio data on the Hat-Bus (docs name it I2S_DOUT). The amplifier receives it, so the host's data-out pin goes here.", ["bus pin"]),
    "BAT": pin("BAT", "BAT", "io", "Battery pin on the Hat-Bus (docs name it BAT). The docs do not say which way it flows for this Hat, so the example does not wire it.",
               ["bus pin"]),
    "G0": pin("G0", "G0", "strap", "GPIO 0 on the Hat-Bus (docs). It is a boot pin: a load that pulls it low at reset keeps the chip from starting normally.",
              ["bus pin"]),
    "G26": pin("G26", "G26", "gpio", "GPIO 26 on the Hat-Bus (docs). A normal input or output pin on the host.", ["bus pin"]),
    "G36": pin("G36", "G36", "input", "GPIO 36 on the Hat-Bus (docs). Input only: it cannot drive an output and has no internal pull-up or pull-down.",
               ["bus pin"]),
}
BUS_ADC = ["NC", "3V3", "NC", "I2C_SDA", "NC", "I2C_SCL", "NC", "GND"]
BUS_I2C = BUS_ADC


# ------------------------------------------------------------------ sketches
SCAN_TPL = """// @TITLE@
// Scans the I2C bus on SDA = GPIO 21 and SCL = GPIO 22 and prints each address that answers.
// Expected on this Hat: @ADDR@.
// Board: any ESP32 with the esp32:esp32:esp32 core (3.3 V logic). Wiring: HAT 3V3, GND, SDA, SCL.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check 3V3, GND, SDA and SCL.");
  Serial.println("---");
  delay(3000);
}
"""


def scan(title, addr):
    return SCAN_TPL.replace("@TITLE@", title).replace("@ADDR@", addr)


ADC_RAW = """// Hat ADC v1.1: reads 3 raw bytes from the ADS1110 at I2C address 0x48 and prints them in hex.
// The docs give the address but not the data format, so this sketch does not turn the bytes into volts.
// Board: any ESP32 with the esp32:esp32:esp32 core (3.3 V logic). Wiring: HAT 3V3, GND, SDA = GPIO 21, SCL = GPIO 22.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  Serial.println("Reading the ADS1110 at 0x48");
}

void loop() {
  Wire.requestFrom(0x48, 3);
  Serial.print("raw:");
  while (Wire.available()) {
    byte b = Wire.read();
    Serial.print(b < 16 ? " 0" : " ");
    Serial.print(b, HEX);
  }
  Serial.println();
  delay(1000);
}
"""

SERVO_8 = """// Hat 8Servos v1.1 on I2C address 0x36. Register map from the docs:
//   0x00 to 0x07 = CH1 to CH8 angle, 0 to 180
//   0x30         = MOS servo power control, 0 = off, 1 = on
// Board: any ESP32 with the esp32:esp32:esp32 core. Wiring: HAT 3V3, GND, SDA = GPIO 21, SCL = GPIO 22.
// The servos are not connected in this sketch: attach one to channel 1 before you run it.
#include <Wire.h>

const byte ADDR = 0x36;

void writeReg(byte reg, byte value) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  writeReg(0x30, 1);
  Serial.println("Servo power on. Sweeping CH1 between 0 and 180 degrees.");
}

void loop() {
  writeReg(0x00, 0);
  delay(1000);
  writeReg(0x00, 90);
  delay(1000);
  writeReg(0x00, 180);
  delay(1000);
}
"""

SPK2_TONE = """// Hat SPK2 (MAX98357A I2S amplifier): plays a 1 kHz tone through the Hat's speaker.
// Board: any ESP32 with the esp32:esp32:esp32 core, which includes the driver/i2s.h legacy I2S API.
// Wiring: HAT 3V3 and GND, I2S_BCLK = GPIO 26, I2S_LRCK = GPIO 25, I2S_DOUT = GPIO 27.
#include <driver/i2s.h>
#include <math.h>

const i2s_port_t PORT = I2S_NUM_0;
const int SAMPLE_RATE = 16000;
const int TONE_HZ = 1000;
int16_t buf[512];
double phase = 0.0;

void setup() {
  Serial.begin(115200);
  i2s_config_t cfg = {
    .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX),
    .sample_rate = SAMPLE_RATE,
    .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
    .channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT,
    .communication_format = I2S_COMM_FORMAT_STAND_I2S,
    .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
    .dma_buf_count = 8,
    .dma_buf_len = 256,
    .use_apll = false,
    .tx_desc_auto_clear = true,
    .fixed_mclk = 0
  };
  i2s_pin_config_t pins = {
    .bck_io_num = 26,
    .ws_io_num = 25,
    .data_out_num = 27,
    .data_in_num = I2S_PIN_NO_CHANGE
  };
  i2s_driver_install(PORT, &cfg, 0, NULL);
  i2s_set_pin(PORT, &pins);
  Serial.println("Playing a 1 kHz tone");
}

void loop() {
  for (int i = 0; i < 256; i++) {
    int16_t s = (int16_t)(8000.0 * sin(phase));
    buf[2 * i] = s;
    buf[2 * i + 1] = s;
    phase += 2.0 * PI * TONE_HZ / SAMPLE_RATE;
    if (phase > 2.0 * PI) phase -= 2.0 * PI;
  }
  size_t written = 0;
  i2s_write(PORT, buf, sizeof(buf), &written, portMAX_DELAY);
}
"""

PROTO_LOOP = """// Hat Proto: sets G26 high and low once a second and prints the level read on G36.
// Board: any ESP32 with the esp32:esp32:esp32 core. Wiring: HAT G26 to GPIO 26, HAT G36 to GPIO 36 (input only).
// Join the Hat's G26 and G36 holes with a jumper wire to see the reading follow the output.
const int OUT_PIN = 26;
const int IN_PIN = 36;
bool level = false;

void setup() {
  Serial.begin(115200);
  pinMode(OUT_PIN, OUTPUT);
  pinMode(IN_PIN, INPUT);
}

void loop() {
  level = !level;
  digitalWrite(OUT_PIN, level ? HIGH : LOW);
  delay(50);
  Serial.print("G26 out ");
  Serial.print(level ? "HIGH" : "LOW");
  Serial.print("   G36 read ");
  Serial.println(digitalRead(IN_PIN) ? "HIGH" : "LOW");
  delay(950);
}
"""

HUB_SCAN_UNO = """// Unit Hub: scans the I2C bus behind the hub and prints each address that answers.
// Plug a sensor into one of the hub's three output ports to see it. With nothing attached, the scan finds nothing.
// Wiring: the hub's input port to the Uno: GND to GND, red to 5V, yellow to SDA, white to SCL.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check the hub's input port and the wires.");
  Serial.println("---");
  delay(3000);
}
"""


# ------------------------------------------------------------------ geometry helpers
def camera(W, D):
    return [round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34]


def hat(*, cid, name, category, summary, interfaces, specs, size, slug, bus, tops, parts, gotchas, code_title,
        sketch_name, sketch_text, wiring, notes_extra=""):
    """bus: the 8 Hat-Bus names in the docs' front-view order (position 8 to 1, left to right); 'NC' is skipped."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "hat/" + slug,
                 "Hat-Bus pin names (front-view PinMap text), I2C address, specifications and Product Size, read from this page")
    pins = []
    pad_lines = []
    for k, bname in enumerate(bus):
        if bname == "NC":
            continue
        x = round((k - 3.5) * 2.54, 2)
        y = round(-D / 2 + 2.5, 2)
        pins.append(BUS_PINS[bname])
        pad_lines.append(f'kit.cyl("pad_{bname}", 0.45, 0.05, {x}, {y}, PCB_T, P["gold"], 16)')
        pad_lines.append(f'kit.pin_anchor("{bname}", {x}, {y}, PCB_T + 0.6)')
    top_lines = []
    for tid, w, d, h, x, y, m in tops:
        top_lines.append(f'kit.box("{tid}", {w}, {d}, {h}, {x}, {y}, PCB_T, P["{m}"], 0.1)')
        top_lines.append(f'kit.part_anchor("{tid}", {x}, {y}, PCB_T + {h})')
    build_py = f'''"""{name}. Units: mm, Z up, board bottom at z=0.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
{chr(10).join(top_lines)}
{chr(10).join(pad_lines)}
kit.export()
'''
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas,
                model_notes=("Overall size " + f"{W} x {D} x {H} mm is exact, from the docs Product Size. " +
                             "The Hat-Bus pin names and their front-view order are from the docs PinMap text. "
                             "The bus pin positions along the bottom edge are placed by eye (about 0.5 mm). "
                             "The chips, the case and the parts on top are simple boxes, placed by eye. " + notes_extra).strip(),
                sources=[docs_src], code=dict(title=code_title, fqbn=ESP_FQBN, libraries=[]),
                wiring=wiring)
    emit(cid, build_py, data, sketch_name, sketch_text)


def unit_hub(*, cid, name, summary, specs, size, slug, pins, parts, gotchas, code_title, sketch_name, sketch_text,
             wiring, notes_extra):
    """A Grove unit with one HY2.0-4P input port drawn as a pin row. Boxes and the case are placed by eye."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "unit/" + slug,
                 "Specifications, Product Size and the port description, read from this page")
    pids = [p["id"] for p in pins]
    build = f'''"""{name}. Units: mm, Z up.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove housing and the connector are placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = {pids!r}
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
'''
    notes = ("Overall size is exact, from the docs Product Size. The input port is HY2.0-4P (Grove). "
             "The docs' text does not print the wire colours of the port; the order shown (black GND, red 5V, yellow SDA, white SCL) "
             "is the HY2.0-4P colour code used by the other M5Stack units in this library, not a figure from this page. "
             "The three output ports are not modelled as pins; the docs say they are directly connected to the input port. "
             "The case and the connector are placed by eye. " + notes_extra).strip()
    data = dict(name=name, category="module", summary=summary, interfaces=["I2C"], camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id="connector", name="Grove connector (HY2.0-4P)", text="The 4-wire cable socket for the input port.")] +
                      [dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas, model_notes=notes, sources=[docs_src],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch_text)


# ================================================================== HATs
hat(cid="m5-hat-adc-v11", name="M5Stack Hat ADC v1.1", category="sensor",
    summary="A 16-bit ADC Hat for StickC (ADS1110) that measures a voltage from 0 to 12 V at gain 1 and reports it over I2C at 0x48.",
    interfaces=["I2C"],
    specs=[("ADC chip", "ADS1110, 16-bit delta-sigma"), ("Gain", "1, 2, 4 or 8"), ("Data rate", "15 to 240 SPS"),
           ("Input", "DC 0 to 12 V at gain 1, ground-referenced (docs)"), ("I2C address", "0x48"),
           ("Product size", "24.0 x 24.9 x 13.7 mm")],
    size=(24.0, 24.9, 13.7), slug="Hat_ADC_v1.1", bus=BUS_ADC,
    tops=[("adc", 5.0, 5.0, 1.0, -4.0, 0.0, "ic"), ("terminal", 8.0, 6.0, 6.0, 6.0, 0.0, "plastic")],
    parts=[("adc", "ADS1110", "The 16-bit converter. The docs say it has an internal 2.048 V reference, so its range is set by the gain."),
           ("terminal", "Input terminal (HT3.96-2P)", "The two-pole terminal for the voltage to measure. The docs text does not name its two poles, so they are not modelled as pins.")],
    gotchas=["The input is ground-referenced: the docs say the negative terminal is tied to GND. Measure voltages that share the Hat's ground.",
             "The docs give 0 to 12 V as the range at gain 1. Higher gains give a smaller range, so do not raise the gain and expect more input voltage.",
             "The sketch prints the raw bytes only. The docs do not give the data format, so read the ADS1110 datasheet before you turn the bytes into volts."],
    code_title="Print the raw ADS1110 bytes at 0x48", sketch_name="hat_adc_raw",
    sketch_text=ADC_RAW, wiring=esp_wires(),
    notes_extra="The input terminal is not modelled as pins: the docs text does not name its poles.")

hat(cid="m5-hat-dac2", name="M5Stack Hat DAC2", category="module",
    summary="A two-channel 15-bit DAC Hat (GP8413) for StickC that outputs 0 to 5 V or 0 to 10 V per channel, set over I2C.",
    interfaces=["I2C"],
    specs=[("DAC chip", "GP8413, 15-bit"), ("Channels", "2"), ("Output range", "0 to 5 V or 0 to 10 V per channel (docs)"),
           ("Output error", "below 0.2 %"), ("I2C address", "0x58 to 0x5F, default 0x59 (set by A0, A1, A2)"),
           ("Product size", "35.0 x 24.0 x 13.7 mm")],
    size=(35.0, 24.0, 13.7), slug="Hat_DAC2", bus=BUS_I2C,
    tops=[("dac", 6.0, 6.0, 1.2, -6.0, 0.0, "ic"), ("terminal", 14.0, 8.0, 6.0, 9.0, 0.0, "plastic")],
    parts=[("dac", "GP8413 DAC", "The 15-bit converter with its two output channels. It shares ground with the host."),
           ("terminal", "Output terminal (HT3.96-4P)", "The four-pole output terminal. The docs text does not name its poles, so they are not modelled as pins.")],
    gotchas=["The address is set by A0, A1 and A2. The docs say a resistor to the pin reads as high and an open pin reads as low. The default is 0x59.",
             "The docs give 0 to 10 V as the maximum output. Check the load on each channel before you connect it.",
             "The output terminal is not modelled as pins: the docs text does not name its four poles."],
    code_title="Scan the Hat-Bus I2C address", sketch_name="hat_dac2_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the DAC2.", "0x59 (default)"),
    wiring=esp_wires(),
    notes_extra="The output terminal is not modelled as pins; the example only scans the bus.")

hat(cid="m5-hat-thermal", name="M5Stack Hat Thermal", category="sensor",
    summary="An infrared thermal imaging Hat for StickC built around an MLX90640 (32 x 24 pixels), read over I2C at 0x33.",
    interfaces=["I2C"],
    specs=[("Sensor", "MLX90640 thermopile array, 32 x 24 pixels"), ("I2C address", "0x33"),
           ("Field of view", "110 x 75 degrees"), ("Temperature range", "-40 to 300 C"), ("Accuracy", "+-1.5 C (docs)"),
           ("Refresh rate", "0.5 to 64 Hz"), ("Product size", "25.0 x 24.0 x 13.7 mm")],
    size=(25.0, 24.0, 13.7), slug="Hat_Thermal", bus=BUS_I2C,
    tops=[("sensor", 6.0, 6.0, 2.0, -4.0, 0.0, "ic"), ("lens", 9.0, 9.0, 3.0, 5.0, 0.0, "plastic")],
    parts=[("sensor", "MLX90640", "The thermopile array that measures surface temperature across 32 x 24 points."),
           ("lens", "Infrared lens", "The lens over the array. It sets the 110 x 75 degree field of view that the docs give.")],
    gotchas=["The docs give the address 0x33. The scan confirms that the sensor answers; the 32 x 24 data format is in the MLX90640 datasheet, not on this page.",
             "The docs list an accuracy of +-1.5 C. That is the docs' figure, not a calibration of your own target.",
             "The Hat uses the 3.3 V bus. Do not feed it 5 V."],
    code_title="Scan the Hat-Bus I2C address", sketch_name="hat_thermal_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the Thermal Hat.", "0x33"),
    wiring=esp_wires())

hat(cid="m5-hat-yun", name="M5Stack Hat Yun", category="sensor",
    summary="A cloud-shaped environment Hat for StickC with an SHT20 (temperature, humidity), a BMP280 (pressure), a photoresistor and 14 RGB LEDs, all on one I2C bus.",
    interfaces=["I2C"],
    specs=[("MCU", "STM32F030F4P6"), ("I2C addresses", "SHT20 0x40, BMP280 0x76, Yun controller 0x38"),
           ("LEDs", "14 x SK6812 4020 RGB"), ("Sensors", "SHT20, BMP280, photoresistor"), ("Product size", "75 x 55 x 5 mm")],
    size=(75.0, 55.0, 5.0), slug="Hat_Yun", bus=["5V_IN", "3V3", "NC", "I2C_SDA", "NC", "I2C_SCL", "NC", "GND"],
    tops=[("sht20", 6.0, 6.0, 1.5, -26.0, 0.0, "white"), ("mcu", 6.0, 6.0, 1.5, 0.0, 0.0, "ic"),
          ("bmp280", 4.0, 4.0, 1.2, 24.0, 0.0, "ic"), ("leds", 40.0, 8.0, 0.8, 0.0, 16.0, "white")],
    parts=[("sht20", "SHT20", "The temperature and humidity sensor on the top layer of the cloud."),
           ("mcu", "STM32F030F4P6", "The controller that reads the sensors and drives the LEDs."),
           ("bmp280", "BMP280", "The pressure sensor. The docs' table prints it as BMM280; the datasheet list names BMP280."),
           ("leds", "14 RGB LEDs", "The SK6812 LEDs along the top edge of the cloud.")],
    gotchas=["The docs list three I2C addresses on this Hat: 0x40, 0x76 and 0x38. The scan should find all three.",
             "The docs give 5V_IN on the Hat-Bus but do not say what it powers. The example uses the 3.3 V bus only.",
             "The LEDs are driven by the Hat's own controller. The docs give no LED register map, so this batch does not control them."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_yun_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the Yun Hat.", "0x38, 0x40 and 0x76"),
    wiring=esp_wires(),
    notes_extra="The cloud outline is a flat box, placed by eye.")

hat(cid="m5-hat-proto", name="M5Stack Hat Proto", category="basic",
    summary="A 35 x 24 mm perforated prototype Hat for StickC with 2.54 mm holes, with the Hat-Bus pins G26, G36 and G0 brought out to the board.",
    interfaces=["GPIO"],
    specs=[("Holes", "40 holes at 2.54 mm pitch, 1 mm hole size"), ("Bus GPIO", "G0, G26, G36"),
           ("Product size", "35.0 x 24.0 x 13.7 mm"), ("Package", "Hat Proto, double-sided tape")],
    size=(35.0, 24.0, 13.7), slug="Hat_Proto",
    bus=["5V_IN", "3V3", "BAT", "G0", "G36", "G26", "5V", "GND"],
    tops=[("grid", 30.0, 19.0, 0.3, 0.0, 1.0, "pcb_blue")],
    parts=[("grid", "Perforated board", "The 2.54 mm hole grid you solder to. The holes are not modelled.")],
    gotchas=["G0 is a boot pin. A load that pulls it low at reset keeps the chip from starting normally.",
             "G36 is input only. It cannot drive an LED or a relay, and it has no internal pull-up or pull-down, so add your own resistor.",
             "The docs do not say which holes are wired to which Hat-Bus pin. Test each pin with a meter before you rely on it."],
    code_title="Toggle G26 and read G36", sketch_name="hat_proto_loop",
    sketch_text=PROTO_LOOP,
    wiring=esp_wires(extra=[{"pin": "G26", "to": f"{ESP}:J2_10"}, {"pin": "G36", "to": f"{ESP}:J2_3"}], i2c=False),
    notes_extra="The holes are not modelled, only the bus pins and the board.")

hat(cid="m5-hat-mini-encoderc", name="M5Stack Hat Mini EncoderC", category="module",
    summary="A 30-step rotary encoder Hat for StickC with a push button, an SK6812 RGB LED and a 200 mAh battery, read over I2C at 0x42.",
    interfaces=["I2C"],
    specs=[("MCU", "STM32F030F4P6"), ("Encoder", "30 pulses per turn, with a push button"), ("LED", "SK6812-3535 RGB"),
           ("I2C address", "0x42"), ("Power", "3.3 V"), ("Battery", "200 mAh"), ("Product size", "81.1 x 29.0 x 24.0 mm")],
    size=(81.1, 29.0, 24.0), slug="Hat_Mini_EncoderC",
    bus=["NC", "3V3", "BAT", "I2C_SDA", "NC", "I2C_SCL", "5V", "GND"],
    tops=[("body", 30.0, 24.0, 6.0, 22.0, 0.0, "plastic"), ("knob", 12.0, 12.0, 8.0, -18.0, 0.0, "steel")],
    parts=[("body", "Encoder body", "The housing with the LEGO-compatible mounting holes and the battery inside."),
           ("knob", "Rotary knob", "The knob you turn and press. It is a 30-pulse encoder (docs).")],
    gotchas=["The docs give the I2C address 0x42, not the register map. Scan first; do not guess the registers.",
             "The Hat uses the 3.3 V bus. Do not feed it 5 V.",
             "The BAT pin is on the bus, but the docs do not say which way it flows for this Hat, so the example leaves it unwired."],
    code_title="Scan the Hat-Bus I2C address", sketch_name="hat_encoderc_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the Mini EncoderC.", "0x42"),
    wiring=esp_wires())

hat(cid="m5-hat-8servos-v11", name="M5Stack Hat 8Servos v1.1", category="module",
    summary="An 8-channel servo driver Hat for StickC with its own 700 mAh battery and a MOSFET servo power switch, controlled over I2C at 0x36.",
    interfaces=["I2C"],
    specs=[("MCU", "STM32F030F4P6"), ("Channels", "8 servo outputs"), ("Battery", "16340 or 18350, 700 mAh (included)"),
           ("Load", "8 channels together: 4.2 V at 1.3 A (docs)"), ("I2C address", "0x36"),
           ("Product size", "52.0 x 24.0 x 25.0 mm")],
    size=(52.0, 24.0, 25.0), slug="Hat_8Servos_v1.1",
    bus=["NC", "3V3", "BAT", "I2C_SDA", "NC", "I2C_SCL", "NC", "GND"],
    tops=[("mcu", 6.0, 6.0, 1.5, -16.0, 0.0, "ic"), ("battery", 14.0, 10.0, 12.0, 6.0, 0.0, "steel")],
    parts=[("mcu", "STM32F030F4P6", "The controller that makes the 8 PWM signals."),
           ("battery", "16340 or 18350 cell", "The 700 mAh cell that powers the servos. The cell is a plain box here.")],
    gotchas=["The servo power MOSFET is off at start. The docs' register 0x30 turns it on (1) or off (0), so write 1 before the servos should move.",
             "The angle registers 0x00 to 0x07 take 0 to 180. The docs give the pulse-width registers 0x10 to 0x1E as 500 to 2500, 2 bytes each.",
             "The docs give 1.3 A as the load for all 8 channels together. Stalled servos add to this figure."],
    code_title="Power the servos and sweep CH1", sketch_name="hat_8servos_sweep",
    sketch_text=SERVO_8, wiring=esp_wires(),
    notes_extra="The servo connectors are not modelled as pins: the docs text does not give their pinout.")

hat(cid="m5-hat-spk2", name="M5Stack Hat SPK2", category="output",
    summary="A 1 W speaker Hat for StickC with a MAX98357A I2S amplifier. The host sends digital audio over I2S, 8 kHz to 96 kHz.",
    interfaces=["I2S"],
    specs=[("Amplifier", "MAX98357A, I2S digital input"), ("Speaker", "1 W mono"), ("Bit depth", "16, 24 or 32 bits"),
           ("Sample rate", "8 kHz to 96 kHz"), ("Supply", "3.3 V from the host 3V3 pin"),
           ("Product size", "24.0 x 18.6 x 13.7 mm")],
    size=(24.0, 18.6, 13.7), slug="Hat_SPK2",
    bus=["NC", "3V3", "NC", "I2S_LRCK", "I2S_DOUT", "I2S_BCLK", "NC", "GND"],
    tops=[("amp", 4.0, 4.0, 1.0, -6.0, 0.0, "ic"), ("speaker", 12.0, 12.0, 4.0, 4.0, 0.0, "steel")],
    parts=[("amp", "MAX98357A", "The I2S amplifier that drives the speaker. It has no analog input."),
           ("speaker", "1 W speaker", "The mono speaker.")],
    gotchas=["This Hat is I2S, not analog. A PWM or DAC pin does not drive it; the sketch sends I2S frames.",
             "The docs name the audio line I2S_DOUT. Connect the host's I2S data-out pin to it, not the data-in pin.",
             "The docs give short-circuit and thermal protection. They do not give a volume setting: keep the sound level in your sketch."],
    code_title="Play a 1 kHz tone over I2S", sketch_name="hat_spk2_tone",
    sketch_text=SPK2_TONE,
    wiring=esp_wires(extra=[{"pin": "I2S_BCLK", "to": f"{ESP}:J2_10"}, {"pin": "I2S_LRCK", "to": f"{ESP}:J2_9"},
                            {"pin": "I2S_DOUT", "to": f"{ESP}:J2_11"}], i2c=False),
    notes_extra="The speaker is a box here, placed by eye.")


# ================================================================== Unit
unit_hub(cid="m5-unit-hub", name="M5Stack Unit Hub",
    summary="A HY2.0-4P (Grove) expander that turns one port into three, so several I2C units with different addresses can share one port.",
    specs=[("Ports", "1 input and 3 output HY2.0-4P (Grove) ports"), ("Wiring", "the input port's four wires are connected to all three output ports (docs: directly connected)"),
           ("Product size", "32.0 x 24.0 x 10.8 mm"), ("Package", "1 x Unit Hub, 1 x 20 cm HY2.0-4P cable")],
    size=(32.0, 24.0, 10.8), slug="Unit_Hub",
    pins=[gnd(), v5(), sda(), scl()],
    parts=[],
    gotchas=["The docs say the three output ports are directly connected. Treat all four ports as one bus: two devices with the same address will clash.",
             "All devices on the hub share the same four wires, including the power wire. Add up the devices' current draw before you connect them.",
             "The docs do not describe the hub as isolating one port from another. A short on one output port affects the whole bus."],
    code_title="Scan the I2C bus behind the hub", sketch_name="unit_hub_scan",
    sketch_text=HUB_SCAN_UNO,
    wiring=uno_wires([("SDA", "SDA"), ("SCL", "SCL")]),
    notes_extra="The output ports are not modelled as pins. The three output ports are described in the text only.")
