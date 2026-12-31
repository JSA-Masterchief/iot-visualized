// Storm barometer on an ESP32-S3: BME280 and 128x32 OLED on I2C (SDA GPIO10, SCL GPIO9),
// warning LED on GPIO7 (through 220 Ohm), passive buzzer on GPIO15.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SDA_PIN = 10;
const int SCL_PIN = 9;
const int LED_PIN = 7;
const int BUZZ_PIN = 15;
const int HISTORY = 180;               // one reading a minute for three hours
const float STORM_DROP = 1.0;          // hPa lost over the history window that counts as a warning
const unsigned long SAMPLE_MS = 60000;

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
float history[HISTORY];
int count = 0;                         // readings stored so far
int nextSlot = 0;
unsigned long lastSample = 0;

float oldest() {
  if (count < HISTORY) return history[0];
  return history[nextSlot];            // the slot about to be overwritten holds the oldest reading
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  bme.begin(0x77);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  history[nextSlot] = bme.readPressure() / 100.0;   // first reading straight away
  nextSlot = (nextSlot + 1) % HISTORY;
  count = 1;
  lastSample = millis();
}

void loop() {
  float hPa = bme.readPressure() / 100.0;
  if (millis() - lastSample >= SAMPLE_MS) {
    lastSample = millis();
    history[nextSlot] = hPa;
    nextSlot = (nextSlot + 1) % HISTORY;
    if (count < HISTORY) count++;
  }

  float drop = 0;
  bool storm = false;
  if (count >= 10) {                   // a trend needs at least ten minutes of readings
    drop = oldest() - hPa;
    storm = drop >= STORM_DROP;
  }

  display.clearDisplay();
  display.setCursor(0, 0);
  display.print(hPa, 1);
  display.print(" hPa  ");
  display.print(bme.readTemperature(), 1);
  display.print("C");
  display.setCursor(0, 14);
  if (count < 10) {
    display.print("trend: wait...");
  } else if (storm) {
    display.print("STORM COMING");
  } else {
    display.print("trend: "); display.print(-drop, 1); display.print(" hPa");
  }
  display.display();

  Serial.print("pressure "); Serial.print(hPa, 2);
  Serial.print(" hPa, readings "); Serial.print(count);
  Serial.print(", change "); Serial.println(-drop, 2);

  if (storm) {
    digitalWrite(LED_PIN, HIGH);
    tone(BUZZ_PIN, 900, 250);
    delay(250);
    digitalWrite(LED_PIN, LOW);
    delay(750);
  } else {
    noTone(BUZZ_PIN);
    digitalWrite(LED_PIN, LOW);
    delay(1000);
  }
}
