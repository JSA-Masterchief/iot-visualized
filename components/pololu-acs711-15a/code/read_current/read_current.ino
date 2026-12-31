// Read the current sensor output on A0 and print the current in amps.
// Wiring: VCC -> 5V, GND -> GND, OUT -> A0. The load current flows through IP+ and IP- (not through the Uno).
// Zero point and sensitivity are set below from the product page: Vcc/2 at 0 A (Vcc = 5 V).

const float VCC = 5.0;
const float ZERO_POINT = 2.5;    // volts at 0 A
const float SENSITIVITY = 0.136;   // volts per amp

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * VCC / 1023.0;
  float amps = (v - ZERO_POINT) / SENSITIVITY;
  Serial.print(v, 3);
  Serial.print(" V  ");
  Serial.print(amps, 2);
  Serial.println(" A");
  delay(500);
}
