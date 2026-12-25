// Grove UV sensor on A0. The wiki's formula: illumination intensity = 307 * Vsig, with Vsig in volts from the SIG pin.
// The Uno's ADC is referenced to 5 V here. Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int UV_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(UV_PIN);
  float vsig = raw * 5.0 / 1023.0;
  float intensity = 307.0 * vsig;
  Serial.print("Vsig = ");
  Serial.print(vsig);
  Serial.print(" V, intensity = ");
  Serial.println(intensity);
  delay(500);
}
