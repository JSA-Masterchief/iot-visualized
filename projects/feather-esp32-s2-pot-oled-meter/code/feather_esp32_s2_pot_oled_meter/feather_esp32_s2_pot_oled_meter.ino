// Pot meter with modes on a Feather ESP32-S2.
// Pot wiper A0, OLED on the default I2C pins (SDA, SCL), LEDs on pins 13, 12, 11, mode button pin 9 to GND,
// buzzer on pin 6.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int POT_PIN = A0;
const int LED_1 = 13;
const int LED_2 = 12;
const int LED_3 = 11;
const int MODE_PIN = 9;
const int BUZZ_PIN = 6;

Adafruit_SSD1306 display(128, 32, &Wire, -1);
int mode = 0;                     // 0 = bar, 1 = percent, 2 = min and max
int minRaw = 4095, maxRaw = 0;
bool lastMode = HIGH;
unsigned long modeDownAt = 0;
bool buzzing = false;

void drawBar(int pct) {
  display.setCursor(0, 0);
  display.setTextSize(1);
  display.print("LEVEL");
  display.drawRect(0, 12, 128, 14, SSD1306_WHITE);
  display.fillRect(2, 14, (124 * pct) / 100, 10, SSD1306_WHITE);
}

void setup() {
  pinMode(LED_1, OUTPUT);
  pinMode(LED_2, OUTPUT);
  pinMode(LED_3, OUTPUT);
  pinMode(MODE_PIN, INPUT_PULLUP);
  analogReadResolution(12);
  Wire.begin();                    // default Feather S2 I2C pins
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  bool m = digitalRead(MODE_PIN);
  if (lastMode == HIGH && m == LOW) modeDownAt = millis();
  if (lastMode == LOW && m == HIGH) {
    if (mode == 2 && millis() - modeDownAt > 2000) {
      minRaw = 4095; maxRaw = 0;                 // long press in min/max view clears it
    } else {
      mode = (mode + 1) % 3;                     // short press cycles the view
    }
  }
  lastMode = m;

  int raw = analogRead(POT_PIN);
  if (raw < minRaw) minRaw = raw;
  if (raw > maxRaw) maxRaw = raw;
  int pct = map(raw, 0, 4095, 0, 100);

  digitalWrite(LED_1, pct >= 33);
  digitalWrite(LED_2, pct >= 66);
  digitalWrite(LED_3, pct >= 95);

  if (pct >= 90 && !buzzing) { tone(BUZZ_PIN, 2000, 80); buzzing = true; }
  if (pct < 85) buzzing = false;

  display.clearDisplay();
  if (mode == 0) {
    drawBar(pct);
  } else if (mode == 1) {
    display.setTextSize(2);
    display.setCursor(10, 8);
    display.print(pct); display.print(" %");
  } else {
    display.setTextSize(1);
    display.setCursor(0, 4);
    display.print("min "); display.print(map(minRaw, 0, 4095, 0, 100)); display.print("%");
    display.setCursor(0, 16);
    display.print("max "); display.print(map(maxRaw, 0, 4095, 0, 100)); display.print("%");
  }
  display.display();
  delay(60);
}
