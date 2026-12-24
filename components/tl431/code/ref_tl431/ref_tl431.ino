// TL431 used as a 2.5 V shunt reference, read on A0 through a 2.2 kOhm resistor from 5V.
// Wiring: CATHODE -> 5V through 2.2 kOhm, and CATHODE -> A0 (the reading point), REF -> CATHODE, ANODE -> GND.
// The Uno's 5 V ADC reads the cathode voltage: expect about 2.5 V.

void setup() {
  Serial.begin(9600);
  analogReference(DEFAULT);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(A0);
  float v = (sum / 16.0) * 5.0 / 1023.0;
  Serial.print("reference voltage about ");
  Serial.print(v, 3);
  Serial.println(" V (datasheet 2.495 V)");
  delay(500);
}
