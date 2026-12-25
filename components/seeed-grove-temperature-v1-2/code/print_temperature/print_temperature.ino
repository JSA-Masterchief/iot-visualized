// Grove temperature sensor V1.1/1.2 (NTC thermistor) on A0.
// Constants and the equation are from the wiki's demo: B = 4275000, R0 = 100 kOhm (the zero power resistance).
// B is declared as long here, because 4275000 does not fit in a 16-bit int on an AVR Uno.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

#include <math.h>

const long B = 4275000;
const long R0 = 100000;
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
