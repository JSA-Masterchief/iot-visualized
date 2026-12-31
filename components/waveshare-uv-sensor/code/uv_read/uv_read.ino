// Print the analog output (AOUT) of the module. Library-free. Wiring: AOUT to A0.
void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.print("AOUT = ");
  Serial.println(analogRead(A0));
  delay(300);
}
