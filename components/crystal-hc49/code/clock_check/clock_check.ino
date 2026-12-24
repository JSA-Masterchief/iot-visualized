// A crystal-clocked board keeps time to a few seconds per day. Print how far
// micros() drifts from millis() as a quick sanity check of the clock source.

void setup() {
  Serial.begin(9600);
}

void loop() {
  unsigned long m0 = millis(), u0 = micros();
  delay(10000);
  long dm = millis() - m0, du = (micros() - u0) / 1000;
  Serial.print("millis "); Serial.print(dm);
  Serial.print("  micros/1000 "); Serial.println(du);
}
