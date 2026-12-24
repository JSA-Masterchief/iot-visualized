// LM35 on A0: 10 mV per degree C.
// Wiring: +VS -> 5V, VOUT -> A0, GND -> GND

void setup() {
  Serial.begin(9600);
  analogReference(INTERNAL);         // 1.1 V full scale: about 0.1 C per step
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(A0);
  float mv = (sum / 16.0) * 1100.0 / 1023.0;
  Serial.print(mv / 10.0, 1);
  Serial.println(" C");
  delay(1000);
}
