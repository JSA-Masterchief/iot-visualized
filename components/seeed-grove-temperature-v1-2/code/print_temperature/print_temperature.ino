// Grove temperature sensor V1.1/1.2 (NTC thermistor) on A0.
// Constants from the wiki's Python demo: B = 4275 K, R0 = 100 kOhm (the zero power resistance).
// The wiki's C demo writes B as 4275000, which makes the equation read about 25 C for every reading.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

#include <math.h>

const float B = 4275.0;
const float R0 = 100000.0;
const int TEMP_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int a = analogRead(TEMP_PIN);
  float R = 1023.0 / a - 1.0;
  R = R0 * R;
  float temperature = 1.0 / (log(R / R0) / B + 1 / 298.15) - 273.15;
  Serial.print("temperature = ");
  Serial.println(temperature);
  delay(100);
}
