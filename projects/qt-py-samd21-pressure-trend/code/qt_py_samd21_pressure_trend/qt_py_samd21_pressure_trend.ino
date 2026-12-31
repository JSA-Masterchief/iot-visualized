// Pressure trend for the Adafruit QT Py SAMD21.
// A BME280 reads pressure every minute. The last ten samples give a
// trend: rising, falling or steady. The OLED shows the result.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const unsigned long SAMPLE_MS = 60000;   // one sample per minute
const int HISTORY = 10;                  // ten samples = ten minutes
const float STEADY_HPA = 0.5;            // change below this counts as steady

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

float history[HISTORY];
int count = 0;
int nextSlot = 0;
unsigned long lastSample = 0;

void showStatus(const char* label, float hpa) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(label);
  display.setCursor(0, 16);
  display.print(hpa, 1);
  display.print(" hPa");
  display.display();
}

void setup() {
  Serial.begin(115200);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (!bme.begin(0x77)) {
    showStatus("NO BME280", 0);
    while (true) {}
  }
  lastSample = millis() - SAMPLE_MS;   // take the first sample now
}

void loop() {
  if (millis() - lastSample < SAMPLE_MS) return;
  lastSample = millis();

  float hpa = bme.readPressure() / 100.0;
  history[nextSlot] = hpa;
  nextSlot = (nextSlot + 1) % HISTORY;
  if (count < HISTORY) count++;

  Serial.print("pressure hPa: ");
  Serial.println(hpa, 2);

  if (count < HISTORY) {
    showStatus("COLLECTING", hpa);
    return;
  }

  // the oldest sample sits in the slot we are about to overwrite next
  float oldest = history[nextSlot];
  float change = hpa - oldest;

  if (change > STEADY_HPA) {
    showStatus("RISING", hpa);
  } else if (change < -STEADY_HPA) {
    showStatus("FALLING", hpa);
  } else {
    showStatus("STEADY", hpa);
  }
}
