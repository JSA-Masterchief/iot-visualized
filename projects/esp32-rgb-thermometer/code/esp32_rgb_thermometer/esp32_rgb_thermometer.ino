// Colour thermometer on a LOLIN D32.
// DS18B20 on GPIO4 (4.7 kOhm pull-up to 3V3). RGB LED, common cathode:
// red GPIO25, green GPIO26, blue GPIO27 (each through 220 Ohm).

#include <OneWire.h>
#include <DallasTemperature.h>

const int BUS_PIN = 4;
const int R_PIN = 25, G_PIN = 26, B_PIN = 27;
const float COLD_C = 15.0;   // blue at or below this
const float HOT_C = 35.0;    // red at or above this

OneWire oneWire(BUS_PIN);
DallasTemperature sensors(&oneWire);

void setColour(uint8_t r, uint8_t g, uint8_t b) {
  ledcWrite(R_PIN, r);
  ledcWrite(G_PIN, g);
  ledcWrite(B_PIN, b);
}

// Blue at COLD_C, through green at the middle, to red at HOT_C.
void colourFor(float t) {
  float f = constrain((t - COLD_C) / (HOT_C - COLD_C), 0.0, 1.0);
  uint8_t r, g, b;
  if (f < 0.5) {
    r = 0;
    g = (uint8_t)(f * 2 * 255);
    b = (uint8_t)((1 - f * 2) * 255);
  } else {
    r = (uint8_t)((f - 0.5) * 2 * 255);
    g = (uint8_t)((1 - (f - 0.5) * 2) * 255);
    b = 0;
  }
  setColour(r, g, b);
}

void setup() {
  Serial.begin(115200);
  ledcAttach(R_PIN, 5000, 8);
  ledcAttach(G_PIN, 5000, 8);
  ledcAttach(B_PIN, 5000, 8);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();
  float t = sensors.getTempCByIndex(0);
  if (t == DEVICE_DISCONNECTED_C) {
    setColour(255, 255, 255);          // white means no probe
    Serial.println("probe missing");
  } else {
    colourFor(t);
    Serial.print("temperature: ");
    Serial.print(t, 2);
    Serial.println(" C");
  }
  delay(1000);
}
