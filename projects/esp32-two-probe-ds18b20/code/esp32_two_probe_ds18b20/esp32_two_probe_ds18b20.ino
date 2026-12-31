// Two DS18B20 probes on one one-wire bus, on a LOLIN D32.
// Bus on GPIO4 (4.7 kOhm pull-up to 3V3 is wired on the board). LED on GPIO19.

#include <OneWire.h>
#include <DallasTemperature.h>

const int BUS_PIN = 4;
const int LED_PIN = 19;
const float DIFF_LIMIT = 2.0;

OneWire oneWire(BUS_PIN);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  sensors.begin();
  Serial.print("Probes found: ");
  Serial.println(sensors.getDeviceCount());
}

void loop() {
  sensors.requestTemperatures();
  float a = sensors.getTempCByIndex(0);
  float b = sensors.getTempCByIndex(1);

  if (a == DEVICE_DISCONNECTED_C || b == DEVICE_DISCONNECTED_C) {
    Serial.println("A probe is missing: check its wires and the pull-up");
    digitalWrite(LED_PIN, LOW);
    delay(1000);
    return;
  }

  float diff = a - b;
  digitalWrite(LED_PIN, abs(diff) > DIFF_LIMIT ? HIGH : LOW);

  Serial.print("A: ");
  Serial.print(a, 2);
  Serial.print(" C   B: ");
  Serial.print(b, 2);
  Serial.print(" C   A-B: ");
  Serial.print(diff, 2);
  Serial.println(" C");
  delay(1000);
}
