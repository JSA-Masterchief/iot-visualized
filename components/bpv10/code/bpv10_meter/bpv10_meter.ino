// BPV10 wiring: C -> 5 V, A -> A0, A -> GND through 10 kOhm.
// The anode voltage rises as more light hits the photodiode.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int reading = analogRead(A0);
  Serial.print("light: ");
  Serial.println(reading);
  delay(300);
}
