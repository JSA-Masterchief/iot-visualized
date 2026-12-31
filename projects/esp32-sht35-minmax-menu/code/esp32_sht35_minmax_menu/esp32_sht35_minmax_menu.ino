// Temperature and humidity memory on an ESP32. SHT35 at 0x44 and SSD1306 OLED at 0x3C on GPIO21 SDA / GPIO22 SCL.
// View button GPIO26 (cycles NOW, MIN, MAX), clear button GPIO27 (resets MIN and MAX), buzzer GPIO25.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 display(128, 64, &Wire, -1);

const int PIN_VIEW = 26;
const int PIN_CLEAR = 27;
const int PIN_BUZZ = 25;
const uint8_t SHT_ADDR = 0x44;
const float HOT_C = 30.0;

float nowT = 0, nowH = 0;
float minT = 0, maxT = 0, minH = 0, maxH = 0;
bool haveMemory = false;
int view = 0;                  // 0 = now, 1 = min, 2 = max
bool lastView = HIGH;
bool lastClear = HIGH;
unsigned long lastReadMs = 0;
unsigned long lastBeepMs = 0;
bool beepOn = false;

// One single-shot high repeatability measurement. Returns false if the sensor does not answer.
bool readSht(float &tempC, float &rh) {
  Wire.beginTransmission(SHT_ADDR);
  Wire.write(0x2C);
  Wire.write(0x06);
  if (Wire.endTransmission() != 0) return false;
  delay(20);
  if (Wire.requestFrom((int)SHT_ADDR, 6) != 6) return false;
  uint8_t d[6];
  for (int i = 0; i < 6; i++) d[i] = Wire.read();
  uint16_t rawT = ((uint16_t)d[0] << 8) | d[1];
  uint16_t rawH = ((uint16_t)d[3] << 8) | d[4];
  tempC = -45.0 + 175.0 * rawT / 65535.0;
  rh = 100.0 * rawH / 65535.0;
  return true;
}

void rememberReading() {
  if (!haveMemory) {
    minT = maxT = nowT;
    minH = maxH = nowH;
    haveMemory = true;
    return;
  }
  if (nowT < minT) minT = nowT;
  if (nowT > maxT) maxT = nowT;
  if (nowH < minH) minH = nowH;
  if (nowH > maxH) maxH = nowH;
}

void checkButtons() {
  bool v = digitalRead(PIN_VIEW);
  if (lastView == HIGH && v == LOW) {
    view = (view + 1) % 3;
  }
  lastView = v;

  bool c = digitalRead(PIN_CLEAR);
  if (lastClear == HIGH && c == LOW) {
    haveMemory = false;      // the next reading starts a fresh min and max
  }
  lastClear = c;
}

void drawScreen() {
  float t = nowT, h = nowH;
  const char *label = "NOW";
  if (view == 1) { t = minT; h = minH; label = "MIN"; }
  if (view == 2) { t = maxT; h = maxH; label = "MAX"; }

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(label);
  if (!haveMemory && view != 0) display.print(" (cleared)");
  display.setCursor(0, 14);
  display.setTextSize(2);
  display.print(t, 1);
  display.print(" C");
  display.setCursor(0, 40);
  display.print(h, 1);
  display.print(" %RH");
  display.setTextSize(1);
  display.setCursor(0, 56);
  display.print("view:GPIO26  clr:27");
  display.display();
}

void buzzer() {
  if (nowT < HOT_C) {
    digitalWrite(PIN_BUZZ, LOW);
    beepOn = false;
    return;
  }
  if (millis() - lastBeepMs > 300) {
    lastBeepMs = millis();
    beepOn = !beepOn;
    digitalWrite(PIN_BUZZ, beepOn ? HIGH : LOW);
  }
}

void setup() {
  pinMode(PIN_VIEW, INPUT_PULLUP);
  pinMode(PIN_CLEAR, INPUT_PULLUP);
  pinMode(PIN_BUZZ, OUTPUT);
  digitalWrite(PIN_BUZZ, LOW);
  Serial.begin(115200);

  Wire.begin(21, 22);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED not found at 0x3C");
    while (true) {
    }
  }
  display.clearDisplay();
  display.display();
}

void loop() {
  checkButtons();

  if (millis() - lastReadMs > 1000) {
    lastReadMs = millis();
    if (readSht(nowT, nowH)) {
      rememberReading();
      Serial.print("T ");
      Serial.print(nowT);
      Serial.print(" C  RH ");
      Serial.println(nowH);
    } else {
      Serial.println("SHT35 not answering at 0x44: run an I2C scan");
    }
    drawScreen();
  }
  buzzer();
  delay(10);
}
