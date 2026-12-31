// Magnetic knob angle on a SparkFun Thing Plus ESP32.
// AS5600 at I2C address 0x36 and OLED at 0x3C on SDA / SCL.
// Zero button on GPIO27 (to GND).
// The AS5600 angle register pair is ANGLE high at 0x0E and low at 0x0F (12-bit).
// Status register 0x0B bit 5 is MD (magnet detected).

#include <Wire.h>
#include <Adafruit_SSD1306.h>

const uint8_t AS5600_ADDR = 0x36;
const int BTN_PIN = 27;

Adafruit_SSD1306 display(128, 32, &Wire, -1);
int zeroRaw = 0;
bool lastBtn = HIGH;

int readRawAngle() {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(0x0E);
  if (Wire.endTransmission(false) != 0) return -1;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)2) != 2) return -1;
  uint16_t hi = Wire.read();
  uint16_t lo = Wire.read();
  return ((hi & 0x0F) << 8) | lo;
}

bool magnetDetected() {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(0x0B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)1) != 1) return false;
  uint8_t status = Wire.read();
  return (status & 0x20) != 0;
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  Wire.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  zeroRaw = readRawAngle();
  if (zeroRaw < 0) zeroRaw = 0;
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  int raw = readRawAngle();
  bool magnet = magnetDetected();

  if (lastBtn == HIGH && b == LOW && raw >= 0) {
    zeroRaw = raw;
    Serial.println("Zero set");
  }
  lastBtn = b;

  int deg = 0;
  if (raw >= 0) deg = ((raw - zeroRaw + 4096) % 4096) * 360 / 4096;

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  if (!magnet) {
    display.setTextSize(1);
    display.print("NO MAGNET");
  } else {
    display.print(deg);
    display.print(" deg");
  }
  display.setTextSize(1);
  display.setCursor(0, 24);
  display.print("raw ");
  display.print(raw);
  display.print("  btn = zero");
  display.display();

  Serial.printf("raw=%d deg=%d magnet=%d\n", raw, deg, magnet);
  delay(100);
}
